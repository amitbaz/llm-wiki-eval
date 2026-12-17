# Checking Claims against many sources

How can we check each Claim of an Article that links to many Raw Sources cheaply, without missing
contradictions between them? Researched on 2026-12-14 for
[#85](https://github.com/amitbaz/llm-wiki-eval/issues/85), then tested with paid runs on a private Wiki
up to 2026-12-17. The work continues in [#104](https://github.com/amitbaz/llm-wiki-eval/issues/104).

Statements are marked **[source]** (a source says it directly), **[measured]** (counted in our own runs),
**[inferred]** (we reason from sources) or **[estimate]** (our own arithmetic). Prices are those of Claude
Haiku 5.5, our judge.

**No person checked the measurements below.** Claude Opus 5.5, reading the Article and its full linked
sources, stood in for one. The private Wiki's text is not published; only totals are.

## Short answer

The first recommendation of this note (cheaper Comparative Claims, several Claims per call, the Batch API)
was made before any run on a real Wiki, from an outdated estimate. Tests on a real Wiki changed the picture:
**the bigger problem was false alarms, not only cost.** **[measured]**

The way that tested best asks **one question per Claim**, with the Article passage around it and excerpts of
the Raw Sources that look related (the top 8 by keyword search plus the top 8 by meaning). The judge gives
a Verdict for each source within that answer, and code combines them. It becomes an opt-in option in
[#104](https://github.com/amitbaz/llm-wiki-eval/issues/104). It is not the default, because it missed 3 of
22 unsupported Claims that today's way flagged.

| | Today | One question per Claim |
| --- | --- | --- |
| False alarms on 46 supported Claims, new set | 31 | 7 |
| Unsupported Claims caught | 22 of 22 | 19 of 22 |
| Planted Faults caught | 58 of 58 | 57 of 58 |
| Blended Contradictions of `sample/contradictions.json` | 7 of 9 (published) | 8 of 9, in two runs |
| Estimated cost for the 97-Article Wiki | $313 | about $135 |

## What we measured

All on a private Wiki of 97 Articles and 723 Raw Sources. 72 Articles link to more than 5 sources
(median 12, at most 91). Both test Wikis in this repository have at most 5. **[measured]**

1. **Estimate.** `eval --dry-run` says $313: judging each Claim against each source $241, Comparative
   Claims $51 (1,473 of their 1,731 calls are over 100,000 tokens), the second chance $19, extraction $2.
   The 10 dearest Articles make up 62% of it. The $276 in #85 was out of date.
2. **Pilot.** `eval` on 6 Articles with 8 to 24 Raw Links cost $4.58, against $3.68 estimated. It flagged
   431 of 939 Claims (46%; 10% on the sample). 222 were Blended Contradictions, and 83% of all Verdicts
   were Not Found.
3. **Second reader, 60 Claims.** Opus found 36 of 42 flagged Claims supported, and 18 of 18 passed ones.
   None of 90 Contradicted Verdicts was confirmed.
4. **Causes.** 44 of the 60 Claims were unclear without the Article. "Different" was read as
   "contradicts". Support was overlooked though it was in the excerpt (29 Verdicts), or wasn't in the
   excerpts (21).
5. **Ways of asking**, on those 60 Claims, 58 Planted Faults in a copy of the Wiki and the sample's 9
   human-verified contradictions. One call with all sources and a single overall Verdict found only 2 to 4
   of the 9 contradictions: the judge explained conflicts away. A Verdict for each source within one call
   fixed that at almost the same price.
6. **Check on new Claims.** The chosen way, with one rule added for advice that a source gives for another
   tool, was checked on 52 new Claims of 3 other Articles, again read by Opus. Its rules were written after
   seeing misses on the first 60 Claims and on the 9 contradictions, so those rows are flattering.

**Skipping sources.** On the sample's recorded runs, padded to 18 sources per Claim, the top 5 by keyword
plus the top 5 by meaning kept both sides of 74 of 76 contradiction pairs. The top 8 of each kept 75, and
the top 8 of three searches kept 76. **[measured]**

The paid tests cost about $26 in all.

## Where the money goes

*This section was written from the outdated numbers in #85 ($276, 656,375 calls). Today's estimate is under
[What we measured](#what-we-measured).*

**One call costs about $0.00028.** [#85](https://github.com/amitbaz/llm-wiki-eval/issues/85) has 656,375
calls, and those that aren't about Comparative Claims cost $180. About two thirds of that is the text we
send. The rest is the answer: 175 tokens in our estimate, mostly a reason. **[estimate]**

**Comparative Claims pay a fivefold price.** Haiku 5.5 charges
[five times as much for a call over 100,000 tokens](https://platform.claude.com/docs/en/about-claude/pricing#long-context-pricing):

| Haiku 5.5, per million tokens | Up to 100,000 tokens | Over 100,000 |
| --- | --- | --- |
| Input | $0.10 | $0.50 |
| Written to the cache, for 5 minutes | $0.125 | $0.625 |
| Read from the cache | $0.01 | $0.05 |
| Output | $0.50 | $2.50 |

Cached text counts towards the 100,000, so caching doesn't avoid it. **[source]** A fully cached call *under*
the limit costs about a tenth of a cent. So nearly all of it must come from calls *over* it: $51 of today's $313 estimate.
**[inferred]** The code already knows both prices (`cli/providers.py`), but nothing tries to stay below the
limit.

## What the research says

### 1. Choosing evidence among many documents

Fact-checking systems do what #85 suggests: search first, then judge a few documents.

| System | Documents kept | How often the evidence was there |
| --- | --- | --- |
| [FEVER](https://arxiv.org/pdf/1803.05355), 2018, word matching in Wikipedia | 5 | 55% of claims |
| Same | 25 / 100 | 76% / 87% |
| [UKP-Athene](https://aclanthology.org/W18-5516.pdf), 2018, searching by names | A few pages | 94% (its measure of document accuracy) |
| [SciFact](https://arxiv.org/pdf/2004.14974), 2020, 5,000 abstracts | 3 | I found no figure |
| [SciFact-Open](https://arxiv.org/pdf/2210.13777), 2022, 500,000 abstracts | 50 | 89% of known evidence; the "great majority" was in the top 20 |
| [A 2026 checker of research agents](https://arxiv.org/pdf/2601.22984) | 5 passages | Not reported. 95% right on FEVER overall |

**These numbers don't carry over to us.** **[inferred]** They search thousands to millions of documents; we
choose among 18. That makes our task easier. But they mostly need *one* good document, while a Blended
Contradiction needs *two*, one from each side. Your test shows the difference: 99% against 87% at 5 sources.

SciFact-Open has a warning for our tests: much of its evidence was found by only one of four systems.
**[source]** Right answers that come from one judge, as ours do, miss what that judge missed.

### 2. Do searches under-rank contradicting evidence?

**Yes, somewhat, when the rival is a source that agrees.**

- On FEVER, with 20 documents kept, a search missed the evidence for
  [147 false claims and 82 true ones](https://arxiv.org/pdf/2112.07618), out of 3,333 each. That is 4.4%
  against 2.5%. A false claim often names things that the refuting text doesn't. **[source]**
- In a [November 2026 preprint](https://arxiv.org/pdf/2611.38271), two real Wikipedia sentences differ in
  one fact, mostly a number. Search by meaning put the contradicting one above the agreeing one for only
  **1.2%** of queries. **[source]**
- Most search models do [worse than chance on negation](https://arxiv.org/pdf/2502.13506). Chance is 25%;
  embedding models mostly score 7% to 23%. **[source]**

This doesn't mean that contradictions rank *last*. A contradicting source is usually about the same subject,
so it should beat sources about something else. The danger is an Article with **many sources on one
subject**: those that agree fill the first places. **[inferred]** Your lookalike test comes close to that.

What might help:

| Idea | Evidence | For us |
| --- | --- | --- |
| Also search for the *negated* Claim | [Small, mixed effect](https://arxiv.org/pdf/2602.18693) on the final answer; it got worse in some setups | Weak. Free to test if code writes the negation |
| A model trained to find contradictions ([SparseCL](https://arxiv.org/pdf/2406.10746), MOLDCAST) | Large gains on LLM-written test sets. On real sentences SparseCL put the contradiction first for [12%, and MOLDCAST for 40%](https://arxiv.org/pdf/2611.38271) | Not ready |
| Separate searches for support and refutation | Recall [0.919 → 0.936](https://arxiv.org/pdf/2112.07618), and fewer missed refutations (330 → 241) | Needs training. Too much work |
| A reranker | Next section | Maybe |

### 3. Reranking

A reranker reads the Claim and a passage together and scores the pair. It is slower than comparing
embeddings, and usually better.

- Anthropic measured it on top of keyword plus embedding search. The share of needed passages missing from
  the top 20 fell from [2.9% to 1.9%](https://www.anthropic.com/engineering/contextual-retrieval). That
  setup also added context to each chunk, which we don't do. **[source]**
- More is not always better. When rerankers scored many documents, quality
  [fell, often below the plain search](https://arxiv.org/pdf/2411.11767). With 18 sources we are at the safe
  end. **[source; the last sentence is inferred]**
- On [negation](https://arxiv.org/pdf/2502.13506), small rerankers are only a little better than chance: 28% to
  35%, where chance is 25%. **[source]**

These run through [fastembed](https://qdrant.github.io/fastembed/examples/Supported_Models/), which we
already use (sizes and licences are from the installed version, 0.9.1):

| Model | Size | Licence | Input limit | [Negation test](https://arxiv.org/pdf/2502.13506) (chance 25%) |
| --- | --- | --- | --- | --- |
| [ms-marco-MiniLM-L-6-v2](https://huggingface.co/cross-encoder/ms-marco-MiniLM-L6-v2) | 0.08 GB | Apache-2.0 | 512 tokens | Not tested |
| [jina-reranker-v1-turbo-en](https://huggingface.co/jinaai/jina-reranker-v1-turbo-en) | 0.15 GB | Apache-2.0 | 8,192 | Not tested |
| [bge-reranker-v2-m3](https://huggingface.co/BAAI/bge-reranker-v2-m3), also as int8 | 2.27 GB; int8 0.57 GB | Apache-2.0 | 8,192 | 43.5% |
| [jina-reranker-v2-base-multilingual](https://huggingface.co/jinaai/jina-reranker-v2-base-multilingual) | 1.11 GB | **Non-commercial** | Not checked | 65.2% |

**CPU speed is the open question.** The only official speed I found is
[1,800 pairs a second](https://huggingface.co/cross-encoder/ms-marco-MiniLM-L6-v2) for the first model, on a
graphics card. The large Wiki needs about 2 million pairs if every Claim is scored against 3 chunks of every
source. At 50 pairs a second that is 11 hours. **[estimate; the 50 is a guess]** So note the speed in your
test, not only the ranking.

### 4. A small model first, then the judge

[Our comparison](comparison-with-other-evaluators.md#grounding-models-as-the-judge) already covers MiniCheck,
AlignScore and HHEM, and advises against them as a first pass: about 75% accuracy, and no "Contradicted".
Nothing I found changes that.

The best new evidence is a [2026 cascade](https://arxiv.org/pdf/2601.22984). A small NLI model, which labels a
pair of texts as agreeing, contradicting or neither, settled about 40% of the claims. The LLM judged the rest.
Accuracy stayed the same (0.940 against 0.933 on FEVER). **[source]** It doesn't fit us, for two reasons:

- It skips the LLM only when the small model is over 99% sure of *support*. On scientific text, 10% of those
  sure answers were wrong.
- It only asks whether *any* source supports a claim. Stopping at the first support is exactly how a Blended
  Contradiction is missed. **[inferred]**

**A better use: as an alarm, not a filter.** **[inferred]** If we ever skip low-ranked sources, an NLI model
could bring one back when it smells a contradiction.
[nli-deberta-v3-xsmall](https://huggingface.co/cross-encoder/nli-deberta-v3-xsmall) is Apache-2.0, takes 512
tokens, and is 87 MB in its smallest form. It isn't in fastembed's list. fastembed can add custom models, and
keeps the first score, which for this model is "contradiction". I didn't run it.

### 5. Several questions in one call

There are two ways to do this.

**One Claim, all sources (option C in #85).** One call *can* return a Verdict per source: the answer format
only needs a list of source and Verdict. But:

- It saves less. The passages of 18 sources are still sent, and no text is shared. About $100 to $145 instead
  of $180. The $14 in #85 sends only a few passages in all, so it skips sources too. **[estimate]**
- Asking a model to find conflicts inside a pile of documents works badly.
  [Claude 3 Haiku found 34%](https://arxiv.org/pdf/2504.00180) at best, Claude 3 Sonnet 57%. These are old
  models, and weren't given a claim to check. **[source]**

**One source, several Claims (step 2).** This saves more, because neighbouring Claims need the same passages.
I counted it in the [latest sample run](../results/README.md#two-fixes-to-the-extraction), for sources of 15
chunks or more. **[measured]**

| Claims per call, in Article order | Calls | Source text per Claim | Length of one call's source text |
| --- | --- | --- | --- |
| 1 (today) | 1,195 | 2,876 characters | 2,876 |
| 5 | 251 | 1,601 (44% less) | 7,621 |
| 10 | 132 | 1,230 (57% less) | 11,133 |
| 20 | 71 | 952 (67% less) | 16,016 |

Each Claim also gets to see its neighbours' passages, which can repair a failed search. **[inferred]** And
DeepEval's prompt was made for this: it takes a list of claims and asks for one verdict each. We pass it one.

What it does to accuracy is mixed:

| Study | Task | Result |
| --- | --- | --- |
| [Call transcripts](https://arxiv.org/pdf/2509.21732), 2025 | Yes-or-no questions about one text, GPT-4o | 5 questions: 96%. 10: 95%. 20: 91%. 50: 84% |
| [BatchPrompt](https://arxiv.org/pdf/2309.00384), 2024 | Separate items, GPT-3.5 and GPT-4 | Falls as the batch grows, and depends on an item's position. Voting over shuffled batches repairs it |
| [Relevance of passages](https://arxiv.org/pdf/2505.12570), 2025 | Several passages per query | One pass: about equal. Over 15 passes: batches win |
| [Rubric checks](https://arxiv.org/pdf/2606.29920), 2026 | Several criteria on one long text | Reports: small, mixed change. Coding logs: **every model lost with 4 or 5 per call, often over 10 points** |
| [Legal checks](https://www.langchain.com/blog/designing-efficient-verifiers-for-legal-agents), 2026 | A whole rubric per call, often over 50 | Lower agreement for all models, at a tenth of the price. A false "pass" rose from 10.7% to 15.6% for one, and fell from 48% to 35% for Claude Haiku 4.5 |

So 5 to 10 looks reasonable and 20 or more doesn't, at least to start with. **[inferred]** The closest study
to ours is the first.

**Keep the text short too.** In [NoLiMa](https://arxiv.org/pdf/2502.05167), where the answer doesn't share
words with the question, GPT-4o fell from 99% to 70% at 32,000 tokens, and 11 of 13 models lost at least half
of their score. **[source]** Hence passages for step 2, not whole sources, even though a cached whole source
would cost about the same.

### 6. Provider levers that miss nothing

| Lever | Price | Limits | Do we use it? |
| --- | --- | --- | --- |
| [Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) | Reading costs a tenth; writing costs 1.25 times for 5 minutes, twice for 1 hour | At least 512 tokens for Haiku 5.5. Readable only once the first answer has begun | **Yes**, 5 minutes, and calls are ordered for it |
| [Batch API](https://platform.claude.com/docs/en/build-with-claude/batch-processing) | [Half price](https://platform.claude.com/docs/en/about-claude/pricing#batch-processing), input and output | 100,000 requests or 256 MB per batch. Most finish within 1 hour; they expire after 24 | **No** |
| Both together | [The discounts stack](https://platform.claude.com/docs/en/about-claude/pricing#prompt-caching) | Cache hits are "best-effort": 30% to 98% | No |

- **Alone, the Batch API takes $313 to about $157** without changing a single question. **[estimate]** It also
  helps with the 63 hours.
- A new account may have [200,000 requests waiting](https://platform.claude.com/docs/en/api/rate-limits#message-batches-api)
  at once. Today's 656,375 calls need several rounds; after step 2 they fit in one. This is why the batch
  comes last. **[inferred]**
- The run must work in rounds: extract everything, judge everything, then the second chances. Today each Claim
  goes through its steps alone (`checks/flow.py`).
- **Privacy:** batch requests and results are
  [kept for 29 days](https://platform.claude.com/docs/en/build-with-claude/batch-processing), and the feature
  isn't covered by zero data retention. Make it an option, and say so in "What leaves your machine".

**A smaller lever: the reasons.** In the latest sample run, 1,853 of 3,390 Verdicts were Not Found, each with
a reason of about 317 characters. **[measured]** Few are ever read. Asking for a reason only when it matters
would save part of the $180, but needs our own prompt, and may change the Verdicts.

### 7. Comparative Claims: showing that something is absent

I found no method that *proves* absence from a few passages. A failed search and a true absence look the same,
so [ADR 0005](../adr/0005-own-prompt-for-comparative-claims.md) is right to want the full text. Models are
weak at this too. In [AbsenceBench](https://arxiv.org/pdf/2506.11440), the best one scored 69.6% at naming
what was removed from a 5,000-token text. **[source]** That task is harder than ours, which names the thing to
look for. **[inferred]**

But full text doesn't have to mean *all sources in one call*:

1. **Send only the sources the Claim compares.** "The V2 docs add a noneof operator" needs the V1 and V2
   docs, not 18 sources. Extraction could return their names, since it sees the links. If the names are
   unclear, send all.
2. **Split what is still too long.** Give each call whole sources up to 100,000 tokens, and ask "what does
   each say about this? Quote it, or say it is not there". Then one short call compares the quotes. Every
   source is still read in full, at a fifth of the price: $51 → about $10. **[estimate]** It also fixes the 3
   Articles that may not fit in one call.

A long source is also easier to search in pieces, as NoLiMa suggests. But a two-step answer can lose something
between the steps. I found no test of that for this task.

### 8. Cutoffs that adapt

- **A score limit instead of a fixed number.** [Conformal prediction](https://arxiv.org/pdf/2511.17908) picks
  the limit from examples with known answers, so that a chosen share of good passages is kept. Keeping 95%
  removed 22% of the text with embedding scores, and 47% with LLM scores. **[source]** So safe limits save far
  less than "5 of 18".
- **It is only as good as its examples.** The promise holds on average, for data like the examples. Our 76
  pairs come from two overlapping runs on a Wiki with about 3 sources per Article. **[inferred]**
- **A very low limit can be safe.** [One system](https://arxiv.org/pdf/2604.26180) drops only texts that are
  clearly unrelated. The filter kept over 99% of what it should, but overall recall still fell from 0.97 to
  0.90. **[source]**
- **Asking more when all are Not Found** protects true Claims, and is cheap. It does **nothing** for Blended
  Contradictions: there, one source has already said Supported, so nothing triggers a second look.
  **[inferred]**

## What became of the first recommendation

This note first recommended, from estimates only: cheaper Comparative Claims, then several Claims per call,
then the Batch API, and not "best 5 sources" alone. After the tests:

- **Comparative Claims** stay as they are for now. A cheaper way is
  [#106](https://github.com/amitbaz/llm-wiki-eval/issues/106), untested.
- **Several Claims per call** was not tried. One question per Claim, with many sources, was tried instead,
  and it tested better than one question per Claim and source.
- **The Batch API** halves the price without touching accuracy. It may become an option later.
- **"Best 5 sources" alone** was not adopted. The adopted choice is wider (8 by keyword plus 8 by meaning),
  and the report lists what was skipped.
- **Re-checking only what changed** turned out to matter as much: `eval` re-checks every Article on every
  run. See [#105](https://github.com/amitbaz/llm-wiki-eval/issues/105).


## What is weak or missing

- **No study of our exact case:** Claims of an LLM-written Article, many linked sources, and the share of
  contradictions lost. The nearest ones use Wikipedia, abstracts, call transcripts or rubrics.
- **Claude Haiku 5.5 isn't in any of these studies.** Most used models from 2023 to 2025.
- **No published CPU speed** for the rerankers and NLI models. The official figure is for a graphics card.
- **Preprints.** The 1.2% figure, the cascade and the rubric study are recent preprints. LangChain's is a
  company blog that compares models with Claude Opus, not with people.
- **Our savings come from a Wiki with short sources.** Half of the sample's Raw Sources have under 2,800
  characters. In longer ones, neighbouring Claims may share fewer passages, and step 2 would save less.
- **Our right answers come from the judge itself.** A contradiction it never noticed is in no test here. The
  human-verified contradictions files are the only independent check, and they are small.
- **One private Wiki.** All real-Wiki numbers come from one Wiki, 6 of its Articles and 112 Claims read by an AI,
  not a person. [#103](https://github.com/amitbaz/llm-wiki-eval/issues/103) adds two test Wikis.

**How our numbers were made.** The text counts come from `clean-findings.json.xz` in
[`docs/results/extraction-fixes/sample-haiku`](../results/extraction-fixes/sample-haiku), from the recorded
passages of each Claim. No result of the Held-out Wiki was used. Costs assume 2.3 characters per token, as our
own estimate does, about 2,500 characters of instructions, and 200 tokens of answer per call plus 33 for each
Claim, or 175 for each Claim if every Verdict keeps its reason. The savings of "best 5" and "best 8" assume
that a typical Claim of the large Wiki has 26 linked sources, not 18, because long Articles have more of both.
I worked that out from the call counts in #85.
