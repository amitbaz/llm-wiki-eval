import tempfile
import time
from collections.abc import Callable, Generator, Mapping, Sequence
from contextlib import ExitStack, contextmanager
from dataclasses import dataclass, replace
from functools import partial
from pathlib import Path

from llm_wiki_eval.bench import (
    JUDGE_REPORT,
    AnswerKey,
    Baseline,
    BaselineResult,
    BaselineRun,
    BenchResults,
    BenchRun,
    ContradictionsDocument,
    InvalidEntriesError,
    JudgeCase,
    JudgeResults,
    JudgeScore,
    LabelCounts,
    LabelsDocument,
    UnacceptedLabelsError,
    accept_labels,
    copy_wiki,
    expected_baseline_calls,
    expected_judge_calls,
    judge_cases,
    labeled_cases,
    labels_name,
    plant,
    ragtruth_cases,
    read_contradictions,
    read_labels,
    read_selection,
    render_judge_results,
    run_baseline,
    score,
    score_baseline,
    score_clean,
    score_judge,
    summarize,
    unverified_contradictions,
)
from llm_wiki_eval.checks import (
    ALL_ARTICLES,
    SILENT,
    ArticleSelection,
    Check,
    Checkpoints,
    Estimate,
    FaithfulnessCheck,
    Progress,
    StructuralCheck,
    articles_to_judge,
    estimate,
    evaluation_key,
    open_checkpoints,
    run_key,
)
from llm_wiki_eval.cli.providers import Models, cost_usd
from llm_wiki_eval.cli.wording import mode_name
from llm_wiki_eval.core import (
    LLM,
    FindingsDocument,
    GitCommit,
    LLMCall,
    LLMUsage,
    ProducedBy,
    Providers,
    RetrievalMode,
    RunUsage,
)
from llm_wiki_eval.report import write_json, write_report, write_text
from llm_wiki_eval.retrieval import (
    FullTextRetriever,
    HybridRetriever,
    Retriever,
    SqliteVectorStore,
    checkpoint_file,
    default_cache_dir,
    discard_checkpoints,
    largest_passage,
    prepare_checkpoints,
)
from llm_wiki_eval.wiki import (
    DEFAULT_LAYOUT,
    Layout,
    RawSource,
    UnreadableWikiFileError,
    Wiki,
    load_wiki,
    wiki_commit,
)

DEFAULT_OUTPUT_DIR = Path("llm-wiki-eval-report")
DEFAULT_BENCH_DIR = Path("llm-wiki-eval-bench")
DEFAULT_JUDGE_DIR = Path("llm-wiki-eval-judge")


class CheckError(Exception):
    """The run cannot start. The message is meant for the user."""


def _is_inside_wiki(path: Path, wiki_root: Path, layout: Layout) -> bool:
    """Compares folder identity, not spelling: letter case and symlinks do not matter."""
    protected = [wiki_root, wiki_root / layout.wiki_dir, wiki_root / layout.raw_dir]
    resolved = path.resolve()
    return any(
        ancestor.samefile(folder)
        for ancestor in (resolved, *resolved.parents)
        if ancestor.exists()
        for folder in protected
        if folder.exists()
    )


def _require_wiki(wiki_root: Path, layout: Layout) -> None:
    if not (wiki_root / layout.wiki_dir).is_dir():
        raise CheckError(f"no {layout.wiki_dir.as_posix()}/ directory under {wiki_root}")


def _read(wiki_root: Path, layout: Layout) -> Wiki:
    try:
        return load_wiki(wiki_root, layout)
    except UnreadableWikiFileError as error:
        raise CheckError(str(error)) from error


def _load(wiki_root: Path, output_dir: Path, layout: Layout) -> Wiki:
    """The Wiki, once it is known the run can write its reports without touching it."""
    _require_wiki(wiki_root, layout)
    if _is_inside_wiki(output_dir, wiki_root, layout):
        raise CheckError(
            f"output directory {output_dir.resolve()} is inside the Wiki, which is never "
            "written to; pass --output with a directory outside it"
        )
    return _read(wiki_root, layout)


def _refuse_cache_inside_wiki(cache_dir: Path, wiki_root: Path, layout: Layout) -> None:
    if _is_inside_wiki(cache_dir, wiki_root, layout):
        raise CheckError(
            f"cache directory {cache_dir.resolve()} is inside the Wiki, which is never written "
            "to; point the cache elsewhere"
        )


