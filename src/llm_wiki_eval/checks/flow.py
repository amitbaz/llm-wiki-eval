"""The flow of a run, as LangGraph graphs whose finished steps are saved as checkpoints.

Per Article: extract its Claims, then ask once more about the sentences left out and
those that lost a detail.
Per Claim: retrieve passages, judge the Claim against each, route. `judge` and `search` make one LLM
call at a time and are repeated until done, so that each answer is saved before the next question.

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
from llm_wiki_eval.checks.verdicts import ClaimJudge, evidence, judged_together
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
    verdicts_so_far: NotRequired[tuple[SourceVerdict, ...]]
    """Those of the first linked Raw Sources, until `verdicts` has all; empty in between."""
    joint_verdict: NotRequired[JointVerdict]
    """Set instead of `verdicts` when all linked Raw Sources were judged against together."""
    took: NotRequired[Annotated[Took, operator.add]]
    """Added up over the steps."""
    supported_elsewhere: NotRequired[SourceVerdict | None]
    """The Verdict of an unlinked Raw Source that supports the Claim, once those are searched."""
    found_elsewhere: NotRequired[Annotated[tuple[Passage, ...], UntrackedValue]]
    """The passages of unlinked Raw Sources to judge against. Not saved, like `passages`."""
    rejected_elsewhere: NotRequired[int]
    """How many of those do not support the Claim."""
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
        self._judge = ClaimJudge(llm)
        self._retriever = retriever
        self._raw_texts = raw_texts
        self._checkpoints = checkpoints
        self._shared: dict[str, frozenset[CallTexts]] = {}
        """For each Article, by path, what more than one Claim of it or of the Articles before it is
        judged against; see `plan_article`."""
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

    def plan_article(
        self, path: str, claims: Sequence[Claim], linked: tuple[str, ...]
    ) -> list[int]:
        """Prepares for the Claims of the Article at `path`, which must be done before any is run,
        and gives their positions in the order to run them in.

        What several of them are judged against is marked as shared, to be cached, for this Article
        and those planned after it.
        """
        judged_against = [self._judged_against(claim, linked) for claim in claims]
        self._shared_so_far |= shared_texts(judged_against)
        self._shared[path] = self._shared_so_far
        return judging_order(judged_against)

    def _is_shared(self, claim: Claim, texts: CallTexts) -> bool:
        return texts in self._shared[claim.location.path]

    def _judged_against(self, claim: Claim, linked: tuple[str, ...]) -> list[CallTexts]:
        """The texts of the Claim's first judge calls, each with all the texts of that call."""
        if judged_together(claim, linked):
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
        return "compare" if judged_together(state["claim"], state["linked"]) else "retrieve"

    def _compare_node(self, state: ClaimState) -> dict[str, object]:
        linked = state["linked"]
        texts = {path: self._raw_texts[path] for path in linked}

        def compare() -> JointVerdict:
            shared = self._is_shared(state["claim"], tuple(texts.values()))
            return self._judge.against_all(
                state["claim"], state["article_passage"], texts, shared=shared
            )

        return measured(self._llm, lambda: {"joint_verdict": compare()})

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
        """Judges against the passages up to the first that takes an LLM call, and that one."""
        passages = state.get("passages") or self._retrieve(state)
        before = {verdict.raw_source: verdict for verdict in state.get("verdicts", ())}
        so_far = state.get("verdicts_so_far", ())

        def judge() -> dict[str, object]:
            verdicts = list(so_far)
            for passage in passages[len(so_far) :]:
                # A passage the retry found again keeps its Verdict; judging it twice adds nothing.
                earlier = before.get(passage.raw_source)
                if earlier and earlier.passage == evidence(passage):
                    verdicts.append(earlier)
                    continue
                verdicts.append(self._verdict(state["claim"], passage))
                break
            if len(verdicts) < len(passages):
                return {"passages": passages, "verdicts_so_far": tuple(verdicts)}
            return {"verdicts": tuple(verdicts), "verdicts_so_far": ()}

        return measured(self._llm, judge)

    def _verdict(self, claim: Claim, passage: Passage) -> SourceVerdict:
        shared = self._is_shared(claim, (passage.text,))
        return self._judge.against(claim, passage, shared=shared)

    @staticmethod
    def _route(state: ClaimState) -> str:
        """The node to go to next, or END."""
        if "not_judged" in state:
            return END
        if state.get("verdicts_so_far"):
            return "judge"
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
        """Judges against the next Raw Source found; sets `supported_elsewhere` at the end."""
        claim = state["claim"]
        passages = state.get("found_elsewhere")
        if passages is None:
            query = f"{claim.text} {state.get('query', '')}"
            passages = self._retriever.search(query, excluded=state["linked"])
        rejected = state.get("rejected_elsewhere", 0)

        def judge_next() -> dict[str, object]:
            if rejected == len(passages):
                return {"supported_elsewhere": None}
            verdict = self._verdict(claim, passages[rejected])
            if verdict.verdict is Verdict.SUPPORTED:
                return {"supported_elsewhere": verdict}
            return {"found_elsewhere": passages, "rejected_elsewhere": rejected + 1}

        return measured(self._llm, judge_next)

    @staticmethod
    def _route_search(state: ClaimState) -> str:
        if "not_judged" in state:
            return END
        if "supported_elsewhere" not in state:
            return "search"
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
        verdict = judged.verdict
        assert verdict is not Verdict.SUPPORTED, "routed here only when nothing supports the Claim"
        return {
            "finding": UnsupportedClaim(
                location=claim.location,
                claim=claim.text,
                article_quote=claim.article_quote,
                comparative=claim.comparative,
                verdict=verdict,
                sources=judged.verdicts,
                joint_verdict=judged.joint_verdict,
            )
        }


def _calls(state: ExtractionState | ClaimState) -> tuple[LLMCall, ...]:
    took = state.get("took")
    return took.calls if took else ()


def _judged(state: ClaimState) -> JudgedClaim:
    return JudgedClaim(
        claim=state["claim"],
        verdicts=state.get("verdicts", ()),
        joint_verdict=state.get("joint_verdict"),
    )
