"""The per-Claim flow, a LangGraph graph: retrieve passages, judge the Claim against each, route.

Routes after `judge`:
- Supported by one linked Raw Source, Contradicted by another, not under a `Status: Disputed`
  block -> Blended Contradiction;
- not Supported by any -> Unsupported Claim;
- otherwise -> done.
Later routes (reformulated retrieval, whole-collection search) add branches after `judge`.
"""

from dataclasses import dataclass
from typing import NotRequired, TypedDict

from langgraph.graph import END, START, StateGraph  # pyright: ignore[reportMissingTypeStubs]

from llm_wiki_eval.core import (
    BlendedContradiction,
    Claim,
    Finding,
    JudgedClaim,
    SourceVerdict,
    UnsupportedClaim,
    Verdict,
)
from llm_wiki_eval.judge import Judge
from llm_wiki_eval.retrieval import Passage, Retriever


class ClaimState(TypedDict):
    claim: Claim
    linked: tuple[str, ...]
    """The Raw Sources the Article links to, by path from the Wiki root."""
    disputed: bool
    """Whether a `Status: Disputed` block in the Article covers the Claim."""
    passages: NotRequired[tuple[Passage, ...]]
    verdicts: NotRequired[tuple[SourceVerdict, ...]]
    finding: NotRequired[Finding]


@dataclass(frozen=True)
class ClaimOutcome:
    judged: JudgedClaim
    finding: Finding | None
    """The problem the Verdicts reveal, if any."""


class ClaimFlow:
    """Judges one Claim against the passages retrieved from its Article's linked Raw Sources."""

    def __init__(self, judge: Judge, retriever: Retriever) -> None:
        self._judge = judge
        self._retriever = retriever
        graph = StateGraph(ClaimState)
        graph.add_node("retrieve", self._retrieve_node)  # pyright: ignore[reportUnknownMemberType]
        graph.add_node("judge", self._judge_node)  # pyright: ignore[reportUnknownMemberType]
        graph.add_node("blended", self._blended_node)  # pyright: ignore[reportUnknownMemberType]
        graph.add_node("unsupported", self._unsupported_node)  # pyright: ignore[reportUnknownMemberType]
        graph.add_edge(START, "retrieve")
        graph.add_edge("retrieve", "judge")
        graph.add_conditional_edges("judge", self._route)  # pyright: ignore[reportUnknownMemberType]
        graph.add_edge("blended", END)
        graph.add_edge("unsupported", END)
        self._graph = graph.compile()  # pyright: ignore[reportUnknownMemberType]

    def run(self, claim: Claim, linked: tuple[str, ...], *, disputed: bool) -> ClaimOutcome:
        state: ClaimState = self._graph.invoke(  # pyright: ignore[reportAssignmentType, reportUnknownMemberType]
            {"claim": claim, "linked": linked, "disputed": disputed}
        )
        return ClaimOutcome(
            judged=_judged(state),
            finding=state.get("finding"),
        )

    def _retrieve_node(self, state: ClaimState) -> dict[str, object]:
        return {"passages": self._retriever.retrieve(state["claim"].text, state["linked"])}

    def _judge_node(self, state: ClaimState) -> dict[str, object]:
        verdicts: list[SourceVerdict] = []
        for passage in state.get("passages", ()):
            judgment = self._judge.judge(state["claim"].text, passage.text)
            verdicts.append(
                SourceVerdict(
                    raw_source=passage.raw_source,
                    verdict=judgment.verdict,
                    reason=judgment.reason,
                    passage=None if passage.whole else passage.text,
                )
            )
        return {"verdicts": tuple(verdicts)}

    @staticmethod
    def _route(state: ClaimState) -> str:
        """The node to go to next, or END."""
        judged = _judged(state)
        if not judged.supported:
            return "unsupported"
        if judged.contradicted_by and not state["disputed"]:
            return "blended"
        return END

    @staticmethod
    def _blended_node(state: ClaimState) -> dict[str, object]:
        judged = _judged(state)
        claim = judged.claim
        return {
            "finding": BlendedContradiction(
                location=claim.location,
                claim=claim.text,
                article_quote=claim.article_quote,
                supported_by=judged.supported_by,
                contradicted_by=judged.contradicted_by,
            )
        }

    @staticmethod
    def _unsupported_node(state: ClaimState) -> dict[str, object]:
        judged = _judged(state)
        claim = judged.claim
        return {
            "finding": UnsupportedClaim(
                location=claim.location,
                claim=claim.text,
                article_quote=claim.article_quote,
                verdict=Verdict.CONTRADICTED if judged.contradicted_by else Verdict.NOT_FOUND,
                sources=judged.verdicts,
            )
        }


def _judged(state: ClaimState) -> JudgedClaim:
    return JudgedClaim(claim=state["claim"], verdicts=state.get("verdicts", ()))
