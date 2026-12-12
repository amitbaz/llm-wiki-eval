"""Lets a human review proposed Labeled Claims, or contradictions to plant, in the browser.

    uv run python review_labels.py open <wiki root> <labels or contradictions file>
    uv run python review_labels.py apply <labels or contradictions file>

`open` serves a page with one unverified entry at a time, to approve or to reject with a reason. It
saves the review beside the file as the human works, and exits once they submit it. `apply` then
marks the approved entries as verified by a human, and lists the rejected ones and any comments on
the approved ones.
"""

import argparse
import hashlib
import json
import sys
import threading
import webbrowser
from collections.abc import Callable
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from llm_wiki_eval.bench import InvalidEntriesError, read_contradictions, read_labels
from llm_wiki_eval.wiki import Layout, UnreadableWikiFileError, Wiki, load_wiki

Json = dict[str, Any]

TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "review.html"
BRAND = Path(__file__).resolve().parents[4] / "docs" / "brand"
LOGOS = {"/favicon.svg", "/horizontal.svg", "/horizontal-dark.svg"}
APPROVE, REJECT = "approve", "reject"


class ReviewError(Exception):
    """Something the caller has to fix first."""


@dataclass(frozen=True)
class Kind:
    """A kind of file to review, and the names of the fields its entries differ in."""

    noun: str
    text: str
    """What the human judges."""
    place: str
    """The Article text an entry rests on."""
    validate: Callable[[Path, Wiki], object]

    @property
    def plural(self) -> str:
        """Also the name of the list in the file."""
        return f"{self.noun}s"


LABELS = Kind("label", "claim", "article_quote", read_labels)
CONTRADICTIONS = Kind("contradiction", "statement", "after", read_contradictions)


def kind_of(document: object) -> Kind:
    is_contradictions = isinstance(document, dict) and CONTRADICTIONS.plural in document
    return CONTRADICTIONS if is_contradictions else LABELS


def review_path(file: Path) -> Path:
    return file.with_name(f"{file.stem}-review.json")


def fingerprint(item: Json) -> str:
    """Identifies exactly what the human saw, so that a later edit is never taken as approved."""
    content = {name: value for name, value in item.items() if name != "verified_by"}
    return hashlib.sha256(json.dumps(content, sort_keys=True).encode()).hexdigest()


