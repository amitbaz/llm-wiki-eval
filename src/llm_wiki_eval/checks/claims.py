"""Extracts Claims from an Article, each anchored to the Article text it came from."""

import re

from pydantic import BaseModel

from llm_wiki_eval.core import LLM, Claim, Location
from llm_wiki_eval.wiki import Article

_EXTRACT_PROMPT = """You split a wiki article into claims.

A claim is one self-contained factual assertion: it names what it is about instead of using
pronouns, so it can be checked on its own. Take claims from the article's prose only, not from its
title, metadata lines (lines starting with ">") or links.

For each claim, give `article_quote`: the shortest span of the article that states it, copied
character for character, without changing case, punctuation or spacing.

Article:
<article>
{article}
</article>
"""

_REQUOTE_PROMPT = """The quote below was given for a claim from a wiki article, but the quote does
not appear in the article. Give `article_quote`: the shortest span of the article that states the
claim, copied character for character from the article.

Claim: {claim}
Quote that was not found: {quote}

Article:
<article>
{article}
</article>
"""


class _ExtractedClaim(BaseModel):
    claim: str
    article_quote: str


class _ExtractedClaims(BaseModel):
    claims: list[_ExtractedClaim]


class _Requote(BaseModel):
    article_quote: str


def _line_of(text: str, quote: str) -> int | None:
    """The line the quote starts on, matching runs of whitespace loosely."""
    words = quote.split()
    if not words:
        return None
    match = re.search(r"\s+".join(re.escape(word) for word in words), text)
    return text.count("\n", 0, match.start()) + 1 if match else None


class ClaimExtractor:
    def __init__(self, llm: LLM) -> None:
        self._llm = llm

    def extract(self, article: Article) -> list[Claim]:
        extracted = self._llm.generate(
            _EXTRACT_PROMPT.format(article=article.text), _ExtractedClaims
        )
        return [self._locate(article, item.claim, item.article_quote) for item in extracted.claims]

    def _locate(self, article: Article, claim: str, quote: str) -> Claim:
        """A quote not found in the Article is asked for once more, then kept without a line."""
        line = _line_of(article.text, quote)
        if line is None:
            prompt = _REQUOTE_PROMPT.format(claim=claim, quote=quote, article=article.text)
            requoted = self._llm.generate(prompt, _Requote).article_quote
            if (requoted_line := _line_of(article.text, requoted)) is not None:
                quote, line = requoted, requoted_line
        return Claim(
            text=claim, article_quote=quote, location=Location(path=article.path, line=line)
        )
