"""Which Articles a run judges, and what judging them is expected to take, before any LLM call."""

import math
import re
from collections.abc import Callable
from dataclasses import dataclass
from fnmatch import fnmatchcase

from llm_wiki_eval.checks.claims import EXTRACT_PROMPT_CHARS
from llm_wiki_eval.core import LLMCall, NotJudgedArticle, NotJudgedReason
from llm_wiki_eval.judge import COMPARE_PROMPT_CHARS, JUDGE_PROMPT_CHARS
from llm_wiki_eval.wiki import Article, RawSource, Wiki
from llm_wiki_eval.wiki.document import blocks, parse_document

CLAIMS_PER_SENTENCE = 1.5
"""A sentence often holds more than one Claim; erring high keeps the estimate on the safe side."""
COMPARATIVE_SHARE = 0.15
"""The share of Claims taken to be comparative in an Article with two or more linked Raw Sources.
In the recorded `eval` of the 6-Article sample Wiki it was 31 of 214."""
CHARS_PER_TOKEN = 4
EXTRACTED_TOKENS_PER_CLAIM = 50
"""A Claim and its quote, as structured output."""
VERDICT_TOKENS = 60
"""One verdict with its reason, as structured output."""

_SENTENCE_END_RE = re.compile(r"[.!?](?=\s|$)")
_ITEM_RE = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+")
_TABLE_RULE_RE = re.compile(r"^\s*\|?[\s:|-]+\|?\s*$")


@dataclass(frozen=True)
class ArticleSelection:
    """Limits a run to some Articles. Unset fields do not limit it."""

    pattern: str | None = None
    """A glob matched against the Article's path from the Wiki root; `*` also matches `/`."""
    limit: int | None = None
    """The most Articles judged, in path order, after `pattern`."""


ALL_ARTICLES = ArticleSelection()


@dataclass(frozen=True)
class Estimate:
    """What a run is expected to take. Claims are guessed from sentences, not extracted."""

    articles: int
    claims: int
    calls: tuple[LLMCall, ...]

    @property
    def input_tokens(self) -> int:
        return sum(call.input_tokens for call in self.calls)

    @property
    def output_tokens(self) -> int:
        return sum(call.output_tokens for call in self.calls)


def linked_raw_sources(article: Article, wiki: Wiki) -> tuple[str, ...]:
    """The Raw Sources the Article links to that exist, in link order, once each."""
    by_file = {raw.resolved: raw.path for raw in wiki.raw_sources}
    paths = [by_file[link.resolved] for link in article.raw_links if link.resolved in by_file]
    return tuple(dict.fromkeys(paths))


def _matching(wiki: Wiki, selection: ArticleSelection) -> list[Article]:
    return [
        article
        for article in wiki.articles
        if selection.pattern is None or fnmatchcase(article.path, selection.pattern)
    ]


def articles_to_judge(
    wiki: Wiki, selection: ArticleSelection = ALL_ARTICLES
) -> list[tuple[Article, tuple[str, ...]]]:
    """The selected Articles that link to an existing Raw Source, with those Raw Sources.

    Articles that link to none are not judged (docs/adr/0004).
    """
    judged = [
        (article, linked)
        for article in _matching(wiki, selection)
        if (linked := linked_raw_sources(article, wiki))
    ]
    return judged if selection.limit is None else judged[: selection.limit]


def articles_without_raw_source(
    wiki: Wiki, selection: ArticleSelection = ALL_ARTICLES
) -> list[NotJudgedArticle]:
    """The Articles matching the selection's pattern that link to no existing Raw Source.

    The selection's limit does not apply: it counts only Articles that can be judged.
    """
    return [
        NotJudgedArticle(
            path=article.path,
            reason=NotJudgedReason.NO_EXISTING_RAW_SOURCE
            if article.raw_links
            else NotJudgedReason.NO_RAW_LINK,
        )
        for article in _matching(wiki, selection)
        if not linked_raw_sources(article, wiki)
    ]


def _claim_units(block: str) -> int:
    """Sentences, list items and table rows in one block of prose."""
    if block.startswith("#"):
        return 0
    lines = block.splitlines()
    if all(_ITEM_RE.match(line) or line.startswith((" ", "\t")) for line in lines):
        return sum(1 for line in lines if _ITEM_RE.match(line))
    if all(line.lstrip().startswith("|") for line in lines):
        return sum(1 for line in lines[1:] if not _TABLE_RULE_RE.match(line))
    return max(1, len(_SENTENCE_END_RE.findall(block)))


def expected_claims(article: Article) -> int:
    """About how many Claims the Article's prose holds: its sentences, list items and table rows."""
    body = "\n".join(line for _, line in parse_document(article.text).body)
    sentences = sum(_claim_units(block) for block in blocks(body))
    return math.ceil(sentences * CLAIMS_PER_SENTENCE)


def expected_tokens(chars: int) -> int:
    """About how many tokens a text of this many characters is."""
    return math.ceil(chars / CHARS_PER_TOKEN)


def estimate(
    wiki: Wiki,
    selection: ArticleSelection,
    passage_chars: Callable[[RawSource], int],
) -> Estimate:
    """One extraction call per Article, then one judge call per Claim per linked Raw Source.

    With two or more linked Raw Sources, `COMPARATIVE_SHARE` of the Claims take one call each
    instead, with the whole text of all of them.

    `passage_chars` gives the most characters of a Raw Source any other Claim is judged against.
    """
    whole_chars = {raw.path: len(raw.text) for raw in wiki.raw_sources}
    judged_chars = {raw.path: passage_chars(raw) for raw in wiki.raw_sources}
    to_judge = articles_to_judge(wiki, selection)
    calls: list[LLMCall] = []
    claims = 0
    for article, linked in to_judge:
        expected = expected_claims(article)
        claims += expected
        calls.append(
            LLMCall(
                input_tokens=expected_tokens(EXTRACT_PROMPT_CHARS + len(article.text)),
                output_tokens=expected * EXTRACTED_TOKENS_PER_CLAIM,
            )
        )
        claim_chars = len(article.text) // max(expected, 1)
        comparative = math.ceil(expected * COMPARATIVE_SHARE) if len(linked) > 1 else 0
        all_chars = sum(whole_chars[path] for path in linked)
        compared_chars = COMPARE_PROMPT_CHARS + claim_chars + all_chars
        calls.extend(
            LLMCall(input_tokens=expected_tokens(compared_chars), output_tokens=VERDICT_TOKENS)
            for _ in range(comparative)
        )
        calls.extend(
            LLMCall(
                input_tokens=expected_tokens(JUDGE_PROMPT_CHARS + claim_chars + judged_chars[path]),
                output_tokens=VERDICT_TOKENS,
            )
            for _ in range(expected - comparative)
            for path in linked
        )
    return Estimate(articles=len(to_judge), claims=claims, calls=tuple(calls))
