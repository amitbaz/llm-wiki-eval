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
from llm_wiki_eval.cli.dashboard import framed, main_width, show_error, terminal

if TYPE_CHECKING:
    from _typeshed import SupportsWrite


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


class Parser(argparse.ArgumentParser):
    """Its subparsers are of the same class."""

    def print_help(self, file: "SupportsWrite[str] | None" = None) -> None:
        console = terminal(cast(TextIO, file or sys.stdout))
        if console is None:
            super().print_help(file)
            return
        width = main_width(console)
        plain = self.formatter_class
        drawn = Console(
            file=StringIO(), force_terminal=True, color_system="truecolor", width=width + 1
        )
        self.formatter_class = partial(_Formatter, max_help_position=26, width=width, console=drawn)
        try:
            text = Text.from_ansi(self.format_help().rstrip())
        finally:
            self.formatter_class = plain
        facts = [("Version", version("llm-wiki-eval")), ("Writes to wiki", "never")]
        console.print(framed(console, self.prog, text, face=logo.draw("supported"), facts=facts))

    def error(self, message: str) -> NoReturn:
        console = terminal(sys.stderr)
        if console is None:
            super().error(message)
        self.print_usage(sys.stderr)
        show_error(console, message)
        self.exit(2)
