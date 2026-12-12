"""The flow of a run, as LangGraph graphs whose finished steps are saved as checkpoints.

Per Article: extract its Claims, then ask once more about the sentences left out and
those that lost a detail.
Per Claim: retrieve passages, judge the Claim against each, route.

A Comparative Claim of an Article with two or more linked Raw Sources goes to `compare` instead: it
is judged once, against the whole text of all of them, since a passage cannot show that something is
absent. Supported -> done, else -> Unsupported Claim.

Routes after `judge`:
- Supported by one linked Raw Source, Contradicted by another, not under a `Status: Disputed`
  block -> Blended Contradiction;
- Contradicted and not Supported by any -> Unsupported Claim;
- Not Found in all, the first time -> reformulate the query, retrieve and judge again;
- Not Found in all, again, and a Comparative Claim -> Unsupported Claim: the Article does not link
  to what it compares with;
- Not Found in all, again -> search the Raw Sources the Article does not link to. One supports the
  Claim -> Misattributed Claim, none -> Unsupported Claim;
- otherwise -> done.

A broken LLM answer ends the flow at any step: the Article or Claim is then not judged.
"""

import operator
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Annotated, NotRequired, TypedDict

from langgraph.channels import UntrackedValue  # pyright: ignore[reportMissingTypeStubs]
from langgraph.graph import END, START, StateGraph  # pyright: ignore[reportMissingTypeStubs]

from llm_wiki_eval.checks.checkpoints import Checkpoints, Took, measured
from llm_wiki_eval.checks.claims import ClaimExtractor, Extracted, reformulate
from llm_wiki_eval.checks.sharing import CallTexts, judging_order, shared_texts
from llm_wiki_eval.core import (
    LLM,
    ArticleSentence,
    BlendedContradiction,
    Claim,
    Finding,
    JointVerdict,
    JudgedClaim,
    LLMCall,
    MisattributedClaim,
    NotJudgedClaim,
    NotJudgedReason,
    SentenceWithLostDetails,
    SourceVerdict,
    UnsupportedClaim,
    Verdict,
)
from llm_wiki_eval.judge import ComparisonJudge, Judge
from llm_wiki_eval.retrieval import Passage, Retriever
from llm_wiki_eval.wiki import Article


class ExtractionState(TypedDict):
    path: str
    """The Article's."""
    extracted: NotRequired[Extracted]
    not_judged: NotRequired[NotJudgedReason]
    """Set instead of `extracted` when the first LLM answer was broken."""
    took: NotRequired[Annotated[Took, operator.add]]


@dataclass(frozen=True)
class Extraction:
    claims: tuple[Claim, ...]
    not_judged: NotJudgedReason | None
    """Why the Article has no Claims to judge, when an LLM answer was broken."""
    unchecked: tuple[ArticleSentence, ...]
    """The Unchecked Sentences; empty when `not_judged`."""
    nothing_to_check: tuple[ArticleSentence, ...]
    with_lost_details: tuple[SentenceWithLostDetails, ...]
    calls: tuple[LLMCall, ...]