def write_json(path: Path, content: Json) -> None:
    partial = path.with_name(f".{path.name}.partial")
    partial.write_text(json.dumps(content, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    partial.replace(path)


def read_json(path: Path) -> Json:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise ReviewError(f"cannot read {path}: {error}") from error


def planted(contradiction: Json, article: str) -> str:
    """The Article with the statement added, as `bench` would plant it."""
    before, after, rest = article.partition(contradiction["after"])
    return f"{before}{after} {contradiction['statement'].strip()}{rest}"


class Review:
    """The entries waiting for a human, and what the human has decided about each so far."""

    def __init__(self, wiki: Wiki, file: Path) -> None:
        self._wiki = wiki
        self._file = file
        self.path = review_path(file)
        document = read_json(file)
        self.kind = kind_of(document)
        self.items = [each for each in document[self.kind.plural] if each["verified_by"] != "human"]
        if self.kind is LABELS:
            # What needs the most care comes first, while the human is fresh.
            self.items.sort(
                key=lambda each: each["verdict"] == "supported" and not each["comparative"]
            )
        self.entries = self._restored_entries()
        self.submitted = threading.Event()
        """Set once the human's browser has been told that the submission is saved."""
        self._complete = False
        self._lock = threading.Lock()

    def _restored_entries(self) -> list[Json]:
        """Picks up an unfinished review, or shows why an entry was rejected the last time."""
        text, place = self.kind.text, self.kind.place
        saved = read_json(self.path) if self.path.exists() else {"reviews": []}
        current = {(item["article"], item[text]) for item in self.items}
        by_text: dict[tuple[str, str], Json] = {}
        reworded: dict[tuple[str, str], Json] = {}
        for each in saved["reviews"]:
            by_text[each["article"], each[text]] = each
            if (each["article"], each[text]) not in current and each["decision"] == REJECT:
                reworded[each["article"], each[place]] = each
        entries: list[Json] = []
        for item in self.items:
            # An entry reworded after a rejection still rests on the same Article text.
            earlier = by_text.get((item["article"], item[text])) or reworded.get(
                (item["article"], item[place]), {}
            )
            entry: Json = {
                text: item[text],
                "article": item["article"],
                place: item[place],
                "fingerprint": fingerprint(item),
                "decision": None,
                "reason": "",
                "previous_reason": earlier.get("previous_reason", ""),
            }
            if saved.get("status") == "complete" and earlier.get("decision") == REJECT:
                entry["previous_reason"] = earlier["reason"]
            elif earlier.get("fingerprint") == entry["fingerprint"]:
                entry |= {"decision": earlier["decision"], "reason": earlier["reason"]}
            entries.append(entry)
        return entries

    def page(self) -> str:
        articles = {each.path: each for each in self._wiki.articles}
        linked: dict[str, list[str]] = {}
        files: dict[str, str] = {}
        for path in {item["article"] for item in self.items}:
            targets = {link.resolved for link in articles[path].raw_links}
            sources = [each for each in self._wiki.raw_sources if each.resolved in targets]
            linked[path] = [each.path for each in sources]
            files |= {path: articles[path].text} | {each.path: each.text for each in sources}
        data = {
            "kind": self.kind.plural,
            "file": self._file.name,
            "items": self.items,
            "entries": self.entries,
            "planted": [
                planted(item, files[item["article"]])
                for item in self.items
                if self.kind is CONTRADICTIONS
            ],
            "linked": linked,
            "files": files,
        }
        # "</script>" inside a Wiki file would otherwise end the page's own script.
        embedded = json.dumps(data).replace("<", "\\u003c")
        return TEMPLATE.read_text(encoding="utf-8").replace("__REVIEW_DATA__", embedded)

    def save(self, decisions: list[Json], *, submit: bool) -> None:
        """Raises ReviewError for decisions that do not fit, or an unfinished submission."""
        with self._lock:
            if self._complete:
                raise ReviewError("this review is already submitted")
            if len(decisions) != len(self.entries):
                raise ReviewError(f"the review does not match the {self.kind.plural}")
            entries = [
                entry | {"decision": each["decision"], "reason": each["reason"].strip()}
                for entry, each in zip(self.entries, decisions, strict=True)
            ]
            for entry in entries:
                if entry["decision"] not in (APPROVE, REJECT, None):
                    raise ReviewError(f"unknown decision: {entry['decision']}")
                if submit and entry["decision"] is None:
                    raise ReviewError(f"not decided yet: {entry[self.kind.text]}")
                if submit and entry["decision"] == REJECT and not entry["reason"]:
                    raise ReviewError(f"rejected without a reason: {entry[self.kind.text]}")
            self.entries = entries
            write_json(
                self.path,
                {
                    "status": "complete" if submit else "in_progress",
                    f"{self.kind.plural}_file": self._file.name,
                    "reviews": entries,
                },
            )
            self._complete = submit


def handler_for(review: Review) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            if not self._is_local():
                self._reply(403, "text/plain", "forbidden")
                return
            if self.path == "/":
                self._reply(200, "text/html", review.page())
            elif self.path in LOGOS:
                self._reply(
                    200, "image/svg+xml", (BRAND / self.path[1:]).read_text(encoding="utf-8")
                )
            else:
                self._reply(404, "text/plain", "not found")

        def do_POST(self) -> None:
            # Other web pages cannot send JSON here without a CORS permission we never give, so
            # only the review page itself can approve an entry.
            if not self._is_local() or self.headers.get_content_type() != "application/json":
                self._reply(403, "text/plain", "forbidden")
                return
            try:
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                review.save(body["decisions"], submit=self.path == "/submit")
            except ReviewError as error:
                self._reply(400, "text/plain", str(error))
            except (ValueError, KeyError, TypeError, AttributeError):
                self._reply(400, "text/plain", "malformed review")
            else:
                try:
                    self._reply(200, "text/plain", "saved")
                finally:
                    if self.path == "/submit":
                        review.submitted.set()

        def _is_local(self) -> bool:
            return (self.headers.get("Host") or "").split(":")[0] in ("127.0.0.1", "localhost")

        def _reply(self, status: int, kind: str, text: str) -> None:
            content = text.encode()
            self.send_response(status)
            self.send_header("Content-Type", f"{kind}; charset=utf-8")
            self.send_header("Content-Length", str(len(content)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(content)

        def log_message(self, format: str, *args: object) -> None:
            pass

    return Handler


def open_review(wiki_root: Path, file: Path, layout: Layout, *, browser: bool) -> None:
    """Returns once the human has submitted the review."""
    wiki = load_wiki(wiki_root, layout)
    kind = kind_of(read_json(file))
    kind.validate(file, wiki)
    review = Review(wiki, file)
    if not review.items:
        print(f"Every {kind.noun} is already verified by a human; there is nothing to review.")
        return
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler_for(review))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_address[1]}/"
    print(f"{len(review.items)} {kind.plural} to review at {url}", flush=True)
    if browser:
        webbrowser.open(url)
    review.submitted.wait()
    server.shutdown()
    print(f"Review submitted: {review.path}")


def apply_review(file: Path) -> None:
    """Marks approved entries as verified, unless they changed since the human saw them."""
    path = review_path(file)
    review = read_json(path)
    if review["status"] != "complete":
        raise ReviewError(f"{path} is not submitted yet")
    document = read_json(file)
    kind = kind_of(document)
    by_fingerprint = {fingerprint(item): item for item in document[kind.plural]}
    approved = 0
    changed: list[str] = []
    commented: list[Json] = []
    rejected: list[Json] = []
    for entry in review["reviews"]:
        item = by_fingerprint.get(entry["fingerprint"])
        if entry["decision"] == REJECT:
            rejected.append(entry)
        elif item is None:
            changed.append(entry[kind.text])
        else:
            item["verified_by"] = "human"
            approved += 1
            if entry["reason"]:
                commented.append(entry)
    write_json(file, document)
    print(f"{approved} approved and now verified by a human, {len(rejected)} rejected.")
    for entry in rejected:
        print(f"\nRejected: {entry[kind.text]}\n  Article: {entry['article']}")
        print(f"  Reason: {entry['reason']}")
    for entry in commented:
        print(f"\nApproved with a comment: {entry[kind.text]}\n  Article: {entry['article']}")
        print(f"  Comment: {entry['reason']}")
    for text in changed:
        print(f"\nChanged after it was approved, so it needs another review: {text}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Review proposed Labeled Claims or contradictions in the browser."
    )
    commands = parser.add_subparsers(dest="command", required=True)
    opening = commands.add_parser("open", help="review the unverified entries, until submitted")
    opening.add_argument("wiki_root", type=Path)
    opening.add_argument("file", type=Path, help="labels or contradictions file")
    opening.add_argument("--wiki-dir", type=Path, default=Path("wiki"))
    opening.add_argument("--raw-dir", type=Path, default=Path("raw"))
    opening.add_argument("--no-browser", action="store_true", help="only print the address")
    applying = commands.add_parser("apply", help="record a submitted review in the file")
    applying.add_argument("file", type=Path, help="labels or contradictions file")
    args = parser.parse_args()
    try:
        if args.command == "open":
            layout = Layout(wiki_dir=args.wiki_dir, raw_dir=args.raw_dir)
            open_review(args.wiki_root, args.file, layout, browser=not args.no_browser)
        else:
            apply_review(args.file)
    except (ReviewError, InvalidEntriesError, UnreadableWikiFileError, OSError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
