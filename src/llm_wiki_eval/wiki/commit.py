"""Which version of a Wiki is on disk, when git tracks its folder."""

from pathlib import Path

from llm_wiki_eval.core import GitCommit, read_git, tracks_files_under


def wiki_commit(root: Path) -> GitCommit | None:
    """The commit of the Wiki in `root`. Its uncommitted changes are any file under `root` that
    differs from the commit or is not in it, files git ignores included, since the evaluator reads
    them all the same; changes elsewhere in the repository don't count. None when git tracks no
    file under `root` (outside a git work tree, in a folder git ignores, or before a commit), or
    git can't be run. Only reads the repository."""
    if not tracks_files_under(root):
        return None
    sha = read_git(root, "rev-parse", "--verify", "--quiet", "HEAD")
    changes = read_git(
        root, "status", "--porcelain", "--untracked-files=all", "--ignored=matching", "--", "."
    )
    if not sha or changes is None:
        return None
    return GitCommit(sha=sha, uncommitted_changes=bool(changes))
