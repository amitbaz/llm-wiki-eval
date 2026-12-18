"""Pydantic models shared by every layer, and the providers bundle they are computed with."""

from datetime import UTC, datetime
from enum import StrEnum
from importlib.metadata import version
from pathlib import Path
from typing import Annotated, Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, computed_field

from llm_wiki_eval.core.git import read_git, tracks_files_under
from llm_wiki_eval.core.providers import LLM, CallLog, Embedder, LLMCall, Providers

__all__ = [
    "LLM",
    "ArticleResult",
    "ArticleSentence",
    "BlendedContradiction",
    "BrokenAnswerError",
    "CallLog",
    "Claim",
    "DefectKind",
    "Embedder",
    "Finding",
    "FindingType",
    "FindingsDocument",
    "FrozenModel",
    "GitCommit",
    "JointVerdict",
    "JudgedClaim",
    "LLMCall",
    "LLMUsage",
    "Location",
    "MisattributedClaim",
    "NotJudgedArticle",
    "NotJudgedClaim",
    "NotJudgedReason",
    "ProducedBy",
    "Providers",
    "RetrievalMode",
    "RunUsage",
    "SentenceWithLostDetails",
    "SourceVerdict",
    "StructuralDefect",
    "UnsupportedClaim",
    "Verdict",
    "read_git",
    "tracks_files_under",
]


class FrozenModel(BaseModel):
    model_config = ConfigDict(frozen=True)


class FindingType(StrEnum):
    STRUCTURAL_DEFECT = "structural_defect"
    UNSUPPORTED_CLAIM = "unsupported_claim"
    BLENDED_CONTRADICTION = "blended_contradiction"
    MISATTRIBUTED_CLAIM = "misattributed_claim"


class DefectKind(StrEnum):
    NO_RAW_LINK = "no_raw_link"
    BROKEN_RAW_LINK = "broken_raw_link"
    RAW_LINK_OUTSIDE_RAW = "raw_link_outside_raw"
    UNREFERENCED_RAW_SOURCE = "unreferenced_raw_source"
    STALE_INDEX_DATE = "stale_index_date"
    INDEX_ENTRY_WITHOUT_ARTICLE = "index_entry_without_article"
    ARTICLE_NOT_IN_INDEX = "article_not_in_index"


class RetrievalMode(StrEnum):
    HYBRID = "hybrid"
    """Each Claim is judged against the passages of each Raw Source that match it best, by keyword
    and by meaning. Comparative Claims are judged against whole Raw Sources here too."""
    FULL_CONTEXT = "full_context"
    """Each Claim is judged against the whole text of each Raw Source."""


class Verdict(StrEnum):
    SUPPORTED = "supported"
    CONTRADICTED = "contradicted"
    NOT_FOUND = "not_found"


class Location(FrozenModel):
    path: str
    """The Article, Raw Source or index the Finding is in, relative to the Wiki root."""
    line: int | None = None


class SourceVerdict(FrozenModel):
    """The Verdict on one Claim against one Raw Source."""

    raw_source: str
    """Relative to the Wiki root."""
    verdict: Verdict
    reason: str
    passage: str | None = None
    """The Raw Source text the Claim was judged against; None when it was the whole Raw Source,
    whose text is in `FindingsDocument.raw_sources`."""


class JointVerdict(FrozenModel):
    """The one Verdict on a Comparative Claim against several Raw Sources together, each shown
    whole. Their texts are in `FindingsDocument.raw_sources`."""

    raw_sources: tuple[str, ...]
    """Relative to the Wiki root."""
    verdict: Verdict
    reason: str


class Claim(FrozenModel):
    text: str
    article_quote: str
    """The Article text the Claim was extracted from, as the extractor quoted it."""
    location: Location
    """The line is None when the quote could not be found in the Article."""
    comparative: bool
    """Whether it is a Comparative Claim: about how two or more Raw Sources relate."""
    sentence_quoted_instead: bool = False
    """The extractor's quote is not in the Article, so `article_quote` is the whole sentence the
    Claim was given for. The Claim may be about any part of it."""