def check(
    wiki_root: Path, *, output_dir: Path = DEFAULT_OUTPUT_DIR, layout: Layout = DEFAULT_LAYOUT
) -> FindingsDocument:
    """Run the Structural Defect checks on a Wiki and write the reports."""
    produced_by = ProducedBy.this_run()
    wiki = _load(wiki_root, output_dir, layout)
    structural: Check = StructuralCheck()
    document = FindingsDocument(
        produced_by=produced_by,
        wiki=str(wiki_root),
        articles_checked=len(wiki.articles),
        findings=tuple(structural.run(wiki)),
    )
    write_report(document, output_dir)
    return document


def validate_labels(
    wiki_root: Path, labels_file: Path, *, layout: Layout = DEFAULT_LAYOUT
) -> LabelsDocument:
    """Check a Wiki's Labeled Claims: their schema, and that every quote is verbatim.

    Raises InvalidLabelsError with every problem found. Labels no human has verified yet are valid.
    """
    _require_wiki(wiki_root, layout)
    return read_labels(labels_file, _read(wiki_root, layout))


def validate_contradictions(
    wiki_root: Path, contradictions_file: Path, *, layout: Layout = DEFAULT_LAYOUT
) -> ContradictionsDocument:
    """Check a Wiki's contradictions to plant: their schema, that every quote is verbatim, and that
    each has a place to go.

    Raises InvalidContradictionsError with every problem found. Entries no human has verified yet
    are valid.
    """
    _require_wiki(wiki_root, layout)
    return read_contradictions(contradictions_file, _read(wiki_root, layout))


def _accepted_labels(labels_file: Path, wiki: Wiki) -> tuple[LabelsDocument, LabelCounts]:
    """The labels the Benchmark may use, and who checked them: valid, and accepted by
    `accept_labels`."""
    document = _valid(labels_file, wiki, read_labels)
    try:
        return document, accept_labels(document)
    except UnacceptedLabelsError as error:
        raise CheckError(f"{labels_file}: {error}") from error


def _verified_contradictions(contradictions_file: Path, wiki: Wiki) -> ContradictionsDocument:
    """The contradictions the Benchmark may plant: valid, and each verified by a human."""
    document = _valid(contradictions_file, wiki, read_contradictions)
    _require_verified(contradictions_file, "contradictions", unverified_contradictions(document))
    return document


def _valid[T](file: Path, wiki: Wiki, read: Callable[[Path, Wiki], T]) -> T:
    try:
        return read(file, wiki)
    except InvalidEntriesError as error:
        raise _not_valid(file, error) from error


def _not_valid(file: Path, error: InvalidEntriesError) -> CheckError:
    return CheckError(f"{file} is not valid:\n{error}")


def _require_verified(file: Path, field: str, unverified: Sequence[int]) -> None:
    if unverified:
        positions = ", ".join(f"{field}[{index}]" for index in unverified)
        raise CheckError(
            f"{file}: {positions} not verified by a human; check each, then set its "
            'verified_by to "human"'
        )


@dataclass(frozen=True, kw_only=True)
class JudgeEstimate(Estimate):
    """Nothing is guessed but tokens, cost and duration: the Claims are given."""

    labeled_claims: int
    agent_labels: int
    ragtruth_sentences: int


