"""An argument parser whose help and errors are drawn when a person is looking at them."""

import argparse
import sys
from functools import partial
from importlib.metadata import version
from io import StringIO
from typing import TYPE_CHECKING, ClassVar, NoReturn, TextIO, cast

from rich.console import Console
from rich.style import StyleType
from rich.text import Text
from rich_argparse import RichHelpFormatter

from llm_wiki_eval.cli import logo
from llm_wiki_eval.cli.dashboard import show_error, shows_logo, terminal

if TYPE_CHECKING:
    from _typeshed import SupportsWrite

MAX_WIDTH = 80


class _Formatter(RichHelpFormatter):
    styles: ClassVar[dict[str, StyleType]] = {
        **RichHelpFormatter.styles,
        "argparse.groups": f"bold {logo.GREEN}",
        "argparse.prog": "bold",
        "argparse.metavar": "dim cyan",
    }
    # The help texts are plain: a [bracket] in one is a bracket.
    help_markup: ClassVar[bool] = False
    text_markup: ClassVar[bool] = False


def _heading(*, with_logo: bool) -> Text:
    """The name and version, beside the logo. No boxes and no spaces at the end of a line: what is
    printed then only wraps when the window is made narrower."""
    name = Text("llm-wiki-eval", style="bold")
    release = Text(f"version {version('llm-wiki-eval')}", style="dim")
    if not with_logo:
        return Text.assemble(name, " ", release)
    lines = logo.draw("supported").split("\n")
    for line in lines:
        line.rstrip()
    for number, words in ((2, name), (3, release)):
        lines[number].append("   ").append_text(words)
    return Text("\n").join(lines)


class Parser(argparse.ArgumentParser):
    """Its subparsers are of the same class."""

    def print_help(self, file: "SupportsWrite[str] | None" = None) -> None:
        console = terminal(cast(TextIO, file or sys.stdout))
        if console is None:
            super().print_help(file)
            return
        # One column is left free, so that no line fills the window and wraps.
        width = min(console.width - 1, MAX_WIDTH)
        plain = self.formatter_class
        drawn = Console(
            file=StringIO(), force_terminal=True, color_system="truecolor", width=width + 1
        )
        self.formatter_class = partial(
            _Formatter, max_help_position=min(26, width * 2 // 5), width=width, console=drawn
        )
        try:
            text = Text.from_ansi(self.format_help().rstrip())
        finally:
            self.formatter_class = plain
        lines = text.wrap(console, width)
        for line in lines:
            line.rstrip()
        heading = _heading(with_logo=shows_logo(console))
        console.print(heading, Text(), *lines, sep="\n")

    def error(self, message: str) -> NoReturn:
        console = terminal(sys.stderr)
        if console is None:
            super().error(message)
        self.print_usage(sys.stderr)
        show_error(console, message)
        self.exit(2)