class ExtractionFlow:
    """Extracts the Claims of one Article."""

    def __init__(self, llm: LLM, articles: list[Article], checkpoints: Checkpoints) -> None:
        self._llm = llm
        self._extractors = {article.path: ClaimExtractor(llm, article) for article in articles}
        self._checkpoints = checkpoints
        graph = StateGraph(ExtractionState)
        graph.add_node("extract", self._extract_node)  # pyright: ignore[reportUnknownMemberType]
        graph.add_node("follow_up", self._follow_up_node)  # pyright: ignore[reportUnknownMemberType]
        graph.add_edge(START, "extract")
        graph.add_conditional_edges("extract", self._route_extracted)  # pyright: ignore[reportUnknownMemberType]
        graph.add_edge("follow_up", END)
        self._graph = graph.compile(checkpointer=checkpoints.saver)  # pyright: ignore[reportUnknownMemberType]

    def run(self, article: Article) -> Extraction:
        state: ExtractionState = self._checkpoints.run(
            self._graph, {"path": article.path}, article.path
        )
        extractor = self._extractors[article.path]
        extracted = state.get("extracted", Extracted({}))
        not_judged = state.get("not_judged")
        answered = extracted.by_sentence.items()
        return Extraction(
            claims=extracted.claims,
            not_judged=not_judged,
            unchecked=() if not_judged else extractor.sentences(extractor.left_out(extracted)),
            nothing_to_check=extractor.sentences(n for n, claims in answered if not claims),
            with_lost_details=extractor.sentences_with_lost_details(extracted),
            calls=_calls(state),
        )

    def _extract_node(self, state: ExtractionState) -> dict[str, object]:
        extractor = self._extractors[state["path"]]
        return measured(self._llm, lambda: {"extracted": extractor.extract()})

    def _route_extracted(self, state: ExtractionState) -> str:
        if "extracted" not in state:
            return END
        extractor = self._extractors[state["path"]]
        return "follow_up" if extractor.needs_follow_up(state["extracted"]) else END

    def _follow_up_node(self, state: ExtractionState) -> dict[str, object]:
        extractor, extracted = self._extractors[state["path"]], state.get("extracted")
        assert extracted is not None, "routed here only with an answer that needs it"
        return measured(self._llm, lambda: {"extracted": extractor.follow_up(extracted)})


class ClaimState(TypedDict):
    claim: Claim
    linked: tuple[str, ...]
    """The Raw Sources the Article links to, by path from the Wiki root."""
    disputed: bool
    """Whether a `Status: Disputed` block in the Article covers the Claim."""
    article_passage: str
    """The Article text around the Claim."""
    query: NotRequired[str]
    """What the retry searches for; set once the Claim was Not Found in its own words."""
    passages: NotRequired[Annotated[tuple[Passage, ...], UntrackedValue]]
    """Not saved, since they can be whole Raw Sources; a resumed Claim has them retrieved again."""
    verdicts: NotRequired[tuple[SourceVerdict, ...]]
    """One per linked Raw Source, in link order; the retry's replace those before it."""
    joint_verdict: NotRequired[JointVerdict]
    """Set instead of `verdicts` when all linked Raw Sources were judged against together."""
    took: NotRequired[Annotated[Took, operator.add]]
    """Added up over the steps."""
    supported_elsewhere: NotRequired[SourceVerdict | None]
    """The Verdict of an unlinked Raw Source that supports the Claim, once those are searched."""
    not_judged: NotRequired[NotJudgedReason]
    """Set when an LLM answer was broken; the Verdicts before it then do not count."""
    finding: NotRequired[Finding]


@dataclass(frozen=True)
class ClaimOutcome:
    result: JudgedClaim | NotJudgedClaim
    finding: Finding | None
    """The problem the Verdicts reveal, if any."""
    calls: tuple[LLMCall, ...]


