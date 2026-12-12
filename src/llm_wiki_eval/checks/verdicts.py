"""What a Claim is judged against, and how the judge's answers become Verdicts: the same in a run of
the evaluator and in a test of the judge alone, which is only worth something if it judges alike."""

from collections.abc import Mapping, Sized

from llm_wiki_eval.core import LLM, Claim, JointVerdict, SourceVerdict
from llm_wiki_eval.judge import ComparisonJudge, Judge
from llm_wiki_eval.retrieval import Passage
from llm_wiki_eval.wiki import Article


def judged_together(claim: Claim, linked: Sized) -> bool:
    """Whether the Claim gets one Verdict against all its linked Raw Sources together, not one
    against each."""
    return claim.comparative and len(linked) > 1


def article_passage(article: Article, claim: Claim) -> str:
    """The Article text around the Claim: its quote alone when that was not located."""
    line = claim.location.line
    return claim.article_quote if line is None else article.block_at(line)


def evidence(passage: Passage) -> str | None:
    """As `SourceVerdict.passage` records it."""
    return None if passage.whole else passage.text


class ClaimJudge:
    """Asks the LLM for a Verdict with one call. `shared` says that other Claims are judged against
    the same texts, so that caching them pays off."""

    def __init__(self, llm: LLM) -> None:
        self._judge = Judge(llm)
        self._comparison = ComparisonJudge(llm)

    def against(self, claim: Claim, passage: Passage, *, shared: bool) -> SourceVerdict:
        judgment = self._judge.judge(claim.text, passage.text, shared=shared)
        return SourceVerdict(
            raw_source=passage.raw_source,
            verdict=judgment.verdict,
            reason=judgment.reason,
            passage=evidence(passage),
        )

    def against_all(
        self, claim: Claim, article_passage: str, raw_texts: Mapping[str, str], *, shared: bool
    ) -> JointVerdict:
        """`article_passage` is the Article text around the Claim.
        `raw_texts` gives whole Raw Sources by path."""
        judgment = self._comparison.judge(claim, article_passage, raw_texts, shared=shared)
        return JointVerdict(
            raw_sources=tuple(raw_texts), verdict=judgment.verdict, reason=judgment.reason
        )
