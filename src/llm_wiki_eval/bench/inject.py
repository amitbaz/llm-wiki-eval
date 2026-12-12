"""Plants known faults into the Articles of a Wiki, without an LLM, the same way for a given seed.

Only Articles that get judged are changed, at most one fault per sentence:
- swapped literal: a number or date in the Article and a linked Raw Source becomes one that no
  Article or Raw Source holds; once those run out, inline code becomes other inline code from the
  same Article;
- invented claim: a sentence naming a city the Wiki never mentions is added to a paragraph;
- negated claim: a "not" is added after the first auxiliary verb, or the only one is removed;
- removed Disputed block: the block is deleted, its statement left as it was.
"""

import random
import re
from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass
from itertools import product

from llm_wiki_eval.bench.answer_key import AnswerKey, FaultType, PlantedFault
from llm_wiki_eval.bench.sentences import (
    Sentence,
    in_quotation,
    line_spans,
    mask_code,
    mask_links,
    sentences,
)
from llm_wiki_eval.checks import articles_to_judge
from llm_wiki_eval.core import Location
from llm_wiki_eval.wiki import Article, StatusBlock, StatusKind, Wiki

_LITERAL_RE = re.compile(
    r"(?<![\w.,\-/#])(?:v(?=\d+\.))?"
    r"(?P<date>\d{4}-\d{2}(?:-\d{2})?)(?![\w-])"
    r"|(?<![\w.,\-/#])(?:v(?=\d+\.))?"
    r"(?P<number>\d+(?:,\d{3})*(?:\.\d+)*)(?=(?:\s*%|[KMBx])?(?!\w|-\d|[.,]\d))"
)
_IDENTIFIER_RE = re.compile(r"(?<!`)`([A-Za-z][\w.$-]{2,})`(?!`)")
_AUXILIARY = r"is|are|was|were|can|must|should|will"
_ADD_NOT_RE = re.compile(rf"\b({_AUXILIARY})\b")
_REMOVE_NOT_RE = re.compile(rf"\b(?:({_AUXILIARY}|do|does|did) not|(can)not)\b")
_NEGATION_RE = re.compile(
    r"\b(?:not|no|none|nothing|never|neither|nor|without|cannot|only|whether|either|unless)\b"
    r"|n['\u2019]t\b",
    re.IGNORECASE,
)
"""Words that make adding or removing one "not" keep the meaning, or leave it unclear."""

CITIES = (
    "Lisbon", "Osaka", "Tallinn", "Montevideo", "Nairobi", "Krakow", "Adelaide", "Winnipeg",
    "Bergen", "Valparaiso",
)  # fmt: skip
# No digits or quotes: the judge has to catch these, not the literal check.
_INVENTIONS = (
    "The first version of this was written by a team of seven in {city}.",
    "A workshop in {city} later adopted this as its standard example.",
    "An independent audit in {city} confirmed these details over nine weeks.",
    "Most of the early users of this were based in {city}.",
    "This was first presented at a conference in {city}.",
    "A group in {city} spent eleven months on the original design of this.",
)


@dataclass(frozen=True)
class Corruption:
    articles: dict[int, dict[str, str]]
    """Per seed, the text of each changed Article, by path from the Wiki root."""
    key: AnswerKey


@dataclass(frozen=True)
class _Edit:
    """Replaces part of an Article with a fault."""

    type: FaultType
    path: str
    start: int
    end: int
    planted: str
    context: tuple[int, int]
    """The sentence changed, or the statement a removed block annotated."""
    lead: str = ""
    """Goes before `planted` but is not part of the fault."""

    @property
    def new(self) -> str:
        return self.lead + self.planted


@dataclass(frozen=True)
class _Place:
    """One sentence of one Article, and the text around it."""

    article: Article
    linked: str
    """The text of the Raw Sources the Article links to."""
    sentence: Sentence

    def edit(self, fault: FaultType, start: int, end: int, planted: str, lead: str = "") -> _Edit:
        context = (self.sentence.start, self.sentence.end)
        return _Edit(fault, self.article.path, start, end, planted, context, lead)

    def masked(self, mask: Callable[[str], str]) -> str:
        """The sentence, with the parts `mask` hides masked."""
        return mask(self.article.text)[self.sentence.start : self.sentence.end]


def _stands_in(literal: str, text: str) -> bool:
    """Whether a number or date is in the text on its own, not inside a longer one."""
    return re.search(rf"(?<![\d.,-]){re.escape(literal)}(?!\d|[.,]\d|-\d)", text) is not None


