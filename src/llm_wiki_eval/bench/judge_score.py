"""Tests the judge alone: its Verdict on Claims whose right Verdict is known, against whole Raw
Sources, so that neither extraction nor retrieval plays a part.

A reader turns its file into `JudgeCase`s; everything after that is the same for every reader.
"""

from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from functools import partial
from typing import Literal

from pydantic import computed_field

from llm_wiki_eval.bench.entries import Evidence
from llm_wiki_eval.bench.labels import LabelsDocument
from llm_wiki_eval.checks import (
    VERDICT_TOKENS,
    CallTexts,
    Checkpoints,
    Progress,
    Step,
    Workers,
    expected_tokens,
    judging_order,
    line_of,
    linked_raw_sources,
    shared_texts,
)
from llm_wiki_eval.core import (
    LLM,
    Claim,
    FrozenModel,
    JointVerdict,
    JudgedClaim,
    LLMCall,
    LLMUsage,
    Location,
    NotJudgedClaim,
    SourceVerdict,
    Verdict,
)
from llm_wiki_eval.judge import (
    COMPARE_PROMPT_CHARS,
    JUDGE_PROMPT_CHARS,
    ComparisonJudge,
    Judge,
)
from llm_wiki_eval.wiki import Wiki


@dataclass(frozen=True)
class JudgeCase:
    """A Claim whose right Verdict is known, with what the judge is shown."""

    claim: Claim
    article_passage: str
    """The text around the Claim. Only Comparative Claims are judged with it."""
    raw_texts: Mapping[str, str]
    """The whole text of each Raw Source to judge against, by path. At least one."""
    expected: Verdict
    reason: str | None = None
    """Why the expected Verdict is right, if recorded."""
    evidence: tuple[Evidence, ...] = ()
    """Quotes for the expected Verdict, if recorded."""
    texts_publishable: bool = True
    """Whether the results may hold the `raw_texts`, or must only name them."""

    @property
    def compared(self) -> bool:
        """Judged once against all Raw Sources together, as `eval` does, not against each."""
        return self.claim.comparative and len(self.raw_texts) > 1

    @property
    def judged_against(self) -> tuple[CallTexts, ...]:
        """The texts of each judge call."""
        texts = tuple(self.raw_texts.values())
        return (texts,) if self.compared else tuple((text,) for text in texts)


class Disagreement(FrozenModel):
    """A Claim on which the judge's Verdict is not the expected one."""

    claim: Claim
    expected: Verdict
    expected_reason: str | None
    evidence: tuple[Evidence, ...]
    """What the expected Verdict rests on."""
    judged: Verdict
    """Over all Raw Sources: Supported if any supports the Claim, else Contradicted if any
    contradicts it, else Not Found."""
    verdicts: tuple[SourceVerdict, ...]
    """The judge's Verdict and reason per Raw Source; none when there is a `joint_verdict`."""
    joint_verdict: JointVerdict | None
    """For a Comparative Claim judged against several Raw Sources together."""


class JudgeScore(FrozenModel):
    """The judge's Verdicts compared with the expected ones. "Unsupported" is either Contradicted
    or Not Found. Claims that were not judged are in none of the counts but the first two."""

    claims: int
    verdicts: dict[Verdict, int]
    """How many Claims are expected to have each Verdict."""
    unsupported: int
    unsupported_caught: int
    """Unsupported Claims the judge did not call Supported, even if it gave the wrong kind."""
    caught_share: float | None
    """unsupported_caught / unsupported; None with no unsupported Claims."""
    supported: int
    supported_passed: int
    """Supported Claims the judge called Supported."""
    passed_share: float | None
    """supported_passed / supported; None with no supported Claims."""
    contradicted_as_not_found: int
    """Caught, but with the wrong kind: expected Contradicted, judged Not Found."""
    not_found_as_contradicted: int
    """Caught, but with the wrong kind: expected Not Found, judged Contradicted."""
    claims_not_judged: tuple[NotJudgedClaim, ...]
    """Those a broken LLM answer left without a Verdict."""
    disagreements: tuple[Disagreement, ...]
    raw_sources: dict[str, str]
    """The text of each Raw Source a disagreement was judged against, by path. Without those that
    are not ours to publish, such as RAGTruth's."""
    usage: LLMUsage

    @computed_field
    @property
    def unjudged_claims(self) -> int:
        return len(self.claims_not_judged)


