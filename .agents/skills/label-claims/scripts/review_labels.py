"""Lets a human review proposed Labeled Claims in the browser.

    uv run python review_labels.py open <wiki root> <labels file>
    uv run python review_labels.py apply <labels file>

`open` serves a page with one unverified label at a time, to approve or to reject with a reason. It
saves the review beside the labels file as the human works, and exits once they submit it. `apply`
then marks the approved labels as verified by a human, and lists the rejected ones and any comments
on the approved ones.
"""

import argparse
import hashlib
import json
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from llm_wiki_eval.bench import InvalidLabelsError, read_labels
from llm_wiki_eval.wiki import Layout, UnreadableWikiFileError, Wiki, load_wiki

Json = dict[str, Any]

TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "review.html"
BRAND = Path(__file__).resolve().parents[4] / "docs" / "brand"
LOGOS = {"/favicon.svg", "/horizontal.svg", "/horizontal-dark.svg"}
APPROVE, REJECT = "approve", "reject"


class ReviewError(Exception):
    """Something the caller has to fix first."""


def review_path(labels_file: Path) -> Path:
    return labels_file.with_name(f"{labels_file.stem}-review.json")


def fingerprint(label: Json) -> str:
    """Identifies exactly what the human saw, so that a later edit is never taken as approved."""
    content = {name: value for name, value in label.items() if name != "verified_by"}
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


class Review:
    """The labels waiting for a human, and what the human has decided about each so far."""

    def __init__(self, wiki: Wiki, labels_file: Path) -> None:
        self._wiki = wiki
        self._labels_file = labels_file
        self.path = review_path(labels_file)
        self.labels = [
            label for label in read_json(labels_file)["labels"] if label["verified_by"] != "human"
        ]
        # What needs the most care comes first, while the human is fresh.
        self.labels.sort(
            key=lambda each: each["verdict"] == "supported" and not each["comparative"]
        )
        self.entries = self._restored_entries()
        self.submitted = threading.Event()
        """Set once the human's browser has been told that the submission is saved."""
        self._complete = False
        self._lock = threading.Lock()

    def _restored_entries(self) -> list[Json]:
        """Picks up an unfinished review, or shows why a label was rejected the last time."""
        saved = read_json(self.path) if self.path.exists() else {"reviews": []}
        claims = {(label["article"], label["claim"]) for label in self.labels}
        by_claim: dict[tuple[str, str], Json] = {}
        reworded: dict[tuple[str, str], Json] = {}
        for each in saved["reviews"]:
            by_claim[each["article"], each["claim"]] = each
            if (each["article"], each["claim"]) not in claims and each["decision"] == REJECT:
                reworded[each["article"], each["article_quote"]] = each
        entries: list[Json] = []
        for label in self.labels:
            # A Claim reworded after a rejection still rests on the same Article text.
            earlier = by_claim.get((label["article"], label["claim"])) or reworded.get(
                (label["article"], label["article_quote"]), {}
            )
            entry: Json = {
                "claim": label["claim"],
                "article": label["article"],
                "article_quote": label["article_quote"],
                "fingerprint": fingerprint(label),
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
        for path in {label["article"] for label in self.labels}:
            targets = {link.resolved for link in articles[path].raw_links}
            sources = [each for each in self._wiki.raw_sources if each.resolved in targets]
            linked[path] = [each.path for each in sources]
            files |= {path: articles[path].text} | {each.path: each.text for each in sources}
        data = {
            "labels_file": self._labels_file.name,
            "labels": self.labels,
            "entries": self.entries,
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
                raise ReviewError("the review does not match the labels")
            entries = [
                entry | {"decision": each["decision"], "reason": each["reason"].strip()}
                for entry, each in zip(self.entries, decisions, strict=True)
            ]
            for entry in entries:
                if entry["decision"] not in (APPROVE, REJECT, None):
                    raise ReviewError(f"unknown decision: {entry['decision']}")
                if submit and entry["decision"] is None:
                    raise ReviewError(f"not decided yet: {entry['claim']}")
                if submit and entry["decision"] == REJECT and not entry["reason"]:
                    raise ReviewError(f"rejected without a reason: {entry['claim']}")
            self.entries = entries
            write_json(
                self.path,
                {
                    "status": "complete" if submit else "in_progress",
                    "labels_file": self._labels_file.name,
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
            # only the review page itself can approve a label.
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


def open_review(wiki_root: Path, labels_file: Path, layout: Layout, *, browser: bool) -> None:
    """Returns once the human has submitted the review."""
    wiki = load_wiki(wiki_root, layout)
    read_labels(labels_file, wiki)
    review = Review(wiki, labels_file)
    if not review.labels:
        print("Every label is already verified by a human; there is nothing to review.")
        return
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler_for(review))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_address[1]}/"
    print(f"{len(review.labels)} labels to review at {url}", flush=True)
    if browser:
        webbrowser.open(url)
    review.submitted.wait()
    server.shutdown()
    print(f"Review submitted: {review.path}")


def apply_review(labels_file: Path) -> None:
    """Marks approved labels as verified, unless they changed since the human saw them."""
    path = review_path(labels_file)
    review = read_json(path)
    if review["status"] != "complete":
        raise ReviewError(f"{path} is not submitted yet")
    document = read_json(labels_file)
    by_fingerprint = {fingerprint(label): label for label in document["labels"]}
    approved = 0
    changed: list[str] = []
    commented: list[Json] = []
    rejected: list[Json] = []
    for entry in review["reviews"]:
        label = by_fingerprint.get(entry["fingerprint"])
        if entry["decision"] == REJECT:
            rejected.append(entry)
        elif label is None:
            changed.append(entry["claim"])
        else:
            label["verified_by"] = "human"
            approved += 1
            if entry["reason"]:
                commented.append(entry)
    write_json(labels_file, document)
    print(f"{approved} approved and now verified by a human, {len(rejected)} rejected.")
    for entry in rejected:
        print(f"\nRejected: {entry['claim']}\n  Article: {entry['article']}")
        print(f"  Reason: {entry['reason']}")
    for entry in commented:
        print(f"\nApproved with a comment: {entry['claim']}\n  Article: {entry['article']}")
        print(f"  Comment: {entry['reason']}")
    for claim in changed:
        print(f"\nChanged after it was approved, so it needs another review: {claim}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Review proposed Labeled Claims in the browser.")
    commands = parser.add_subparsers(dest="command", required=True)
    opening = commands.add_parser("open", help="review the unverified labels, until submitted")
    opening.add_argument("wiki_root", type=Path)
    opening.add_argument("labels_file", type=Path)
    opening.add_argument("--wiki-dir", type=Path, default=Path("wiki"))
    opening.add_argument("--raw-dir", type=Path, default=Path("raw"))
    opening.add_argument("--no-browser", action="store_true", help="only print the address")
    applying = commands.add_parser("apply", help="record a submitted review in the labels file")
    applying.add_argument("labels_file", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "open":
            layout = Layout(wiki_dir=args.wiki_dir, raw_dir=args.raw_dir)
            open_review(args.wiki_root, args.labels_file, layout, browser=not args.no_browser)
        else:
            apply_review(args.labels_file)
    except (ReviewError, InvalidLabelsError, UnreadableWikiFileError, OSError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
