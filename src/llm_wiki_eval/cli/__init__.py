"""The application entry points and the command line around them."""

from llm_wiki_eval.cli.commands import CheckError, check, evaluate
from llm_wiki_eval.cli.main import main

__all__ = ["CheckError", "check", "evaluate", "main"]
