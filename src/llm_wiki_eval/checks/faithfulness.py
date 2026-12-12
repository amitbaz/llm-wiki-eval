"""Unsupported Claims, Blended Contradictions, Misattributed Claims and Faithfulness Scores, from
Claims judged against Raw Sources."""

from collections.abc import Callable
from concurrent.futures import Future
from dataclasses import dataclass
from functools import partial
from pathlib import Path
from threading import Lock
from typing import Protocol

from llm_wiki_eval.checks.checkpoints import Checkpoints, open_checkpoints
from llm_wiki_eval.checks.estimate import (
    ALL_ARTICLES,
    ArticleSelection,
    articles_to_judge,
    articles_without_raw_source,
)
from llm_wiki_eval.checks.flow import ClaimFlow, ClaimOutcome, Extraction, ExtractionFlow
from llm_wiki_eval.checks.workers import Workers
from llm_wiki_eval.core import (
    ArticleResult,
    Claim,
    Finding,
    JudgedClaim,
    LLMCall,
    MisattributedClaim,
    NotJudgedArticle,
    NotJudgedClaim,
    Providers,
)
from llm_wiki_eval.retrieval import IndexProgress, Retriever
from llm_wiki_eval.wiki import Article, Wiki


@dataclass(frozen=True)
class FaithfulnessResult:
    articles: tuple[ArticleResult, ...]
    not_judged: tuple[NotJudgedArticle, ...]
    findings: tuple[Finding, ...]
    raw_sources: dict[str, str]
    """The text of each Raw Source judged against as a whole, by path."""
    extraction_calls: tuple[LLMCall, ...]
    judging_calls: tuple[LLMCall, ...]
    """The LLM calls behind these results, including those made before an interruption."""
    earlier_seconds: float
    """How long the steps finished before an interruption took; 0 for a run not resumed."""


def _disputed(article: Article, claim: Claim) -> bool:
    """A Claim whose quote was not located cannot be shown to be under a Disputed block."""
    line = claim.location.line
    return line is not None and article.disputed(line)


def _passage(article: Article, claim: Claim) -> str:
    """The Article text around the Claim: its quote alone when that was not located."""
    line = claim.location.line
    return claim.article_quote if line is None else article.block_at(line)


def _score(claims: list[JudgedClaim]) -> float | None:
    return sum(claim.supported for claim in claims) / len(claims) if claims else None


class Progress(IndexProgress, Protocol):
    """Told about indexing and each Article as it is judged, for runs long enough to need it.

    Several threads may tell it things at the same time, and several Articles may be started before
    the first is judged."""

    def interrupted_run_found(self) -> None:
        """Told before the estimate: this run was interrupted before, and will resume."""
        ...

    def article_started(self, path: str, number: int, total: int) -> None: ...

    def article_judged(self, result: ArticleResult, finding_count: int) -> None: ...

    def article_not_judged(self, article: NotJudgedArticle) -> None:
        """Told instead of `article_judged` when a broken LLM answer left nothing to judge."""
        ...

    def article_done(self, path: str) -> None:
        """Told instead of `article_judged` by work that gives no result for each Article."""
        ...

    def stopping(self) -> None:
        """The run has to stop, and waits a little for the LLM calls in progress."""
        ...


class _Silent:
    def interrupted_run_found(self) -> None:
        pass

    def indexing_started(self, raw_sources: int, cache_dir: Path) -> None:
        pass

    def embedding_started(self, chunks: int) -> None:
        pass

    def indexing_done(self, raw_sources: int, indexed: int) -> None:
        pass

    def article_started(self, path: str, number: int, total: int) -> None:
        pass

    def article_judged(self, result: ArticleResult, finding_count: int) -> None:
        pass

    def article_not_judged(self, article: NotJudgedArticle) -> None:
        pass

    def article_done(self, path: str) -> None:
        pass

    def stopping(self) -> None:
        pass


SILENT: Progress = _Silent()
"""Progress nobody is told about."""


class _JudgedArticle:
    """Collects what judging the Claims of an Article gives, in whatever order they are judged."""

    def __init__(self, path: str, extracted: Extraction, progress: Progress) -> None:
        self._path = path
        self._extracted = extracted
        self._progress = progress
        self._outcomes: dict[int, ClaimOutcome] = {}
        self._adding = Lock()

    def add(self, position: int, outcome: ClaimOutcome) -> None:
        """Tells `progress` of the Article once it has the outcome of every Claim."""
        with self._adding:
            self._outcomes[position] = outcome
            complete = len(self._outcomes) == len(self._extracted.claims)
        if complete:
            self.tell()

    def tell(self) -> None:
        self._progress.article_judged(self.result, len(self.findings))

    @property
    def outcomes(self) -> list[ClaimOutcome]:
        """In the order of the Claims in the Article."""
        return [self._outcomes[position] for position in sorted(self._outcomes)]

    @property
    def result(self) -> ArticleResult:
        results = [outcome.result for outcome in self.outcomes]
        judged = [each for each in results if isinstance(each, JudgedClaim)]
        return ArticleResult(
            path=self._path,
            faithfulness_score=_score(judged),
            claims=tuple(judged),
            claims_not_judged=tuple(each for each in results if isinstance(each, NotJudgedClaim)),
            unchecked_sentences=self._extracted.unchecked,
            sentences_with_nothing_to_check=self._extracted.nothing_to_check,
            sentences_with_lost_details=self._extracted.with_lost_details,
        )

    @property
    def findings(self) -> list[Finding]:
        return [outcome.finding for outcome in self.outcomes if outcome.finding]