class JudgedClaim(FrozenModel):
    claim: Claim
    verdicts: tuple[SourceVerdict, ...]
    """One per linked Raw Source; none when there is a `joint_verdict`."""
    joint_verdict: JointVerdict | None = None
    """For a Comparative Claim of an Article that links to two or more Raw Sources."""

    @property
    def supported(self) -> bool:
        if self.joint_verdict:
            return self.joint_verdict.verdict is Verdict.SUPPORTED
        return bool(self.supported_by)

    @property
    def contradicted(self) -> bool:
        if self.joint_verdict:
            return self.joint_verdict.verdict is Verdict.CONTRADICTED
        return bool(self.contradicted_by)

    @property
    def verdict(self) -> Verdict:
        """One over all linked Raw Sources: Supported if any supports the Claim, else Contradicted
        if any contradicts it, else Not Found."""
        if self.supported:
            return Verdict.SUPPORTED
        return Verdict.CONTRADICTED if self.contradicted else Verdict.NOT_FOUND

    @property
    def supported_by(self) -> tuple[SourceVerdict, ...]:
        return tuple(source for source in self.verdicts if source.verdict is Verdict.SUPPORTED)

    @property
    def contradicted_by(self) -> tuple[SourceVerdict, ...]:
        return tuple(source for source in self.verdicts if source.verdict is Verdict.CONTRADICTED)


class StructuralDefect(FrozenModel):
    type: Literal[FindingType.STRUCTURAL_DEFECT] = FindingType.STRUCTURAL_DEFECT
    defect: DefectKind
    location: Location
    evidence: str | None = None


class UnsupportedClaim(FrozenModel):
    """A Claim no linked Raw Source supports, nor, when Not Found, any other Raw Source searched.

    A Comparative Claim is not searched for in others."""

    type: Literal[FindingType.UNSUPPORTED_CLAIM] = FindingType.UNSUPPORTED_CLAIM
    location: Location
    claim: str
    article_quote: str
    comparative: bool
    """Whether it is a Comparative Claim."""
    verdict: Literal[Verdict.CONTRADICTED, Verdict.NOT_FOUND]
    """Contradicted when any linked Raw Source contradicts the Claim, or all of them together do,
    else Not Found."""
    sources: tuple[SourceVerdict, ...]
    """Empty when there is a `joint_verdict`."""
    joint_verdict: JointVerdict | None = None
    """For a Claim judged against all linked Raw Sources together."""


class BlendedContradiction(FrozenModel):
    """A Claim one linked Raw Source supports and another contradicts, with no `Status: Disputed`
    block marking the disagreement."""

    type: Literal[FindingType.BLENDED_CONTRADICTION] = FindingType.BLENDED_CONTRADICTION
    location: Location
    claim: str
    article_quote: str
    supported_by: tuple[SourceVerdict, ...]
    contradicted_by: tuple[SourceVerdict, ...]


class MisattributedClaim(FrozenModel):
    """A Claim Not Found in any linked Raw Source that another Raw Source of the Wiki supports."""

    type: Literal[FindingType.MISATTRIBUTED_CLAIM] = FindingType.MISATTRIBUTED_CLAIM
    location: Location
    claim: str
    article_quote: str
    supported_by: SourceVerdict
    """The Raw Source the Article does not link to."""
    sources: tuple[SourceVerdict, ...]
    """The Verdicts of the linked Raw Sources."""


Finding = Annotated[
    StructuralDefect | UnsupportedClaim | BlendedContradiction | MisattributedClaim,
    Field(discriminator="type"),
]


class NotJudgedReason(StrEnum):
    NO_RAW_LINK = "no_raw_link"
    NO_EXISTING_RAW_SOURCE = "no_existing_raw_source"
    """It has Raw Links, but none leads to a Raw Source that exists."""
    CUT_OFF_ANSWER = "cut_off_answer"
    REFUSED_ANSWER = "refused_answer"
    UNREADABLE_ANSWER = "unreadable_answer"
    PROMPT_TOO_LONG = "prompt_too_long"
    """The LLM gave no answer, because the question does not fit its context window."""


class NotJudgedClaim(FrozenModel):
    """A Claim that a broken LLM answer left without a Verdict."""

    claim: Claim
    reason: NotJudgedReason


class ArticleSentence(FrozenModel):
    text: str
    """As the Article has it, Markdown included."""
    location: Location


class SentenceWithLostDetails(ArticleSentence):
    lost_details: tuple[str, ...]
    """Its numbers, inline code and negations that none of its Claims has, as the Article has them.
    Other lost details are not known."""


