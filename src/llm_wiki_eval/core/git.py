"""Runs git to read a repository, never to change it."""

import subprocess
from pathlib import Path


def read_git(folder: Path, *args: str) -> str | None:
    """What git printed, run in `folder`, or None when it failed or can't be run. git is told not
    to refresh its index, so that reading changes nothing."""
    try:
        done = subprocess.run(
            ["git", "--no-optional-locks", *args],
            cwd=folder,
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        return None
    if done.returncode != 0:
        return None
    return done.stdout.strip()


def tracks_files_under(folder: Path) -> bool:
    """Whether git tracks a file under `folder`; false when it is not in a git work tree."""
    return bool(read_git(folder, "ls-files", "--", "."))