class ClaimFlow:
    """Judges one Claim against the passages retrieved from its Article's linked Raw Sources, then,
    when it is Not Found there, from the others. Judges a Comparative Claim against its linked Raw
    Sources together."""

    def __init__(
        self,
        llm: LLM,
        retriever: Retriever,
        raw_texts: Mapping[str, str],
        checkpoints: Checkpoints,
    ) -> None:
        """`raw_texts` gives the whole text of each Raw Source, by path from the Wiki root."""
        self._llm = llm
        self._judge = Judge(llm)
        self._comparison = ComparisonJudge(llm)
        self._retriever = retriever
        self._raw_texts = raw_texts
        self._checkpoints = checkpoints
        self._shared: dict[str, frozenset[CallTexts]] = {}
        """For each Article, by path, what more than one Claim of it or of the Articles before it is
        judged against; see `judging_order`."""
        self._shared_so_far: frozenset[CallTexts] = frozenset()
        graph = StateGraph(ClaimState)
        graph.add_node("compare", self._compare_node)  # pyright: ignore[reportUnknownMemberType]
        graph.add_node("retrieve", self._retrieve_node)  # pyright: ignore[reportUnknownMemberType]
        graph.add_node("judge", self._judge_node)  # pyright: ignore[reportUnknownMemberType]
        graph.add_node("reformulate", self._reformulate_node)  # pyright: ignore[reportUnknownMemberType]
        graph.add_node("search", self._search_node)  # pyright: ignore[reportUnknownMemberType]
        graph.add_node("misattributed", self._misattributed_node)  # pyright: ignore[reportUnknownMemberType]
        graph.add_node("blended", self._blended_node)  # pyright: ignore[reportUnknownMemberType]
        graph.add_node("unsupported", self._unsupported_node)  # pyright: ignore[reportUnknownMemberType]
        graph.add_conditional_edges(START, self._route_claim)  # pyright: ignore[reportUnknownMemberType]
        graph.add_conditional_edges("compare", self._route_compared)  # pyright: ignore[reportUnknownMemberType]
        graph.add_edge("retrieve", "judge")
        graph.add_conditional_edges("judge", self._route)  # pyright: ignore[reportUnknownMemberType]
        graph.add_conditional_edges("reformulate", self._route_reformulated)  # pyright: ignore[reportUnknownMemberType]
        graph.add_conditional_edges("search", self._route_search)  # pyright: ignore[reportUnknownMemberType]
        graph.add_edge("misattributed", END)
        graph.add_edge("blended", END)
        graph.add_edge("unsupported", END)
        self._graph = graph.compile(checkpointer=checkpoints.saver)  # pyright: ignore[reportUnknownMemberType]

    def judging_order(
        self, path: str, claims: Sequence[Claim], linked: tuple[str, ...]
    ) -> list[int]:
        """The positions of the Claims of the Article at `path` in the order to run them in.

        What several of them are judged against is marked as shared, to be cached, for this Article
        and those this is asked for after it.
        """
        judged_against = [self._judged_against(claim, linked) for claim in claims]
        self._shared_so_far |= shared_texts(judged_against)
        self._shared[path] = self._shared_so_far
        return judging_order(judged_against)

    def _is_shared(self, claim: Claim, texts: CallTexts) -> bool:
        return texts in self._shared[claim.location.path]

    def _judged_against(self, claim: Claim, linked: tuple[str, ...]) -> list[CallTexts]:
        """The texts of the Claim's first judge calls, each with all the texts of that call."""
        if _compared(claim, linked):
            return [tuple(self._raw_texts[path] for path in linked)]
        return [(passage.text,) for passage in self._retriever.retrieve(claim.text, linked)]

    def run(
        self,
        claim: Claim,
        linked: tuple[str, ...],
        *,
        number: int,
        disputed: bool,
        article_passage: str,
    ) -> ClaimOutcome:
        """`number` tells the Claim from the others of its Article; `article_passage` is the
        Article text around it."""
        state: ClaimState = self._checkpoints.run(
            self._graph,
            {
                "claim": claim,
                "linked": linked,
                "disputed": disputed,
                "article_passage": article_passage,
            },
            f"{claim.location.path}#{number}",
        )
        reason = state.get("not_judged")
        return ClaimOutcome(
            result=NotJudgedClaim(claim=claim, reason=reason) if reason else _judged(state),
            finding=state.get("finding"),
            calls=_calls(state),
        )

    @staticmethod
    def _route_claim(state: ClaimState) -> str:
        return "compare" if _compared(state["claim"], state["linked"]) else "retrieve"

    def _compare_node(self, state: ClaimState) -> dict[str, object]:
        linked = state["linked"]
        texts = {path: self._raw_texts[path] for path in linked}

        def compare() -> dict[str, object]:
            judgment = self._comparison.judge(
                state["claim"],
                state["article_passage"],
                texts,
                shared=self._is_shared(state["claim"], tuple(texts.values())),
            )
            joint = JointVerdict(
                raw_sources=linked, verdict=judgment.verdict, reason=judgment.reason
            )
            return {"joint_verdict": joint}

        return measured(self._llm, compare)

    @staticmethod
    def _route_compared(state: ClaimState) -> str:
        if "not_judged" in state:
            return END
        return END if _judged(state).supported else "unsupported"

    def _retrieve_node(self, state: ClaimState) -> dict[str, object]:
        return {"passages": self._retrieve(state)}

    def _retrieve(self, state: ClaimState) -> tuple[Passage, ...]:
        query = state.get("query", state["claim"].text)
        return self._retriever.retrieve(query, state["linked"])

    def _reformulate_node(self, state: ClaimState) -> dict[str, object]:
        return measured(self._llm, lambda: {"query": reformulate(self._llm, state["claim"])})

    @staticmethod
    def _route_reformulated(state: ClaimState) -> str:
        return END if "not_judged" in state else "retrieve"

    def _judge_node(self, state: ClaimState) -> dict[str, object]:
        passages = state.get("passages") or self._retrieve(state)
        before = {verdict.raw_source: verdict for verdict in state.get("verdicts", ())}

        def verdict(passage: Passage) -> SourceVerdict:
            """A passage the retry found again keeps its Verdict; judging it twice adds nothing."""
            earlier = before.get(passage.raw_source)
            if earlier and earlier.passage == _evidence(passage):
                return earlier
            return self._verdict(state["claim"], passage)

        return measured(self._llm, lambda: {"verdicts": tuple(map(verdict, passages))})

    def _verdict(self, claim: Claim, passage: Passage) -> SourceVerdict:
        judgment = self._judge.judge(
            claim.text, passage.text, shared=self._is_shared(claim, (passage.text,))
        )
        return SourceVerdict(
            raw_source=passage.raw_source,
            verdict=judgment.verdict,
            reason=judgment.reason,
            passage=_evidence(passage),
        )

    @staticmethod
    def _route(state: ClaimState) -> str:
        """The node to go to next, or END."""
        if "not_judged" in state:
            return END
        judged = _judged(state)
        if not judged.supported:
            if judged.contradicted:
                return "unsupported"
            if "query" not in state:
                return "reformulate"
            return "unsupported" if judged.claim.comparative else "search"
        if judged.contradicted_by and not state["disputed"]:
            return "blended"
        return END

    def _search_node(self, state: ClaimState) -> dict[str, object]:
        claim = state["claim"]
        query = f"{claim.text} {state.get('query', '')}"

        def first_support() -> SourceVerdict | None:
            passages = self._retriever.search(query, excluded=state["linked"])
            verdicts = (self._verdict(claim, passage) for passage in passages)
            return next((each for each in verdicts if each.verdict is Verdict.SUPPORTED), None)

        return measured(self._llm, lambda: {"supported_elsewhere": first_support()})

    @staticmethod
    def _route_search(state: ClaimState) -> str:
        if "not_judged" in state:
            return END
        return "misattributed" if state.get("supported_elsewhere") else "unsupported"

    @staticmethod
    def _misattributed_node(state: ClaimState) -> dict[str, object]:
        judged = _judged(state)
        claim = judged.claim
        support = state.get("supported_elsewhere")
        assert support is not None, "routed here only when a Raw Source supports the Claim"
        return {
            "finding": MisattributedClaim(
                location=claim.location,
                claim=claim.text,
                article_quote=claim.article_quote,
                supported_by=support,
                sources=judged.verdicts,
            )
        }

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
                comparative=claim.comparative,
                verdict=Verdict.CONTRADICTED if judged.contradicted else Verdict.NOT_FOUND,
                sources=judged.verdicts,
                joint_verdict=judged.joint_verdict,
            )
        }


def _compared(claim: Claim, linked: tuple[str, ...]) -> bool:
    """Whether the Claim is judged against all linked Raw Sources together."""
    return claim.comparative and len(linked) > 1


def _evidence(passage: Passage) -> str | None:
    """As `SourceVerdict.passage` records it."""
    return None if passage.whole else passage.text


def _calls(state: ExtractionState | ClaimState) -> tuple[LLMCall, ...]:
    took = state.get("took")
    return took.calls if took else ()


def _judged(state: ClaimState) -> JudgedClaim:
    return JudgedClaim(
        claim=state["claim"],
        verdicts=state.get("verdicts", ()),
        joint_verdict=state.get("joint_verdict"),
    )
