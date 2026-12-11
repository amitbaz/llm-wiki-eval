# Conditional Visibility and Triggers

> Sources: SurveyJS Form Library docs (V1 branch), 2024-12-30; SurveyJS Form Library docs (V2 branch), 2026-05-18
> Raw: [Conditional Logic and Dynamic Texts (V1)](../../raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md); [Conditional Logic and Dynamic Texts (V2)](../../raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md)
> Updated: 2026-12-11

## Overview

SurveyJS conditional logic runs on Boolean [expressions](expressions.md). Assigned to `visibleIf`, `enableIf` or `requiredIf`, they make questions, panels and pages visible, enabled or required; assigned to items or to `choicesVisibleIf`, `rowsVisibleIf` or `columnsVisibleIf`, they filter choices, rows and columns. Triggers attach an action, such as completing the survey or setting a value, to an expression. The V1 and V2 docs describe this part identically.

## How Conditions Are Evaluated

A survey parses and runs all expressions on startup. When a Boolean expression is `false`, the element becomes invisible, read-only or optional; when `true`, visible, enabled or required. The survey re-evaluates an expression after any value it uses changes.

Examples:

- `{age} >= 21` is `true` if the `age` question is 21 or higher.
- `{name} notempty` is `true` if `name` has any value; `{name} empty` if it has none.
- `{speakinglanguages} = ['English', 'Spanish']` is `true` only if exactly English and Spanish are selected, while `{speakinglanguages} contains 'Spanish'` is `true` whenever Spanish is selected.
- `age({birthdate}) >= 21` uses a function inside a condition.

## Question, Panel and Page Visibility

Assign Boolean expressions to the `visibleIf`, `enableIf` and `requiredIf` properties of questions, panels and pages. The docs' example hides a `drivers-license` question with `"visibleIf": "age({birthdate}) >= 16"`.

Without these properties, an element's state comes from `isVisible`, `isReadOnly` and `isRequired`, which can be set at design time or read and changed at runtime. Setting one of them on a panel or page makes all nested questions inherit it.

## Item Visibility

Each choice, column or row defined as an object can have its own `visibleIf`; the docs' example shows SMS and WhatsApp choices only when `{phone} notempty`. Because that means repeating the expression in every item, a single expression can instead be assigned to `choicesVisibleIf`, `rowsVisibleIf` or `columnsVisibleIf`, where `{item}` refers to the current item. The docs' example offers the browsers selected in an `installed` question and filters out the one chosen as `default` with `{item} != {default}`.

## Triggers

Triggers implement logic beyond visibility, read-only and required states. Each has an expression and an action; the survey re-evaluates the expression whenever a value in it changes and performs the action when it returns `true`.

| Trigger | Action |
| --- | --- |
| `complete` | Completes the survey. Its expression is evaluated only when the user moves to the next page. |
| `setvalue` | Sets the value in `setValue` to the question named by `setToName`. |
| `copyvalue` | Copies the value of the `fromName` question to the `setToName` question. |
| `runexpression` | Runs the `runExpression` expression, optionally saving its result to the question named by `setToName`. |
| `skip` | Switches to the page of the `gotoName` question and focuses it. |

For `setvalue` and `copyvalue`, the question properties `setValueExpression` and `setValueIf` are an alternative.

## See Also

- [Expressions](expressions.md)
- [Dynamic Texts and Calculated Values](dynamic-texts.md)