def _other_dates(date: str, rng: random.Random) -> Iterator[str]:
    parts = date.split("-")
    while True:
        new = [parts[0], f"{rng.randint(1, 12):02}", f"{rng.randint(1, 28):02}"]
        yield "-".join(new[: len(parts)])


def _other_numbers(number: str, rng: random.Random) -> Iterator[str]:
    """Plain numbers under 1,000 get a new value; longer ones get one digit changed."""
    while True:
        if number.isdigit() and len(number) < 4:
            yield str(int(number) + rng.randint(11, 89))
            continue
        position = rng.choice([index for index, char in enumerate(number) if char.isdigit()])
        digit = rng.choice("123456789")
        yield number[:position] + digit + number[position + 1 :]


_ATTEMPTS = 50


class _Planter:
    def __init__(self, wiki: Wiki, rng: random.Random) -> None:
        self._rng = rng
        texts = {raw.path: raw.text for raw in wiki.raw_sources}
        self._judged = articles_to_judge(wiki)
        self._everything = "\n".join(
            [*(article.text for article in wiki.articles), *texts.values()]
        )
        self._places = [
            _Place(article, "\n".join(texts[path] for path in linked), sentence)
            for article, linked in self._judged
            for sentence in sentences(article)
        ]
        self._used: set[tuple[str, int]] = set()
        """Sentences that have a fault, by Article path and start."""

    def plant(self, per_type: int) -> list[_Edit]:
        # Scarcest places first, so that the other types do not take them.
        return [
            *self._removed_blocks(per_type),
            *self._in_sentences(per_type, self._swapped_number, self._swapped_identifier),
            *self._in_sentences(per_type, self._negation),
            *self._in_sentences(per_type, self._inventor()),
        ]

    def _in_sentences(self, limit: int, *attempts: Callable[[_Place], _Edit | None]) -> list[_Edit]:
        """Up to `limit` edits in unused sentences, trying a later way only once one runs out."""
        edits: list[_Edit] = []
        for attempt in attempts:
            for place in self._rng.sample(self._places, len(self._places)):
                if len(edits) == limit:
                    return edits
                where = (place.article.path, place.sentence.start)
                if where not in self._used and (edit := attempt(place)):
                    self._used.add(where)
                    edits.append(edit)
        return edits

    def _swapped_number(self, place: _Place) -> _Edit | None:
        matches = [
            match
            for match in _LITERAL_RE.finditer(place.masked(mask_links))
            if _stands_in(match["date"] or match["number"], place.linked)
        ]
        if not matches:
            return None
        match = self._rng.choice(matches)
        group = "date" if match["date"] else "number"
        others = _other_dates if match["date"] else _other_numbers
        options = others(match[group], self._rng)
        for _, new in zip(range(_ATTEMPTS), options, strict=False):
            if not _stands_in(new, self._everything):
                start = place.sentence.start
                return place.edit(
                    FaultType.SWAPPED_LITERAL,
                    start + match.start(group),
                    start + match.end(group),
                    new,
                )
        return None

    def _swapped_identifier(self, place: _Place) -> _Edit | None:
        text = place.article.text
        matches = [
            match
            for match in _IDENTIFIER_RE.finditer(place.masked(mask_links))
            if match[1] in place.linked
        ]
        first, last = place.sentence.block
        nearby = text[first:last]
        others = sorted(
            {match[1] for match in _IDENTIFIER_RE.finditer(text) if match[1] not in nearby}
        )
        if not matches or not others:
            return None
        match = self._rng.choice(matches)
        start = place.sentence.start
        return place.edit(
            FaultType.SWAPPED_LITERAL,
            start + match.start(1),
            start + match.end(1),
            self._rng.choice(others),
        )

    def _negation(self, place: _Place) -> _Edit | None:
        prose = place.masked(lambda text: mask_code(mask_links(text)))
        if prose.endswith(("?", ":")):
            return None
        negations = len(_NEGATION_RE.findall(prose))
        if negations == 0 and (match := _ADD_NOT_RE.search(prose)):
            planted = "cannot" if match[1] == "can" else f"{match[1]} not"
        elif negations == 1 and (match := _REMOVE_NOT_RE.search(prose)):
            planted = match[1] or match[2]
        else:
            return None
        start = place.sentence.start
        if in_quotation(place.article.text, place.sentence.block[0], start + match.start()):
            return None  # The literal check would report the changed quotation instead.
        return place.edit(
            FaultType.NEGATED_CLAIM, start + match.start(), start + match.end(), planted
        )

    def _inventor(self) -> Callable[[_Place], _Edit | None]:
        cities = [city for city in CITIES if city not in self._everything]
        inventions = [template.format(city=city) for template, city in product(_INVENTIONS, cities)]
        self._rng.shuffle(inventions)

        def invent(place: _Place) -> _Edit | None:
            sentence = place.sentence
            ends_well = place.article.text[sentence.start : sentence.end].endswith((".", "!", "?"))
            if sentence.in_list or not ends_well or not inventions:
                return None
            if in_quotation(place.article.text, sentence.block[0], sentence.end):
                return None
            return place.edit(
                FaultType.INVENTED_CLAIM, sentence.end, sentence.end, inventions.pop(), lead=" "
            )

        return invent

    def _removed_blocks(self, limit: int) -> list[_Edit]:
        """Only blocks whose removal leaves a statement undisputed between two Raw Sources."""
        candidates = [
            (article, block)
            for article, linked in self._judged
            if len(linked) > 1
            for block in article.status_blocks
            if block.kind is StatusKind.DISPUTED
            and block.annotated
            and not any(
                other.covers(line)
                for other in article.status_blocks
                if other is not block
                for line in (*block.annotated, *block.lines)
            )
        ]
        chosen = self._rng.sample(candidates, min(limit, len(candidates)))
        return [_removal(article, block) for article, block in chosen]


