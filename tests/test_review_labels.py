"""The label-claims skill's review page, for labels and for contradictions: what it saves, and what
a submitted review changes."""

import json
import threading
from collections.abc import Callable, Generator
from contextlib import contextmanager
from http.server import ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest
import review_labels
from conftest import MakeWiki
from review_labels import Review, ReviewError, apply_review, handler_for
from test_bench import FILES as PRESS_FILES
from test_contradictions import HANDLE, LID, entry, handle
from test_contradictions import write as write_contradictions
from test_labels import FILES, label, sure_labels, write, write_v2

from llm_wiki_eval.cli import main as cli
from llm_wiki_eval.wiki import load_wiki

APPROVED = {"decision": "approve", "reason": ""}
UNDECIDED = {"decision": None, "reason": ""}


def rejected(reason: str) -> dict[str, Any]:
    return {"decision": "reject", "reason": reason}


Labels = Callable[..., Path]


@pytest.fixture
def wiki(make_wiki: MakeWiki) -> Path:
    return make_wiki(FILES)


@pytest.fixture
def labels(tmp_path: Path) -> Labels:
    def build(*items: dict[str, Any]) -> Path:
        return write(tmp_path / "labels.json", *items)

    return build


def proposed(**changes: Any) -> dict[str, Any]:
    return label(verified_by=None) | changes


def review_of(wiki: Path, labels_file: Path) -> Review:
    return Review(load_wiki(wiki), labels_file)


def verified(labels_file: Path) -> list[str | None]:
    return [each["verified_by"] for each in json.loads(labels_file.read_text())["labels"]]


@contextmanager
def served(review: Review) -> Generator[str]:
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler_for(review))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()
    server.server_close()


def post(url: str, decisions: list[dict[str, Any]], **headers: str) -> int:
    body = json.dumps({"decisions": decisions}).encode()
    request = Request(url, body, {"Content-Type": "application/json"} | headers)
    try:
        with urlopen(request) as response:
            return response.status
    except HTTPError as error:
        return error.code


def test_shows_only_unverified_labels_with_the_risky_ones_first(wiki: Path, labels: Labels) -> None:
    review = review_of(
        wiki,
        labels(
            label(claim="Checked."),
            proposed(claim="Plain."),
            proposed(claim="Missing.", verdict="not_found", evidence=[]),
            proposed(claim="Compared.", comparative=True),
        ),
    )

    assert [each["claim"] for each in review.items] == ["Missing.", "Compared.", "Plain."]


def test_page_holds_the_article_and_only_its_linked_raw_sources(wiki: Path, labels: Labels) -> None:
    page = review_of(wiki, labels(proposed(reason="</script><b>"))).page()

    assert "The lid is" in page
    assert "raw/two.md" in page
    assert "raw/unlinked.md" not in page
    assert "</script><b>" not in page


def test_submitted_review_verifies_only_the_approved_labels(
    wiki: Path, labels: Labels, capsys: pytest.CaptureFixture[str]
) -> None:
    labels_file = labels(proposed(claim="A."), proposed(claim="B."))
    review = review_of(wiki, labels_file)

    with served(review) as url:
        assert post(f"{url}/submit", [APPROVED, rejected("Wrong press.")]) == 200
        assert review.submitted.wait(timeout=5)
    apply_review(labels_file)

    assert verified(labels_file) == ["human", None]
    assert "Rejected: B." in (output := capsys.readouterr().out)
    assert "Wrong press." in output


def test_comment_on_an_approved_label_reaches_the_agent(
    wiki: Path, labels: Labels, capsys: pytest.CaptureFixture[str]
) -> None:
    labels_file = labels(proposed())
    commented = {"decision": "approve", "reason": "Label the lid too."}
    review_of(wiki, labels_file).save([commented], submit=True)

    apply_review(labels_file)

    assert verified(labels_file) == ["human"]
    assert "Comment: Label the lid too." in capsys.readouterr().out


@pytest.mark.parametrize("unfinished", [UNDECIDED, rejected("  ")])
def test_refuses_to_submit_an_unfinished_review(
    wiki: Path, labels: Labels, unfinished: dict[str, Any]
) -> None:
    labels_file = labels(proposed())
    review = review_of(wiki, labels_file)

    with served(review) as url:
        assert post(f"{url}/submit", [unfinished]) == 400
        assert post(f"{url}/save", [unfinished]) == 200

    assert not review.submitted.is_set()
    with pytest.raises(ReviewError, match="not submitted"):
        apply_review(labels_file)


