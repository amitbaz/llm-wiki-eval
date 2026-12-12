# Any link into the raw folder is a Raw Link; an Article without one is not judged

The Wiki follows Karpathy's LLM Wiki idea, which fixes no page format, so we cannot depend on the `Raw:` line written by the `karpathy-llm-wiki` skill. Any link from an Article to a file in the raw folder is a Raw Link, wherever it appears: body, frontmatter, metadata header or `[[wikilink]]`. The raw and wiki folder names are configurable. An Article with no Raw Link is reported as a Structural Defect and its Claims are not judged.

## Considered Options

- **Judge Articles without Raw Links against every Raw Source** — works on more wikis, but a Claim would pass if any source backed it, a wrong or missing citation could not be reported, and finding the right passage is less reliable. Rejected for now.
- **One adapter per wiki layout** — more precise, but every new layout needs code.
- **Require the skill's `Raw:` line** — least work, but does not serve other wikis.

## Consequences

- A wiki that records no sources gets findings from `check` but no faithfulness results.
- A body link that only mentions a Raw Source counts as a claim of being built from it.
- A broken `[[wikilink]]` cannot be told apart from a link to an Article not yet written, so only broken path links are reported as broken Raw Links.
- A link in a `Raw:` field declares a source, so one that resolves outside the raw folder is still reported.
- The skill's conventions (`Status: Disputed`, "no material" log entries, index dates) apply only where a wiki uses them.
- On skill wikis, a link into raw outside the `Raw:` line now counts, which differs from upstream's checker (see ADR 0001).
- `<../raw/a.md>` counts as a Raw Link although CommonMark reads it as plain text, because its autolinks need a scheme such as `https:`. The author clearly meant to cite the source, and bare paths in frontmatter already count. Frontmatter is not Markdown, so there only the bare path, without `<` and `>`, is read.
