"""Checks turn a Wiki into Findings."""

from llm_wiki_eval.checks.base import Check
from llm_wiki_eval.checks.structural import StructuralCheck

__all__ = ["Check", "StructuralCheck"]