def judge_labels(
    wiki_root: Path | None = None,
    labels_file: Path | None = None,
    *,
    providers: Providers,
    ragtruth_file: Path | None = None,
    output_dir: Path = DEFAULT_JUDGE_DIR,
    layout: Layout = DEFAULT_LAYOUT,
    progress: Progress = SILENT,
    judging: Callable[[str], None] = lambda _: None,
    concurrency: int = 1,
    confirm: Callable[[JudgeEstimate], bool] | None = None,
) -> JudgeResults | None:
    """Measure the judge alone: compare its Verdict with that of each Labeled Claim of a Wiki, of
    each sentence in a RAGTruth selection, or of both, scored apart.

    The Claims are judged as they are given, against whole Raw Sources; nothing is extracted or
    searched for. Writes `judge-results.json` and `judge-results.md`. Either file is refused unless
    all of it is valid, and the labels unless verified by a human or in a file whose spot check
    passed, as Agent Labels, which the results count apart. `confirm` is given the estimate,
    as in `bench`. An interrupted run is gone on with as in `bench`, and `concurrency` is as in
    `evaluate`.
    """
    if (wiki_root is None) != (labels_file is None):
        raise CheckError("give a Wiki and its labels file together")
    if labels_file is None and ragtruth_file is None:
        raise CheckError("give a Wiki and its labels file, a RAGTruth selection, or both")
    labeled: tuple[JudgeCase, ...] = ()
    label_counts: LabelCounts | None = None
    if wiki_root is not None and labels_file is not None:
        wiki = _load(wiki_root, output_dir, layout)
        document, label_counts = _accepted_labels(labels_file, wiki)
        labeled = labeled_cases(document, wiki)
    sentences = _ragtruth_cases(ragtruth_file) if ragtruth_file else ()
    cases = (*labeled, *sentences)
    cache = default_cache_dir()
    if wiki_root is not None:
        _refuse_cache_inside_wiki(cache, wiki_root, layout)
    run = run_key(providers, "labels judge", str(output_dir.resolve()), labeled, sentences)
    if checkpoint_file(cache, run).exists():
        progress.interrupted_run_found()
    expected = JudgeEstimate(
        articles=len({case.claim.location.path for case in labeled}),
        claims=len(cases),
        judging_calls=expected_judge_calls(cases),
        concurrency=concurrency,
        labeled_claims=label_counts.labeled_claims if label_counts else 0,
        agent_labels=label_counts.agent_labels if label_counts else 0,
        ragtruth_sentences=len(sentences),
    )
    if confirm is not None and not confirm(expected):
        return None
    providers.require_ready()
    produced_by = ProducedBy.this_run()

    with _resumable(cache, run) as checkpoints:

        def scored(part: str, shown: str, cases: Sequence[JudgeCase]) -> JudgeScore | None:
            """`part` names the cases' checkpoints, so must not change; `shown` names them to
            the user."""
            if not cases:
                return None
            judging(shown)
            return _judge_cases(cases, providers.llm, progress, checkpoints.part(part), concurrency)

        results = JudgeResults(
            produced_by=produced_by,
            model=providers.llm.name,
            wiki=None if wiki_root is None else str(wiki_root),
            labels=scored("Labeled Claims", labels_name(label_counts), labeled),
            label_counts=label_counts,
            ragtruth=scored("RAGTruth sentences", "RAGTruth sentences", sentences),
        )
        write_json(results, output_dir / "judge-results.json")
        write_text(render_judge_results(results), output_dir / JUDGE_REPORT)
    return results


def _ragtruth_cases(selection_file: Path) -> tuple[JudgeCase, ...]:
    if not selection_file.exists():
        raise CheckError(
            f"{selection_file} does not exist. RAGTruth's texts are not in the repository; to "
            "download them and build ragtruth/selection.json, run this in a clone of it: "
            "uv run python scripts/select_ragtruth.py"
        )
    try:
        return ragtruth_cases(read_selection(selection_file))
    except InvalidEntriesError as error:
        raise _not_valid(selection_file, error) from error


@contextmanager
def _resumable(cache_dir: Path, run: str) -> Generator[Checkpoints]:
    """The checkpoints an interrupted run left, or new ones. Once this run has ended without an
    error they are removed, so the next one starts over."""
    with open_checkpoints(prepare_checkpoints(cache_dir, run)) as checkpoints:
        yield checkpoints
    discard_checkpoints(cache_dir, run)


def _judge_cases(
    cases: Sequence[JudgeCase],
    llm: LLM,
    progress: Progress,
    checkpoints: Checkpoints,
    concurrency: int,
) -> JudgeScore:
    """`checkpoints` must be a part of the run for these cases only."""
    started = time.monotonic()
    judged, calls = judge_cases(llm, cases, progress, checkpoints, concurrency)
    duration = checkpoints.earlier_seconds + time.monotonic() - started
    usage = _usage(calls, cost_usd(calls, llm.name), duration)
    return score_judge(cases, judged, usage)


