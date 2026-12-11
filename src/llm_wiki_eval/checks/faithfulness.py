from dataclasses import dataclass

from llm_wiki_eval.checks.claims import ClaimExtractor
from llm_wiki_eval.checks.flow import ClaimFlow, Passage
from llm_wiki_eval.core import (
    ArticleResult,
    Claim,
    Finding,
    JudgedClaim,
    Providers,
    UnsupportedClaim,
    Verdict,
)
from llm_wiki_eval.judge import Judge
from llm_wiki_eval.wiki import Article, Wiki


@dataclass(frozen=True)
class FaithfulnessResult:
    articles: tuple[ArticleResult, ...]
    findings: tuple[Finding, ...]


def _unsupported(judged: JudgedClaim) -> UnsupportedClaim | None:
    if judged.supported:
        return None
    contradicted = any(source.verdict is Verdict.CONTRADICTED for source in judged.verdicts)
    return UnsupportedClaim(
        location=judged.claim.location,
        claim=judged.claim.text,
        article_quote=judged.claim.article_quote,
        verdict=Verdict.CONTRADICTED if contradicted else Verdict.NOT_FOUND,
        sources=judged.verdicts,
    )


def _score(claims: list[JudgedClaim]) -> float | None:
    return sum(claim.supported for claim in claims) / len(claims) if claims else None


class FaithfulnessCheck:
    """Unsupported Claims: Claims of each Article judged against its linked Raw Sources.

    Articles that link to no existing Raw Source are not judged (docs/adr/0004).
    """

    def __init__(self, providers: Providers) -> None:
        self._extractor = ClaimExtractor(providers.llm)
        self._flow = ClaimFlow(Judge(providers.llm), self._full_text)
        self._bodies: dict[str, str] = {}

    def run(self, wiki: Wiki) -> list[Finding]:
        return list(self.evaluate(wiki).findings)

    def evaluate(self, wiki: Wiki) -> FaithfulnessResult:
        self._bodies = {raw.path: raw.body.strip() for raw in wiki.raw_sources}
        articles: list[ArticleResult] = []
        findings: list[Finding] = []
        for article in wiki.articles:
            linked = self._linked(article, wiki)
            if not linked:
                continue
            judged = [self._flow.run(claim, linked) for claim in self._extractor.extract(article)]
            articles.append(
                ArticleResult(
                    path=article.path, faithfulness_score=_score(judged), claims=tuple(judged)
                )
            )
            findings.extend(finding for claim in judged if (finding := _unsupported(claim)))
        return FaithfulnessResult(articles=tuple(articles), findings=tuple(findings))

    @staticmethod
    def _linked(article: Article, wiki: Wiki) -> tuple[str, ...]:
        """The Raw Sources the Article links to that exist, in link order, once each."""
        by_file = {raw.resolved: raw.path for raw in wiki.raw_sources}
        paths = [by_file[link.resolved] for link in article.raw_links if link.resolved in by_file]
        return tuple(dict.fromkeys(paths))

    def _full_text(self, claim: Claim, linked: tuple[str, ...]) -> tuple[Passage, ...]:
        """Full-context mode: each linked Raw Source is one passage."""
        return tuple(Passage(raw_source=path, text=self._bodies[path]) for path in linked)
