"""Finds the step of the evaluator at which a missed Planted Fault was lost."""

import re
from dataclasses import dataclass
from enum import StrEnum

from llm_wiki_eval.bench.answer_key import FaultType, PlantedFault
from llm_wiki_eval.bench.inject import CITIES
from llm_wiki_eval.checks import numbers_in_words
from llm_wiki_eval.core import FindingsDocument, MisattributedClaim
from llm_wiki_eval.wiki.sentences import line_spans


class LostAt(StrEnum):
    NO_CLAIM = "no_claim"
    """No Claim was taken from the sentence."""
    DETAIL_LEFT_OUT = "detail_left_out"
    """Claims were taken from the sentence, but none holds what was planted."""
    JUDGE_ACCEPTED = "judge_accepted"
    """A Claim holds what was planted, and the judge found a Raw Source that supports it."""
    NOT_JUDGED = "not_judged"
    """A broken LLM answer left the Article, or a Claim from the sentence, without a Verdict."""
    UNCLEAR = "unclear"
    """None of these can be shown without an LLM."""


def quoted_span(text: str, line: int | None, quote: str | None) -> tuple[int, int] | None:
    """The quote's start and end character in an Article, looked for from the line on.

    None without a line, for a Claim that was not located. The line alone would not do: a compiled
    Article often holds a whole paragraph on one line.
    """
    lines = line_spans(text)
    if line is None or line > len(lines):
        return None
    words = [re.escape(word) for word in (quote or "").split()]
    match = re.compile(r"\s+".join(words)).search(text, lines[line - 1][0]) if words else None
    return match.span() if match else lines[line - 1]


@dataclass(frozen=True)
class _Taken:
    """A Claim, and where its quote stands in the corrupted Article."""

    text: str
    quote: tuple[int, int]
    accepted: bool


_NEGATION_RE = re.compile(
    r"\b(?:not|no|none|nothing|never|neither|nor|without|cannot)\b|n['\u2019]t\b", re.IGNORECASE
)
_HIDDEN_NEGATION_RE = re.compile(
    r"\b(?:unable|fail(?:s|ed)?|lacks?|lacked|avoid(?:s|ed)?|prevent(?:s|ed)?|instead|except)\b",
    re.IGNORECASE,
)
"""Words that may stand for a "not", though only an LLM could tell."""


def overlap(one: tuple[int, int], other: tuple[int, int]) -> bool:
    return one[0] < other[1] and other[0] < one[1]


def _sentence_span(fault: PlantedFault, text: str) -> tuple[int, int]:
    start = text.index(fault.sentence, max(0, fault.span[1] - len(fault.sentence)))
    return start, start + len(fault.sentence)


def _holds_literal(fault: PlantedFault, claim: str) -> bool | None:
    planted = re.escape(fault.planted)
    if re.search(rf"(?<!\w){planted}(?!\w)", claim):
        return True
    if fault.planted.replace(",", "") in {*re.findall(r"\d+", claim), *numbers_in_words(claim)}:
        return True
    date = re.fullmatch(r"(\d{4})-\d{2}(?:-\d{2})?", fault.planted)
    return None if date and date[1] in claim else False


def _holds_invention(fault: PlantedFault, claim: _Taken) -> bool | None:
    """The city is what no other text has; a Claim quoting only the invention is about it too."""
    within = fault.span[0] <= claim.quote[0] and claim.quote[1] <= fault.span[1]
    return True if within or _names_city(fault, claim.text) else None


def _names_city(fault: PlantedFault, claim: str) -> bool:
    return any(city in fault.planted and city in claim for city in CITIES)


