"""Which version of a Wiki, or of the evaluator's own source, is on disk, when its folder is in a
git work tree."""

import subprocess
from pathlib import Path

from llm_wiki_eval.core import FrozenModel


class WikiCommit(FrozenModel):
    """The git commit a Wiki's folder was at."""

    sha: str
    uncommitted_changes: bool
    """Whether a file under the Wiki's folder differed from the commit, or was not in it. Files
    that git ignores do not count; nor do changes elsewhere in the repository."""


def wiki_commit(root: Path) -> WikiCommit | None:
    """None when `root` is not in a git work tree with a commit, or git can't be run. Only reads
    the repository: git is told not to refresh its index."""
    sha = _git(root, "rev-parse", "--verify", "--quiet", "HEAD")
    if not sha:
        return None
    changes = _git(root, "status", "--porcelain", "--untracked-files=all", "--", ".")
    if changes is None:
        return None
    return WikiCommit(sha=sha, uncommitted_changes=bool(changes))


def tracked_commit(folder: Path) -> WikiCommit | None:
    """As `wiki_commit`, but None unless git tracks a file under `folder`: a package installed
    into a virtual environment inside some other repository is not part of its commits."""
    if _git(folder, "ls-files", "--error-unmatch", "--", ".") is None:
        return None
    return wiki_commit(folder)


def _git(root: Path, *args: str) -> str | None:
    """What git printed, or None when it failed."""
    try:
        done = subprocess.run(
            ["git", "--no-optional-locks", *args],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        return None
    if done.returncode != 0:
        return None
    return done.stdout.strip()
