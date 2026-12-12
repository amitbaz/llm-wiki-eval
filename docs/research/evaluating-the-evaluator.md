# Evaluating the evaluator

How published work handles six questions about our Benchmark, judge and Claim extraction, and what we
should do. Researched on 2026-12-12. No paid LLM calls were made. "The sample" here is its first version,
with 6 Articles. [Recall and precision](../strengths-and-limits.md#two-words-recall-and-precision) are
explained on another page.

Each recommendation is marked **[source]** (a source says it directly), **[inferred]** (we reason from
sources) or **[ours]** (our own judgment).

## Summary

| Question | What the field does | Recommendation for us | Evidence |
| --- | --- | --- | --- |
| 1. Planting faults | Rules, or an LLM plus human checks. Newer work prefers real errors. | Keep our injector. Add human-verified one-sided statements, and a separate test on real errors (RAGTruth). | Strong that planted errors can mislead; moderate for the rest |
| 2. Is a change real? | Compare the same items before and after; allow for grouped items. | Exact McNemar test, results per Article, repeated runs. Treat 30 faults as a smoke test. | Strong for the method; the group effect is assumed |
| 3. Judging 3 times | Used, but not a default. Small gains, because errors repeat. | Fine for cutting false alarms. Measure its cost in recall. Count an outvoted Claim as supported. | Moderate; nothing tests our exact design |
| 4. Claim extraction | Sentence by sentence, with neighbouring text. | Keep our own extractor and ADR 0006. Add a check for lost details. | Strong for per-sentence work; the check is ours |
| 5. Held-out data | Tune on one set, test on another, rarely. | One Held-out Wiki is a useful warning light, not proof. Log every use. | Strong in principle; no source gives a reuse limit for small sets |
| 6. Labels | About 50 to 200, with enough failures. | Get at least 30 failing examples first. 21 labels with 1 Contradicted can't validate the judge. | Moderate: practitioner advice plus one paper |

## 1. Planting faults

### Contradictions between sources

Three ways are common:

- **Find real conflicts.** [WikiContradict](https://arxiv.org/pdf/2406.13805) starts from passages that
  Wikipedia editors tagged as inconsistent. Annotators check each tag and extract both sides (253 cases).
- **LLM writes, human verifies.** [ContraDoc](https://arxiv.org/pdf/2311.09182) inserts contradictions
  with an LLM. Two annotators check each document, and the authors review disputed cases.
- **LLM writes, humans check a sample.** [ConflictBank](https://arxiv.org/pdf/2408.12076) filters by
  model, then people check 200 examples.

For labels, [CONFLICTS](https://arxiv.org/pdf/2506.08500) uses two independent experts and a third
reviewer. All of these put the conflict in the *sources*. I found no benchmark for an article that
*hides* a disagreement, which is our Blended Contradiction.

**Recommendation.** Your file of one-sided statements matches the ContraDoc method. **[source]** Improve
it in three ways **[inferred]**:

1. Start from the real conflicts in the sample's `Status: Disputed` blocks, not invented ones.
2. Store two exact quotes per statement, one supporting and one contradicting, and let code check them.
3. Add harmless look-alikes, such as "The V1 guide imports X", to measure false alarms.

Fix the file before running the evaluator on it, so its results don't influence the selection.

### Is there a tool to replace our injector?

| Option | Code or data | Exact location? | What it adds | Fit |
| --- | --- | --- | --- | --- |
| [FactCC](https://github.com/salesforce/factCC) | BSD-3, archived | Yes, [token span](https://github.com/salesforce/factCC/blob/master/data_generation/augmentation_ops.py) | Entity, date and pronoun swaps | Same approach as ours; copy the ideas |
| [SummEdits](https://github.com/salesforce/factualNLG) | Apache-2.0, updated 2026 | Not checked | LLM edits: entity changes, antonyms | Good model for harder faults |
| [HaluEval](https://github.com/RUCAIBox/HaluEval) | MIT, last commit 2024 | Not in the task files' documented fields | LLM-written wrong answers | Poor: see below |
| [Falsesum](https://github.com/joshuabambrick/Falsesum) | Apache-2.0, last commit 2022 | Not checked | Model-written false summaries | Stale |
| [CheckList](https://github.com/marcotcr/checklist/blob/master/checklist/perturb.py) | MIT, last commit 2023 | No | Changes names, places, numbers, negation | Helpers only |
| [TextAttack](https://github.com/QData/TextAttack), [nlpaug](https://github.com/makcedward/nlpaug) | MIT, active | Not their purpose | Word-level noise and attacks | Wrong goal |
| Ragas and DeepEval generators | Active | No | [Questions](https://github.com/vibrantlabsai/ragas/blob/main/docs/concepts/test_data_generation/rag.md) and [test inputs](https://github.com/confident-ai/deepeval/blob/main/docs/content/docs/golden-synthesizer/index.mdx) | Don't plant errors |
| [RAGTruth](https://github.com/ParticleMedia/RAGTruth) | MIT, last commit 2024 | Yes, character span | Real LLM errors, human-marked | **Best for testing the judge** |
| [FaithBench](https://github.com/vectara/FaithBench) | CC BY-NC-SA 4.0 | Yes, character span | Hard real errors, with grey areas | Non-commercial; second choice |
| [FRANK](https://github.com/artidoro/frank) | MIT, last commit 2022 | Sentence | Error categories | Older models |

Our injector misses wrong entities, swapped relations ("A extends B" for "B extends A"), overstated
scope ("always"), and dropped conditions.

### Do planted errors predict real ones?

Not reliably.

- **Against.** An [ACL 2026 paper](https://aclanthology.org/2026.acl-long.680.pdf) ran the same
  detectors on HaluEval (LLM-written errors) and RAGTruth (real errors). F1 is one score combining
  precision and recall. SelfCheckGPT fell from 0.87 to 0.34, and an LLM judge from 0.83 to 0.62. **The
  ranking reversed.** The judge's recall barely moved (0.87 and 0.86); its precision fell. Part of that
  may come from how common errors are in each set.
- **Against.** [Goyal and Durrett](https://arxiv.org/pdf/2104.04302) found that synthetic error types
  don't match real ones, and that models trained on them do poorly on real errors.
- **For.** [HaluCheck](https://arxiv.org/pdf/2611.08231) compared 14 models on altered and natural
  errors. English F1 correlated at 0.89. This ranks *models*, not versions of one pipeline.
- **For, weakly.** [HalluPeer](https://arxiv.org/pdf/2609.03580) trained on planted errors and caught all
  20 real ones, with 22% false alarms.

**Recommendation: combine.** Keep our injector: it is free, repeatable and exact. **[ours]** Use it to
catch regressions, and don't quote its recall as recall on real mistakes. **[inferred]**

**Testing the judge on real errors.** RAGTruth can do this directly. It separates "conflict" from
"baseless" errors, close to our Contradicted and Not Found. I counted its test split: summaries and
question answering hold 141 conflict spans and 338 baseless ones, and every span in the dataset matches
its offsets.

What would not transfer: the text is mostly news and web answers from 2023 models; sources are short
(median about 2,500 characters for summaries); there are no versions, code, Raw Links or Comparative
Claims. It tests neither retrieval nor extraction. Sentences also aren't Claims, so some need rewording.

*Smallest trial:* 50 conflict, 50 baseless and 100 unmarked sentences. Judge each against its full
source, then read every disagreement by hand.

*Result, added after the research.* We [ran this trial](../results/README.md#the-judge-on-ragtruth) with
Claude Haiku. The judge caught 85 of 100 unsupported sentences (95% interval 77% to 91%) and passed 84 of
100 unmarked ones (76% to 90%). An LLM, not a human, read the 52 disagreements. It blamed the label in 27
and the judge in 13. So RAGTruth's labels are too noisy to measure small changes to the judge.

## 2. Deciding that an improvement is real

**What the field does.** [Miller (Anthropic)](https://arxiv.org/pdf/2411.00640) recommends comparing
the same questions before and after, adjusting for groups of related questions, repeating runs, and
checking in advance what a test can detect. In his examples, ignoring groups made the uncertainty look
up to 3 times too small. For caught-or-missed results on the same items, the standard choice is
[McNemar's test](https://arxiv.org/pdf/2010.06595). It looks only at items whose result changed.
Small tests also [exaggerate the gains they do find](https://arxiv.org/pdf/2010.06595).

**Method.** I used the exact form of McNemar's test, at the usual 5% threshold.

- *Smallest visible gain*: the net number of extra catches needed to pass the test.
- *Reliable gain*: the true improvement we would detect 80% of the time. This is the "minimum detectable
  effect".

Faults in one Article resemble each other, so they carry less information than their number suggests.
I shrank the sample with `effective = n / (1 + (n/6 - 1) × r)`, where `r` is how alike faults in an
Article are. When this was written `r` was not measured, and 0.1 is an assumption;
[later runs](#checked-against-the-first-real-results) gave about 0.14. All gains are in percentage points.

| Faults | Smallest visible gain, nothing newly missed | Same, if 5% are newly missed | Reliable gain, independent faults | Reliable gain, `r` = 0.1 |
| --- | --- | --- | --- | --- |
| 30 | 6 faults (20) | 8 faults (27) | 26 to 34 | 36 to 45 |
| 90 | 6 faults (7) | 9 faults (10) | 9 to 16 | 21 to 29 |
| 150 | 6 faults (4) | 12 faults (8) | 6 to 11 | 18 to 26 |

The ranges run from no newly missed faults to 5%. From the 70% recall of that time (21 of 30), the largest
possible gain is 30 points. So **one seed can't reliably confirm anything short of near-perfect recall.**
Going from 90 to 150 faults helps little if `r` is 0.1, because the Articles stay the same.

Our own data shows this. `full-context` caught 4 more faults than `hybrid` and lost none, yet p = 0.125:
a gap that chance can easily produce. Invented claims are already at 10 of 10, so they can't improve.

**Recommendation.**

1. Run old and new versions on the same planted copies. Report faults gained and lost, with the exact
   McNemar test. **[source]**
2. Run each version 3 times, and compare two runs of the *unchanged* version first. That shows the
   noise. **[source]** for repeating, **[ours]** for 3.
3. Show the change per Article. Distrust a gain that comes from one. **[inferred]**
4. Add Articles before seeds. There is no fixed line for "few" groups, but
   [one guide](https://cameron.econ.ucdavis.edu/research/Cameron_Miller_JHR_2015_February.pdf) puts it
   between 20 and 50. We have 6. **[inferred]**
5. Choose the main measure first. Testing each fault type separately invites lucky results. **[ours]**

## 3. Repeated judging

**Is it established?** It is known, not standard. Majority voting comes from
[self-consistency](https://arxiv.org/pdf/2203.11171), tested on reasoning problems. Ragas offers it in
one metric, with a [default of 1 run](https://github.com/vibrantlabsai/ragas/blob/main/src/ragas/metrics/_aspect_critic.py).

**What it gains.** The closest study, [Rating Roulette](https://arxiv.org/pdf/2510.27106), checked
summaries against sources. Three votes raised balanced accuracy by 1 to 3 points (79.4 to 80.6 for the
best model).

**When it doesn't help.** When the judge makes the same mistake each time. In
[one study](https://arxiv.org/pdf/2607.08535), repeated votes were almost copies of each other, and
going from 1 to 3 votes moved accuracy from 46.3% to 47.5%. Different models
[share mistakes too](https://arxiv.org/pdf/2605.29800): nine judges were worth about two.

**Is re-judging only flagged Claims sound?** As a filter, yes. A
[radiology study](https://arxiv.org/pdf/2506.20112) added a check on flagged errors only. Precision
rose from 7.9% to 15.9%, and the share of real errors found stayed about the same. As a *measurement*, it
leans one way: it can remove Findings but never add them, so the Faithfulness Score can only rise. Medicine has the same problem: retesting only
disagreements [makes a test look better than it is](https://pmc.ncbi.nlm.nih.gov/articles/PMC87594/).

It can also cost recall. By our arithmetic, if each judgment catches a real fault 80% of the time,
independently, our design catches 77%; voting on everything catches 90%. At 60% it is 50% against 65%.

**Recommendation.** Keep best-of-3 for Findings, but run the Benchmark with it switched on and off, and
report both recall and false alarms. **[inferred]** Don't compare scores from before and after the
change. **[inferred]**

**How should an outvoted Claim count?** I found no source on this exact case. Ragas takes the majority
as the result; [G-Eval](https://arxiv.org/pdf/2303.16634) averages 20 samples into a fraction. Count it
as **supported**, and show how many were outvoted. **[ours]** Excluding it would hide uncertain Claims,
and a fraction would mix Claims judged once with Claims judged three times.

## 4. Claim extraction

### How others do it

[FActScore](https://arxiv.org/pdf/2305.14251), [SAFE](https://arxiv.org/pdf/2403.18802),
[VeriScore](https://arxiv.org/pdf/2406.19276) and [Claimify](https://arxiv.org/pdf/2502.10855) all split
text into sentences in code, then ask the LLM about one sentence at a time. VeriScore and Claimify also
show the neighbouring sentences. So accounting for every sentence is known practice: Claimify labels
each one, including "No verifiable claims" and "Cannot be disambiguated". Numbering them in a single
call is our variation; I found no test of it.

**Coverage** means how much of the checkable content reaches a Claim. Claimify measures it per sentence
and per *element*, a single fact inside a sentence. The second matters: a sentence can have a Claim and
still lose a detail. [Another study](https://arxiv.org/pdf/2411.02400) lists missing key details as a
main way that splitting hurts fact-checking.

### Should we use an existing tool?

"Elements kept" is the share of checkable facts that reached a Claim. Claimify's authors measured it with
GPT-4o on Bing Copilot answers. They built one of the contestants.

| Option | What exists | Link to source sentence | Skips visible? | Calls per Article | Elements kept |
| --- | --- | --- | --- | --- | --- |
| DeepEval | Apache-2.0, active; [one prompt](https://github.com/confident-ai/deepeval/blob/main/deepeval/metrics/faithfulness/templates/generate_claims.txt) | None | No | 1 | None found |
| Ragas | Apache-2.0, active; [one prompt](https://github.com/vibrantlabsai/ragas/blob/main/src/ragas/metrics/_faithfulness.py) | None | No | 1 | None found |
| [VeriScore](https://github.com/Yixiao-Song/VeriScore) | Apache-2.0 code, last commit 2025; [weights](https://huggingface.co/SYX/mistral_based_claim_extractor) state no licence | Sentence, no line | Partly: an empty answer looks the same | 1 per sentence | 56% |
| [FActScore](https://github.com/shmsw25/FActScore) | MIT, last commit 2025; OpenAI only as written | Sentence | No label | 1 per sentence | Not measured there |
| [SAFE](https://github.com/google-deepmind/long-form-factuality) | Apache-2.0; code from 2024, built on FActScore's splitter | Sentence | No label | 1 per sentence, plus more per fact | 87% |
| Claimify | Paper with [prompts](https://arxiv.org/abs/2502.10855) (CC BY 4.0). No official code found; an [unofficial port](https://github.com/AdamGustavsson/ClaimsMCP) (Apache-2.0) targets OpenAI | Sentence | **Yes** | Up to 7 per sentence | 88% |
| [ClaimExtractor](https://huggingface.co/principled-intelligence/claim-extractor-2B-q-2605) | Apache-2.0 open model, 2026, for chat | Field exists but is always empty | No | Local model | None found |
| [LangExtract](https://github.com/google/langextract) | Apache-2.0, very active; general extraction | **Exact characters** | No | By chunk | Not a Claim tool |

DeepEval, Ragas and VeriScore can run on Claude. None promises to keep conditions and negations.
VeriScore's [prompt](https://github.com/Yixiao-Song/VeriScore/blob/main/prompt/extraction_non_qa_template.txt)
tells the model to skip advice, instructions and hypotheticals, which documentation is full of. One
fault we missed is advice: "Real applications should not send them to a server".

**Recommendation: keep our own extractor and borrow two methods.** No option gives us a quote, a line
number, visible skips and Comparative Claims together. **[inferred]**

- From Claimify: an explicit outcome for every sentence, and element-level coverage as a measure.
  **[source]**
- From VeriScore: mark one target sentence and show its neighbours, if a single call per Article still
  loses details. **[source]**

Add one free check of our own: every number, inline code and "not" in a sentence must appear in one of
its Claims, or we ask again. Of the 9 faults missed in `hybrid` mode, 8 added such a token, so it
could catch them if extraction is where they were lost. The ninth
*removed* a "not", so this check can't see it. **[ours]**

### Should the judge see the original sentence?

[DnDScore](https://arxiv.org/pdf/2412.13175) does this, and tells the judge which part to verify. It
changes results, but the paper doesn't show that they become more accurate. Try it for ordinary Claims.
It won't fix lost details: a judge told to check only the Claim will ignore the rest. **[inferred]**

### Smallest trial

Extraction only, no judge. Use the planted copies from 3 seeds, 3 runs each:

- A: today's prompt
- B: numbered sentences (ADR 0006)
- C: one call per sentence, with neighbours

Count sentences with no Claim, and planted details missing from every Claim. Code finds the candidates
and a human reads them. Choose C over B only if it keeps clearly more, by the test in section 2.

## 5. Held-out data

**What the field does.** Tune on one set and test on another. A widely used
[practitioner guide](https://hamel.dev/blog/posts/evals-faq/) keeps the test set for one final check,
and asks for a *new* one if it reveals overfitting (doing well only on familiar data).
[DSPy](https://github.com/stanfordnlp/dspy/blob/main/docs/docs/learn/optimization/overview.md) also asks
for a separate test set and warns that prompt tuning often overfits small sets.

**How often can it be reused?** Each decision based on it leaks a little information
([Dwork et al.](https://arxiv.org/pdf/1506.02629)). In practice the damage can be small: a
[study of 120 Kaggle contests](https://par.nsf.gov/servlets/purl/10146131) found little overfitting. But
its exceptions included contests with small test sets, which is our case. I found no source that gives a
number for sets as small as ours.

**Recommendation.** One Held-out Wiki is defensible as a warning light. **[inferred]** It can't show that
we do well on Wikis in general, because it is one example. Run it only for finished changes, write down
every run and decision, and retire it after about 5 decisions. **[ours]** Held-back seeds reuse the same
sentences, so treat them as tuning data. **[inferred]**

## 6. Labels

**How many?** The [same guide](https://hamel.dev/blog/posts/evals-faq/how-many-examples-do-i-need-for-an-eval.html)
says 100 to 200 per failure type, with 30 to 50 passing and 30 to 50 failing in both the tuning and test
sets. The [alternative annotator test](https://arxiv.org/pdf/2501.10970) uses 50 to 100 examples, but
needs at least three human annotators.

**How to measure agreement.** Report two rates: the share of real failures caught, and the share of good
items passed. Plain agreement misleads when failures are rare: a judge that always says Supported would
score 20 of 21 on our labels.
[Thakur et al.](https://arxiv.org/pdf/2406.12624) also warn against relying on percent agreement.

**What 21 labels can show.** If the judge gets all 20 Supported labels right, its true rate could still
be as low as 83%. One Contradicted label says almost nothing: the range is 3% to 100%. For comparison,
27 of 30 gives 74% to 97%.

**Recommendation.** Collect 30 failing Claims first, about half Contradicted and half Not Found, then
grow to 50. **[inferred]** The sample has few real mistakes, so use RAGTruth and reviewed planted faults,
and report those separately. **[ours]** An agent proposes our labels, and the guide warns that early
suggestions can bias the reviewer. Label some Claims without seeing the proposal. **[inferred]**

*After the RAGTruth run.* The recommendation stands. RAGTruth gave us 100 failing examples, but none from
a Wiki, where we still have 1. Aim the 30 at what the judge wrongly passed: one wrong detail in an
otherwise right Claim, and a likely addition that the source doesn't give. **[ours]**

## How many Articles we need

Our own simulation, added after the research above. It is an estimate, not a published result.

Chance of noticing a real gain in recall (p ≤ 0.05), for 5 faults per Article unless noted:

| Articles | Faults | Gain of 10 points | 15 | 20 | 25 |
| --- | --- | --- | --- | --- | --- |
| 6 | 30 | 0% | 2% | 5% | 8% |
| 6 (25 each) | 150 | 6% | 17% | 28% | 42% |
| 15 | 75 | 31% | 49% | 75% | 86% |
| 20 | 100 | 41% | 68% | 86% | 93% |
| 30 | 150 | 58% | 88% | 98% | 99% |
| 40 | 200 | 76% | 97% | 100% | 100% |

Method: 400 simulated before and after comparisons per cell. 3 faults in 100 are newly lost in each.
The test flips the sign of each Article's net change at random, so an Article counts as one unit, not
its faults. This is stricter than the McNemar test above. Faults in one Article are assumed to be
somewhat alike (a correlation of 0.2).

### Checked against the first real results

*Added after [the starting point of the Benchmark](../results/README.md#the-starting-point-of-the-benchmark)
was recorded: 33 Articles and 159 faults, twice, and the Held-out Wiki once.* **[ours]**

**The correlation of 0.2 holds up, roughly.** The three runs gave 0.15, -0.04 and 0.31, 0.14 on average.
The intervals are wide, so we keep 0.2. What `compare` tests is the net change per Article, and between
the two sample runs its correlation was 0.10 (0.01 to 0.17).

**Two other assumptions were too hopeful:**

- *Newly lost faults.* The simulation lets 3 in 100 be newly lost. Between two runs of the same version,
  11 of 159 were, 7 in 100.
- *Room to improve.* Recall is already about 85%, so a gain of 20 or 25 points is impossible, and 15
  needs a perfect score.

We simulated our sample again, with its real number of faults per Article and a correlation of 0.2. This
is a new script, 2,000 comparisons per cell. With the old assumptions it came within 10 points of every
cell in the table above, and within 5 for 30 Articles.

| Newly lost | Gain of 5 points | 8 | 10 | 12 | 15 |
| --- | --- | --- | --- | --- | --- |
| 3 in 100 | 20% | 48% | 67% | 80% | 92% |
| 7 in 100 | 13% | 31% | 44% | 61% | 78% |

So one run before and one after will usually miss a real gain below about 10 points. A result of "not
larger than chance" doesn't show that a change failed.

*Later:* [the new extraction](../results/README.md#the-new-extraction) gained 10 to 12 points on the sample and 9
on the Held-out Wiki, each larger than chance. Recall there is now 96% and 97%, so these faults can hardly
show a further gain.

## Where this disagrees with our ADRs

*Later:* ADRs 0006 to 0009 were changed after this review, so the wording criticized here may be gone.

**[ADR 0005](../adr/0005-own-prompt-for-comparative-claims.md): right idea, thin proof.** DnDScore
supports showing the source passage. But judging 12 Claims 5 times is still 12 Claims, and they were the
ones that prompted the change. Rejecting 9 of 9 false Claims is consistent with a true rate of 66%.

**[ADR 0006](../adr/0006-extraction-accounts-for-every-sentence.md): keep the decision, fix the
reasons.**

- It says judging whole sentences is close to our Ragas baseline. But Ragas also splits each sentence
  into statements before judging. The baseline is nearer to *per-sentence extraction*, the option this
  ADR should compare against. Its 28 of 30 supports per-sentence work; its false alarms may come from
  elsewhere, such as missing context.
- Whole-sentence judging is dismissed too quickly. [MiniCheck](https://arxiv.org/pdf/2404.10774), a
  small model trained for this, matched GPT-4 without splitting sentences.
- "All 9 were lost in extraction" holds for the recorded run: the Claims are saved in
  `docs/results/bench-6-articles/hybrid/corrupted/findings.json`. But 4 of the 9 were caught in the other mode,
  which extracted again. So losses may be partly random, and the comparison of modes mixes retrieval
  with extraction luck.
- Add the lost-detail check. By its own count, skipped sentences explain only 2 of the 9 misses.

**[ADR 0007](../adr/0007-extraction-model-separate-from-judge.md): sound, but the decision rule is too
weak.** "The one that misses fewer" will often pick a winner by luck. With 30 faults, Sonnet needs at
least 6 more catches and no new misses.

**[ADR 0008](../adr/0008-best-of-three-for-findings-only.md): overstated in three places.**

- Judging everything 3 times "as is common": it is an option, not the norm.
- It doesn't say that the vote can drop real Findings, or that scores can only rise.
- "The judge lost none of the missed faults" is one run, with the same problem as above.

It also doesn't say how an outvoted Claim counts.

**[ADR 0009](../adr/0009-tune-on-the-sample-check-on-a-held-out-wiki.md): good, but too relaxed.**
Accepting or rejecting changes by their held-out result *is* a mild form of tuning, even if we never fix
individual misses. It needs a log and a limit.

## What I could not find

- A benchmark for articles that hide a disagreement between their sources.
- A test of voting only on flagged items against voting on everything, for this task.
- Evidence that gains on planted faults predict gains on real errors for *versions of one pipeline*.
- Published extraction quality for DeepEval or Ragas, or for documentation wikis on current Claude
  models.
- A reuse limit for small held-out sets.

**Limits of the sources.** Most extraction and summary studies use news, biographies or chat answers,
often with 2023 and 2024 models. Several 2026 papers are preprints. Rating
Roulette found newer, larger judges more consistent, which would leave voting less to fix.

**Could not open:** Microsoft's Claimify blog post (refused automated access; I used the paper) and the
1998 PubMed abstract on discrepant analysis (I used the author's 2000 article). A 2008 paper on tests with
few groups was also unavailable (I used the 2015 guide by two of its authors).
