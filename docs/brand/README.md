# Logo usage

The logo is one page with a face. The solid left half is the Raw Source and the light right half is the Article.
The mouth is the verdict: a ✓ when the Claims are supported, and a line that goes wobbly on the
Article half when one is not.

## Which file

| File | Use |
|---|---|
| `horizontal-animated.svg` | Top of the README (moves; stays still for readers who turn motion off) |
| `horizontal.svg` | The same, without motion; also the `label-claims` review page |
| `symbol.svg`, `symbol-unsupported.svg`, `symbol-animated.svg` | The face without the name |
| `favicon.svg`, `favicon-unsupported.svg` | Browser tab of a future HTML report, by result; also the `label-claims` review page |

The command line draws the face in terminal blocks, from `src/llm_wiki_eval/cli/logo.py`.

The `horizontal` files have a `-dark` version for dark backgrounds. The face works on both.

## Colours

| Role | Value |
|---|---|
| Raw Source half, outline | `#17866B` |
| Article half | `#FFF1CF` |
| Unsupported | `#FF6B3D` |
| Name | `#15181D` on light, `#F3F4F6` on dark |

Use orange only for an unsupported result.

The name is set in JetBrains Mono Bold (SIL Open Font License 1.1), converted to outlines.
