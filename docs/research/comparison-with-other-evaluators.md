# How llm-wiki-eval compares with other evaluators

Design review, 2026-12-12. Sources are code, official docs, papers and model cards. No model was run.
Each weakness is marked **proven** (seen in our code or recorded runs), **likely** or **speculative**.
"The sample" here is its first version: 6 Articles, with two sources each and no transcripts.

**This page describes the evaluator on the day of the review, before the changes it led to.** Since then,
changes 1 to 3, 6, 8 and 11 of [section 7](#7-recommended-changes) were built. So were parts of 4, 7 and 9:
prompts are cached, the judge is compared with the labels, and an interrupted run resumes from its saved
answers. For the evaluator as it is now, see [How it works](../how-it-works.md) and [Strengths and limits](../strengths-and-limits.md).

Terms used below:

- **Judge**: the LLM that decides whether a source backs a statement.
- **Grounding model**: a small model trained only for that decision.
- **Recall**: share of real errors that are caught. **Precision**: share of reports that are right.
- **Balanced accuracy**: the average of accuracy on supported and on unsupported statements. Guessing
  scores 50%.

## 1. Verdict

The core is sound: split an Article into Claims, judge each against its linked sources, show the
evidence. The mainstream tools work the same way, and ours adds things a wiki needs. But it is a
**useful finder of suspicious statements, not yet a trustworthy measure of a wiki**. A reported
Finding can be checked by hand. A clean report or a 100% score can't be trusted: extraction drops
errors silently, one Finding type has never caught a planted fault, and nothing measures how often
Supported is wrong. None of this needs a rewrite.

## 2. Comparison

| Tool | Unit judged | Evidence shown | Verdict | Randomness | Conflicting sources | Own validation |
| --- | --- | --- | --- | --- | --- | --- |
| **Ours** | LLM-extracted Claim | Per source: header + 3 chunks, or whole | Supported, Contradicted, Not Found | Nothing yet; best of 3 planned | Reported | 39 planted faults, one wiki, one run |
| [Ragas](https://github.com/vibrantlabsai/ragas) | LLM-extracted statement | All passages joined | 0 or 1, with reason | No voting | Not handled | [0.95 agreement with humans](https://arxiv.org/abs/2309.15217) on picking the more faithful of two answers |
| [DeepEval](https://deepeval.com/docs/metrics-faithfulness) | LLM-extracted claim | "Truths" an LLM extracts from the passages | yes, no, borderline; borderline passes by default | No voting | Not handled | None found on its metric page |
| [TruLens](https://github.com/truera/trulens/blob/main/src/feedback/trulens/feedback/llm_provider.py) | Sentence; trivial ones removed | The source text passed in | 0 to 3, with reason | Temperature 0 | Not handled | Not checked |
| [RefChecker](https://github.com/amazon-science/RefChecker) | Subject-relation-object triplet | Each reference, can be split | Entailment, Contradiction, Neutral | Temperature 0 | Support wins; a [TODO](https://github.com/amazon-science/RefChecker/blob/main/refchecker/checker/checker_base.py) admits the gap | [11k human-labeled triplets](https://arxiv.org/abs/2405.14486), 95% agreement between labelers on the 23% labeled twice |
| [MiniCheck](https://github.com/Liyan06/MiniCheck) | Sentence | **Every** chunk; the best score wins | Supported or not | Fixed model, no sampling | Not handled | [Human-labeled benchmark](https://arxiv.org/abs/2404.10774), 13K test items in the paper |
| [HHEM-2.1-Open](https://huggingface.co/vectara/hallucination_evaluation_model) | Any text pair | The whole text given | Score 0 to 1 | Fixed model, no sampling | Not handled | Public human-labeled sets |
| [Google check grounding](https://docs.cloud.google.com/generative-ai-app-builder/docs/check-grounding) | Sentence | Facts passed in | Score, with citations | Not documented | Not documented | None found on the page |

None of these metrics searches a document store by itself, except RefChecker's optional Google search.
We do, so we own an extra source of error.

**Adoption, 2026-12-12** (GitHub stars; downloads in the last month):

- General tools: promptfoo 28,288 and 5.1M (npm); DeepEval 20,205 and 3.5M; Ragas 16,592 and 1.3M;
  TruLens 3,719 and 26K. Python figures are from [PyPI Stats](https://pypistats.org/).
- Grounding: MiniCheck 234 stars, 28K model downloads; HHEM 90K model downloads; RefChecker 438 stars,
  844 downloads, and its repository is archived.

**Dropped:**

- [Phoenix](https://arize.com/docs/phoenix/evaluation/pre-built-metrics/faithfulness),
  [MLflow](https://github.com/mlflow/mlflow/blob/master/mlflow/genai/judges/prompts/groundedness.py) and
  [openevals](https://github.com/langchain-ai/openevals) judge a whole answer at once.
- [promptfoo](https://github.com/promptfoo/promptfoo/blob/main/site/docs/configuration/expected-outputs/model-graded/context-faithfulness.md)
  repeats the Ragas pattern. OpenAI Evals was dropped as a general framework, without a deep look.
- [Azure groundedness detection](https://learn.microsoft.com/en-us/azure/ai-services/content-safety/concepts/groundedness)
  retires on 30 April 2027.
  [Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-contextual-grounding-check.html)
  scores whole responses. Both send private text to another cloud.

## 3. What we do right

1. **Not Found is a failure, and differs from Contradicted.** DeepEval counts "borderline" as a pass
   unless told otherwise, so an invented fact can score 100%. We took its verdicts but not its score
   (`judge/__init__.py:31`). All 10 planted inventions were caught in both modes.
2. **Sources stay separate, and every Finding carries its evidence.** Joining sources, as Ragas does,
   hides which one disagrees. RefChecker keeps them apart but lets support silently win. Wikis need
   the disagreement shown.
3. **The evaluator is tested in public against planted faults and a rival, and the bad numbers are
   published.** We raised 4 false alarms against Ragas's 45 in `hybrid` mode, while catching 21 faults
   against its 28. Few tools ship such a test for the user's own data.

Also right: a separate prompt for Comparative Claims. ADR 0005 reports that all 9 false ones were
refused. Its test data is not in the repo, so this can't be re-checked.

## 4. What we do wrong

### 4.1 Extraction loses errors, and the report hides it (proven)

The judge sees only the Claim (`flow.py:230`). "An integer when `precision` is **not** omitted" became
"The V2 docs add the round and trunc functions", which is true. All 9 misses in the `hybrid` run
happened this way, as ADR 0006 says. The published `eval` run also skipped at least 4 factual sentences
of `expressions.md`, such as "The V2 docs also support async functions that return a `Promise`". The
report doesn't say so.

ADR 0006 fixes skipped sentences but accepts that a lost detail stays invisible. **It need not.** I
compared each sentence with its Claims in the recorded run, using plain code: is a number missing, is
a negation missing, is there no Claim at all? That flags **8 of the 9** misses. On the unmodified copy, 7
more sentences are flagged for a lost number or negation. The rule was written after seeing the
misses, and planted faults *are* numbers and negations, so expect less on real errors.

Is extraction itself the mistake? The evidence is split. MiniCheck's authors found
[no consistent gain](https://arxiv.org/abs/2404.10774) from splitting sentences into facts. RefChecker
found its triplets [4 to 9 points better](https://arxiv.org/abs/2405.14486) than other units. Keep it,
but check it.

### 4.2 Blended Contradiction does not work yet (proven)

- It caught 0 of 9 removed `Disputed` blocks, in both modes.
- It produced one Finding in each of the three runs on the unmodified sample. I judge all three to be
  false alarms.
- The usual cause is version wording. "The V1 guide lists a React template" is judged against the V2
  guide, and the judge answers "this is V2, not V1" with Contradicted.

The benchmark is also at fault. After the block is removed, "The V1 guide imports
`survey-core/defaultV2.min.css`" is true and names its source. Our own glossary says that is **not** a
Blended Contradiction. So 0 of 9 measures neither success nor failure, and ADR 0002 chose the judge
largely for this feature.

**It should get worse with more sources (likely).** Articles in the sample link to two sources. Each
further source is another chance of a false Contradicted. An Article built from 10 interviews gets 10
tries per Claim.

### 4.3 Three chunks cause false alarms, and their cost reason is weak (proven; savings estimated)

Two of the 5 Findings on the unmodified copy in `hybrid` mode exist because the needed text wasn't shown.
For the `sumInArray` Claim, the judge wrote that the excerpt "does not describe sumInArray,
minInArray". With whole sources, the same Claim was Supported by both. Whole sources brought two other
false alarms, so the total stayed at 5, but they caught 25 faults instead of 21. Part of that gap is
extraction varying between runs.

Cost is why chunks are the default. But the provider sends each prompt uncached (`providers.py:92`).
Anthropic charges
[a tenth of the price](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) for a
repeated prompt start, and DeepEval's prompt puts the source before the Claim. From the recorded
tokens, I estimate that judging the sample against whole sources would fall from about $0.65-0.71 to
**about $0.20-0.23**, close to today's $0.21 with chunks.

*Later:* prompts are now cached, but the new paid comparison was skipped and chunks stay the default.
That doesn't show that chunks are better: with only 7 of 159 Planted Faults missed on the sample, the run
could hardly have shown a difference ([how passages are found](../how-it-works.md#how-passages-are-found)).

### 4.4 The Faithfulness Score looks more exact than it is (proven)

It is supported Claims divided by extracted Claims (`faithfulness.py:49`). It hides:

- **Skipped text.** In the corrupted copy, `dynamic-texts.md` scored 94% with 4 false statements
  planted, 2 of them missed.
- **An unstable bottom number.** The same text of that Article gave 53 Claims in one run and 29 in the
  other.
- **Conflicts.** An Article with a Blended Contradiction can score 100%, and one did.
- **Severity and cause.** A wrong link and an invented fact cost the same.

A 96% and a 97% Article differ by less than one Claim. Sorting by score invites a ranking the data
can't support.

### 4.5 The labels don't test the judge (proven)

`bench --labels` only counts the labels (`labels.py:105`); it never compares them with Verdicts. Of the
21, 20 are Supported, so a judge that always says Supported would score 95%. The invented claims are
also easy: an unrelated city in a software wiki. Work on summaries found that
[simple synthetic errors don't reflect real ones](https://arxiv.org/abs/2104.04302).

### 4.6 DeepEval adds coupling for little value (proven coupling, speculative accuracy loss)

We use one prompt and one parser, through private members. The prompt asks whether a Claim
"contradicts any facts" but defines "borderline" as "not backed up", which are two different
questions. It asks for no reason on "yes", so we store a fixed sentence (`judge/__init__.py:41`). It
also can't be told "judge only what this source can settle", which 4.2 needs.

A small judge is not itself a proven fault: in the `hybrid` run it lost none of the missed faults. In
`full-context` it did accept one Claim carrying a swapped number, "`age({birthdate}) >= 57` uses a
function inside a condition". That is arguably true as worded.

## 5. What is missing

For a large wiki built from many transcripts, worst first:

1. **Coverage in the report (proven).** `eval` skips Articles with no Raw Link, and "Articles checked"
   counts only judged ones (`commands.py:287`). If 40 of 100 Articles have no link, the report says 60
   checked and never mentions the 40. Only `check` does.
2. **Any check on Supported (proven gap).** A wrong Supported gives no Finding, no real reason and, under
   ADR 0008, no second look. You can't see it, and we don't know how often it happens.
3. **One bad answer stops the run (proven in code).** TruLens marks one unreadable answer as ungraded
   and goes on. We abort. I fed the provider fake replies:
   - A reply cut off at the 16,000-token limit raises a `ValidationError` that `main.py:411` doesn't
     catch, so the user gets a traceback. A very long Article could cause this.
   - A refusal is caught, but resuming asks the same question again. One transcript on a sensitive
     topic could block the whole wiki.
4. **Claims that need several sources (likely).** "Three of the five interviewees use Postgres" is
   backed by no single transcript. If extraction doesn't mark it comparative, it is Not Found
   everywhere and becomes a false Unsupported Claim. Ragas's joined context handles this better. The
   two-source sample can't show it.
5. **Comparisons over many sources (likely).** A Comparative Claim always gets every linked source
   whole (`flow.py:192`). Prompts over 100,000 tokens cost
   [5 times more per token](https://platform.claude.com/docs/en/build-with-claude/prompt-caching), and
   the model's limit is 1M.
6. **Who said it (speculative).** A chunk of about 1,000 characters can cut a quote from its speaker's
   name. "Dana opposed the plan" may then be Supported by someone else's words.
7. **Omissions (known).** Material no Article carries isn't measured. The report should say so.

## 6. Build or reuse

`src/` is about 6,500 lines. We already lean on libraries for the hard parts: DeepEval, LangGraph,
fastembed, SQLite's keyword search, NumPy and markdown-it-py (`pyproject.toml`). Having a library
available is not a reason to switch. The test used here is whether results get more trustworthy, or
upkeep clearly drops.

| Our part (lines) | Best alternative | Gain from switching | Loss | Advice |
| --- | --- | --- | --- | --- |
| Judging one Claim (89) | Our own prompt; MiniCheck or HHEM as a second opinion | Reasons for Supported; version-aware Verdicts | DeepEval's maintained wording, and re-testing | **Replace** DeepEval's prompt, **try** a second opinion (below) |
| Comparing sources (70) | None found. MiniCheck's paper says its data doesn't require reasoning across documents | None | The feature | **Keep** |
| Run flow (330) and checkpoints (124) | Plain functions plus a saved answer per LLM call | See below | Rewrite of working code | **Try** |
| Cost estimate (136) and prices | Anthropic's free [token counting](https://platform.claude.com/docs/en/build-with-claude/token-counting); [LiteLLM's price list](https://github.com/BerriAI/litellm/blob/main/model_prices_and_context_window.json) | Right token counts | Counting needs a key and network, and sends wiki text before the user agrees | **Keep**, fix one constant |
| Wiki parsing (773) | markdown-it-py with [plugins](https://mdit-py-plugins.readthedocs.io/en/latest/) for frontmatter; [obsidiantools](https://github.com/mfarragher/obsidiantools) for wikilinks | One Markdown parser instead of several regexes | Line-for-line match with the upstream checker (ADR 0001); ADR 0004's link rules stay ours anyway | **Keep** |
| Retrieval (694) | [LanceDB](https://docs.lancedb.com/search/hybrid-search): keyword and vector search with the same rank fusion | About 250 fewer lines, at a guess | Exact, repeatable ranking; the whole-source fallback, the per-source search and the cache cleanup stay ours | **Keep** |
| Chunking (72, in the above) | [Chonkie](https://docs.chonkie.ai/oss/chunkers/overview) | Overlap, sentence-aware splits | The separate source header; every cached embedding | **Keep**; add speaker handling if transcripts need it |
| Labels (138) and review page (646, in the skill) | [Label Studio](https://github.com/HumanSignal/label-studio), [Argilla](https://github.com/argilla-io/argilla) | Several reviewers on one project | A server to run; our checks that quotes are verbatim and that approved text wasn't edited later | **Keep** for one reviewer |
| Structural and literal checks (282) | The upstream script | None | One report format (ADR 0001) | **Keep** |
| Scoring and Ragas baseline (442) | None found for planted faults in a wiki | None | Location matching | **Keep** |
| Reports, commands, dashboard (about 2,170) | None that knows our Findings | None | The evidence layout | **Keep** |

Claim extraction and fault planting are covered in
[evaluating-the-evaluator.md](evaluating-the-evaluator.md).

**Run flow: worth a trial, because it affects trust.** LangGraph runs a small, mostly linear set of
steps, and brings `langchain-core` and `langsmith` with it. The larger point is what gets saved. The
run's key covers the text of *every* judged Article and *every* Raw Source (`checkpoints.py:71`), and
the file is deleted when the run ends. So after fixing one sentence, you pay for the whole wiki again, and
unchanged Claims can get new Verdicts. You can't tell a fix from judge noise.

Saving each LLM answer by model, prompt and answer format would resume runs *and* keep unchanged
answers stable. A small table in our existing SQLite file is enough. The obvious library,
[diskcache](https://github.com/grantjenks/python-diskcache), last changed in August 2024 and stores
values with pickle, which can run code when read. Two costs: best of 3 (ADR 0008) must add the attempt
number to the key, and a wrong answer is kept until you clear it.

*Smallest trial:* add the table around `AnthropicLLM.generate` and leave LangGraph in place. Run `eval`
with fake answers, edit one Article, run again, and count the calls. Remove LangGraph only if the table
makes its checkpoints redundant.

**Cost estimate: the method is fine, one number is wrong.** It assumes 4 characters per token
(`estimate.py:17`). In the recorded runs I measure about 2.2 to 2.5, including the overhead of structured
answers. The results page blames the doubled cost on skipped work; this is likely the larger cause.
Setting it to about 2.4 needs no new dependency.

This was written before [#57](https://github.com/amitbaz/llm-wiki-eval/pull/57), which raised the
estimate to allow for Comparative Claims. Check the two changes together, or it may overshoot.

### Grounding models as the judge

| | MiniCheck-Flan-T5-L | Bespoke-MiniCheck-7B | HHEM-2.1-Open | AlignScore | Granite Guardian 3.3 |
| --- | --- | --- | --- | --- | --- |
| Contradicted apart from Not Found | No | No | No | 3-way head exists, but the default returns one score | No |
| Reason | No; gives a score per chunk | No | No | No | Reasoning trace |
| Long input | Scans 500-word chunks | 32K tokens, then chunks | "Unlimited" | Scans ~350-word chunks | 32K tokens in MiniCheck's code |
| Language | English | English | English | Not stated; not checked | English |
| Weights licence | [MIT](https://huggingface.co/lytang/MiniCheck-Flan-T5-Large) | [Non-commercial](https://huggingface.co/bespokelabs/Bespoke-MiniCheck-7B); paid licence on request | Apache-2.0 | MIT | [Apache-2.0](https://huggingface.co/ibm-granite/granite-guardian-3.3-8b) |
| Laptop CPU | 3.1 GB; no speed published | Wants a GPU; its package is Linux only | Under 600 MB, [~1.5 s per 2K tokens](https://huggingface.co/vectara/hallucination_evaluation_model) | 2-5 GB; no speed published | 8B; wants a GPU |
| Last activity | Code Aug 2025 | Same | Oct 2026 | Code Mar 2024 | Sep 2025 |
| [LLM-AggreFact](https://llm-aggrefact.github.io/) balanced accuracy | 75.0 | 77.4 | Not listed | [70.4](https://arxiv.org/abs/2404.10774) | 76.5 |

Code licences: MiniCheck Apache-2.0, AlignScore MIT. LettuceDetect (MIT code, Apache-2.0 models, 7
languages) can label a span as a contradiction. It is active and worth watching, but it marks words in
an answer rather than judging a Claim.

AlignScore's number is from the 2024 paper, on an earlier version with 10 datasets. On the
leaderboard, Claude 3.5 Sonnet scores 77.2, GPT-4o 75.9, and the best system listed 79.5. So
a small free model matches LLM judges **of 2024**. Claude Haiku 5.5 wasn't in the results I saw. The
benchmark has 11 human-labeled datasets, but none is a compiled wiki.

**Replace the judge? No.** We would lose Contradicted, and so Blended Contradiction, as well as the
reasons people use to check a Finding, and other languages.

**Was leaving them out of ADR 0002 a real gap? Yes.** It calls DeepEval "the only candidate with a
native three-way verdict". RefChecker had one, and AlignScore has a three-way head. The decision
probably stands, since neither is maintained, but the reason given is too strong.

**Where a free model could help:**

- *First pass that skips the LLM:* no. At roughly 75% accuracy it would hide errors.
- *Second opinion on Supported:* the best use. Nothing covers this today.
- *Second opinion on Findings:* complements ADR 0008. Repeating one model removes only its random
  errors. "The V2 docs give only your own database" was falsely reported in **all 5** recorded runs, so
  voting would keep it. A different model errs differently, but may share this weakness.

**Smallest trial that settles it**, about a day, no paid calls:

1. Take the Claims in the recorded `findings.json` files, without the comparative ones.
2. Score each against its whole sources with HHEM and MiniCheck-Flan-T5-L on a laptop. Put the source
   header on every chunk, or they can't tell V1 from V2.
3. Use the caught planted faults as known errors. Label by hand every Claim where the model and our
   judge disagree.
4. Adopt it as an optional second opinion only if it flags at least 90% of the known errors, flags at
   most 10% of true Claims, and takes under 10 minutes. If it also finds one real wrong Supported, it
   has paid for itself. Otherwise drop it and record why in ADR 0002.

The thresholds are my suggestion. Both models need `transformers` and PyTorch, which we don't install
today, so it should be an optional extra.

## 7. Recommended changes

| # | Change | Effort | ADR |
| --- | --- | --- | --- |
| 1 | Show coverage in the report: Articles not judged, sentences without a Claim, what isn't measured | 1 day | Extends 0006 |
| 2 | Flag numbers, code and negations missing from a sentence's Claims; ask extraction again | 1 day | **Changes 0006**: a lost detail can become visible |
| 3 | Mark a failed Claim or Article "not judged" and go on | 1 day | None |
| 4 | Cache prompts, then compare whole sources with chunks again. Keep chunks for very long sources | 1-2 days | **Changes the cost basis of 0007** |
| 5 | Replace DeepEval with our own judge prompt: reason and quote for every Verdict, plus "this source can't settle it" for Claims about another version | 2-3 days with re-testing | **Replaces 0002**; 0005 then shares one definition of a Verdict |
| 6 | Plant real Blended Contradictions: an unattributed statement that one source supports and another denies. Until some are caught, mark that Finding experimental | 1-2 days | None |
| 7 | Run the judge on the labels and report agreement. Add false and Not Found labels from real errors | 2 days plus labeling | Extends 0009 |
| 8 | Show "supported / checked / unchecked" counts next to the score | Half a day | None |
| 9 | Save each LLM answer, so a second run re-judges only what changed | 1-2 days | None; must fit 0008 |
| 10 | Run the second-opinion trial | 1 day | Amends 0002; may extend 0008 |
| 11 | Correct characters per token in the estimate | 1 hour | None |

On the planned ADRs:

- **0006:** right, with change 2.
- **0007:** right to separate the models; redo its cost sums after caching.
- **0008:** sound but low value. It can't fix repeated errors and never looks at Supported. Do it after
  changes 1 to 5.
- **0009:** right. Choose a held-out wiki with **many sources per Article and real transcripts**, since
  the sample hides 4.2 and most of section 5.

## 8. What could not be verified

- How often our judge wrongly says Supported. No recorded data can answer it.
- The prompt caching saving. It is arithmetic on recorded tokens, not a run.
- Behavior with many sources, transcripts, or languages other than English. The sample has none.
- MiniCheck's and AlignScore's speed on a laptop CPU, and Claude Haiku 5.5's score on LLM-AggreFact.
- Leaderboard scores above MiniCheck's. I didn't check who submitted them or how.
- How TruLens and DeepEval validated their metrics. I found nothing on the pages I read, which doesn't
  prove that nothing exists.
- How Google check grounding handles randomness and conflicting facts. The page doesn't say.