def test_refuses_posts_another_web_page_could_send(wiki: Path, labels: Labels) -> None:
    with served(review_of(wiki, labels(proposed()))) as url:
        assert post(f"{url}/submit", [APPROVED], **{"Content-Type": "text/plain"}) == 403
        assert post(f"{url}/submit", [APPROVED], Host="evil.example") == 403


def test_late_save_does_not_reopen_a_submitted_review(wiki: Path, labels: Labels) -> None:
    review = review_of(wiki, labels(proposed()))
    review.save([APPROVED], submit=True)

    with pytest.raises(ReviewError, match="already submitted"):
        review.save([UNDECIDED], submit=False)

    assert json.loads(review.path.read_text())["status"] == "complete"


def test_resumes_an_unfinished_review(wiki: Path, labels: Labels) -> None:
    labels_file = labels(proposed(claim="A."), proposed(claim="B."))
    review_of(wiki, labels_file).save([APPROVED, rejected("Half a")], submit=False)

    entries = review_of(wiki, labels_file).entries

    assert [(each["decision"], each["reason"]) for each in entries] == [
        ("approve", ""),
        ("reject", "Half a"),
    ]


def test_label_edited_after_approval_is_not_verified(
    wiki: Path, labels: Labels, capsys: pytest.CaptureFixture[str]
) -> None:
    labels_file = labels(proposed())
    review_of(wiki, labels_file).save([APPROVED], submit=True)
    labels(proposed(verdict="contradicted"))

    apply_review(labels_file)

    assert verified(labels_file) == [None]
    assert "Changed after it was approved" in capsys.readouterr().out
    assert review_of(wiki, labels_file).entries[0]["decision"] is None


@pytest.mark.parametrize("revised", [{"verdict": "contradicted"}, {"claim": "Reworded."}, {}])
def test_rejected_label_comes_back_undecided_with_the_old_reason(
    wiki: Path, labels: Labels, revised: dict[str, Any]
) -> None:
    labels_file = labels(proposed())
    review_of(wiki, labels_file).save([rejected("Wrong press.")], submit=True)
    labels(proposed(**revised))

    (entry,) = review_of(wiki, labels_file).entries

    assert entry["decision"] is None
    assert entry["previous_reason"] == "Wrong press."


