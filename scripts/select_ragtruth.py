"""Build the RAGTruth selection that `labels judge --ragtruth` tests the judge on.

Run from the repository root:

    uv run python scripts/select_ragtruth.py

The source texts are not ours to publish, so the repository holds only which sentences were chosen
(`ragtruth/sentences.json`) and what was changed in them (`ragtruth/review.json`). This downloads
RAGTruth (MIT) at a pinned commit, checks it against the checksums below, makes the choice again and
writes `ragtruth/selection.json`, which holds the texts and is ignored by git. A choice that differs
from the recorded one is refused; after changing how it is made, pass `--update` to record the new
one.
"""

import argparse
import hashlib
import json
import re
import sys
import urllib.request
from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

REPO = "ParticleMedia/RAGTruth"
COMMIT = "c103204b9ce28d6bbad859304bf30de72b8ed8fe"
RAW_URL = f"https://raw.githubusercontent.com/{REPO}/{COMMIT}"
CHECKSUMS = {
    "dataset/response.jsonl": "e4c2e4ac24fff676d8984cc61c35d791612fadc58015335d97dd632375e18073",
    "dataset/source_info.jsonl": "0dffc26ea9f3c1c3d7c7e8336b56ef1646e3cec876edffcca3c9c624d12d578b",
}
"""SHA-256 of each file, by its path in RAGTruth."""
LICENCE = "MIT License, Copyright (c) 2023 Particle Media"
DEFAULT_DIR = Path("ragtruth")
COUNTS = {"Conflict": 50, "Baseless Info": 50, "": 100}
"""How many sentences of each kind, by the end of the label type; "" for unmarked ones."""

HttpGet = Callable[[str], bytes]

_TASKS = {"Summary", "QA"}
"""Not Data2txt: its sources are structured data, not text."""
_LIST_MARKER_RE = re.compile(r"\s*(?:(?:[-*•]|\d+[.)])\s+)?")
_SENTENCE_END_RE = re.compile(
    r"(?<!\bMr)(?<!\bMrs)(?<!\bMs)(?<!\bDr)(?<!\bSt)(?<!\bJr)(?<!\bvs)(?<!\bNo)(?<!\bSen)(?<!\bGov)"
    r"(?<!\bGen)(?<!\be\.g)(?<!\bi\.e)(?<!(?<!°)\b[A-Z])"
    r"[.!?][\"”')\]]*(?=\s+[A-Z0-9\"“(]|\s*$)"
)
"""Not the evaluator's own splitter, so that a change there does not change the choice."""
_ABOUT_THE_TASK_RE = re.compile(
    r"\b(?:(?i:passages?|provided|context|summary|summariz\w+|articles?|the text|the question"
    r"|answer|unable to|based on|according to the given|the writer|the author)"
    r"|I|[Ww]e|Us|us|[Ll]et me)\b|\?"
)
"""Sentences about the task or the source text, which state nothing to check against it."""
_WORDS = range(6, 61)


class SelectionError(Exception):
    """What was downloaded or chosen is not what the repository records."""


@dataclass(frozen=True)
class Candidate:
    """A sentence that can be chosen."""

    response: dict[str, Any]
    start: int
    sentence: str
    marks: tuple[dict[str, Any], ...]

    @property
    def id(self) -> str:
        return f"{self.response['id']}:{self.start}"


def _get(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "llm-wiki-eval-ragtruth-fetch"})
    with urllib.request.urlopen(request, timeout=120) as response:
        body: bytes = response.read()
    return body


def _spans(text: str) -> Iterator[tuple[int, int]]:
    """Start and end character of each sentence that ends in a full stop or the like."""
    line_start = 0
    for line in text.splitlines(keepends=True):
        marker = _LIST_MARKER_RE.match(line)
        start = marker.end() if marker else 0
        for end in _SENTENCE_END_RE.finditer(line, start):
            yield line_start + start, line_start + end.end()
            start = end.end() + len(line[end.end() :]) - len(line[end.end() :].lstrip())
        line_start += len(line)


def _candidates(response: dict[str, Any]) -> Iterator[Candidate]:
    """The sentences that state something, and in which no mark crosses an end."""
    for start, end in _spans(response["response"]):
        sentence = response["response"][start:end]
        overlapping = [
            mark for mark in response["labels"] if mark["start"] < end and mark["end"] > start
        ]
        if (
            all(start <= mark["start"] and mark["end"] <= end for mark in overlapping)
            and len(sentence.split()) in _WORDS
            and re.match(r"[A-Z0-9\"“]", sentence)
            and not _ABOUT_THE_TASK_RE.search(sentence)
        ):
            yield Candidate(response, start, sentence, tuple(overlapping))


def _is_kind(candidate: Candidate, kind: str) -> bool:
    if not kind:
        return not candidate.marks
    return bool(candidate.marks) and all(
        mark["label_type"].endswith(kind) for mark in candidate.marks
    )


