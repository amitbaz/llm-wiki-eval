from typing import Protocol

from llm_wiki_eval.core import Finding
from llm_wiki_eval.wiki import Wiki


class Check(Protocol):
    def run(self, wiki: Wiki) -> list[Finding]: ...
