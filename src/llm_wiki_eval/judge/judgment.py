from dataclasses import dataclass

from llm_wiki_eval.core import Verdict


@dataclass(frozen=True)
class Judgment:
    verdict: Verdict
    reason: str
