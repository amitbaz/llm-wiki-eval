"""The RAGTruth selection, built through `select_ragtruth` with a fake HTTP client."""

import hashlib
import json
from pathlib import Path
from typing import Any

import pytest
import select_ragtruth
from fakes import FakeLLM, providers_with

from llm_wiki_eval.cli import main

RAGTRUTH = Path(__file__).parent.parent / "ragtruth"


def response(number: int, text: str, *marks: tuple[str, str], **changes: Any) -> dict[str, Any]:
    labels = [
        {
            **{"start": text.index(marked), "end": text.index(marked) + len(marked)},
            **{"label_type": label_type, "text": marked, "meta": "A note.", "implicit_true": False},
        }
        for label_type, marked in marks
    ]
    return {
        **{"id": str(number), "source_id": f"s{number}", "model": "some-model-7b"},
        **{"split": "test", "quality": "good", "labels": labels, "response": text},
    } | changes


def fake_web(responses: list[dict[str, Any]]) -> select_ragtruth.HttpGet:
    sources = [
        {
            "source_id": f"s{each['id']}",
            "task_type": "Summary",
            "source_info": f"Text {each['id']}.",
        }
        for each in responses
    ]
    pages = {
        "dataset/source_info.jsonl": "\n".join(map(json.dumps, sources)),
        "dataset/response.jsonl": "\n".join(map(json.dumps, responses)),
    }
    return lambda url: pages[url.removeprefix(f"{select_ragtruth.RAW_URL}/")].encode()


@pytest.fixture
def folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """With no sentence reviewed, where one sentence of each kind is wanted."""
    monkeypatch.setattr(select_ragtruth, "COUNTS", {"Conflict": 1, "Baseless Info": 1, "": 1})
    monkeypatch.setattr(select_ragtruth, "CHECKSUMS", dict(select_ragtruth.CHECKSUMS))
    review(tmp_path)
    return tmp_path


def review(folder: Path, **changes: Any) -> None:
    text = json.dumps({"skipped": {}, "reworded": {}} | changes)
    (folder / "review.json").write_text(text, "utf-8")


def build(folder: Path, responses: list[dict[str, Any]], *, update: bool) -> Path:
    """With the checksums of these responses."""
    get = fake_web(responses)
    for path in select_ragtruth.CHECKSUMS:
        body = get(f"{select_ragtruth.RAW_URL}/{path}")
        select_ragtruth.CHECKSUMS[path] = hashlib.sha256(body).hexdigest()
    return select_ragtruth.select_ragtruth(folder, update=update, get=get)


def select(folder: Path, responses: list[dict[str, Any]]) -> list[dict[str, Any]]:
    path = build(folder, responses, update=True)
    return json.loads(path.read_text("utf-8"))["sentences"]


CONFLICT = response(1, "The old mill burned on Monday night.", ("Evident Conflict", "Monday night"))
BASELESS = response(
    2, "A cat started the fire at the mill.", ("Subtle Baseless Info", "A cat started")
)
UNMARKED = response(3, "Nobody was hurt in the fire there.")
ALL = [CONFLICT, BASELESS, UNMARKED]


def test_takes_the_wanted_number_of_each_kind(folder: Path) -> None:
    sentences = select(folder, ALL)

    assert [each["response"] for each in sentences] == ["1", "2", "3"]
    assert [[mark["text"] for mark in each["marks"]] for each in sentences] == [
        ["Monday night"],
        ["A cat started"],
        [],
    ]


def test_what_is_recorded_for_the_repository_holds_no_text(folder: Path) -> None:
    select(folder, ALL)

    text = (folder / "sentences.json").read_text("utf-8")
    assert json.loads(text)["sentences"][0] == {
        **{"response": "1", "start": 0, "end": 36, "source": "s1"},
        "marks": [{"label_type": "Evident Conflict", "start": 23, "end": 35}],
    }
    for each in ALL:
        assert each["response"] not in text
        assert f"Text {each['id']}." not in text


