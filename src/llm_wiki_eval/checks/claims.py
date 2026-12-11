"""Extracts Claims from an Article, each anchored to the Article text it came from, and rewords them
for search."""

import re

from pydantic import BaseModel

from llm_wiki_eval.core import LLM, Claim, Location
from llm_wiki_eval.wiki import Article
from llm_wiki_eval.wiki.document import parse_document

_EXTRACT_PROMPT = """You split a wiki article into claims.

A claim is one self-contained factual assertion: it names what it is about instead of using
pronouns, so it can be checked on its own. Take claims from the article's prose only, not from its
title, metadata lines (lines starting with ">") or links.

For each claim, give `article_quote`: the shortest span of the article that states it, copied
character for character, without changing case, punctuation or spacing.

Also give `comparative`: true only if the claim is about how two or more of the article's sources
(such as two versions of the docs, or two guides) relate to each other: they say the same, they
differ or disagree, one adds, replaces, extends, drops or no longer mentions something the other
has, or both contain something. Such a claim can only be checked by reading those sources side by
side. It is false for a claim that one source can settle alone, even if it names that source or its
version, and for a claim that compares things other than sources.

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

_REFORMULATE_PROMPT = """A keyword search of a wiki's raw sources (transcripts, posts, docs
pages) found nothing that backs up the claim below. The raw sources may word it differently.

Give `query`: the words to search for instead. Keep names, numbers and versions from the claim, and
add synonyms and the words a speaker or author would likely use. No operators or quotes.

Claim: {claim}
"""

EXTRACT_PROMPT_CHARS = len(_EXTRACT_PROMPT.format(article=""))
"""The extraction prompt without the Article, for cost estimates."""


class _ExtractedClaim(BaseModel):
    claim: str
    article_quote: str
    comparative: bool


class _ExtractedClaims(BaseModel):
    claims: list[_ExtractedClaim]


class _Requote(BaseModel):
    article_quote: str


class _Reformulated(BaseModel):
    query: str


def reformulate(llm: LLM, claim: Claim) -> str:
    """A search query for the Claim in other words than its own."""
    prompt = _REFORMULATE_PROMPT.format(claim=claim.text)
    return llm.generate(prompt, _Reformulated).query.strip() or claim.text


def _line_of(text: str, quote: str) -> int | None:
    """The line the quote starts on, matching runs of whitespace loosely.

    Claims come from prose, so a match in the body wins over one in the title or metadata header.
    """
    words = quote.split()
    if not words:
        return None
    pattern = r"\s+".join(re.escape(word) for word in words)
    lines = [text.count("\n", 0, match.start()) + 1 for match in re.finditer(pattern, text)]
    body = {number for number, _ in parse_document(text).body}
    return next((line for line in lines if line in body), lines[0] if lines else None)


class ClaimExtractor:
    """Asks the LLM for an Article's Claims and anchors each to an Article line."""

    def __init__(self, llm: LLM) -> None:
        self._llm = llm

    def extract(self, article: Article) -> list[Claim]:
        extracted = self._llm.generate(
            _EXTRACT_PROMPT.format(article=article.text), _ExtractedClaims
        )
        return [self._locate(article, item) for item in extracted.claims]

    def _locate(self, article: Article, item: _ExtractedClaim) -> Claim:
        """A quote not found in the Article is asked for once more, then kept without a line."""
        quote = item.article_quote
        line = _line_of(article.text, quote)
        if line is None:
            prompt = _REQUOTE_PROMPT.format(claim=item.claim, quote=quote, article=article.text)
            requoted = self._llm.generate(prompt, _Requote).article_quote
            if (requoted_line := _line_of(article.text, requoted)) is not None:
                quote, line = requoted, requoted_line
        return Claim(
            text=item.claim,
            article_quote=quote,
            location=Location(path=article.path, line=line),
            comparative=item.comparative,
        )
