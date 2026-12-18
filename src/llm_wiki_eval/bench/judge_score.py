"""Tests the judge alone: its Verdict on Claims whose right Verdict is known, against whole Raw
Sources, so that neither extraction nor retrieval plays a part.

A reader turns its file into `JudgeCase`s; everything after that is the same for every reader.
"""

from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from functools import partial
from typing import Literal, Protocol

from pydantic import computed_field

from llm_wiki_eval.bench.entries import HUMAN, Evidence
from llm_wiki_eval.bench.labels import LabelCounts, LabelsDocument
from llm_wiki_eval.checks import (
    VERDICT_TOKENS,
    CallTexts,
    Checkpoints,
    ClaimJudge,
    Progress,
    Workers,
    article_passage,
    expected_tokens,
    judged_together,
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
    ProducedBy,
    SourceVerdict,
    Verdict,
)
from llm_wiki_eval.judge import COMPARE_PROMPT_CHARS, JUDGE_PROMPT_CHARS
from llm_wiki_eval.retrieval import Passage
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
    agent_label: bool = False
    """Whether the expected Verdict is an Agent Label, which no human verified."""

    @property
    def compared(self) -> bool:
        """Judged once against all Raw Sources together, as `eval` does, not against each."""
        return judged_together(self.claim, self.raw_texts)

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
    agent_label: bool = False
    """Whether the expected Verdict is an Agent Label, which no human verified."""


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
    """The contents of `judge-results.json`. Bump `schema_version` when the format changes."""

    schema_version: Literal[2] = 2
    produced_by: ProducedBy
    model: str
    wiki: str | None = None
    """The Wiki the Labeled Claims are from; None without them."""
    labels: JudgeScore | None = None
    """On the Wiki's labels: Labeled Claims, and Agent Labels if their spot check passed."""
    label_counts: LabelCounts | None = None
    """Who checked the `labels`; None without them, and in files from before this was recorded,
    when every label was a Labeled Claim."""
    ragtruth: JudgeScore | None = None
    """On sentences from RAGTruth. Kept apart: they are news and web answers, not Wikis."""


def labeled_cases(document: LabelsDocument, wiki: Wiki) -> tuple[JudgeCase, ...]:
    """The labels, which `read_labels` has checked against the same Wiki: Labeled Claims, and
    Agent Labels if any."""
    articles = {article.path: article for article in wiki.articles}
    texts = {raw.path: raw.text for raw in wiki.raw_sources}
    cases: list[JudgeCase] = []
    for label in document.labels:
        article = articles[label.article]
        claim = Claim(
            text=label.claim,
            article_quote=label.article_quote,
            location=Location(path=label.article, line=line_of(article.text, label.article_quote)),
            comparative=label.comparative,
        )
        cases.append(
            JudgeCase(
                claim=claim,
                article_passage=article_passage(article, claim),
                raw_texts={path: texts[path] for path in linked_raw_sources(article, wiki)},
                expected=label.verdict,
                reason=label.reason,
                evidence=label.evidence,
                agent_label=label.verified_by != HUMAN,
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


class _Question(Protocol):
    """Makes one judge call."""

    def __call__(self, *, shared: bool) -> SourceVerdict | JointVerdict: ...


def _questions(judge: ClaimJudge, case: JudgeCase) -> list[tuple[CallTexts, _Question]]:
    """The judge calls about a case, each with the texts it is judged against."""
    if case.compared:
        [texts] = case.judged_against
        return [
            (texts, partial(judge.against_all, case.claim, case.article_passage, case.raw_texts))
        ]
    return [
        (
            (text,),
            partial(judge.against, case.claim, Passage(raw_source=path, text=text, whole=True)),
        )
        for path, text in case.raw_texts.items()
    ]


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
    `progress` is told of each Claim as if it were an Article of its own. Each Verdict is saved
    in `checkpoints`, which must be for these cases only."""
    judged_against = [case.judged_against for case in cases]
    shared = shared_texts(judged_against)

    results: dict[int, JudgedClaim | NotJudgedClaim] = {}
    calls: list[LLMCall] = []
    order = judging_order(judged_against)
    with Workers(concurrency, progress.stopping) as workers:
        limited = workers.limited(llm)
        judge = ClaimJudge(limited)

        def ask(numbered: tuple[int, int]) -> tuple[JudgedClaim | NotJudgedClaim, list[LLMCall]]:
            number, position = numbered
            case = cases[position]
            path = case.claim.location.path
            progress.article_started(path, number, len(cases))
            verdicts: list[SourceVerdict] = []
            joint: JointVerdict | None = None
            made: list[LLMCall] = []
            for index, (texts, verdict) in enumerate(_questions(judge, case)):
                done = checkpoints.step(
                    limited, f"{position}/{index}", partial(verdict, shared=texts in shared)
                )
                made.extend(done.calls)
                if done.not_judged:
                    progress.article_done(path)
                    return NotJudgedClaim(claim=case.claim, reason=done.not_judged), made
                if isinstance(done.result, JointVerdict):
                    joint = done.result
                elif done.result:
                    verdicts.append(done.result)
            progress.article_done(path)
            return (
                JudgedClaim(claim=case.claim, verdicts=tuple(verdicts), joint_verdict=joint),
                made,
            )

        for position, (result, made) in zip(
            order, workers.map(ask, enumerate(order, start=1)), strict=True
        ):
            results[position] = result
            calls.extend(made)
    return tuple(results[position] for position in range(len(cases))), tuple(calls)


def score_judge(
    cases: Sequence[JudgeCase], judged: Sequence[JudgedClaim | NotJudgedClaim], usage: LLMUsage
) -> JudgeScore:
    """Compares what `judge_cases` gave for the same cases with the expected Verdicts."""
    pairs = [
        (case, claim, claim.verdict)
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
        caught_share=share(caught, unsupported),
        supported=supported,
        supported_passed=passed,
        passed_share=share(passed, supported),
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
                agent_label=case.agent_label,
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


def share(part: int, whole: int) -> float | None:
    return round(part / whole, 4) if whole else None
