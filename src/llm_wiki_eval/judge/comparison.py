"""Judges a Comparative Claim against several Raw Sources together, with our own prompt instead of
DeepEval's; docs/adr/0005 gives the reasons."""

from collections.abc import Mapping

from pydantic import BaseModel

from llm_wiki_eval.core import LLM, Claim, Verdict
from llm_wiki_eval.judge.judgment import Judgment

_SOURCES_PROMPT = """You check one claim from a wiki article against the sources the article was
compiled from. The claim is about how those sources relate to each other, so compare them. You are
given every source in full.

First give `reason`: one or two sentences naming what in the sources settles the claim. Then give
`verdict`:
- "supported": comparing the sources bears out every part of the claim.
- "contradicted": comparing the sources shows that a part of the claim is wrong.
- "not_found": the sources do not settle the claim.

How to compare:
- The sources need not mention each other or state the comparison. What one contains and another
  lacks is evidence: you see all of both, so something you cannot find in a source is absent from
  it.
- A source adds something when it has it and the earlier one does not, and drops, no longer offers
  or no longer mentions something when only the earlier one has it.
- Sources disagree or differ on a point when a reader would learn something different about it from
  each, also when one says more than the other.
- Sources say the same when they agree in substance. Ignore wording, spelling, formatting and
  metadata lines (lines starting with ">").
- The sources may cover more than the article does. Read the claim as being about the article's
  subject, or the part the passage is on; differences elsewhere do not count against it.
- Use only the sources, not what you know from elsewhere.

Sources:
{sources}
"""
_CLAIM_PROMPT = """
Article: {path}
The claim was taken from this passage of it, which says what words such as "this part" refer to:
<passage>
{passage}
</passage>

Claim: {claim}
"""
"""After the sources, so that the prompts for other Claims start the same."""

COMPARE_PROMPT_CHARS = len(
    _SOURCES_PROMPT.format(sources="") + _CLAIM_PROMPT.format(path="", passage="", claim="")
)
"""The comparison prompt without the Claim, its passage and the Raw Sources, for cost estimates."""


def comparison_prompts() -> tuple[str, ...]:
    return _SOURCES_PROMPT, _CLAIM_PROMPT


class _Comparison(BaseModel):
    reason: str
    """Before the verdict, so that the model compares before it decides."""
    verdict: Verdict


class ComparisonJudge:
    """Gives one Verdict, with its reason, on a Comparative Claim."""

    def __init__(self, llm: LLM) -> None:
        self._llm = llm

    def judge(
        self,
        claim: Claim,
        article_passage: str,
        raw_texts: Mapping[str, str],
        *,
        shared: bool = False,
    ) -> Judgment:
        """`article_passage` is the Article text around the Claim. `raw_texts` gives the whole text
        of each Raw Source to compare, by path from the Wiki root. `shared` says that other Claims
        are judged against the same Raw Sources, so that caching them pays off."""
        sources = "\n\n".join(
            f'<source path="{path}">\n{text}\n</source>' for path, text in raw_texts.items()
        )
        start = _SOURCES_PROMPT.format(sources=sources)
        prompt = start + _CLAIM_PROMPT.format(
            path=claim.location.path, passage=article_passage, claim=claim.text
        )
        answer = self._llm.generate(prompt, _Comparison, shared=start if shared else "")
        return Judgment(verdict=answer.verdict, reason=answer.reason)