def _holds_negation(
    fault: PlantedFault, claim: _Taken, text: str, sentence: tuple[int, int]
) -> bool | None:
    negated = _NEGATION_RE.search(claim.text) is not None
    after = re.search(r"\w{4,}", text[fault.span[1] : sentence[1]])
    # Whether the Claim has the word the "not" was put before, or taken from.
    on_topic = after is not None and after[0].lower() in claim.text.lower()
    if _NEGATION_RE.search(fault.planted):
        if negated:
            # A quote that runs past the sentence may bring a "not" from the next one.
            within = sentence[0] <= claim.quote[0] and claim.quote[1] <= sentence[1]
            return True if within or on_topic else None
        return None if _HIDDEN_NEGATION_RE.search(claim.text) else False
    if negated or not overlap(claim.quote, fault.span):
        return False
    return True if on_topic else None


def _holds_statement(fault: PlantedFault, claim: str) -> bool | None:
    """Only a Claim with every word of the statement, in order, surely holds the part on which the
    Raw Sources disagree: nothing shows which part that is."""
    words = iter(re.findall(r"\w+", claim.lower()))
    every_word = all(word in words for word in re.findall(r"\w+", fault.planted.lower()))
    negations = [len(_NEGATION_RE.findall(text)) for text in (claim, fault.planted)]
    return True if every_word and negations[0] == negations[1] else None


def _holds_fault(
    fault: PlantedFault, claim: _Taken, text: str, sentence: tuple[int, int]
) -> bool | None:
    """Whether the Claim says what was planted; None when that takes an LLM to tell."""
    match fault.type:
        case FaultType.SWAPPED_LITERAL:
            return _holds_literal(fault, claim.text)
        case FaultType.INVENTED_CLAIM:
            return _holds_invention(fault, claim)
        case FaultType.NEGATED_CLAIM:
            return _holds_negation(fault, claim, text, sentence)
        case FaultType.BLENDED_CONTRADICTION:
            return _holds_statement(fault, claim.text)


def shows_fault(fault: PlantedFault, text: str, claim: str, quote: tuple[int, int]) -> bool:
    """Whether a Claim whose quote only says which sentence it is from is surely about the fault:
    all of the sentence was planted, or the Claim holds what was. `text` is the corrupted Article,
    and `quote` where the quote stands in it."""
    if fault.span[0] <= quote[0] and quote[1] <= fault.span[1]:
        return True
    taken = _Taken(claim, quote, accepted=False)
    return _holds_fault(fault, taken, text, _sentence_span(fault, text)) is True


def lost_at(fault: PlantedFault, text: str, document: FindingsDocument) -> LostAt:
    """Where a fault no Finding caught was lost, from the Claims of its Article.

    `text` is the corrupted Article, and `document` what judging its copy gave.
    """
    result = next((each for each in document.articles if each.path == fault.location.path), None)
    if result is None:
        return LostAt.NOT_JUDGED
    supported_elsewhere = {
        (finding.location, finding.claim)
        for finding in document.findings
        if isinstance(finding, MisattributedClaim)
    }
    sentence = _sentence_span(fault, text)
    taken: list[_Taken] = []
    all_located = True
    for judged in result.claims:
        claim = judged.claim
        quote = quoted_span(text, claim.location.line, claim.article_quote)
        if quote is None:
            all_located = False
        elif overlap(quote, sentence):
            accepted = judged.supported or (claim.location, claim.text) in supported_elsewhere
            taken.append(_Taken(claim.text, quote, accepted))

    held = [(_holds_fault(fault, claim, text, sentence), claim.accepted) for claim in taken]
    if (True, True) in held:
        return LostAt.JUDGE_ACCEPTED
    unjudged = [
        quoted_span(text, each.claim.location.line, each.claim.article_quote)
        for each in result.claims_not_judged
    ]
    if any(quote and overlap(quote, sentence) for quote in unjudged):
        return LostAt.NOT_JUDGED
    # A Claim that was not located may be from this sentence.
    if not all_located or None in unjudged or any(holds is not False for holds, _ in held):
        return LostAt.UNCLEAR
    return LostAt.DETAIL_LEFT_OUT if taken else LostAt.NO_CLAIM
