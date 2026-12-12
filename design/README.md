# Design files

Designs are [pen.dev](https://pen.dev) files. Open them with the pen.dev app or the `pen` CLI; they are not readable as text.

| File | What it is |
|---|---|
| `llm-wiki-eval.lib.pen` | The design system: tokens and components, in light and dark. Every other file imports it. |
| `eval-report.pen` | The HTML report that `eval` opens. Five screens and a sheet of the Finding detail for the other Finding types, each in light and dark. |

## How the library is built

Tokens come in two tiers. A design uses the second tier only.

| Tier | Examples | Who may use it |
|---|---|---|
| Primitive | `neutral.900`, `green.500`, `orange.50` | Only semantic tokens. Never a node. |
| Semantic | `color.bg.surface`, `color.fg.muted`, `color.status.unsupported.fg`, `space.8`, `radius.md`, `font.size.lg` | Every node in every design and component. |

There is no third tier of per-component tokens. Add one only when three or more components need the same value and no semantic token fits.

A semantic name says what the token is for, from broad to specific: `color.<property>.<role>`. The properties are `bg`, `fg`, `border` and `status`. A name never says what the value looks like.

Status colours follow the Verdicts, not generic words: `supported` (green), `unsupported` (orange) and `neutral` (grey, for Not Found). Orange is for an unsupported result only, as in `docs/brand/README.md`.

The `Tokens · light` and `Tokens · dark` frames in the library show every semantic token. The values live there and nowhere else.

## Light and dark

The library has one theme axis, `mode`, with the values `light` and `dark`. Each semantic colour has a value for both. A frame turns dark when its `theme` is set to dark; everything inside follows.

Rules the dark values keep:

- A surface gets lighter as it comes forward: page, then card, then control. Nothing is pure black.
- Text has a contrast of at least 4.5:1 on every background it is used on. Borders and marks that carry meaning have at least 3:1.
- The logo keeps its colours in both modes. The name is `color.fg.default`.

## Components

| Component | Variants | Parts to override |
|---|---|---|
| `Badge` | tone: unsupported, supported, neutral | `Icon`, `Label` |
| `Count Badge` | tone: unsupported, neutral, emphasis | `Count` |
| `Kbd` | | `Label` |
| `Button` | variant: secondary, link | `Leading Icon`, `Label`, `Trailing Icon` |
| `Tab` | state: selected, default | `Icon`, `Label`, the nested `Count Badge` |
| `Filter Chip` | state: selected, default | `Label`, `Count` |
| `Search Field` | | `Icon`, `Placeholder`, the nested `Kbd` |
| `Menu`, `Menu Item` | item state: default, highlighted | `Icon`, `Title`, `Detail` |
| `Card` | | `Content` (a slot) |
| `Stat` | | `Value`, `Label` |
| `Progress Bar` | | `Fill`, `Remainder` |
| `Quote Block` | | `Caption`, `Quote` |
| `Logo`, `Brand Lockup` | result: unsupported, supported | `Wordmark` |

A layout that only one screen needs stays in that screen's file, built from these components. `Summary Card` and `Raw Source Verdict` in `eval-report.pen` are examples.

## Use the library in a new design

With the CLI agent:

```bash
pen --library design/llm-wiki-eval.lib.pen --out design/<name>.pen --prompt "<what to design>"
```

In an existing file, from the `design/` directory:

```text
pen interactive --in <name>.pen
pen > import_library({ path: "./llm-wiki-eval.lib.pen" })
pen > save()
```

The import is a relative path, so keep the design next to the library. pen gives the import a short alias, for example `q`. Library tokens are then `$q:color.bg.surface`, and the dark theme is `{"q:mode": "dark"}`.

The link is live: a change in the library shows in every file that imports it.

## Change the library

- **Change a colour:** change the semantic token, in both modes. Check the contrast of the new value on each background it sits on.
- **Add a token:** first look for a semantic token with the same role. Add a primitive only when no step of a ramp fits.
- **Add a component:** only when two or more screens need it. Use semantic tokens for every colour, font, radius and border width. Give each part a unique name, and add the component with a one-line description to the `Components` frame and to the table above.
- **Remove or rename:** mark the old token or component as deprecated in its description, move every design to the new one, then remove it. A renamed token breaks every file that still uses the old name.
- **After any change:** export `eval-report.pen` in light and dark and look at it.

## Where the rules come from

- Token tiers and naming: [Primer primitives](https://primer.style/product/primitives/token-names/), [Spectrum design tokens](https://spectrum.adobe.com/page/design-tokens/), [Atlassian design tokens](https://atlassian.design/foundations/tokens/design-tokens), [Design Tokens Format 2025.10](https://www.designtokens.org/tr/2025.10/format/)
- Dark themes: [Carbon themes](https://carbondesignsystem.com/elements/themes/overview/), [Apple dark mode guidance](https://developer.apple.com/design/human-interface-guidelines/dark-mode)
- Contrast: WCAG 2.2, [1.4.3](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) and [1.4.11](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html)
- Components: [Carbon component checklist](https://carbondesignsystem.com/contributing/component-checklist/), [Brad Frost on governance](https://bradfrost.com/blog/post/a-design-system-governance-process/)
