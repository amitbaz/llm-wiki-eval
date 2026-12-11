"""Unsupported Claims and Faithfulness Scores, from Claims judged against linked Raw Sources."""

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from llm_wiki_eval.checks.claims import ClaimExtractor
from llm_wiki_eval.checks.flow import ClaimFlow
from llm_wiki_eval.core import (
    ArticleResult,
    Finding,
    JudgedClaim,
    Providers,
    UnsupportedClaim,
    Verdict,
)
from llm_wiki_eval.judge import Judge
from llm_wiki_eval.retrieval import IndexProgress, Retriever
from llm_wiki_eval.wiki import Article, Wiki


@dataclass(frozen=True)
class FaithfulnessResult:
    articles: tuple[ArticleResult, ...]
    findings: tuple[Finding, ...]
    raw_sources: dict[str, str]
    """The text of each Raw Source judged against as a whole, by path."""


def _unsupported(judged: JudgedClaim) -> UnsupportedClaim | None:
    if judged.supported:
        return None
    return UnsupportedClaim(
        location=judged.claim.location,
        claim=judged.claim.text,
        article_quote=judged.claim.article_quote,
        verdict=Verdict.CONTRADICTED if judged.contradicted else Verdict.NOT_FOUND,
        sources=judged.verdicts,
    )


def _score(claims: list[JudgedClaim]) -> float | None:
    return sum(claim.supported for claim in claims) / len(claims) if claims else None


class Progress(IndexProgress, Protocol):
    """Told about indexing and each Article as it is judged, for runs long enough to need it."""

    def article_started(self, path: str, number: int, total: int) -> None: ...

    def article_judged(self, result: ArticleResult, unsupported: int) -> None: ...


class _Silent:
    def indexing_started(self, raw_sources: int, cache_dir: Path) -> None:
        pass

    def indexing_done(self, raw_sources: int, indexed: int) -> None:
        pass

    def article_started(self, path: str, number: int, total: int) -> None:
        pass

    def article_judged(self, result: ArticleResult, unsupported: int) -> None:
        pass


SILENT: Progress = _Silent()
"""Progress nobody is told about."""


class FaithfulnessCheck:
    """Unsupported Claims: Claims of each Article judged against its linked Raw Sources.

    Articles that link to no existing Raw Source are not judged (docs/adr/0004).
    """

    def __init__(self, providers: Providers, retriever: Callable[[Wiki], Retriever]) -> None:
        """`retriever` gives the Retriever that finds passages in a given Wiki's Raw Sources."""
        self._extractor = ClaimExtractor(providers.llm)
        self._judge = Judge(providers.llm)
        self._retriever = retriever

    def run(self, wiki: Wiki) -> list[Finding]:
        return list(self.evaluate(wiki).findings)

    def evaluate(self, wiki: Wiki, progress: Progress = SILENT) -> FaithfulnessResult:
        """Each judged Article's Claims and score, and the Unsupported Claims among them."""
        flow = ClaimFlow(self._judge, self._retriever(wiki))
        to_judge = [
            (article, linked)
            for article in wiki.articles
            if (linked := self._linked(article, wiki))
        ]
        articles: list[ArticleResult] = []
        findings: list[Finding] = []
        for number, (article, linked) in enumerate(to_judge, start=1):
            progress.article_started(article.path, number, len(to_judge))
            judged = [flow.run(claim, linked) for claim in self._extractor.extract(article)]
            unsupported = [finding for claim in judged if (finding := _unsupported(claim))]
            result = ArticleResult(
                path=article.path, faithfulness_score=_score(judged), claims=tuple(judged)
            )
            progress.article_judged(result, len(unsupported))
            articles.append(result)
            findings.extend(unsupported)
        judged_whole = {
            verdict.raw_source
            for article in articles
            for claim in article.claims
            for verdict in claim.verdicts
            if verdict.passage is None
        }
        texts = {raw.path: raw.text for raw in wiki.raw_sources if raw.path in judged_whole}
        return FaithfulnessResult(
            articles=tuple(articles), findings=tuple(findings), raw_sources=texts
        )

    @staticmethod
    def _linked(article: Article, wiki: Wiki) -> tuple[str, ...]:
        """The Raw Sources the Article links to that exist, in link order, once each."""
        by_file = {raw.resolved: raw.path for raw in wiki.raw_sources}
        paths = [by_file[link.resolved] for link in article.raw_links if link.resolved in by_file]
        return tuple(dict.fromkeys(paths))