def _select(candidates: list[Candidate], skipped: dict[str, str]) -> list[Candidate]:
    """In the order of a hash, which is fixed but depends on nothing in the sentences. A source
    text is used once, so that no single one weighs more than the others."""
    ordered = sorted(candidates, key=lambda each: hashlib.sha256(each.id.encode()).hexdigest())
    selected: list[Candidate] = []
    used: set[str] = set()
    for kind, count in COUNTS.items():
        wanted = count
        for each in ordered:
            source = each.response["source_id"]
            if wanted and _is_kind(each, kind) and source not in used and each.id not in skipped:
                selected.append(each)
                used.add(source)
                wanted -= 1
        if wanted:
            raise SelectionError(f"{wanted} too few sentences marked {kind or 'as nothing'}")
    return selected


def _source(source: dict[str, Any]) -> dict[str, Any]:
    info = source["source_info"]
    if source["task_type"] == "Summary":
        return {"task": "Summary", "question": None, "text": info}
    return {"task": "QA", "question": info["question"], "text": info["passages"]}


def _entry(candidate: Candidate, reworded: dict[str, dict[str, str]]) -> dict[str, Any]:
    rewording = reworded.get(candidate.id)
    return {
        "response": candidate.response["id"],
        "start": candidate.start,
        "model": candidate.response["model"],
        "source": candidate.response["source_id"],
        "marks": [
            {
                "label_type": mark["label_type"],
                "text": candidate.response["response"][mark["start"] : mark["end"]],
                "note": mark["meta"] or "",
                "implicit_true": mark["implicit_true"],
            }
            for mark in candidate.marks
        ],
        "sentence": candidate.sentence,
        "claim": rewording["claim"] if rewording else candidate.sentence,
        "rewording": rewording["why"] if rewording else None,
    }


def _record(candidate: Candidate) -> dict[str, Any]:
    """Where the sentence is in RAGTruth and how it was marked, without any of its text."""
    return {
        "response": candidate.response["id"],
        "start": candidate.start,
        "end": candidate.start + len(candidate.sentence),
        "source": candidate.response["source_id"],
        "marks": [
            {"label_type": mark["label_type"], "start": mark["start"], "end": mark["end"]}
            for mark in candidate.marks
        ],
    }


def _download(path: str, get: HttpGet) -> list[dict[str, Any]]:
    body = get(f"{RAW_URL}/{path}")
    if (found := hashlib.sha256(body).hexdigest()) != CHECKSUMS[path]:
        raise SelectionError(f"{path} has checksum {found}, not {CHECKSUMS[path]}")
    return [json.loads(line) for line in body.splitlines()]


def _write(path: Path, document: dict[str, Any]) -> None:
    path.write_text(json.dumps(document, indent=2, ensure_ascii=False) + "\n", "utf-8")


def select_ragtruth(directory: Path, *, update: bool = False, get: HttpGet = _get) -> Path:
    """Write `selection.json` in `directory`, applying the `review.json` there: which sentences are
    reworded, and which state nothing to check and make way for the next.

    Raises SelectionError, and writes nothing, when the download or the choice is not the recorded
    one. With `update`, the choice is recorded in `sentences.json` instead of compared with it.
    """
    review = json.loads((directory / "review.json").read_text("utf-8"))
    sources = {each["source_id"]: each for each in _download("dataset/source_info.jsonl", get)}
    candidates = [
        candidate
        for response in _download("dataset/response.jsonl", get)
        if response["split"] == "test"
        and response["quality"] == "good"
        and sources[response["source_id"]]["task_type"] in _TASKS
        for candidate in _candidates(response)
    ]
    selected = _select(candidates, review["skipped"])
    if unused := review["reworded"].keys() - {each.id for each in selected}:
        raise SelectionError(f"reworded but not selected: {', '.join(sorted(unused))}")
    origin = {
        "schema_version": 1,
        "dataset": f"https://github.com/{REPO}",
        "commit": COMMIT,
        "licence": LICENCE,
    }
    record = {**origin, "sentences": [_record(each) for each in selected]}
    recorded = directory / "sentences.json"
    if update:
        _write(recorded, record)
    elif json.loads(recorded.read_text("utf-8")) != record:
        raise SelectionError(f"the choice differs from {recorded}; pass --update to record it")
    path = directory / "selection.json"
    _write(
        path,
        {
            **origin,
            "sources": {
                each.response["source_id"]: _source(sources[each.response["source_id"]])
                for each in selected
            },
            "sentences": [_entry(each, review["reworded"]) for each in selected],
        },
    )
    return path


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build ragtruth/selection.json.")
    parser.add_argument(
        "--update", action="store_true", help="record the choice in ragtruth/sentences.json"
    )
    args = parser.parse_args(argv)
    try:
        path = select_ragtruth(DEFAULT_DIR, update=args.update)
    except (SelectionError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    print(f"Wrote {path}. It holds texts that are not ours to publish: do not commit it.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
