"""The words and numbers of the command line's output, and its plain-text form."""

import sys
from collections import Counter
from pathlib import Path
from types import TracebackType
from typing import Self

from llm_wiki_eval.bench import BenchRun, FaultType, JudgeScore, LostAt, describe_judge_score
from llm_wiki_eval.checks import COMPARATIVE_SHARE, Estimate
from llm_wiki_eval.cli.providers import cost_usd, duration_seconds
from llm_wiki_eval.core import ArticleResult, FindingsDocument, LLMUsage, NotJudgedArticle, RunUsage
from llm_wiki_eval.retrieval import TOP_SOURCES

INTERRUPTED_RUN = (
    "An interrupted run is saved. Claims it judged are not judged again, so less is left "
    "than the estimate says."
)

ARTICLE_NOT_JUDGED = "Not judged: broken LLM answer"


def tokens(count: int) -> str:
    if count >= 1_000_000:
        return f"{count / 1_000_000:.1f}M"
    if count >= 1_000:
        return f"{count / 1_000:.0f}K"
    return str(count)


def cost_text(estimate: Estimate, model: str) -> str:
    cost = cost_usd(estimate.calls, model)
    if cost is None:
        return f"unknown: no price on record for {model}"
    return "under $0.01" if cost < 0.01 else f"about ${cost:,.2f}"


def dollars(cost: float | None) -> str:
    return "unknown" if cost is None else f"${cost:,.4f}"


def elapsed(seconds: float) -> str:
    minutes, rest = divmod(round(seconds), 60)
    return f"{minutes} min {rest} s" if minutes else f"{rest} s"


def describe_actual(usage: RunUsage, articles: int, estimate: Estimate, model: str) -> str:
    """The measured values, each beside its estimate."""
    return "\n".join(
        [
            "Actual:",
            f"  Articles:  {articles} (estimated {estimate.articles})",
            f"  Claims:    {usage.claims} (estimated about {estimate.claims})",
            f"  LLM calls: {usage.llm_calls} (estimated about {len(estimate.calls)}); "
            f"{usage.input_tokens:,} input, {usage.output_tokens:,} output tokens "
            f"(estimated {tokens(estimate.input_tokens)}, {tokens(estimate.output_tokens)})",
            f"  Cost:      {dollars(usage.cost_usd)} (estimated {cost_text(estimate, model)})",
            f"  Duration:  {elapsed(usage.duration_seconds)} "
            f"(estimated {duration_text(duration_seconds(estimate.calls))})",
        ]
    )


def duration_text(seconds: float) -> str:
    if seconds < 60:
        return "under a minute"
    minutes = round(seconds / 60)
    if minutes < 60:
        return f"about {minutes} minute{'' if minutes == 1 else 's'}"
    return f"about {seconds / 3600:.1f} hours"


def describe_estimate(estimate: Estimate, model: str) -> str:
    return "\n".join(
        [
            f"Estimate for {model} (Claims guessed from sentences, before extraction):",
            f"  Articles:  {estimate.articles}",
            f"  Claims:    about {estimate.claims}",
            f"  LLM calls: about {len(estimate.calls)} ({tokens(estimate.input_tokens)} input, "
            f"{tokens(estimate.output_tokens)} output tokens)",
            f"  Cost:      {cost_text(estimate, model)}",
            f"  Duration:  {duration_text(duration_seconds(estimate.calls))}",
            "  Not counted: for each Claim Not Found in its linked Raw Sources, up to "
            f"{1 + TOP_SOURCES} more LLM calls plus one per linked Raw Source.",
            f"  Assumed: {COMPARATIVE_SHARE:.0%} of the Claims in an Article with two or more "
            "linked Raw Sources are Comparative Claims, each taking one LLM call with the whole "
            "text of all of them.",
        ]
    )


def _counted(count: int, noun: str) -> str:
    return f"{count} {noun}{'' if count == 1 else 's'}"


def describe_not_judged(document: FindingsDocument) -> str | None:
    """None when `eval` judged everything it was asked to."""
    claims = sum(article.unjudged_claims for article in document.articles)
    counts = ((len(document.articles_not_judged), "Article"), (claims, "Claim"))
    missing = ", ".join(_counted(count, noun) for count, noun in counts if count)
    return f"Not judged: {missing}. The report says why." if missing else None


def describe_judge_estimate(estimate: Estimate, model: str) -> str:
    return "\n".join(
        [
            f"Estimate for {model} (each Claim is judged against whole Raw Sources):",
            f"  Labeled Claims: {estimate.claims}",
            f"  LLM calls:      {len(estimate.calls)} ({tokens(estimate.input_tokens)} input, "
            f"{tokens(estimate.output_tokens)} output tokens)",
            f"  Cost:           {cost_text(estimate, model)}",
            f"  Duration:       {duration_text(duration_seconds(estimate.calls))}",
        ]
    )


def raw_sources_text(count: int) -> str:
    return f"{count} Raw Source{'' if count == 1 else 's'}"


