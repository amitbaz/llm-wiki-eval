"""Unsupported Claims, Blended Contradictions, Misattributed Claims and Faithfulness Scores, from
Claims judged against Raw Sources."""

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from llm_wiki_eval.checks.checkpoints import Checkpoints, open_checkpoints
from llm_wiki_eval.checks.estimate import (
    ALL_ARTICLES,
    ArticleSelection,
    articles_to_judge,
    articles_without_raw_source,
)
from llm_wiki_eval.checks.flow import ClaimFlow, ExtractionFlow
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
    """Told about indexing and each Article as it is judged, for runs long enough to need it."""

    def interrupted_run_found(self) -> None:
        """Told before the estimate: this run was interrupted before, and will resume."""
        ...

    def article_started(self, path: str, number: int, total: int) -> None: ...

    def article_judged(self, result: ArticleResult, finding_count: int) -> None: ...

    def article_not_judged(self, article: NotJudgedArticle) -> None:
        """Told instead of `article_judged` when a broken LLM answer left nothing to judge."""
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


SILENT: Progress = _Silent()
"""Progress nobody is told about."""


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
        return list(self.evaluate(wiki).findings)

    def evaluate(
        self,
        wiki: Wiki,
        progress: Progress = SILENT,
        selection: ArticleSelection = ALL_ARTICLES,
        checkpoint_file: Path | None = None,
    ) -> FaithfulnessResult:
        """Each judged Article's Claims and score, and the Findings among them.

        Finished steps are saved in `checkpoint_file` and not run again when it already holds
        them, so it must be this run's own; see `run_key`.
        """
        with open_checkpoints(checkpoint_file) as checkpoints:
            return self._evaluate(wiki, progress, selection, checkpoints)

    def _evaluate(
        self,
        wiki: Wiki,
        progress: Progress,
        selection: ArticleSelection,
        checkpoints: Checkpoints,
    ) -> FaithfulnessResult:
        to_judge = articles_to_judge(wiki, selection)
        extraction = ExtractionFlow(
            self._extractor, [article for article, _ in to_judge], checkpoints
        )
        raw_texts = {raw.path: raw.text for raw in wiki.raw_sources}
        flow = ClaimFlow(self._llm, self._retriever(wiki), raw_texts, checkpoints)
        extraction_calls: list[LLMCall] = []
        judging_calls: list[LLMCall] = []
        articles: list[ArticleResult] = []
        not_judged = articles_without_raw_source(wiki, selection)
        findings: list[Finding] = []
        for number, (article, linked) in enumerate(to_judge, start=1):
            progress.article_started(article.path, number, len(to_judge))
            extracted = extraction.run(article)
            extraction_calls.extend(extracted.calls)
            if extracted.not_judged:
                skipped = NotJudgedArticle(path=article.path, reason=extracted.not_judged)
                progress.article_not_judged(skipped)
                not_judged.append(skipped)
                continue
            by_position = {
                position: flow.run(
                    claim := extracted.claims[position],
                    linked,
                    number=position + 1,
                    disputed=_disputed(article, claim),
                    article_passage=_passage(article, claim),
                )
                for position in flow.judging_order(extracted.claims, linked)
            }
            outcomes = [by_position[position] for position in sorted(by_position)]
            judging_calls.extend(call for outcome in outcomes for call in outcome.calls)
            results = [outcome.result for outcome in outcomes]
            judged = [each for each in results if isinstance(each, JudgedClaim)]
            found = [outcome.finding for outcome in outcomes if outcome.finding]
            result = ArticleResult(
                path=article.path,
                faithfulness_score=_score(judged),
                claims=tuple(judged),
                claims_not_judged=tuple(
                    each for each in results if isinstance(each, NotJudgedClaim)
                ),
            )
            progress.article_judged(result, len(found))
            articles.append(result)
            findings.extend(found)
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