def evaluate(
    wiki_root: Path,
    *,
    providers: Providers,
    output_dir: Path = DEFAULT_OUTPUT_DIR,
    layout: Layout = DEFAULT_LAYOUT,
    progress: Progress = SILENT,
    retrieval: RetrievalMode = RetrievalMode.HYBRID,
    cache_dir: Path | None = None,
    selection: ArticleSelection = ALL_ARTICLES,
    concurrency: int = 1,
    confirm: Callable[[Estimate], bool] | None = None,
) -> FindingsDocument | None:
    """Judge the Claims of each Article against its linked Raw Sources, and those Not Found there
    against others, and write the reports.

    Hybrid retrieval keeps its index and embeddings in `cache_dir`, by default the user cache
    directory. So are the run's checkpoints until its reports are written: the same run, started
    again after an interruption, goes on from them.
    Before any LLM call, and before indexing, `confirm` is given the run's estimate; when it
    declines, nothing is judged or written and the result is None.
    At most `concurrency` LLM calls are made at once. It changes how long the run takes, not its
    results, so an interrupted run can go on with another number.
    """
    wiki = _load(wiki_root, output_dir, layout)
    cache = cache_dir or default_cache_dir()
    _refuse_cache_inside_wiki(cache, wiki_root, layout)
    run = evaluation_key(wiki, selection, providers, retrieval)
    if checkpoint_file(cache, run).exists():
        progress.interrupted_run_found()
    expected = replace(_estimate(wiki, retrieval, selection), concurrency=concurrency)
    if confirm is not None and not confirm(expected):
        return None
    if expected.calls:
        providers.require_ready()
    with _resumable(cache, run) as checkpoints:
        document = _judge(
            wiki,
            name=str(wiki_root),
            settings=_RunSettings(
                produced_by=ProducedBy.this_run(),
                providers=providers,
                progress=progress,
                retrieval=retrieval,
                cache_dir=cache,
                embeddings_dir=cache,
                concurrency=concurrency,
                selection=selection,
            ),
            checkpoints=checkpoints,
        )
        write_report(document, output_dir)
    return document


def _passage_chars(retrieval: RetrievalMode) -> Callable[[RawSource], int]:
    """The most characters of a Raw Source that a Claim is judged against."""
    if retrieval is RetrievalMode.FULL_CONTEXT:
        return lambda raw: len(raw.text)
    return lambda raw: largest_passage(raw.text)


def _estimate(wiki: Wiki, retrieval: RetrievalMode, selection: ArticleSelection) -> Estimate:
    return estimate(wiki, selection, _passage_chars(retrieval))


@dataclass(frozen=True, kw_only=True)
class _RunSettings:
    """What every part of judging a Wiki needs to know."""

    produced_by: ProducedBy
    providers: Providers
    progress: Progress
    retrieval: RetrievalMode
    cache_dir: Path
    """Where the keyword index goes."""
    embeddings_dir: Path
    concurrency: int
    selection: ArticleSelection = ALL_ARTICLES


def _retriever(settings: _RunSettings, wiki: Wiki) -> Retriever:
    """Writes only to the two caches."""
    if settings.retrieval is RetrievalMode.FULL_CONTEXT:
        return FullTextRetriever(wiki, settings.cache_dir, settings.progress)
    linked = [path for _, paths in articles_to_judge(wiki, settings.selection) for path in paths]
    return HybridRetriever(
        wiki,
        linked,
        settings.providers.embedder,
        SqliteVectorStore(settings.embeddings_dir),
        settings.cache_dir,
        settings.progress,
    )


def _judge(
    wiki: Wiki, *, name: str, settings: _RunSettings, checkpoints: Checkpoints
) -> FindingsDocument:
    """The results of judging a Wiki, recorded under `name`. Writes only to the two caches.

    Goes on from `checkpoints` and saves to them; they must be for this Wiki and retrieval only.
    """
    providers = settings.providers
    models = Models(judge=providers.llm.name, extraction=providers.extractor.name)
    started = time.monotonic()
    result = FaithfulnessCheck(providers, partial(_retriever, settings)).evaluate(
        wiki, checkpoints, settings.progress, settings.selection, settings.concurrency
    )
    duration = result.earlier_seconds + time.monotonic() - started
    calls = result.extraction_calls + result.judging_calls
    cost = models.cost_usd(extraction=result.extraction_calls, judging=result.judging_calls)
    usage = RunUsage(
        claims=sum(len(article.claims) for article in result.articles),
        **_usage(calls, cost, duration).model_dump(),
    )
    return FindingsDocument(
        produced_by=settings.produced_by,
        wiki=name,
        model=models.judge,
        extraction_model=models.extraction,
        retrieval=settings.retrieval,
        articles_checked=len(result.articles),
        usage=usage,
        findings=result.findings,
        articles=result.articles,
        articles_not_judged=result.not_judged,
        articles_left_out=len(wiki.articles) - len(result.articles) - len(result.not_judged),
        raw_sources=result.raw_sources,
    )


