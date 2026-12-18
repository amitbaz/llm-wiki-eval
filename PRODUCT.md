# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

The primary user keeps their own LLM wiki: a Wiki in Karpathy's pattern, with immutable Raw Sources and
Articles an LLM compiled from them. They run `check` or `eval`, then read the report to decide which
Articles to fix. They are technical enough to run a Python command-line tool and set an API key, and may
be new to evals: words like recall, precision and Verdict need a plain explanation.

They read the report at their desk, after a run that cost them money, with the Wiki open beside it. The
job is triage: find the Findings worth a second look, read the evidence, and fix the Article or its Raw
Links.

## Product Purpose

`llm-wiki-eval` checks every statement of an LLM wiki against its Raw Sources, with evidence, and
publishes how often it is wrong. It never writes to the Wiki.

It reports broken Raw Links, and Claims that the Raw Sources contradict or don't support, each with the
source text behind it. Success is a Wiki owner who fixes real mistakes faster and trusts the report
because they can see why each Finding was raised. A clean report is not proof that a Wiki is correct, and
no surface may suggest it is.

## Positioning

Most LLM wiki tools lint by comparing pages with each other and checking links. This tool judges each
Claim against the Raw Source it came from, with a judge separate from the LLM that wrote the Wiki, and
publishes its own measured recall on planted mistakes. The goal is a good wiki checker, not a
general-purpose rival to faithfulness metrics such as Ragas.

## Operating Context

- Commands: `check` (free, no LLM) and `eval` (calls the Anthropic API, shows a cost estimate and asks
  before it starts). Both write `report.md` and `findings.json` to `./llm-wiki-eval-report/`.
- The `eval` HTML report is a single file the user opens locally after a run. It is designed in
  `design/eval-report.pen` and not built yet.
- README and docs render as Markdown on GitHub, in light and dark.
- A project website does not exist yet. Its stack and host are undecided.
- The `label-claims` skill has its own review page (`.agents/skills/label-claims/assets/review.html`),
  outside the scope of this file.

## Capabilities and Constraints

- The HTML report is one offline file: no network calls, no CDN fonts or scripts. Wiki text can be
  private and must not leave the user's machine.
- Every HTML surface works in light and dark and meets WCAG 2.2 AA, including contrast and keyboard use.
- Terms follow `GLOSSARY.md` and are capitalised: Wiki, Raw Source, Article, Raw Link, Claim, Verdict
  (Supported, Contradicted, Not Found), Finding, Faithfulness Score, Unsupported Claim, Misattributed
  Claim. Use these words, not the listed alternatives.
- Supported means "the source says so", not "this is true". Every surface keeps that distinction.
- Design work starts from `design/README.md` and the pen.dev library `design/llm-wiki-eval.lib.pen`:
  semantic tokens only, one `mode` axis (light, dark), and the listed components.

## Brand Commitments

- Name: `llm-wiki-eval`, always lowercase, set in monospace.
- Logo: one page with a face. The solid left half is the Raw Source, the light right half is the
  Article, and the mouth is the Verdict. Files and usage are in `docs/brand/README.md`.
- Colours from the logo: Raw Source green `#17866B`, Article cream `#FFF1CF`, unsupported orange
  `#FF6B3D`. Orange is for an unsupported result only.
- Status colours follow the Verdicts: supported (green), unsupported (orange), neutral (grey, for Not
  Found).
- Wordmark: JetBrains Mono Bold, outlined.
- Voice: plain, short sentences, defined terms, concrete numbers and examples (the docs explain
  precision with a spell checker). No hype, no claim the measurements don't back.

## Evidence on Hand

- Measured results in `docs/results/README.md` and `docs/strengths-and-limits.md`: 96–97% of planted
  mistakes found in two test Wikis; true precision unknown. Quote these only with their caveats.
- Cost example: $0.98 for the 33 Articles of the sample Wiki in the last recorded run.
- Demo: `docs/images/eval.gif`; sample Wiki in `sample/`.
- Brand assets in `docs/brand/`.
- No testimonials, users, logos of adopters or press exist. Don't invent any.

## Product Principles

1. Evidence before verdict: every Finding shows the source text that led to it.
2. Honest about limits: say what the tool can't see, and never let a clean report read as proof.
3. Built for fixing: rank and order by what helps someone repair their Wiki.
4. Private by default: Wiki text stays on the user's machine.
5. One vocabulary: the glossary terms, used the same way in the CLI, reports, docs and site.

## Accessibility & Inclusion

WCAG 2.2 AA on every HTML surface: text contrast at least 4.5:1, meaningful borders and marks at least
3:1, full keyboard use, and motion that stops for readers who turn it off. Status never relies on colour
alone: Verdicts also carry an icon or a word.