def test_builds_what_was_recorded_and_refuses_another_choice(folder: Path) -> None:
    select(folder, ALL)
    first = (folder / "selection.json").read_bytes()

    build(folder, ALL, update=False)
    assert (folder / "selection.json").read_bytes() == first

    other = response(9, "The whole mill is gone for good.")
    with pytest.raises(select_ragtruth.SelectionError, match="differs from"):
        build(folder, [CONFLICT, BASELESS, other], update=False)
    assert (folder / "selection.json").read_bytes() == first


def test_refuses_a_download_with_another_checksum(folder: Path) -> None:
    with pytest.raises(select_ragtruth.SelectionError, match="checksum"):
        select_ragtruth.select_ragtruth(folder, update=True, get=fake_web(ALL))

    assert not (folder / "selection.json").exists()


def test_the_built_selection_is_accepted_by_labels_judge(
    folder: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = build(folder, ALL, update=True)

    status = main(
        ["labels", "judge", "--ragtruth", str(path), "-o", str(tmp_path / "out"), "--yes"],
        make_providers=lambda _: providers_with(FakeLLM()),
    )

    assert status == 0
    assert (
        "3 RAGTruth sentences: 1 supported, 1 contradicted, 1 not found" in capsys.readouterr().out
    )


def test_leaves_out_sentences_that_cannot_be_a_fair_test(folder: Path) -> None:
    unfit = [
        response(4, "The passage does not say who was hurt."),
        response(5, "Nobody was hurt in the mill fire.", split="train"),
        response(6, "Nobody was hurt."),
        response(
            7,
            "The mill burned down last night. The owner was asleep at the time.",
            ("Evident Conflict", "last night. The owner was asleep"),
        ),
    ]

    assert [each["response"] for each in select(folder, [*unfit, *ALL])] == ["1", "2", "3"]


def test_a_reworded_sentence_keeps_the_original_beside_it(folder: Path) -> None:
    claim = "Nobody was hurt in the fire at the mill."
    review(folder, reworded={"3:0": {"claim": claim, "why": '"there" is the mill.'}})

    last = select(folder, ALL)[-1]

    assert last["claim"] == claim
    assert last["sentence"] == "Nobody was hurt in the fire there."
    assert last["rewording"] == '"there" is the mill.'


def test_a_skipped_sentence_makes_way_for_the_next(folder: Path) -> None:
    other = response(8, "The fire at the mill is out now.")
    [chosen] = [each for each in select(folder, [*ALL, other]) if not each["marks"]]

    review(folder, skipped={f"{chosen['response']}:0": "States nothing."})

    [next_one] = [each for each in select(folder, [*ALL, other]) if not each["marks"]]
    assert {chosen["response"], next_one["response"]} == {"3", "8"}


def test_the_choice_in_the_repository_has_the_planned_size_and_its_licence() -> None:
    record = json.loads((RAGTRUTH / "sentences.json").read_text("utf-8"))
    changed = json.loads((RAGTRUTH / "review.json").read_text("utf-8"))

    chosen = record["sentences"]
    kinds = [
        {mark["label_type"].split(" ", 1)[1] for mark in each["marks"]} or {""} for each in chosen
    ]
    for kind, count in select_ragtruth.COUNTS.items():
        assert kinds.count({kind}) == count
    assert len({each["source"] for each in chosen}) == len(chosen)
    ids = {f"{each['response']}:{each['start']}" for each in chosen}
    assert changed["reworded"].keys() <= ids
    assert all(each["claim"] and each["why"] for each in changed["reworded"].values())
    assert record["commit"] == select_ragtruth.COMMIT
    licence = (RAGTRUTH / "LICENSE-ragtruth").read_text("utf-8")
    assert "Copyright (c) 2023 Particle Media" in licence
    assert "Permission is hereby granted" in licence