class JudgeResults(FrozenModel):
    """The contents of `judge-results.json`. Bump `schema_version` on breaking changes."""

    schema_version: Literal[1] = 1
    model: str
    wiki: str | None = None
    """The Wiki the Labeled Claims are from; None without them."""
    labels: JudgeScore | None = None
    """On the Wiki's human-verified Labeled Claims."""
    ragtruth: JudgeScore | None = None
    """On sentences from RAGTruth. Kept apart: they are news and web answers, not Wikis."""


def labeled_cases(document: LabelsDocument, wiki: Wiki) -> tuple[JudgeCase, ...]:
    """The Labeled Claims, which `read_labels` has checked against the same Wiki."""
    articles = {article.path: article for article in wiki.articles}
    texts = {raw.path: raw.text for raw in wiki.raw_sources}
    cases: list[JudgeCase] = []
    for label in document.labels:
        article = articles[label.article]
        line = line_of(article.text, label.article_quote)
        cases.append(
            JudgeCase(
                claim=Claim(
                    text=label.claim,
                    article_quote=label.article_quote,
                    location=Location(path=label.article, line=line),
                    comparative=label.comparative,
                ),
                article_passage=label.article_quote if line is None else article.block_at(line),
                raw_texts={path: texts[path] for path in linked_raw_sources(article, wiki)},
                expected=label.verdict,
                reason=label.reason,
                evidence=label.evidence,
            )
        )
    return tuple(cases)


def expected_judge_calls(cases: Sequence[JudgeCase]) -> tuple[LLMCall, ...]:
    """The LLM calls `judge_cases` makes, with their tokens guessed from the length of the text."""
    judged_against = [case.judged_against for case in cases]
    shared = shared_texts(judged_against)
    written: set[CallTexts] = set()
    calls: list[LLMCall] = []
    for position in judging_order(judged_against):
        case = cases[position]
        prompt = COMPARE_PROMPT_CHARS if case.compared else JUDGE_PROMPT_CHARS
        own = len(case.claim.text) + (len(case.article_passage) if case.compared else 0)
        for texts in case.judged_against:
            start = prompt + sum(map(len, texts))
            cached = expected_tokens(start) if texts in shared else 0
            calls.append(
                LLMCall(
                    input_tokens=expected_tokens(start + own),
                    output_tokens=VERDICT_TOKENS,
                    cache_write_tokens=0 if texts in written else cached,
                    cache_read_tokens=cached if texts in written else 0,
                )
            )
            written.add(texts)
    return tuple(calls)