class ArticleResult(FrozenModel):
    path: str
    faithfulness_score: float | None
    """The share of the Article's judged Claims its linked Raw Sources support; None with none."""
    claims: tuple[JudgedClaim, ...]
    claims_not_judged: tuple[NotJudgedClaim, ...] = ()
    """Extracted, but left out of `claims` and the score."""
    unchecked_sentences: tuple[ArticleSentence, ...] = ()
    """The Unchecked Sentences: the LLM did not answer about them, also when asked again."""
    sentences_with_nothing_to_check: tuple[ArticleSentence, ...] = ()
    """Those the LLM said assert nothing. Table rows are in neither list."""
    sentences_with_lost_details: tuple[SentenceWithLostDetails, ...] = ()
    """After asking again. Their Claims are in `claims` like any other."""

    @computed_field
    @property
    def supported_claims(self) -> int:
        return sum(claim.supported for claim in self.claims)

    @computed_field
    @property
    def judged_claims(self) -> int:
        return len(self.claims)

    @computed_field
    @property
    def unjudged_claims(self) -> int:
        return len(self.claims_not_judged)


class BrokenAnswerError(Exception):
    """The LLM gave nothing usable for one question. Other questions can still be answered, so
    unlike a lost connection this need not stop a run."""

    def __init__(self, reason: NotJudgedReason) -> None:
        super().__init__(reason.value)
        self.reason = reason


class NotJudgedArticle(FrozenModel):
    """An Article the run was asked to judge but could not."""

    path: str
    reason: NotJudgedReason


class LLMUsage(FrozenModel):
    """What a run's LLM calls took, as measured."""

    llm_calls: int
    input_tokens: int
    output_tokens: int
    """As the model provider counted them."""
    cache_write_tokens: int = 0
    cache_read_tokens: int = 0
    """The input tokens written to the provider's prompt cache and read from it, each with a price
    of its own. They are among `input_tokens`."""
    cost_usd: float | None
    """None when no price is on record for the model."""
    duration_seconds: float
    """From the first LLM call, or indexing before it, to the last result."""


class RunUsage(LLMUsage):
    """What judging took, over all its attempts when it was resumed. LLM calls that
    an interruption left without an answer are made again and counted once; the time of the steps
    finished before the interruption is added."""

    claims: int


class ProducedBy(FrozenModel):
    """Which evaluator wrote a result, and in which run."""

    version: str
    """Of llm-wiki-eval. Commits between two releases have the version of the earlier one."""
    started_at: AwareDatetime
    """When the run started, or was resumed after an interruption, in UTC."""

    @classmethod
    def this_run(cls) -> "ProducedBy":
        """For a run that starts now. All outputs of the run should share it."""
        return cls(
            version=version("llm-wiki-eval"), started_at=datetime.now(UTC).replace(microsecond=0)
        )


class GitCommit(FrozenModel):
    """The git commit a folder was at. Where it is recorded says which files
    `uncommitted_changes` covers."""

    sha: str
    uncommitted_changes: bool
    """Whether a file it covers differed from the commit, or was not in it."""

    @classmethod
    def of_evaluator(cls) -> "GitCommit | None":
        """The commit of the git checkout llm-wiki-eval runs from. Its uncommitted changes are any
        in the checkout, such as in `pyproject.toml` or `uv.lock`, but not files git ignores. None
        when git tracks no file of the package: an installed release, even one in a virtual
        environment inside some other repository, or when git can't be run."""
        package = Path(__file__).parent.parent
        if not tracks_files_under(package):
            return None
        sha = read_git(package, "rev-parse", "--verify", "--quiet", "HEAD")
        changes = read_git(package, "status", "--porcelain", "--untracked-files=all", "--", ":/")
        if not sha or changes is None:
            return None
        return cls(sha=sha, uncommitted_changes=bool(changes))


class FindingsDocument(FrozenModel):
    """The contents of `findings.json`. Bump `schema_version` when the format changes."""

    schema_version: Literal[8, 9] = 9
    produced_by: ProducedBy | None = None
    """None only in a file of schema version 8, from before this was recorded."""
    wiki: str
    model: str | None = None
    """The LLM that judged the Claims; None when no LLM ran."""
    extraction_model: str | None = None
    """The LLM that extracted the Claims, often the same; None when no LLM ran."""
    retrieval: RetrievalMode | None = None
    """How the passages Claims were judged against were chosen; None when no LLM ran."""
    articles_checked: int
    usage: RunUsage | None = None
    """What judging took; None when no LLM ran."""
    findings: tuple[Finding, ...]
    articles: tuple[ArticleResult, ...] = ()
    """Faithfulness results, one per judged Article."""
    articles_not_judged: tuple[NotJudgedArticle, ...] = ()
    """Without those the user left out; empty when no LLM was to judge any."""
    articles_left_out: int = 0
    """How many Articles the user's own selection kept from being judged."""
    raw_sources: dict[str, str] = Field(default_factory=dict[str, str])
    """The text of each Raw Source judged against as a whole, by path from the Wiki root, stored
    once however many Verdicts refer to it."""
