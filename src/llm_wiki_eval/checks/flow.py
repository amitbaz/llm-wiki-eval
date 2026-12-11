"""The per-Claim flow, a LangGraph graph: retrieve passages, then judge the Claim against each.

One path for now: one passage per linked Raw Source, from the Retriever. Later routes
(reformulated retrieval, whole-collection search) add branches after `judge`.
"""

from typing import NotRequired, TypedDict

from langgraph.graph import END, START, StateGraph  # pyright: ignore[reportMissingTypeStubs]

from llm_wiki_eval.core import Claim, JudgedClaim, SourceVerdict, Verdict
from llm_wiki_eval.judge import Judge, Judgment
from llm_wiki_eval.retrieval import Passage, Retriever

_NO_MATCH = Judgment(
    verdict=Verdict.NOT_FOUND, reason="No passage of the Raw Source shares a word with the Claim."
)


class ClaimState(TypedDict):
    claim: Claim
    linked: tuple[str, ...]
    """The Raw Sources the Article links to, by path from the Wiki root."""
    passages: NotRequired[tuple[Passage, ...]]
    verdicts: NotRequired[tuple[SourceVerdict, ...]]


class ClaimFlow:
    """Judges one Claim against the passages retrieved from its Article's linked Raw Sources."""

    def __init__(self, judge: Judge, retriever: Retriever) -> None:
        self._judge = judge
        self._retriever = retriever
        graph = StateGraph(ClaimState)
        graph.add_node("retrieve", self._retrieve_node)  # pyright: ignore[reportUnknownMemberType]
        graph.add_node("judge", self._judge_node)  # pyright: ignore[reportUnknownMemberType]
        graph.add_edge(START, "retrieve")
        graph.add_edge("retrieve", "judge")
        graph.add_edge("judge", END)
        self._graph = graph.compile()  # pyright: ignore[reportUnknownMemberType]

    def run(self, claim: Claim, linked: tuple[str, ...]) -> JudgedClaim:
        state: ClaimState = self._graph.invoke({"claim": claim, "linked": linked})  # pyright: ignore[reportAssignmentType, reportUnknownMemberType]
        return JudgedClaim(claim=claim, verdicts=state.get("verdicts", ()))

    def _retrieve_node(self, state: ClaimState) -> dict[str, object]:
        return {"passages": self._retriever.retrieve(state["claim"].text, state["linked"])}

    def _judge_node(self, state: ClaimState) -> dict[str, object]:
        verdicts: list[SourceVerdict] = []
        for passage in state.get("passages", ()):
            judgment = (
                self._judge.judge(state["claim"].text, passage.text)
                if passage.text.strip()
                else _NO_MATCH
            )
            verdicts.append(
                SourceVerdict(
                    raw_source=passage.raw_source,
                    verdict=judgment.verdict,
                    reason=judgment.reason,
                    passage=None if passage.whole else passage.text,
                )
            )
        return {"verdicts": tuple(verdicts)}