def judge_cases(
    llm: LLM,
    cases: Sequence[JudgeCase],
    progress: Progress,
    checkpoints: Checkpoints,
    concurrency: int = 1,
) -> tuple[tuple[JudgedClaim | NotJudgedClaim, ...], tuple[LLMCall, ...]]:
    """The judge's Verdicts on each Claim, in the order given, or why it has none; and the LLM calls
    behind them, including those made before an interruption. Claims that share Raw Sources are
    judged one after another, to find them in the provider's prompt cache. At most `concurrency`
    LLM calls are made at once.
    `progress` is told of each Claim as if it were an Article of its own. Each judged Claim is saved
    in `checkpoints`, which must be for these cases only."""
    judged_against = [case.judged_against for case in cases]
    shared = shared_texts(judged_against)

    def judged(judge: Judge, comparison: ComparisonJudge, case: JudgeCase) -> JudgedClaim:
        if case.compared:
            [texts] = case.judged_against
            joint = comparison.judge(
                case.claim, case.article_passage, case.raw_texts, shared=texts in shared
            )
            return JudgedClaim(
                claim=case.claim,
                verdicts=(),
                joint_verdict=JointVerdict(
                    raw_sources=tuple(case.raw_texts), verdict=joint.verdict, reason=joint.reason
                ),
            )
        verdicts: list[SourceVerdict] = []
        for path, text in case.raw_texts.items():
            judgment = judge.judge(case.claim.text, text, shared=(text,) in shared)
            verdicts.append(
                SourceVerdict(raw_source=path, verdict=judgment.verdict, reason=judgment.reason)
            )
        return JudgedClaim(claim=case.claim, verdicts=tuple(verdicts))

    results: dict[int, JudgedClaim | NotJudgedClaim] = {}
    calls: list[LLMCall] = []
    order = judging_order(judged_against)
    with Workers(concurrency, progress.stopping) as workers:
        limited = workers.limited(llm)
        judge, comparison = Judge(limited), ComparisonJudge(limited)

        def step(numbered: tuple[int, int]) -> Step[JudgedClaim]:
            number, position = numbered
            case = cases[position]
            path = case.claim.location.path
            progress.article_started(path, number, len(cases))
            done = checkpoints.step(
                limited, str(position), partial(judged, judge, comparison, case)
            )
            progress.article_done(path)
            return done

        for position, done in zip(order, workers.map(step, enumerate(order, start=1)), strict=True):
            calls.extend(done.calls)
            if done.result:
                results[position] = done.result
            else:
                assert done.not_judged, "a step without a result has a reason"
                results[position] = NotJudgedClaim(
                    claim=cases[position].claim, reason=done.not_judged
                )
    return tuple(results[position] for position in range(len(cases))), tuple(calls)


def score_judge(
    cases: Sequence[JudgeCase], judged: Sequence[JudgedClaim | NotJudgedClaim], usage: LLMUsage
) -> JudgeScore:
    """Compares what `judge_cases` gave for the same cases with the expected Verdicts."""
    pairs = [
        (case, claim, _overall(claim))
        for case, claim in zip(cases, judged, strict=True)
        if isinstance(claim, JudgedClaim)
    ]
    counts = Counter((case.expected, verdict) for case, _, verdict in pairs)
    expected = Counter(case.expected for case in cases)
    supported = sum(case.expected is Verdict.SUPPORTED for case, _, _ in pairs)
    passed = counts[Verdict.SUPPORTED, Verdict.SUPPORTED]
    unsupported = len(pairs) - supported
    caught = unsupported - sum(
        counts[verdict, Verdict.SUPPORTED] for verdict in (Verdict.CONTRADICTED, Verdict.NOT_FOUND)
    )
    differing = [
        (case, claim, verdict) for case, claim, verdict in pairs if verdict != case.expected
    ]
    return JudgeScore(
        claims=len(cases),
        verdicts={verdict: expected[verdict] for verdict in Verdict if expected[verdict]},
        unsupported=unsupported,
        unsupported_caught=caught,
        caught_share=_share(caught, unsupported),
        supported=supported,
        supported_passed=passed,
        passed_share=_share(passed, supported),
        contradicted_as_not_found=counts[Verdict.CONTRADICTED, Verdict.NOT_FOUND],
        not_found_as_contradicted=counts[Verdict.NOT_FOUND, Verdict.CONTRADICTED],
        claims_not_judged=tuple(each for each in judged if isinstance(each, NotJudgedClaim)),
        disagreements=tuple(
            Disagreement(
                claim=case.claim,
                expected=case.expected,
                expected_reason=case.reason,
                evidence=case.evidence,
                judged=verdict,
                verdicts=claim.verdicts,
                joint_verdict=claim.joint_verdict,
            )
            for case, claim, verdict in differing
        ),
        raw_sources={
            path: text
            for case, _, _ in differing
            if case.texts_publishable
            for path, text in case.raw_texts.items()
        },
        usage=usage,
    )


def _overall(judged: JudgedClaim) -> Verdict:
    """One Verdict over all Raw Sources, as a label has."""
    if judged.supported:
        return Verdict.SUPPORTED
    return Verdict.CONTRADICTED if judged.contradicted else Verdict.NOT_FOUND


def _share(part: int, whole: int) -> float | None:
    return round(part / whole, 4) if whole else None