def _usage(calls: tuple[LLMCall, ...], cost: float | None, seconds: float) -> LLMUsage:
    return LLMUsage(
        llm_calls=len(calls),
        input_tokens=sum(call.input_tokens for call in calls),
        output_tokens=sum(call.output_tokens for call in calls),
        cache_write_tokens=sum(call.cache_write_tokens for call in calls),
        cache_read_tokens=sum(call.cache_read_tokens for call in calls),
        cost_usd=cost,
        duration_seconds=round(seconds, 3),
    )


_UNMODIFIED_COPY = "unmodified copy"


def _copy_name(seed: int, seeds: Sequence[int]) -> str:
    """A corrupted copy, as shown to the user. The seed is left out when there is only one."""
    return f"corrupted copy of seed {seed}" if len(seeds) > 1 else "corrupted copy"


def _run_baseline(
    baseline: Baseline,
    key: AnswerKey,
    corrupted: Mapping[int, Wiki],
    clean: Wiki,
    *,
    settings: _RunSettings,
    judging: Callable[[str], None],
    checkpoints: Checkpoints,
) -> BaselineRun:
    """Scores every copy with the baseline, whose LLM calls go through the LLM that judges."""
    llm = settings.providers.llm
    parts: list[Checkpoints] = []
    started = time.monotonic()

    def result(copy: str, copied: Wiki) -> BaselineResult:
        judging(f"{copy} with {baseline.name}, {mode_name(settings.retrieval)}")
        # Silent, since the evaluator has just indexed the same copy.
        retriever = _retriever(replace(settings, progress=SILENT), copied)
        parts.append(part := checkpoints.part(copy))
        return run_baseline(
            baseline, llm, copied, retriever, settings.progress, part, settings.concurrency
        )

    on_corrupted = {
        seed: result(_copy_name(seed, key.seeds), copied) for seed, copied in corrupted.items()
    }
    on_clean = result(_UNMODIFIED_COPY, clean)
    calls = tuple(call for each in (*on_corrupted.values(), on_clean) for call in each.calls)
    duration = sum(part.earlier_seconds for part in parts) + time.monotonic() - started
    usage = _usage(calls, cost_usd(calls, llm.name), duration)
    return score_baseline(baseline.name, key, on_corrupted, on_clean, usage)


def _together(usages: Sequence[RunUsage]) -> RunUsage:
    costs = [usage.cost_usd for usage in usages if usage.cost_usd is not None]
    return RunUsage(
        claims=sum(usage.claims for usage in usages),
        llm_calls=sum(usage.llm_calls for usage in usages),
        input_tokens=sum(usage.input_tokens for usage in usages),
        output_tokens=sum(usage.output_tokens for usage in usages),
        cache_write_tokens=sum(usage.cache_write_tokens for usage in usages),
        cache_read_tokens=sum(usage.cache_read_tokens for usage in usages),
        cost_usd=sum(costs) if len(costs) == len(usages) else None,
        duration_seconds=round(sum(usage.duration_seconds for usage in usages), 3),
    )


def _bench_estimate(
    copies: Sequence[Wiki],
    modes: Sequence[RetrievalMode],
    baseline: Baseline | None,
    cases: Sequence[JudgeCase],
    concurrency: int,
) -> Estimate:
    """Of judging every copy in every mode, the baseline on them, and the Labeled Claims."""
    estimates = [_estimate(copied, mode, ALL_ARTICLES) for mode in modes for copied in copies]
    baseline_calls = (
        call
        for mode in modes
        for copied in copies
        if baseline
        for call in expected_baseline_calls(baseline, copied, _passage_chars(mode))
    )
    return Estimate(
        articles=sum(each.articles for each in estimates),
        claims=sum(each.claims for each in estimates),
        extraction_calls=tuple(call for each in estimates for call in each.extraction_calls),
        judging_calls=(
            *(call for each in estimates for call in each.judging_calls),
            *baseline_calls,
            *expected_judge_calls(cases),
        ),
        concurrency=concurrency,
    )


