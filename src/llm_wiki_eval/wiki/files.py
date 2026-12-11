"""Reading the files of a Wiki."""

from pathlib import Path

NOT_ARTICLES = {"index.md", "log.md"}
"""Files in the wiki folder, by path inside it, that are not Articles."""


class UnreadableWikiFileError(Exception):
    pass


def read_markdown(path: Path) -> str:
    try:
        return path.read_text("utf-8")
    except UnicodeDecodeError as error:
        raise UnreadableWikiFileError(f"{path} is not UTF-8") from error