def test_open_ends_when_the_review_is_submitted(
    wiki: Path, labels: Labels, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    labels_file = labels(proposed())

    def human(url: str) -> bool:
        return post(f"{url}submit", [APPROVED]) == 200

    monkeypatch.setattr("webbrowser.open", human)
    monkeypatch.setattr("sys.argv", ["review_labels.py", "open", str(wiki), str(labels_file)])

    assert review_labels.main() == 0
    assert "Review submitted" in capsys.readouterr().out


# --- Contradictions -----------------------------------------------------------------------------


@pytest.fixture
def press(make_wiki: MakeWiki) -> Path:
    return make_wiki(PRESS_FILES)


@pytest.fixture
def contradictions(tmp_path: Path) -> Path:
    """Two entries an agent proposed, the lid and the handle."""
    return write_contradictions(
        tmp_path / "contradictions.json", entry(verified_by=None), handle(verified_by=None)
    )


def verified_contradictions(path: Path) -> list[str | None]:
    return [each["verified_by"] for each in json.loads(path.read_text())["contradictions"]]


def run(monkeypatch: pytest.MonkeyPatch, *arguments: str | Path) -> int:
    monkeypatch.setattr("sys.argv", ["review_labels.py", *map(str, arguments)])
    return review_labels.main()


def test_contradiction_page_shows_the_statement_where_it_would_be_planted(
    press: Path, contradictions: Path
) -> None:
    page = review_of(press, contradictions).page()

    assert f"The trays are emptied weekly. {LID}" in page
    assert f"Its belts are not waterproof. {HANDLE}" in page
    assert "The lid is grey and the handle is pine." in page


def test_shows_only_unverified_contradictions(press: Path, tmp_path: Path) -> None:
    path = write_contradictions(tmp_path / "some.json", entry(), handle(verified_by=None))

    assert [each["statement"] for each in review_of(press, path).items] == [HANDLE]


def test_only_a_submitted_review_verifies_contradictions(
    press: Path,
    contradictions: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    def human(url: str) -> bool:
        assert post(f"{url}save", [APPROVED, UNDECIDED]) == 200
        assert run(monkeypatch, "apply", contradictions) == 1
        assert post(f"{url}submit", [APPROVED, rejected("Two handles.")]) == 200
        return True

    monkeypatch.setattr("webbrowser.open", human)

    assert run(monkeypatch, "open", press, contradictions) == 0
    assert verified_contradictions(contradictions) == [None, None]
    assert run(monkeypatch, "apply", contradictions) == 0
    assert verified_contradictions(contradictions) == ["human", None]
    output = capsys.readouterr().out
    assert "2 contradictions to review" in output
    assert f"Rejected: {HANDLE}" in output
    assert "Two handles." in output


def test_resumes_an_unfinished_review_of_contradictions(press: Path, contradictions: Path) -> None:
    review_of(press, contradictions).save([rejected("Half a"), UNDECIDED], submit=False)

    entries = review_of(press, contradictions).entries

    assert [(each["decision"], each["reason"]) for each in entries] == [
        ("reject", "Half a"),
        (None, ""),
    ]


def test_contradiction_edited_after_approval_is_not_verified(
    press: Path, contradictions: Path
) -> None:
    review_of(press, contradictions).save([APPROVED, APPROVED], submit=True)
    other_quote = {"raw_source": "raw/press/two.md", "quote": "The lid is grey and"}
    write_contradictions(
        contradictions,
        entry(verified_by=None, contradicted_by=other_quote),
        handle(verified_by=None),
    )

    apply_review(contradictions)

    assert verified_contradictions(contradictions) == [None, "human"]


def test_reworded_contradiction_comes_back_with_the_old_reason(
    press: Path, contradictions: Path
) -> None:
    review_of(press, contradictions).save([rejected("Names no press."), APPROVED], submit=True)
    write_contradictions(
        contradictions,
        entry(verified_by=None, statement="The press has a green lid."),
        handle(verified_by=None),
    )

    lid, _ = review_of(press, contradictions).entries

    assert lid["decision"] is None
    assert lid["previous_reason"] == "Names no press."


def test_refuses_to_open_contradictions_with_a_quote_that_is_not_verbatim(
    press: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    wrong = {"raw_source": "raw/press/two.md", "quote": "The lid is red"}
    path = write_contradictions(
        tmp_path / "wrong.json", entry(verified_by=None, contradicted_by=wrong)
    )

    assert run(monkeypatch, "open", press, path, "--no-browser") == 1
    assert "contradicted_by.quote is not verbatim" in capsys.readouterr().err


# --- Spot check ---------------------------------------------------------------------------------


def spot_checked(
    path: Path, sure: int, unsure: int = 0, seed: int = 7, rounds: list[Any] | None = None
) -> Path:
    """A labels file of `sure` sure labels, then `unsure` unsure ones, none verified."""
    labels = [
        *sure_labels(sure),
        *(proposed(claim=f"Unsure {n}.", unsure="The units differ.") for n in range(unsure)),
    ]
    return write_v2(path, labels, spot_check={"seed": seed, "rounds": rounds or []})


def shown(review: Review) -> list[str]:
    return [each["claim"] for each in review.items]


def test_spot_check_shows_every_unsure_label_and_twenty_sure_ones(
    wiki: Path, tmp_path: Path
) -> None:
    labels_file = spot_checked(tmp_path / "labels.json", sure=30, unsure=3)

    claims = shown(review_of(wiki, labels_file))

    assert claims[:3] == ["Unsure 0.", "Unsure 1.", "Unsure 2."]
    assert len(set(claims[3:])) == 20
    assert all(each.startswith("Claim ") for each in claims[3:])


def test_spot_check_sample_depends_only_on_the_seed(wiki: Path, tmp_path: Path) -> None:
    first = shown(review_of(wiki, spot_checked(tmp_path / "a.json", sure=30, seed=7)))
    again = shown(review_of(wiki, spot_checked(tmp_path / "b.json", sure=30, seed=7)))
    other = shown(review_of(wiki, spot_checked(tmp_path / "c.json", sure=30, seed=8)))

    assert first == again
    assert set(first) != set(other)


def spot_check_of(labels_file: Path) -> dict[str, Any]:
    return json.loads(labels_file.read_text())["spot_check"]


def submit(review: Review, decide: Callable[[str], dict[str, Any]]) -> None:
    """Submits the review through the page's server, deciding each label by its Claim."""
    with served(review) as url:
        assert post(f"{url}/submit", [decide(claim) for claim in shown(review)]) == 200
        assert review.submitted.wait(timeout=5)


def test_applied_spot_check_records_the_round_and_verifies_the_approved(
    wiki: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    labels_file = spot_checked(tmp_path / "labels.json", sure=25, unsure=1)
    review = review_of(wiki, labels_file)
    sample = [claim for claim in shown(review) if claim.startswith("Claim ")]
    wrong = set(sample[:2])

    submit(review, lambda claim: rejected("Wrong press.") if claim in wrong else APPROVED)
    apply_review(labels_file)

    (round_,) = spot_check_of(labels_file)["rounds"]
    assert sorted(f"Claim {index}." for index in round_["sampled"]) == sorted(sample)
    assert round_["rejected"] == 2
    labels = json.loads(labels_file.read_text())["labels"]
    by_claim = {each["claim"]: each["verified_by"] for each in labels}
    assert by_claim["Unsure 0."] == "human"
    assert [by_claim[claim] for claim in sample].count("human") == 18
    assert all(by_claim[claim] is None for claim in wrong)
    output = capsys.readouterr().out
    assert "2 of 20 sampled sure labels rejected" in output
    assert "passes only once a person approves the rejected labels" in output


def test_applying_a_spot_check_twice_records_its_round_once(wiki: Path, tmp_path: Path) -> None:
    labels_file = spot_checked(tmp_path / "labels.json", sure=5)
    submit(review_of(wiki, labels_file), lambda claim: APPROVED)

    apply_review(labels_file)
    apply_review(labels_file)

    assert len(spot_check_of(labels_file)["rounds"]) == 1


def sampled_claims(review: Review) -> set[str]:
    return {claim for claim in shown(review) if claim.startswith("Claim ")}


def test_more_than_two_rejected_samples_twenty_more_not_sampled_before(
    wiki: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    labels_file = spot_checked(tmp_path / "labels.json", sure=50)
    first = review_of(wiki, labels_file)
    wrong = set(sorted(sampled_claims(first))[:3])
    submit(first, lambda claim: rejected("Wrong press.") if claim in wrong else APPROVED)
    apply_review(labels_file)

    second = review_of(wiki, labels_file)

    fresh = sampled_claims(second) - wrong
    assert len(fresh) == 20
    assert not fresh & sampled_claims(first)
    assert "open the review again for another round" in capsys.readouterr().out


def test_two_rejected_passes_once_a_person_approves_them_and_every_unsure_label(
    wiki: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    labels_file = spot_checked(tmp_path / "labels.json", sure=30, unsure=2)
    review = review_of(wiki, labels_file)
    wrong = set(sorted(sampled_claims(review))[:2])
    submit(review, lambda claim: rejected("Wrong press.") if claim in wrong else APPROVED)
    apply_review(labels_file)

    assert cli(["labels", "validate", str(wiki), str(labels_file)]) == 0
    assert "was rejected in round 1 and not yet approved by a human" in capsys.readouterr().out
    again = review_of(wiki, labels_file)
    assert sampled_claims(again) == wrong

    submit(again, lambda claim: APPROVED)
    apply_review(labels_file)

    assert cli(["labels", "validate", str(wiki), str(labels_file)]) == 0
    assert "spot check passed: 2 of 20 sampled sure labels rejected" in capsys.readouterr().out


def test_fewer_than_twenty_sure_labels_left_samples_them_all(wiki: Path, tmp_path: Path) -> None:
    labels_file = spot_checked(
        tmp_path / "labels.json",
        sure=25,
        rounds=[{"sampled": list(range(20)), "rejected": 3}],
    )

    sample = sampled_claims(review_of(wiki, labels_file)) - {f"Claim {n}." for n in range(20)}

    assert sample == {f"Claim {n}." for n in range(20, 25)}


def test_label_changed_after_a_rejection_in_the_sample_is_shown_again(
    wiki: Path, tmp_path: Path
) -> None:
    labels_file = spot_checked(tmp_path / "labels.json", sure=30)
    review = review_of(wiki, labels_file)
    wrong = min(sampled_claims(review))
    submit(review, lambda claim: rejected("Wrong press.") if claim == wrong else APPROVED)
    apply_review(labels_file)
    document = json.loads(labels_file.read_text())
    (fixed,) = (each for each in document["labels"] if each["claim"] == wrong)
    fixed["verdict"] = "contradicted"
    labels_file.write_text(json.dumps(document))

    again = review_of(wiki, labels_file)

    assert shown(again) == [wrong]
    assert again.entries[0]["decision"] is None
    assert again.entries[0]["previous_reason"] == "Wrong press."
    submit(again, lambda claim: APPROVED)
    apply_review(labels_file)
    assert len(spot_check_of(labels_file)["rounds"]) == 1
    assert None not in [
        verified(labels_file)[i] for i in spot_check_of(labels_file)["rounds"][0]["sampled"]
    ]


def test_open_with_spot_check_records_a_seed_and_reviews_the_sample(
    wiki: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    labels_file = write_v2(
        tmp_path / "labels.json",
        [*sure_labels(30), proposed(claim="Unsure 0.", unsure="The units differ.")],
    )
    seen: list[str] = []

    def human(url: str) -> bool:
        with urlopen(url) as response:
            seen.append(response.read().decode())
        return post(f"{url}submit", [APPROVED] * 21) == 200

    monkeypatch.setattr("webbrowser.open", human)

    assert run(monkeypatch, "open", wiki, labels_file, "--spot-check") == 0
    assert isinstance(spot_check_of(labels_file)["seed"], int)
    assert "21 labels to review" in capsys.readouterr().out
    assert "The units differ." in seen[0]
    assert run(monkeypatch, "apply", labels_file) == 0
    assert len(spot_check_of(labels_file)["rounds"][0]["sampled"]) == 20


def test_open_with_spot_check_refuses_a_version_1_file(
    wiki: Path,
    labels: Labels,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    labels_file = labels(proposed())

    assert run(monkeypatch, "open", wiki, labels_file, "--spot-check", "--no-browser") == 1
    assert "schema_version 2" in capsys.readouterr().err
    assert "spot_check" not in json.loads(labels_file.read_text())


def test_open_says_when_the_spot_check_needs_nothing_more(
    wiki: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    labels_file = spot_checked(
        tmp_path / "labels.json", sure=3, rounds=[{"sampled": [0, 1, 2], "rejected": 0}]
    )
    document = json.loads(labels_file.read_text())
    for each in document["labels"]:
        each["verified_by"] = "human"
    labels_file.write_text(json.dumps(document))

    assert run(monkeypatch, "open", wiki, labels_file, "--no-browser") == 0
    assert "nothing to review in the spot check" in capsys.readouterr().out


def append_labels(labels_file: Path, *labels: dict[str, Any]) -> None:
    document = json.loads(labels_file.read_text())
    document["labels"] += labels
    labels_file.write_text(json.dumps(document))


def test_sure_labels_added_after_a_passed_spot_check_are_sampled_in_another_round(
    wiki: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    labels_file = spot_checked(tmp_path / "labels.json", sure=25)
    first = review_of(wiki, labels_file)
    submit(first, lambda claim: APPROVED)
    apply_review(labels_file)
    append_labels(labels_file, *(proposed(claim=f"Added {n}.") for n in range(30)))

    assert cli(["labels", "validate", str(wiki), str(labels_file)]) == 0
    assert "sure labels changed or were added since round 1" in capsys.readouterr().out
    again = review_of(wiki, labels_file)
    assert len(shown(again)) == 20
    assert not set(shown(again)) & set(shown(first))

    submit(again, lambda claim: APPROVED)
    apply_review(labels_file)

    assert cli(["labels", "validate", str(wiki), str(labels_file)]) == 0
    assert "spot check passed: 0 of 40 sampled sure labels rejected" in capsys.readouterr().out


def test_sure_labels_added_while_the_review_is_open_need_another_round(
    wiki: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    labels_file = spot_checked(tmp_path / "labels.json", sure=25)
    review = review_of(wiki, labels_file)
    append_labels(labels_file, proposed(claim="Added late."))

    submit(review, lambda claim: APPROVED)
    apply_review(labels_file)

    assert cli(["labels", "validate", str(wiki), str(labels_file)]) == 0
    assert "sure labels changed or were added since round 1" in capsys.readouterr().out
    assert "Added late." in shown(review_of(wiki, labels_file))