class FaithfulnessCheck:
    """Unsupported Claims, Blended Contradictions and Misattributed Claims: Claims of each Article
    judged against each of its linked Raw Sources, then against others when Not Found there.
    Comparative Claims are judged against the linked Raw Sources together.

    Articles that link to no existing Raw Source are not judged (docs/adr/0004).
    """

    def __init__(self, providers: Providers, retriever: Callable[[Wiki], Retriever]) -> None:
        """`retriever` gives the Retriever that finds passages in a given Wiki's Raw Sources."""
        self._llm = providers.llm
        self._extractor = providers.extractor
        self._retriever = retriever

    def run(self, wiki: Wiki) -> list[Finding]:
        with open_checkpoints(None) as checkpoints:
            return list(self.evaluate(wiki, checkpoints).findings)

    def evaluate(
        self,
        wiki: Wiki,
        checkpoints: Checkpoints,
        progress: Progress = SILENT,
        selection: ArticleSelection = ALL_ARTICLES,
        concurrency: int = 1,
    ) -> FaithfulnessResult:
        """Each judged Article's Claims and score, and the Findings among them.

        Makes at most `concurrency` LLM calls at once, for Claims of any Article. Judging an Article
        starts once its Claims and those of the Articles before it are extracted: which texts are
        worth caching, and so the cost, then does not depend on which answer comes first.

        Finished steps are saved in `checkpoints` and not run again when it already holds them, so
        it must be this run's own; see `evaluation_key`.
        """
        to_judge = articles_to_judge(wiki, selection)
        raw_texts = {raw.path: raw.text for raw in wiki.raw_sources}
        extraction_calls: list[LLMCall] = []
        judging: list[_JudgedArticle] = []
        not_judged = articles_without_raw_source(wiki, selection)
        with Workers(concurrency, progress.stopping) as workers:
            extraction = ExtractionFlow(
                workers.limited(self._extractor), [article for article, _ in to_judge], checkpoints
            )
            flow = ClaimFlow(
                workers.limited(self._llm), self._retriever(wiki), raw_texts, checkpoints
            )

            def extract(numbered: tuple[int, Article]) -> Extraction:
                number, article = numbered
                progress.article_started(article.path, number, len(to_judge))
                return extraction.run(article)

            def judge(
                judged: _JudgedArticle,
                article: Article,
                linked: tuple[str, ...],
                position: int,
                claim: Claim,
            ) -> None:
                outcome = flow.run(
                    claim,
                    linked,
                    number=position + 1,
                    disputed=_disputed(article, claim),
                    article_passage=_passage(article, claim),
                )
                judged.add(position, outcome)

            started: list[Future[None]] = []
            extractions = workers.map(extract, enumerate((each for each, _ in to_judge), start=1))
            for (article, linked), extracted in zip(to_judge, extractions, strict=True):
                extraction_calls.extend(extracted.calls)
                if extracted.not_judged:
                    skipped = NotJudgedArticle(path=article.path, reason=extracted.not_judged)
                    progress.article_not_judged(skipped)
                    not_judged.append(skipped)
                    continue
                claims = extracted.claims
                judging.append(judged := _JudgedArticle(article.path, extracted, progress))
                if not claims:
                    judged.tell()
                started.extend(
                    workers.start(
                        partial(judge, judged, article, linked, position, claims[position])
                    )
                    for position in flow.judging_order(article.path, claims, linked)
                )
            for each in started:
                workers.result(each)
        articles = [each.result for each in judging]
        findings = [finding for each in judging for finding in each.findings]
        judging_calls = [
            call for each in judging for outcome in each.outcomes for call in outcome.calls
        ]
        judged_claims = [claim for article in articles for claim in article.claims]
        verdicts = [
            *(verdict for claim in judged_claims for verdict in claim.verdicts),
            *(each.supported_by for each in findings if isinstance(each, MisattributedClaim)),
        ]
        judged_whole = {verdict.raw_source for verdict in verdicts if verdict.passage is None}
        for claim in judged_claims:
            if claim.joint_verdict:
                judged_whole.update(claim.joint_verdict.raw_sources)
        return FaithfulnessResult(
            articles=tuple(articles),
            not_judged=tuple(not_judged),
            findings=tuple(findings),
            raw_sources={path: raw_texts[path] for path in raw_texts if path in judged_whole},
            extraction_calls=tuple(extraction_calls),
            judging_calls=tuple(judging_calls),
            earlier_seconds=checkpoints.earlier_seconds,
        )
