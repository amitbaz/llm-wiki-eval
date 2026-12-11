"""The flow of a run, as LangGraph graphs whose finished steps are saved as checkpoints.

Per Article: extract its Claims. Per Claim: retrieve passages, judge the Claim against each, route.

Routes after `judge`:
- Supported by one linked Raw Source, Contradicted by another, not under a `Status: Disputed`
  block -> Blended Contradiction;
- not Supported by any -> Unsupported Claim;
- otherwise -> done.
Later routes (reformulated retrieval, whole-collection search) add branches after `judge`.
"""

from dataclasses import dataclass
from typing import Annotated, NotRequired, TypedDict

from langgraph.channels import UntrackedValue  # pyright: ignore[reportMissingTypeStubs]
from langgraph.graph import END, START, StateGraph  # pyright: ignore[reportMissingTypeStubs]

from llm_wiki_eval.checks.checkpoints import Checkpoints, Took, measured
from llm_wiki_eval.checks.claims import ClaimExtractor
from llm_wiki_eval.core import (
    LLM,
    BlendedContradiction,
    Claim,
    Finding,
    JudgedClaim,
    LLMCall,
    SourceVerdict,
    UnsupportedClaim,
    Verdict,
)
from llm_wiki_eval.judge import Judge
from llm_wiki_eval.retrieval import Passage, Retriever
from llm_wiki_eval.wiki import Article


class ExtractionState(TypedDict):
    path: str
    """The Article's."""
    claims: NotRequired[tuple[Claim, ...]]
    took: NotRequired[Took]


@dataclass(frozen=True)
class Extraction:
    claims: tuple[Claim, ...]
    calls: tuple[LLMCall, ...]


class ExtractionFlow:
    """Extracts the Claims of one Article."""

    def __init__(self, llm: LLM, articles: list[Article], checkpoints: Checkpoints) -> None:
        self._llm = llm
        self._extractor = ClaimExtractor(llm)
        self._articles = {article.path: article for article in articles}
        self._checkpoints = checkpoints
        graph = StateGraph(ExtractionState)
        graph.add_node("extract", self._extract_node)  # pyright: ignore[reportUnknownMemberType]
        graph.add_edge(START, "extract")
        graph.add_edge("extract", END)
        self._graph = graph.compile(checkpointer=checkpoints.saver)  # pyright: ignore[reportUnknownMemberType]

    def run(self, article: Article) -> Extraction:
        state: ExtractionState = self._checkpoints.run(
            self._graph, {"path": article.path}, article.path
        )
        return Extraction(claims=state.get("claims", ()), calls=_calls(state))

    def _extract_node(self, state: ExtractionState) -> dict[str, object]:
        article = self._articles[state["path"]]
        claims, took = measured(self._llm, lambda: tuple(self._extractor.extract(article)))
        return {"claims": claims, "took": took}


class ClaimState(TypedDict):
    claim: Claim
    linked: tuple[str, ...]
    """The Raw Sources the Article links to, by path from the Wiki root."""
    disputed: bool
    """Whether a `Status: Disputed` block in the Article covers the Claim."""
    passages: NotRequired[Annotated[tuple[Passage, ...], UntrackedValue]]
    """Not saved, since they can be whole Raw Sources; a resumed Claim has them retrieved again."""
    verdicts: NotRequired[tuple[SourceVerdict, ...]]
    took: NotRequired[Took]
    finding: NotRequired[Finding]


@dataclass(frozen=True)
class ClaimOutcome:
    judged: JudgedClaim
    finding: Finding | None
    """The problem the Verdicts reveal, if any."""
    calls: tuple[LLMCall, ...]


class ClaimFlow:
    """Judges one Claim against the passages retrieved from its Article's linked Raw Sources."""

    def __init__(self, llm: LLM, retriever: Retriever, checkpoints: Checkpoints) -> None:
        self._llm = llm
        self._judge = Judge(llm)
        self._retriever = retriever
        self._checkpoints = checkpoints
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
        self._graph = graph.compile(checkpointer=checkpoints.saver)  # pyright: ignore[reportUnknownMemberType]

    def run(
        self, claim: Claim, linked: tuple[str, ...], *, number: int, disputed: bool
    ) -> ClaimOutcome:
        """`number` tells the Claim from the others of its Article."""
        state: ClaimState = self._checkpoints.run(
            self._graph,
            {"claim": claim, "linked": linked, "disputed": disputed},
            f"{claim.location.path}#{number}",
        )
        return ClaimOutcome(
            judged=_judged(state),
            finding=state.get("finding"),
            calls=_calls(state),
        )

    def _retrieve_node(self, state: ClaimState) -> dict[str, object]:
        return {"passages": self._retrieve(state)}

    def _retrieve(self, state: ClaimState) -> tuple[Passage, ...]:
        return self._retriever.retrieve(state["claim"].text, state["linked"])

    def _judge_node(self, state: ClaimState) -> dict[str, object]:
        passages = state.get("passages") or self._retrieve(state)
        verdicts, took = measured(self._llm, lambda: self._verdicts(state["claim"], passages))
        return {"verdicts": verdicts, "took": took}

    def _verdicts(self, claim: Claim, passages: tuple[Passage, ...]) -> tuple[SourceVerdict, ...]:
        verdicts: list[SourceVerdict] = []
        for passage in passages:
            judgment = self._judge.judge(claim.text, passage.text)
            verdicts.append(
                SourceVerdict(
                    raw_source=passage.raw_source,
                    verdict=judgment.verdict,
                    reason=judgment.reason,
                    passage=None if passage.whole else passage.text,
                )
            )
        return tuple(verdicts)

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


def _calls(state: ExtractionState | ClaimState) -> tuple[LLMCall, ...]:
    took = state.get("took")
    return took.calls if took else ()


def _judged(state: ClaimState) -> JudgedClaim:
    return JudgedClaim(claim=state["claim"], verdicts=state.get("verdicts", ()))
