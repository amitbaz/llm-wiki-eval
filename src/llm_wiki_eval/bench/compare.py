"""Compares two Benchmarks of the same Planted Faults: what a change gained, what it lost, and
whether the difference is larger than chance."""

from collections import Counter
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import get_args

from pydantic import JsonValue, TypeAdapter, ValidationError

from llm_wiki_eval.bench.answer_key import FaultType, PlantedFault
from llm_wiki_eval.bench.score import BenchResults, BenchRun

SIGNIFICANCE = 0.05
"""A difference is larger than chance when its p-value is at most this."""

SCHEMA_VERSIONS: tuple[int, ...] = get_args(BenchResults.model_fields["schema_version"].annotation)
"""Those that can be read. Recorded results keep the one they were written with."""


class ComparisonError(Exception):
    """Two results that cannot be compared. The message is meant for the user."""


@dataclass(frozen=True)
class Change:
    """Of a group of Planted Faults, how many each version caught."""

    planted: int
    before: int
    after: int

    @property
    def net(self) -> int:
        return self.after - self.before


@dataclass(frozen=True)
class RunComparison:
    """Two runs on the same Planted Faults."""

    before: BenchRun
    after: BenchRun
    gained: tuple[PlantedFault, ...]
    """Caught only by the after version."""
    lost: tuple[PlantedFault, ...]
    """Caught only by the before version."""
    overall: Change
    types: Mapping[FaultType, Change]
    articles: Mapping[str, Change]
    """By path, over all seeds, in path order. Only Articles with a Planted Fault."""
    p_value: float
    """How often overall recall would differ at least this much, in either direction, if both
    versions were equally good."""

    @property
    def changed_articles(self) -> int:
        return sum(change.net != 0 for change in self.articles.values())


def read_results(path: Path) -> BenchResults:
    """The contents of a `bench.json`."""
    try:
        content: JsonValue = TypeAdapter[JsonValue](JsonValue).validate_json(path.read_bytes())
    except ValidationError as error:
        raise ComparisonError(f"{path} is not valid JSON") from error
    found = content.get("schema_version") if isinstance(content, dict) else None
    if not isinstance(content, dict) or "runs" not in content or found is None:
        raise ComparisonError(f"{path} is not a bench.json")
    if found not in SCHEMA_VERSIONS:
        raise ComparisonError(
            f"{path} has schema_version {found}, and compare reads only "
            f"{' and '.join(map(str, SCHEMA_VERSIONS))}. "
            "Run bench again with this version of llm-wiki-eval"
        )
    try:
        return BenchResults.model_validate(content)
    except ValidationError as error:
        first = error.errors()[0]
        place = ".".join(map(str, first["loc"]))
        raise ComparisonError(
            f"{path} is not a valid bench.json: {place}: {first['msg']}"
        ) from error


def compare_results(before: BenchResults, after: BenchResults) -> tuple[RunComparison, ...]:
    """Compares the runs of the same retrieval mode, or the only run of each whatever its mode."""
    if len(before.runs) == len(after.runs) == 1:
        pairs = [(before.runs[0], after.runs[0])]
    else:
        by_mode = {run.retrieval: run for run in after.runs}
        pairs = [(run, by_mode[run.retrieval]) for run in before.runs if run.retrieval in by_mode]
    if not pairs:
        raise ComparisonError("the two results have no retrieval mode in common")
    for pair in pairs:
        _require_same_faults(before, after, *pair)
    return tuple(_compare(*pair) for pair in pairs)


def _identity(fault: PlantedFault) -> str:
    """All of the fault but its id, which depends on the order the seeds were given in."""
    return fault.model_dump_json(exclude={"id"})


def _require_same_faults(
    before: BenchResults, after: BenchResults, run_before: BenchRun, run_after: BenchRun
) -> None:
    faults_before = {_identity(outcome.fault) for outcome in run_before.faults}
    faults_after = {_identity(outcome.fault) for outcome in run_after.faults}
    if faults_before == faults_after:
        if not faults_before:
            raise ComparisonError("the two results have no Planted Faults to compare")
        return
    if set(before.seeds) != set(after.seeds):
        reason = f"the seeds are {_listed(before.seeds)} before and {_listed(after.seeds)} after"
    elif before.faults_per_type != after.faults_per_type:
        reason = (
            f"--faults-per-type is {before.faults_per_type} before and "
            f"{after.faults_per_type} after"
        )
    else:
        reason = (
            "the seeds are the same, so the Wiki, the contradictions file or the way faults are "
            "planted has changed in between"
        )
    raise ComparisonError(
        f"the two results have different Planted Faults, so they can't be compared: {reason} "
        f"({len(faults_before - faults_after)} faults only before, "
        f"{len(faults_after - faults_before)} only after)"
    )


def _listed(seeds: Iterable[int]) -> str:
    return ", ".join(map(str, sorted(seeds)))


def _compare(before: BenchRun, after: BenchRun) -> RunComparison:
    caught_after = {_identity(outcome.fault): bool(outcome.caught_by) for outcome in after.faults}
    outcomes = [
        (outcome.fault, bool(outcome.caught_by), caught_after[_identity(outcome.fault)])
        for outcome in before.faults
    ]

    def changes[Group: (FaultType, str)](
        group: Callable[[PlantedFault], Group],
    ) -> dict[Group, Change]:
        planted = Counter(group(fault) for fault, _, _ in outcomes)
        was_caught = Counter(group(fault) for fault, caught, _ in outcomes if caught)
        is_caught = Counter(group(fault) for fault, _, caught in outcomes if caught)
        return {each: Change(planted[each], was_caught[each], is_caught[each]) for each in planted}

    articles = dict(sorted(changes(lambda fault: fault.location.path).items()))
    return RunComparison(
        before=before,
        after=after,
        gained=tuple(fault for fault, was, now in outcomes if now and not was),
        lost=tuple(fault for fault, was, now in outcomes if was and not now),
        overall=Change(
            len(outcomes),
            sum(was for _, was, _ in outcomes),
            sum(now for _, _, now in outcomes),
        ),
        types=changes(lambda fault: fault.type),
        articles=articles,
        p_value=sign_flip_p_value([change.net for change in articles.values()]),
    )


def sign_flip_p_value(differences: Iterable[int]) -> float:
    """The exact two-sided sign-flip test.

    If both versions were equally good, each Article's net change could as well have gone the other
    way. This is the share of all ways to choose the directions whose total is at least as far from
    zero as the real one. Faults in one Article are alike, so the Article is the unit, not the
    fault."""
    changed = [difference for difference in differences if difference]
    totals = Counter({0: 1})
    """How many choices of directions give each total."""
    for difference in changed:
        flipped: Counter[int] = Counter()
        for total, ways in totals.items():
            flipped[total + difference] += ways
            flipped[total - difference] += ways
        totals = flipped
    observed = abs(sum(changed))
    extreme = sum(ways for total, ways in totals.items() if abs(total) >= observed)
    return extreme / 2 ** len(changed)
