# llm-wiki-eval

Measures whether an LLM-compiled wiki faithfully reflects the raw sources it was compiled from.

## The wiki being evaluated

**Wiki**:
A project that follows Karpathy's LLM Wiki pattern: immutable raw sources plus LLM-compiled articles, usually with an index and a log. No particular tool or skill has to have built it.
_Avoid_: Knowledge base, vault, corpus

**Raw Source**:
One immutable source document of the wiki (e.g. a transcript or a docs page). The ground truth an article is judged against.
_Avoid_: Raw file, input, document

**Article**:
One LLM-compiled page of the wiki, excluding the index and the log.
_Avoid_: Page, note, wiki entry

**Raw Link**:
A link from an article to a raw source, read as the article's claim to be built from it, or to a source page, which stands for the source page's raw source. Defines which raw sources an article is judged against.
_Avoid_: Citation, reference

**Source Page**:
An article in the wiki's `sources` folder that names exactly one raw source by its path, as the summary of that raw source. It is judged like any article, and a link to it is a raw link to its raw source.
_Avoid_: Source summary, source note

## Judging

**Claim**:
One self-contained factual assertion extracted from an article. It is the unit that gets judged.
_Avoid_: Statement, fact, sentence

**Unchecked Sentence**:
A sentence of an article that no claim was taken from, although it was not found to hold nothing to check. The faithfulness score says nothing about it.
_Avoid_: Skipped text, uncovered sentence

**Lost Detail**:
A number, piece of inline code or negation of a sentence that none of the claims taken from it has, so it was not judged. A lost condition or other detail is not one: it goes unnoticed.
_Avoid_: Missing detail, dropped literal

**Comparative Claim**:
A claim about how two or more raw sources relate (the same, different, added, removed, present in both), so only the raw sources together can support it.
_Avoid_: Cross-source claim, multi-source claim

**Verdict**:
The judgment of one claim against one raw source's passages: **Supported**, **Contradicted** (the passages say otherwise), or **Not Found** (the passages don't back it up). Always carries a reason. A labeled claim has one verdict for all the article's linked raw sources: Supported if any of them supports it, else Contradicted if any contradicts it, else Not Found. A comparative claim gets one verdict against all the article's linked raw sources together, so one source backing its own half is not enough.
_Avoid_: Score, label, yes/no/borderline

**Finding**:
One reported problem in the wiki, with its location and evidence: a structural defect, unsupported claim, misattributed claim, or blended contradiction.
_Avoid_: Issue, error, warning

**Faithfulness Score**:
For one article, the share of its judged claims that are supported by its linked raw sources.
_Avoid_: Accuracy, quality score

## Failure modes

**Unsupported Claim**:
A statement in an article that its linked raw sources do not support, whether invented, distorted, or contradicted, and that is not a misattributed claim.
_Avoid_: Hallucination (too vague), error

**Misattributed Claim**:
A claim its linked raw sources don't support, but some other raw source in the wiki does. The fault is the article's raw links, not the claim.
_Avoid_: Wrong citation, wrong raw link

**Blended Contradiction**:
An article states something as settled, without saying which raw source it comes from, while one of its linked raw sources supports it and another contradicts it, and no `Status: Disputed` block covers it. A true statement that names its source ("The V1 guide imports X") is not one, even if the article never says that another source differs.
_Avoid_: Conflict, inconsistency

**Omission**:
Material in a raw source that no article carries. Recognised but not measured yet.
_Avoid_: Missing detail, coverage gap

## Measuring the evaluator

**Benchmark**:
A run of the evaluator over a copy of a wiki, normally the public sample, with planted faults, scored against the answer key. Measures the evaluator, not the wiki.
_Avoid_: Test run, eval run

**Held-out Wiki**:
A wiki the evaluator is benchmarked on but never tuned on, to show whether an improvement holds beyond the public sample.
_Avoid_: Test set, second sample

**Planted Fault**:
A deliberate, known corruption injected into a copy of the wiki: swapped literal, invented claim, negated claim, or a blended contradiction.
_Avoid_: Mutation, seeded bug, synthetic error

**Unmodified Copy**:
The copy of the wiki that a benchmark plants no faults in. Every finding on it is taken for a false alarm. Output folders and fields call it `clean`.
_Avoid_: Clean copy, control

**Answer Key**:
The list of planted faults for one benchmark run, with the type and location of each, that findings are scored against.
_Avoid_: Ground truth, gold set

**Baseline**:
An off-the-shelf metric, such as Ragas Faithfulness, scored against the same answer key as the evaluator, to compare with.
_Avoid_: Competitor, reference

**Labeled Claim**:
A claim from a wiki, normally the public sample, whose verdict, evidence quote and whether it is a comparative claim were proposed by an agent and verified by a human. On the sample, establishes which of these claims are mistakes in the unmodified wiki, how well comparative claims are told apart, and how often the judge is right.
_Avoid_: Gold label, annotation

**Agent Label**:
A verdict for a claim proposed by an agent that reads the article and its full linked raw sources without seeing the evaluator's verdict, and that no human has verified. A human checks the agent labels it marks as unsure and a random sample of 20 of the rest, to estimate how often they are wrong. The labels pass when the human approves every unsure one, rejects at most 2 of the 20 sampled, and later approves every sampled label they rejected once it is fixed or defended; with more rejected, 20 more are sampled. A label the human rejected never counts as an agent label. Never counted as a labeled claim.
_Avoid_: Gold label, human label, ground truth

**Structural Defect**:
A wiki-shape problem detectable without judgment: broken raw link, article with no raw link, unreferenced raw source, index drift.
_Avoid_: Lint error