def bench(
    wiki_root: Path,
    *,
    providers: Providers,
    output_dir: Path = DEFAULT_BENCH_DIR,
    layout: Layout = DEFAULT_LAYOUT,
    seeds: Sequence[int] = (0,),
    faults_per_type: int = 10,
    retrieval: Sequence[RetrievalMode] = (RetrievalMode.HYBRID,),
    labels_file: Path | None = None,
    contradictions_file: Path | None = None,
    baseline: Baseline | None = None,
    progress: Progress = SILENT,
    judging: Callable[[str], None] = lambda _: None,
    concurrency: int = 1,
    confirm: Callable[[Estimate], bool] | None = None,
) -> BenchResults | None:
    """Measure the evaluator: plant faults in a copy of a Wiki and score the Findings on it.

    A corrupted copy per seed and one unmodified copy are checked for Structural Defects and judged,
    once per retrieval mode. Writes `bench.json`, with the Wiki's git commit when it has one, its
    totals in `summary.json`, which holds no text or path of the Wiki and is safe to publish,
    `answer-key.json` and the reports on all copies, as `<mode>/corrupted` and `<mode>/clean`;
    with several seeds, the first is `<mode>/seed-<seed>/corrupted`. The copies and their keyword
    index are temporary; embeddings are kept in the user cache directory, where any run finds them.
    `judging` is told which copy is judged next. `confirm` is given the estimate of all of it, as
    in `evaluate`. The judge's Verdicts are compared with the labels in `labels_file`, as in
    `judge_labels`, and the file is refused before any LLM call on the same terms. Their
    disagreements are also written to `judge-results.md`. The statements in
    `contradictions_file`, refused unless each is valid and verified by a human, are planted as
    blended contradictions, each once however many seeds there are.
    A `baseline`, which must ask `providers.llm`, is scored on the same copies in every mode,
    once the evaluator's own scores are written.
    The same run, started again after an interruption, goes on from its checkpoints, as in
    `evaluate`. Another `output_dir` makes it another run, so that two can go on side by side.
    `concurrency` is as in `evaluate`; the copies are judged one after another.
    """
    for folder in (layout.wiki_dir, layout.raw_dir):
        if folder.is_absolute() or ".." in folder.parts:
            raise CheckError(
                f"{folder} must be a folder inside the Wiki, given relative to {wiki_root}, to "
                "be copied"
            )
    if not seeds or len(set(seeds)) < len(seeds):
        raise CheckError("give at least one seed, and each seed only once")
    wiki = _load(wiki_root, output_dir, layout)
    commit = wiki_commit(wiki_root)
    evaluator_commit = GitCommit.of_evaluator()
    cache = default_cache_dir()
    _refuse_cache_inside_wiki(cache, wiki_root, layout)
    accepted = _accepted_labels(labels_file, wiki) if labels_file else None
    cases = labeled_cases(accepted[0], wiki) if accepted else ()
    label_counts = accepted[1] if accepted else None
    contradictions = (
        _verified_contradictions(contradictions_file, wiki).contradictions
        if contradictions_file
        else ()
    )
    corruption = plant(
        wiki,
        name=str(wiki_root),
        seeds=seeds,
        faults_per_type=faults_per_type,
        contradictions=contradictions,
    )
    if not corruption.key.faults:
        raise CheckError(
            f"nowhere to plant a fault in {wiki_root}: no Article that links to a Raw Source has "
            "a sentence to change"
        )
    run = run_key(
        providers,
        "bench",
        str(wiki_root.resolve()),
        str(output_dir.resolve()),
        [(article.path, article.text) for article in wiki.articles],
        [(raw.path, raw.text) for raw in wiki.raw_sources],
        [(seed, sorted(changed.items())) for seed, changed in corruption.articles.items()],
        corruption.key,
        faults_per_type,
        list(retrieval),
        cases,
        (baseline.name, baseline.version) if baseline else None,
    )
    if checkpoint_file(cache, run).exists():
        progress.interrupted_run_found()
    with (
        tempfile.TemporaryDirectory(prefix="llm-wiki-eval-bench-") as temporary,
        ExitStack() as resumable,
    ):

        def copied_to(folder: str, changed: Mapping[str, str]) -> Wiki:
            root = Path(temporary) / folder
            copy_wiki(wiki_root, layout, root, changed)
            return load_wiki(root, layout)

        corrupted = {
            seed: copied_to(f"corrupted-{seed}", changed)
            for seed, changed in corruption.articles.items()
        }
        clean = copied_to("clean", {})
        copies = [*corrupted.values(), clean]
        if confirm is not None:
            expected = _bench_estimate(copies, retrieval, baseline, cases, concurrency)
            if not confirm(expected):
                return None
        providers.require_ready()
        produced_by = ProducedBy.this_run()

        checkpoints = resumable.enter_context(_resumable(cache, run))

        # First, since it is quick: a problem with the judge shows before the long part.
        labels: JudgeScore | None = None
        if cases:
            judging(labels_name(label_counts))
            labels = _judge_cases(
                cases, providers.llm, progress, checkpoints.part("labels"), concurrency
            )
            tested = JudgeResults(
                produced_by=produced_by,
                wiki=str(wiki_root),
                model=providers.llm.name,
                labels=labels,
                label_counts=label_counts,
            )
            write_text(render_judge_results(tested), output_dir / JUDGE_REPORT)

        settings = {
            mode: _RunSettings(
                produced_by=produced_by,
                providers=providers,
                progress=progress,
                retrieval=mode,
                cache_dir=Path(temporary) / "cache",
                embeddings_dir=cache,
                concurrency=concurrency,
            )
            for mode in retrieval
        }
        structural: Check = StructuralCheck()
        runs: list[BenchRun] = []

        def judged(copy: str, copied: Wiki, folder: str, mode: RetrievalMode) -> FindingsDocument:
            judging(f"{copy}, {mode_name(mode)}")
            document = _judge(
                copied,
                name=f"{wiki_root} ({copy})",
                settings=settings[mode],
                checkpoints=checkpoints.part(f"{mode.value}/{folder}"),
            )
            findings = (*structural.run(copied), *document.findings)
            document = document.model_copy(update={"findings": findings})
            write_report(document, output_dir / mode.value / folder)
            return document

        for mode in retrieval:
            documents = {
                seed: judged(
                    _copy_name(seed, seeds),
                    copied,
                    f"seed-{seed}/corrupted" if len(seeds) > 1 else "corrupted",
                    mode,
                )
                for seed, copied in corrupted.items()
            }
            on_clean = judged(_UNMODIFIED_COPY, clean, "clean", mode)
            scores, faults = score(corruption.key, corrupted, documents)
            usages = [each.usage for each in (*documents.values(), on_clean) if each.usage]
            runs.append(
                BenchRun(
                    retrieval=mode,
                    scores=scores,
                    faults=faults,
                    clean=score_clean(on_clean),
                    usage=_together(usages),
                )
            )
        results = BenchResults(
            produced_by=produced_by,
            wiki=str(wiki_root),
            wiki_commit=commit,
            model=providers.llm.name,
            extraction_model=providers.extractor.name,
            seeds=tuple(seeds),
            faults_per_type=faults_per_type,
            runs=tuple(runs),
            labels=labels,
            label_counts=label_counts,
        )
        key = corruption.key.model_copy(update={"produced_by": produced_by})
        write_json(key, output_dir / "answer-key.json")
        write_results = partial(
            _write_bench_results,
            output_dir=output_dir,
            wiki=wiki_root.resolve().name,
            articles=len(wiki.articles),
            raw_sources=len(wiki.raw_sources),
            evaluator_commit=evaluator_commit,
            contradictions=bool(contradictions),
        )
        write_results(results)
        if baseline:
            compared = [
                each.model_copy(
                    update={
                        "baseline": _run_baseline(
                            baseline,
                            corruption.key,
                            corrupted,
                            clean,
                            settings=settings[each.retrieval],
                            judging=judging,
                            checkpoints=checkpoints.part(f"baseline {each.retrieval.value}"),
                        )
                    }
                )
                for each in runs
            ]
            results = results.model_copy(update={"runs": tuple(compared)})
            write_results(results)
    return results


def _write_bench_results(
    results: BenchResults,
    *,
    output_dir: Path,
    wiki: str,
    articles: int,
    raw_sources: int,
    evaluator_commit: GitCommit | None,
    contradictions: bool,
) -> None:
    """`bench.json`, and its totals in `summary.json`, which holds no text or path of the Wiki."""
    write_json(results, output_dir / "bench.json")
    summary = summarize(
        results,
        wiki=wiki,
        articles=articles,
        raw_sources=raw_sources,
        evaluator_commit=evaluator_commit,
        contradictions=contradictions,
    )
    write_json(summary, output_dir / "summary.json")
