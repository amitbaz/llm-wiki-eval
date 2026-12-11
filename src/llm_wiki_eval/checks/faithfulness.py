"""Unsupported Claims, Blended Contradictions and Faithfulness Scores, from Claims judged
against linked Raw Sources."""

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from llm_wiki_eval.checks.claims import ClaimExtractor
from llm_wiki_eval.checks.estimate import ALL_ARTICLES, ArticleSelection, articles_to_judge
from llm_wiki_eval.checks.flow import ClaimFlow
from llm_wiki_eval.core import ArticleResult, Claim, Finding, JudgedClaim, Providers
from llm_wiki_eval.judge import Judge
from llm_wiki_eval.retrieval import IndexProgress, Retriever
from llm_wiki_eval.wiki import Article, Wiki


@dataclass(frozen=True)
class FaithfulnessResult:
    articles: tuple[ArticleResult, ...]
    findings: tuple[Finding, ...]
    raw_sources: dict[str, str]
    """The text of each Raw Source judged against as a whole, by path."""


def _disputed(article: Article, claim: Claim) -> bool:
    """A Claim whose quote was not located cannot be shown to be under a Disputed block."""
    line = claim.location.line
    return line is not None and article.disputed(line)


def _score(claims: list[JudgedClaim]) -> float | None:
    return sum(claim.supported for claim in claims) / len(claims) if claims else None


class Progress(IndexProgress, Protocol):
    """Told about indexing and each Article as it is judged, for runs long enough to need it."""

    def article_started(self, path: str, number: int, total: int) -> None: ...

    def article_judged(self, result: ArticleResult, finding_count: int) -> None: ...


class _Silent:
    def indexing_started(self, raw_sources: int, cache_dir: Path) -> None:
        pass

    def indexing_done(self, raw_sources: int, indexed: int) -> None:
        pass

    def article_started(self, path: str, number: int, total: int) -> None:
        pass

    def article_judged(self, result: ArticleResult, finding_count: int) -> None:
        pass


SILENT: Progress = _Silent()
"""Progress nobody is told about."""


class FaithfulnessCheck:
    """Unsupported Claims and Blended Contradictions: Claims of each Article judged against each
    of its linked Raw Sources.

    Articles that link to no existing Raw Source are not judged (docs/adr/0004).
    """

    def __init__(self, providers: Providers, retriever: Callable[[Wiki], Retriever]) -> None:
        """`retriever` gives the Retriever that finds passages in a given Wiki's Raw Sources."""
        self._extractor = ClaimExtractor(providers.llm)
        self._judge = Judge(providers.llm)
        self._retriever = retriever

    def run(self, wiki: Wiki) -> list[Finding]:
        return list(self.evaluate(wiki).findings)

    def evaluate(
        self,
        wiki: Wiki,
        progress: Progress = SILENT,
        selection: ArticleSelection = ALL_ARTICLES,
    ) -> FaithfulnessResult:
        """Each judged Article's Claims and score, and the Findings among them."""
        to_judge = articles_to_judge(wiki, selection)
        flow = ClaimFlow(self._judge, self._retriever(wiki))
        articles: list[ArticleResult] = []
        findings: list[Finding] = []
        for number, (article, linked) in enumerate(to_judge, start=1):
            progress.article_started(article.path, number, len(to_judge))
            outcomes = [
                flow.run(claim, linked, disputed=_disputed(article, claim))
                for claim in self._extractor.extract(article)
            ]
            judged = [outcome.judged for outcome in outcomes]
            found = [outcome.finding for outcome in outcomes if outcome.finding]
            result = ArticleResult(
                path=article.path, faithfulness_score=_score(judged), claims=tuple(judged)
            )
            progress.article_judged(result, len(found))
            articles.append(result)
            findings.extend(found)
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