class PrintedProgress:
    """Lines on stderr: a run to resume, one per Article as it starts and one when it is judged, and
    indexing: before the first Article, or in full-context mode when a search first needs it."""

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        kind: type[BaseException] | None,
        error: BaseException | None,
        trace: TracebackType | None,
    ) -> None:
        pass

    def judging(self, copy: str) -> None:
        """Told by `bench` which copy is judged next."""
        print(f"Judging the {copy}", file=sys.stderr, flush=True)

    def interrupted_run_found(self) -> None:
        print(INTERRUPTED_RUN, file=sys.stderr, flush=True)

    def indexing_started(self, raw_sources: int, cache_dir: Path) -> None:
        print(
            f"Indexing {raw_sources_text(raw_sources)} in {cache_dir}...",
            file=sys.stderr,
            flush=True,
        )

    def embedding_started(self, chunks: int) -> None:
        print(
            f"Embedding {chunks} new chunk{'' if chunks == 1 else 's'} on this machine...",
            file=sys.stderr,
            flush=True,
        )

    def indexing_done(self, raw_sources: int, indexed: int) -> None:
        print(
            f"Indexed {raw_sources_text(raw_sources)} ({indexed} new or changed)",
            file=sys.stderr,
            flush=True,
        )

    def article_started(self, path: str, number: int, total: int) -> None:
        print(f"[{number}/{total}] {path}", file=sys.stderr, flush=True)

    def article_judged(self, result: ArticleResult, finding_count: int) -> None:
        unjudged = f"{result.unjudged_claims} not judged, " if result.unjudged_claims else ""
        score = result.faithfulness_score
        print(
            f"      {_counted(result.judged_claims, 'Claim')}, {unjudged}"
            f"{_counted(finding_count, 'Finding')}, "
            f"Faithfulness Score {'n/a' if score is None else f'{score:.0%}'}",
            file=sys.stderr,
            flush=True,
        )

    def article_not_judged(self, article: NotJudgedArticle) -> None:
        print(f"      {ARTICLE_NOT_JUDGED}", file=sys.stderr, flush=True)


FAULT_NAMES = {
    FaultType.SWAPPED_LITERAL: "swapped literal",
    FaultType.INVENTED_CLAIM: "invented claim",
    FaultType.NEGATED_CLAIM: "negated claim",
    FaultType.REMOVED_DISPUTED_BLOCK: "removed Disputed block",
}


_LOST_AT_NAMES = {
    LostAt.NO_CLAIM: "no Claim taken from the sentence",
    LostAt.DETAIL_LEFT_OUT: "planted detail left out of the Claim",
    LostAt.JUDGE_ACCEPTED: "Claim accepted by the judge",
    LostAt.NOT_JUDGED: "not judged, because of a broken LLM answer",
    LostAt.UNCLEAR: "unclear",
}


def percent(ratio: float | None) -> str:
    return "n/a" if ratio is None else f"{ratio:.0%}"


def describe_bench_run(run: BenchRun) -> str:
    """A table of the scores, then where misses were lost and the false alarms on the clean copy."""
    baseline = run.baseline
    rows = [f"  {'Planted Fault':<24}{'planted':>8}{'caught':>8}{'recall':>8}{'precision':>11}"]
    rows += [
        f"  {FAULT_NAMES[fault_type]:<24}{score.planted:>8}{score.caught:>8}"
        f"{percent(score.recall):>8}{percent(score.precision):>11}"
        for fault_type, score in run.scores.items()
    ]
    if baseline:
        recall, precision = f"  {baseline.name} recall", f"  {baseline.name} precision"
        rows[0] += recall + precision
        for number, fault_type in enumerate(run.scores, start=1):
            score = baseline.scores.get(fault_type)
            rows[number] += f"{percent(score.recall if score else None):>{len(recall)}}"
            rows[number] += f"{percent(score.precision if score else None):>{len(precision)}}"
    return "\n".join(
        [
            f"Retrieval: {run.retrieval.value.replace('_', ' ')}",
            *rows,
            *(f"  {line}" for line in (*describe_misses(run), *describe_clean_copy(run))),
        ]
    )


def describe_misses(run: BenchRun) -> list[str]:
    """How many faults the evaluator missed, then how many were lost at each step."""
    lost = Counter(outcome.lost_at for outcome in run.faults if outcome.lost_at)
    if not lost:
        return ["Missed faults: none"]
    return [
        f"Missed faults: {lost.total()}",
        *(f"  {lost[place]} {name}" for place, name in _LOST_AT_NAMES.items()),
    ]


def describe_clean_copy(run: BenchRun) -> list[str]:
    """What was flagged on the copy with no Planted Faults."""
    clean, baseline = run.clean, run.baseline
    alarms = ", ".join(
        f"{count} {detection.value.replace('_', ' ')}"
        for detection, count in clean.false_alarms.items()
    )
    lines = [
        f"Clean copy: {clean.flagged_claims} of {clean.claims} Claims flagged "
        f"({percent(clean.false_alarm_rate)}); false alarms: {alarms or 'none'}"
    ]
    if baseline:
        lines.append(
            f"Clean copy, {baseline.name}: {baseline.clean.flagged_sentences} of "
            f"{baseline.clean.sentences} sentences flagged "
            f"({percent(baseline.clean.false_alarm_rate)})"
        )
    return lines


def describe_llm_calls(run: BenchRun) -> list[str]:
    lines = [f"LLM calls: {describe_usage(run.usage)}"]
    if run.baseline:
        lines.append(f"LLM calls, {run.baseline.name}: {describe_usage(run.baseline.usage)}")
    return lines


def describe_labels(labels: JudgeScore) -> list[str]:
    """What the labels hold, then how the judge did on them."""
    verdicts = ", ".join(
        f"{count} {verdict.value.replace('_', ' ')}" for verdict, count in labels.verdicts.items()
    )
    return [
        f"{labels.claims} human-verified labels: {verdicts}",
        *(f"  {line}" for line in describe_judge_score(labels)),
    ]


def describe_findings(count: int, report: Path) -> str:
    return f"{count} {'finding' if count == 1 else 'findings'}. Report: {report}"


def describe_usage(usage: LLMUsage) -> str:
    return (
        f"{usage.llm_calls}; {usage.input_tokens:,} input, {usage.output_tokens:,} output tokens; "
        f"cost {dollars(usage.cost_usd)}; {elapsed(usage.duration_seconds)}"
    )