def _removal(article: Article, block: StatusBlock) -> _Edit:
    """Deletes the block, and the blank line after it if there is one before it too."""
    assert block.annotated is not None
    lines = line_spans(article.text)
    first, last = block.lines
    blank_before = not article.text[slice(*lines[first - 2])].strip()
    if blank_before and last < len(lines) and not article.text[slice(*lines[last])].strip():
        last += 1
    end = lines[last][0] if last < len(lines) else len(article.text)
    return _Edit(
        type=FaultType.REMOVED_DISPUTED_BLOCK,
        path=article.path,
        start=lines[first - 1][0],
        end=end,
        planted="",
        context=(lines[block.annotated[0] - 1][0], lines[block.annotated[1] - 1][1]),
    )


def _apply(article: Article, edits: list[_Edit], seed: int) -> tuple[str, list[PlantedFault]]:
    """The corrupted text, and each fault where it stands in it, in order, with no id yet."""
    edits = sorted(edits, key=lambda edit: edit.start)
    text = article.text

    def moved(position: int, done: list[_Edit]) -> int:
        return position + sum(len(edit.new) - (edit.end - edit.start) for edit in done)

    pieces: list[str] = []
    copied = 0
    for edit in edits:
        pieces += [text[copied : edit.start], edit.new]
        copied = edit.end
    corrupted = "".join([*pieces, text[copied:]])

    faults: list[PlantedFault] = []
    for index, edit in enumerate(edits):
        before = [done for done in edits[:index] if done.end <= edit.context[0]]
        context_start = moved(edit.context[0], before)
        if edit.type is FaultType.REMOVED_DISPUTED_BLOCK:
            span = (context_start, moved(edit.context[1], before))
            sentence = corrupted[slice(*span)]
        else:
            start = moved(edit.start, edits[:index]) + len(edit.lead)
            span = (start, start + len(edit.planted))
            if edit.type is FaultType.INVENTED_CLAIM:
                sentence = edit.planted
            else:
                sentence = corrupted[context_start : moved(edit.context[1], [*before, edit])]
        faults.append(
            PlantedFault(
                id=0,
                seed=seed,
                type=edit.type,
                location=Location(path=edit.path, line=corrupted.count("\n", 0, span[0]) + 1),
                span=span,
                original=text[edit.start : edit.end].strip(),
                planted=edit.planted,
                sentence=sentence,
            )
        )
    return corrupted, faults


def plant(wiki: Wiki, *, name: str, seeds: Sequence[int], faults_per_type: int) -> Corruption:
    """Up to `faults_per_type` faults of each type for each seed; `name` is recorded as the
    Wiki's. A seed plants the same faults whichever others are given."""
    articles: dict[int, dict[str, str]] = {}
    faults: list[PlantedFault] = []
    for seed in seeds:
        edits = _Planter(wiki, random.Random(seed)).plant(faults_per_type)
        articles[seed] = {}
        for article in wiki.articles:
            mine = [edit for edit in edits if edit.path == article.path]
            if mine:
                articles[seed][article.path], planted = _apply(article, mine, seed)
                faults.extend(planted)
    numbered = tuple(
        fault.model_copy(update={"id": number}) for number, fault in enumerate(faults, start=1)
    )
    key = AnswerKey(wiki=name, seeds=tuple(seeds), faults_per_type=faults_per_type, faults=numbered)
    return Corruption(articles=articles, key=key)
