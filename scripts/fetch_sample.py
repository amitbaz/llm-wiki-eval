"""Fetch the public sample Wiki's Raw Sources: SurveyJS docs from the V1 and V2 branches (MIT).

Run from the repository root:

    uv run python scripts/fetch_sample.py

Each doc is pinned to a commit, so a re-run leaves the committed Raw Sources unchanged,
Collected date included. Files are written in the `karpathy-llm-wiki` raw format, with the
branch and the MIT licence attribution added to the metadata header.
"""

import json
import re
import sys
import urllib.request
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

REPO = "surveyjs/survey-library"
RAW_URL = f"https://raw.githubusercontent.com/{REPO}"
TOPIC = "surveyjs"
DEFAULT_RAW_DIR = Path("sample/raw")
MAX_SLUG = 60

HttpGet = Callable[[str], bytes]


@dataclass(frozen=True)
class SampleSource:
    branch: str
    commit: str
    path: str
    """Relative to the repository's `docs/` folder."""

    def raw_url(self) -> str:
        return f"{RAW_URL}/{self.commit}/docs/{self.path}"

    def blob_url(self) -> str:
        return f"https://github.com/{REPO}/blob/{self.commit}/docs/{self.path}"

    def commits_url(self) -> str:
        return (
            f"https://api.github.com/repos/{REPO}/commits"
            f"?path=docs/{self.path}&sha={self.commit}&per_page=1"
        )


V1 = "945f22c6d88d7b4681a2f3b39e0426709e0845da"
V2 = "55430b8edd5d7bac132241aaa77088bfbf821df1"

# The same four topics on both branches, so the versions genuinely disagree on some points
# (for example, the stylesheet a React app imports and how results are stored).
DOCS = (
    "get-started-react.md",
    "design-survey-conditional-logic.md",
    "how-to-store-survey-results.md",
    "access-and-modify-survey-results.md",
)
SAMPLE_SOURCES = tuple(
    SampleSource(branch=branch, commit=commit, path=doc)
    for branch, commit in (("V1", V1), ("V2", V2))
    for doc in DOCS
)

_FRONTMATTER = re.compile(r"\A---\n.*?\n---\n", re.DOTALL)
_COLLECTED = re.compile(r"^> Collected: (\S+)$", re.MULTILINE)


def _get(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "llm-wiki-eval-sample-fetch"})
    with urllib.request.urlopen(request, timeout=30) as response:
        body: bytes = response.read()
    return body


@dataclass(frozen=True)
class _Fetched:
    """One doc as fetched, before it is written as a Raw Source."""

    source: SampleSource
    title: str
    body: str
    published: str
    licence: str

    def file_name(self) -> str:
        return f"{self.published}-{_slug(self.title, self.source.branch)}.md"

    def text(self, collected: str) -> str:
        header = "\n".join(
            [
                f"> Source: {self.source.blob_url()}",
                f"> Collected: {collected}",
                f"> Published: {self.published}",
                f"> Branch: {self.source.branch} (commit {self.source.commit})",
                f"> Licence: {self.licence}",
            ]
        )
        return f"# {self.title}\n\n{header}\n\n{self.body}"


def _published(source: SampleSource, get: HttpGet) -> str:
    """The date of the last commit that changed the doc, up to the pinned commit."""
    commits: list[dict[str, Any]] = json.loads(get(source.commits_url()))
    return str(commits[0]["commit"]["committer"]["date"])[:10]


def _licence(commit: str, get: HttpGet) -> str:
    """The licence name and copyright line, read from the repository at that commit."""
    licence = get(f"{RAW_URL}/{commit}/LICENSE").decode()
    lines = [line.strip() for line in licence.splitlines() if line.strip()]
    holder = next(line for line in lines if line.startswith("Copyright"))
    return f"{lines[0]}, {holder}"


def _title_and_body(markdown: str) -> tuple[str, str]:
    """Drop the docs site's YAML frontmatter and split off the first `# ` heading."""
    text = _FRONTMATTER.sub("", markdown.replace("\r\n", "\n"), count=1).lstrip("\n")
    first, _, rest = text.partition("\n")
    if not first.startswith("# "):
        raise ValueError(f"expected a '# ' title, got {first!r}")
    return first.removeprefix("# ").strip(), rest.strip("\n") + "\n"


def _slug(title: str, branch: str) -> str:
    suffix = f"-{branch.lower()}"
    words = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return words[: MAX_SLUG - len(suffix)].rstrip("-") + suffix


def _fetch(source: SampleSource, get: HttpGet, licences: dict[str, str]) -> _Fetched:
    title, body = _title_and_body(get(source.raw_url()).decode())
    if source.commit not in licences:
        licences[source.commit] = _licence(source.commit, get)
    return _Fetched(source, title, body, _published(source, get), licences[source.commit])


def _text_to_write(fetched: _Fetched, path: Path, today: str) -> str:
    """Keep an unchanged Raw Source as it is, so a re-run leaves the committed files alone."""
    if path.is_file():
        existing = path.read_text(encoding="utf-8")
        prior = _COLLECTED.search(existing)
        if prior and fetched.text(prior[1]) == existing:
            return existing
    return fetched.text(today)


def fetch_sample(
    raw_dir: Path,
    *,
    sources: Sequence[SampleSource] = SAMPLE_SOURCES,
    get: HttpGet = _get,
    today: date | None = None,
) -> list[Path]:
    """Write one Raw Source per entry under `raw_dir/surveyjs/` and return their paths.

    Everything is fetched before anything is written, so a network failure leaves the folder
    as it was. The folder belongs to this script: Raw Sources it no longer fetches are removed.
    """
    topic_dir = raw_dir / TOPIC
    licences: dict[str, str] = {}
    fetched = {
        topic_dir / item.file_name(): item
        for item in (_fetch(source, get, licences) for source in sources)
    }
    collected = (today or date.today()).isoformat()
    raw_sources = {path: _text_to_write(item, path, collected) for path, item in fetched.items()}

    topic_dir.mkdir(parents=True, exist_ok=True)
    for stale in topic_dir.glob("*.md"):
        if stale not in raw_sources:
            stale.unlink()
    for path, text in raw_sources.items():
        path.write_text(text, encoding="utf-8")
    return list(raw_sources)


def main() -> int:
    for path in fetch_sample(DEFAULT_RAW_DIR):
        print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
