"""Fetch the public sample Wiki's Raw Sources: SurveyJS docs from the V1 and V2 branches (MIT).

Run from the repository root:

    uv run python scripts/fetch_sample.py

Each doc is pinned to a commit, so a re-run writes the same Raw Sources; only the Collected
date changes. Files are written in the `karpathy-llm-wiki` raw format, with the branch and the
MIT licence attribution added to the metadata header.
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
TOPIC = "surveyjs"
DEFAULT_RAW_DIR = Path("sample/raw")
MAX_SLUG = 60

Get = Callable[[str], bytes]


@dataclass(frozen=True)
class SampleSource:
    branch: str
    commit: str
    path: str
    """Relative to the repository's `docs/` folder."""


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


def _get(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "llm-wiki-eval-sample-fetch"})
    with urllib.request.urlopen(request, timeout=30) as response:
        body: bytes = response.read()
    return body


def _published(source: SampleSource, get: Get) -> str:
    """The date of the last commit that changed the doc, up to the pinned commit."""
    url = (
        f"https://api.github.com/repos/{REPO}/commits"
        f"?path=docs/{source.path}&sha={source.commit}&per_page=1"
    )
    commits: list[dict[str, Any]] = json.loads(get(url))
    return str(commits[0]["commit"]["committer"]["date"])[:10]


def _copyright(source: SampleSource, get: Get) -> str:
    licence = get(f"https://raw.githubusercontent.com/{REPO}/{source.commit}/LICENSE").decode()
    lines = [line.strip() for line in licence.splitlines() if line.strip()]
    holder = next(line for line in lines if line.startswith("Copyright"))
    return f"{lines[0]}, {holder}"


def _title_and_body(doc: str) -> tuple[str, str]:
    """Drop the docs site's YAML frontmatter and split off the first `# ` heading."""
    text = _FRONTMATTER.sub("", doc.replace("\r\n", "\n"), count=1).lstrip("\n")
    first, _, rest = text.partition("\n")
    if not first.startswith("# "):
        raise ValueError(f"expected a '# ' title, got {first!r}")
    return first.removeprefix("# ").strip(), rest.strip("\n") + "\n"


def _slug(title: str, branch: str) -> str:
    suffix = f"-{branch.lower()}"
    words = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return words[: MAX_SLUG - len(suffix)].rstrip("-") + suffix


def fetch_sample(
    raw_dir: Path,
    *,
    sources: Sequence[SampleSource] = SAMPLE_SOURCES,
    get: Get = _get,
    today: date | None = None,
) -> list[Path]:
    """Write one Raw Source per entry under `raw_dir/surveyjs/` and return their paths.

    Everything is fetched before anything is written, so a network failure leaves the folder
    as it was. The folder belongs to this script: Raw Sources it no longer fetches are removed.
    """
    collected = (today or date.today()).isoformat()
    pages: dict[Path, str] = {}
    for source in sources:
        url = f"https://raw.githubusercontent.com/{REPO}/{source.commit}/docs/{source.path}"
        title, body = _title_and_body(get(url).decode())
        published = _published(source, get)
        header = "\n".join(
            [
                f"> Source: https://github.com/{REPO}/blob/{source.commit}/docs/{source.path}",
                f"> Collected: {collected}",
                f"> Published: {published}",
                f"> Branch: {source.branch} (commit {source.commit})",
                f"> Licence: {_copyright(source, get)}",
            ]
        )
        path = raw_dir / TOPIC / f"{published}-{_slug(title, source.branch)}.md"
        pages[path] = f"# {title}\n\n{header}\n\n{body}"

    topic_dir = raw_dir / TOPIC
    topic_dir.mkdir(parents=True, exist_ok=True)
    for old in topic_dir.glob("*.md"):
        if old not in pages:
            old.unlink()
    for path, text in pages.items():
        path.write_text(text, encoding="utf-8")
    return list(pages)


def main() -> int:
    for path in fetch_sample(DEFAULT_RAW_DIR):
        print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
