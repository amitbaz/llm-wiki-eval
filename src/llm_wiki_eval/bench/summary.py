"""The totals of a Benchmark, safe to publish for a private Wiki."""

from typing import Literal

from llm_wiki_eval.bench.answer_key import FaultType
from llm_wiki_eval.bench.score import BenchResults, Detection
from llm_wiki_eval.core import FrozenModel, ProducedBy, RetrievalMode
from llm_wiki_eval.wiki import WikiCommit


class TypeTotals(FrozenModel):
    """How one Planted Fault type was detected, as in `bench.json`."""

    planted: int
    caught: int
    recall: float | None
    false_alarms: int
    precision: float | None


class CleanTotals(FrozenModel):
    """What was reported on the Unmodified Copy, all of it taken for false alarms."""

    claims: int
    flagged_claims: int
    false_alarms: dict[Detection, int]


class RunTotals(FrozenModel):
    retrieval: RetrievalMode
    scores: dict[FaultType, TypeTotals]
    clean: CleanTotals


class SummaryOptions(FrozenModel):
    model: str
    extraction_model: str | None
    seeds: tuple[int, ...]
    faults_per_type: int
    retrieval: tuple[RetrievalMode, ...]
    labels: bool
    """Whether the run was given a labels file."""
    contradictions: bool
    """Whether the run was given a contradictions file."""


class BenchSummary(FrozenModel):
    """The contents of `summary.json`: totals only. No Planted Fault, sentence, Claim, quote, path
    or line of the Wiki. Bump `schema_version` when the format changes."""

    schema_version: Literal[1] = 1
    produced_by: ProducedBy | None
    evaluator_commit: WikiCommit | None
    """The commit of llm-wiki-eval's own source; None when it was not run from a git checkout."""
    wiki: str
    """The name of the Wiki's folder, not its path."""
    wiki_commit: WikiCommit | None
    options: SummaryOptions
    runs: tuple[RunTotals, ...]


def summarize(
    results: BenchResults,
    *,
    wiki: str,
    evaluator_commit: WikiCommit | None,
    contradictions: bool,
) -> BenchSummary:
    """`wiki` is the name to give the Wiki; `contradictions` whether a contradictions file was
    given."""
    return BenchSummary(
        produced_by=results.produced_by,
        evaluator_commit=evaluator_commit,
        wiki=wiki,
        wiki_commit=results.wiki_commit,
        options=SummaryOptions(
            model=results.model,
            extraction_model=results.extraction_model,
            seeds=results.seeds,
            faults_per_type=results.faults_per_type,
            retrieval=tuple(run.retrieval for run in results.runs),
            labels=results.labels is not None,
            contradictions=contradictions,
        ),
        runs=tuple(
            RunTotals(
                retrieval=run.retrieval,
                scores={
                    fault_type: TypeTotals(
                        planted=score.planted,
                        caught=score.caught,
                        recall=score.recall,
                        false_alarms=score.false_alarms,
                        precision=score.precision,
                    )
                    for fault_type, score in run.scores.items()
                },
                clean=CleanTotals(
                    claims=run.clean.claims,
                    flagged_claims=run.clean.flagged_claims,
                    false_alarms=run.clean.false_alarms,
                ),
            )
            for run in results.runs
        ),
    )
