# How LLM Wiki tools lint

What does the lint step of an LLM Wiki check, and what does `llm-wiki-eval` add over it? We read Karpathy's
gist and the lint code and prompts of the 7 most-starred open-source LLM Wiki tools on GitHub. Checked on
2026-12-17 for [#100](https://github.com/amitbaz/llm-wiki-eval/issues/100), which rewrites the README.
Every code link points at the commit we read.

Statements are marked **[source]** (the gist, code or docs say it directly) or **[inferred]** (we reason
from what we read). "Rereads Raw Sources" means the check opens a Raw Source file, for any reason.

## Short answer

- Karpathy's lint compares pages with each other and checks links. It doesn't ask the LLM to check Claims
  against their Raw Sources. The gist doesn't forbid it either, so "never rereads" says too much. **[source]**
- 4 of the 7 tools follow that pattern: their lint compares pages and checks structure. 3 tools do read Raw
  Source text: one matches numbers, dates and quotes literally, one spot-checks a sample by hand, and one has
  a separate `eval` command with an LLM judge. **[source]**
- Wherever a tool judges meaning, the judge is by default the same LLM or agent that wrote the Wiki. **[source]**
  for the 3 tools with code; **[inferred]** for the 3 skill-based tools, which run inside the user's agent.
- None of the 7 publishes how often its lint misses a problem or raises a false alarm. **[inferred]**, from
  reading their docs and searching their repos.
- One tool does show source text per problem: `llm-wiki-compiler eval judgements` prints the cited span of
  the Raw Source next to each judged Claim. So "no tool shows a quote from the source" is **false**. The span
  is the one the Article cited, not evidence the judge found. **[source]**
- `llm-wiki-compiler eval` samples 20 cited paragraphs by default, gives "unsupported" and "contradicted" the
  same score, and judges each paragraph against one cited span, so it can't see two sources that disagree.
  **[source]**

## The tools

Stars as of 2026-12-17. Picked from `gh search repos "llm wiki"`, `"llm-wiki"` and `"karpathy wiki"`,
sorted by stars, keeping tools that build a Karpathy-style Wiki. We left out general agent-memory and RAG
platforms (Tencent repos, `inkeep/openknowledge`).

| Tool | Stars | What lint checks | Rereads Raw Sources? | Who judges meaning | Source text per problem? | Published miss / false-alarm rates? |
|---|---|---|---|---|---|---|
| [nashsu/llm_wiki](https://github.com/nashsu/llm_wiki/tree/e08cfce65aad8b76b13546a081c1a8d4422b70c3) | 22,302 | Orphans, broken links, pages with no outlinks; an LLM reads the first 500 characters of each page for contradictions, stale info, missing pages | No | The app's configured LLM | No | No |
| [AgriciDaniel/claude-obsidian](https://github.com/AgriciDaniel/claude-obsidian/tree/c4caf861f34bb53a6ee427b3722775e9a6122334) | 17,186 | Links, orphans, frontmatter, empty sections, stale index, source and claim ledger format | Only to compare a SHA-256 hash | Nobody; the skill says not to claim a contradiction check | No | No |
| [Ar9av/obsidian-wiki](https://github.com/Ar9av/obsidian-wiki/tree/9882997bc454841955b5bd7eb20153e6fd60b4cc) | 4,014 | Orphans, links, frontmatter, stale pages (source file times), citation line ranges, undated numbers; the agent compares pages for contradictions | File times and line counts only | The agent running the skill | No | No |
| [SamurAIGPT/llm-wiki-agent](https://github.com/SamurAIGPT/llm-wiki-agent/tree/f314232d6d58e46eb9f9e8d5e9d9d40235532fd9) | 3,798 | Orphans, broken links, missing entities, link density, graph checks; an LLM reads 20 pages (1,500 characters each) for contradictions, stale content, gaps | No | Same default model as ingest | No | No |
| [Astro-Han/karpathy-llm-wiki](https://github.com/Astro-Han/karpathy-llm-wiki/tree/eafcc77001e496cc43499e4923b663aec722c813) | 2,937 | Index, links, Raw Links; a script checks that each number, date and quote appears verbatim in the linked Raw Sources; the agent judges the rest | Yes, literal match | The agent running the skill | No; lists the Article's value only | No |
| [sdyckjq-lab/llm-wiki-skill](https://github.com/sdyckjq-lab/llm-wiki-skill/tree/87ef029732a3175e65e9e6d77403e44892f9c045) | 2,628 | Script: orphans, index, images, wikilinks. Agent, on 20 pages: contradictions between pages, and a spot check that `EXTRACTED` items appear in the Raw Source | Yes, spot check by the agent | The agent running the skill | No | No |
| [atomicstrata/llm-wiki-compiler](https://github.com/atomicstrata/llm-wiki-compiler/tree/7901066cfa3a790b518e690394c07e768f77045e) | 2,332 | `lint`: links, orphans, stale pages (source hashes), citation files and line ranges, and contradiction and confidence flags the compiler stored. `eval --suite full`: an LLM judges sampled cited paragraphs | `lint`: hashes and line counts. `eval`: yes, the cited span | The configured model, the same one that compiles unless the user changes it | `eval judgements` shows the cited span and a one-sentence reason | No |

We also read [maystudios/better-second-brain](https://github.com/maystudios/better-second-brain/tree/ab6f2a91d66d97be4bd9cf911b86c7294b85f784)
(5 stars), a candidate test Wiki. Its lint checks structure and grades pages by how many sources they cite. Its
published benchmarks measure query cost and answer quality, not lint. **[source]**

## Claim 1: Karpathy's lint compares pages and checks structure

**Partly true.** The gist's lint step, in full: "Look for: contradictions between pages, stale claims that
newer sources have superseded, orphan pages with no inbound links, important concepts mentioned but lacking
their own page, missing cross-references, data gaps that could be filled with a web search." **[source]**

- Every item compares pages or checks the link graph, except "stale claims that newer sources have
  superseded", which needs some knowledge of the sources, and "data gaps", which points at the web. **[source]**
- No item asks the LLM to check a Claim against the Raw Source it came from. **[source]**
- The gist says nothing about whether the LLM opens Raw Sources during lint. So "it never rereads the Raw
  Sources" claims more than the text shows. Safe wording: "it doesn't check Claims against their Raw
  Sources". **[inferred]**

## Claim 2: most tools copy that, and the writer checks itself

**Mostly true, with exceptions to name.**

- 4 of 7 lints check only structure and page-against-page meaning: nashsu/llm_wiki
  ([lint.ts L265-L290](https://github.com/nashsu/llm_wiki/blob/e08cfce65aad8b76b13546a081c1a8d4422b70c3/src/lib/lint.ts#L265-L290)),
  SamurAIGPT/llm-wiki-agent
  ([lint.py L272-L298](https://github.com/SamurAIGPT/llm-wiki-agent/blob/f314232d6d58e46eb9f9e8d5e9d9d40235532fd9/tools/lint.py#L272-L298)),
  claude-obsidian
  ([SKILL.md L64-L69](https://github.com/AgriciDaniel/claude-obsidian/blob/c4caf861f34bb53a6ee427b3722775e9a6122334/skills/wiki-lint/SKILL.md#L64-L69))
  and obsidian-wiki
  ([SKILL.md L90-L117](https://github.com/Ar9av/obsidian-wiki/blob/9882997bc454841955b5bd7eb20153e6fd60b4cc/skills/wiki-lint/SKILL.md#L90-L117)).
  **[source]**
- Some of these open Raw Source files, but only for hashes, file times or line counts, never for meaning:
  claude-obsidian
  ([ledgers.py L670-L680](https://github.com/AgriciDaniel/claude-obsidian/blob/c4caf861f34bb53a6ee427b3722775e9a6122334/claude_obsidian/ledgers.py#L670-L680)),
  obsidian-wiki (above) and the `lint` of llm-wiki-compiler
  ([rules.ts L158-L190](https://github.com/atomicstrata/llm-wiki-compiler/blob/7901066cfa3a790b518e690394c07e768f77045e/src/linter/rules.ts#L158-L190),
  [rules-citations.ts L169-L215](https://github.com/atomicstrata/llm-wiki-compiler/blob/7901066cfa3a790b518e690394c07e768f77045e/src/linter/rules-citations.ts#L169-L215)).
  **[source]**
- 3 tools read Raw Source text:
  - karpathy-llm-wiki checks every number, date and quote of 15+ characters for a verbatim match in the
    linked Raw Sources
    ([check_evidence.py L1-L33](https://github.com/Astro-Han/karpathy-llm-wiki/blob/eafcc77001e496cc43499e4923b663aec722c813/scripts/check_evidence.py#L1-L33)),
    then the agent judges each miss "against the raw context"
    ([SKILL.md L197](https://github.com/Astro-Han/karpathy-llm-wiki/blob/eafcc77001e496cc43499e4923b663aec722c813/SKILL.md#L197)).
    **[source]**
  - llm-wiki-skill has the agent spot-check that items marked `EXTRACTED` can be found in the Raw Source
    ([SKILL.md L685](https://github.com/sdyckjq-lab/llm-wiki-skill/blob/87ef029732a3175e65e9e6d77403e44892f9c045/SKILL.md#L685)).
    **[source]**
  - llm-wiki-compiler's `eval --suite full` (see Claim 4). **[source]**
- The judge is the writer, by default:
  - SamurAIGPT lint and ingest both call `call_llm` with the same `LLM_MODEL` default
    ([_utils.py L47-L51](https://github.com/SamurAIGPT/llm-wiki-agent/blob/f314232d6d58e46eb9f9e8d5e9d9d40235532fd9/tools/_utils.py#L47-L51)).
    **[source]**
  - nashsu/llm_wiki passes the app's single `llmConfig` to semantic lint
    ([lint-view.tsx L165](https://github.com/nashsu/llm_wiki/blob/e08cfce65aad8b76b13546a081c1a8d4422b70c3/src/components/lint/lint-view.tsx#L165)).
    **[source]**
  - llm-wiki-compiler's judge uses the active provider and `LLMWIKI_MODEL`, the same setting as compile, and
    has no separate judge setting
    ([citation-support.ts L243-L246](https://github.com/atomicstrata/llm-wiki-compiler/blob/7901066cfa3a790b518e690394c07e768f77045e/src/eval/citation-support.ts#L243-L246)).
    Its `lint` contradiction flags were written by the compiling LLM
    ([prompts.ts L134-L144](https://github.com/atomicstrata/llm-wiki-compiler/blob/7901066cfa3a790b518e690394c07e768f77045e/src/compiler/prompts.ts#L134-L144)).
    **[source]**
  - The skill-based tools (obsidian-wiki, karpathy-llm-wiki, llm-wiki-skill) run lint as instructions
    to the same coding agent that ingests. A user could run lint with another model, but nothing sets that
    up. **[inferred]**

## Claim 3: no quote per problem, no published miss or false-alarm rates

**Half false.**

- Quote per problem: `llmwiki eval judgements` prints, for each judged pair, the file, line range, Claim,
  the cited source span and the judge's reason
  ([report.ts L351-L364](https://github.com/atomicstrata/llm-wiki-compiler/blob/7901066cfa3a790b518e690394c07e768f77045e/src/eval/report.ts#L351-L364)).
  That is source text per problem. **[source]** What differs from `llm-wiki-eval` is narrower: the span is the
  one the Article cited, not a passage the judge picked as evidence, and only sampled pairs get one.
  **[inferred]**
- The other 6 tools report a page, a rule and a message, with no source text. karpathy-llm-wiki lists the
  Article's unmatched value, not a source passage. **[source]**
- Rates: none of the 7 publishes how often its lint or judge misses a problem or raises a false alarm. We
  searched each repo for "false positive", "false alarm", "precision", "recall", "accuracy" and "gold". The
  hits are about retrieval (claude-obsidian, obsidian-wiki), query answers (better-second-brain), or
  "citation precision", which in llm-wiki-compiler means the share of citations whose file exists
  ([citations.mdx L119](https://github.com/atomicstrata/llm-wiki-compiler/blob/7901066cfa3a790b518e690394c07e768f77045e/docs/concepts/citations.mdx#L119)).
  **[inferred]**

## Claim 4: llm-wiki-compiler's `eval`

**True, with one caveat.**

- It judges cited prose paragraphs: each (paragraph, cited span) pair goes to an LLM with the prompt "rate
  whether the source supports the claim"
  ([citation-support.ts L49-L68](https://github.com/atomicstrata/llm-wiki-compiler/blob/7901066cfa3a790b518e690394c07e768f77045e/src/eval/citation-support.ts#L49-L68),
  [L250-L259](https://github.com/atomicstrata/llm-wiki-compiler/blob/7901066cfa3a790b518e690394c07e768f77045e/src/eval/citation-support.ts#L250-L259)).
  **[source]**
- It samples: 20 pairs by default, kept stable between runs
  ([eval/index.ts L34](https://github.com/atomicstrata/llm-wiki-compiler/blob/7901066cfa3a790b518e690394c07e768f77045e/src/eval/index.ts#L34),
  [citation-support.ts L202-L217](https://github.com/atomicstrata/llm-wiki-compiler/blob/7901066cfa3a790b518e690394c07e768f77045e/src/eval/citation-support.ts#L202-L217)).
  `--sample N` raises it. **[source]**
- It scores unsupported and contradicted alike: score 0 is "not supported or contradicted". **[source]**
- It doesn't detect sources that disagree: each paragraph is judged against one span at a time, and the
  report has no step that compares spans. **[source]**
- Caveat: at compile time the LLM can mark a concept `ambiguous` "if the source is contradictory" and list
  concepts that contradict it
  ([prompts.ts L183-L184](https://github.com/atomicstrata/llm-wiki-compiler/blob/7901066cfa3a790b518e690394c07e768f77045e/src/compiler/prompts.ts#L183-L184));
  `lint` then shows those flags
  ([rules.ts L333-L357](https://github.com/atomicstrata/llm-wiki-compiler/blob/7901066cfa3a790b518e690394c07e768f77045e/src/linter/rules.ts#L333-L357)).
  So the tool can surface conflicts, but only ones the writer itself noticed. **[source]**
- Uncited paragraphs aren't judged; `eval` counts them as citation coverage instead. **[source]**

## Wording these findings support

- Can: "Karpathy's lint compares pages and checks links; it doesn't check Claims against their Raw Sources."
- Can: "Among the 7 most-starred LLM Wiki tools we read on 2026-12-17, none publishes how often its lint
  misses a problem or raises a false alarm."
- Can: "Where these tools judge meaning, the judge is by default the LLM that wrote the Wiki."
- Can't: "no tool rereads the Raw Sources". karpathy-llm-wiki, llm-wiki-skill and llm-wiki-compiler do.
- Can't: "no tool shows a quote from the source". llm-wiki-compiler shows the cited span.
- Can't: "no tool" without "among the 7 we read".

## Sources

- Andrej Karpathy, "LLM Wiki" gist, revision
  [ac46de1](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f/ac46de1ad27f92b28ac95459c782c07f6b8c964a),
  lint paragraph (line 41) and Raw Sources paragraph (line 29).
- Tool repos at the commits linked in the table, all read on 2026-12-17.
- atomicstrata/llm-wiki-compiler docs:
  [lint-eval.mdx](https://github.com/atomicstrata/llm-wiki-compiler/blob/7901066cfa3a790b518e690394c07e768f77045e/docs/cli/lint-eval.mdx).
