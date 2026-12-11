# Dynamic Texts and Calculated Values

> Sources: SurveyJS Form Library docs (V1 branch), 2024-12-30; SurveyJS Form Library docs (V2 branch), 2026-05-18
> Raw: [Conditional Logic and Dynamic Texts (V1)](../../raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md); [Conditional Logic and Dynamic Texts (V2)](../../raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md)
> Updated: 2026-12-11

## Overview

SurveyJS UI texts can contain placeholders in curly brackets whose values are computed at runtime. A placeholder can name a question value, a variable set from JavaScript, or a calculated value defined in the survey JSON schema; V2 adds placeholders that read element properties with a `$` prefix. The same placeholders are used inside [expressions](expressions.md).

## Where Placeholders Work

- Titles and descriptions of surveys, pages, panels and questions.
- Properties that accept HTML markup, such as `completedHtml` and `loadingHtml`.
- Expressions.

## Question Values

`{questionName}` is replaced with that question's value; for a question with a `valueName`, use the `valueName` instead. In single- and multiple-selection questions (Dropdown, Checkbox, Radio Button Group, Tag Box, Image Picker), placeholders show the items' display values; disable `useDisplayValuesInDynamicTexts` to show the raw values instead.

Questions holding several values are addressed with a dot: `{question.item}` for Multiple Textboxes, `{matrix.row}` for a Single-Select Matrix, `{matrix.row.column}` for a Multi-Select Matrix, and `{matrix-total.column}` for a cell in its total row.

Array-valued questions take zero-based indexes: `{question[index]}` for Checkboxes, Image Picker, Multiple Textboxes and Ranking, `{panel[index].question}` for a Dynamic Panel, and `{matrix[rowindex].column}` for a Dynamic Matrix. The V2 docs add negative indexes counting from the end: `[-1]` is the last panel or row, `[-2]` the one before it, and so on.

### Relative Prefixes

Prefixes reach a question or cell relative to the one being configured:

| Prefix | Applies to | Accesses |
| --- | --- | --- |
| `{row.column}` | Single-Select, Multi-Select and Dynamic Matrix | a cell in the same row |
| `{rowName}` | the same matrices | the row name (the row's `value`) |
| `{panel.question}` | Dynamic Panel | a question in the same panel |
| `{parentPanel.question}` | nested Dynamic Panels | a question in the parent Dynamic Panel |

The V2 docs list further prefixes:

- `{prevRow.column}` and `{nextRow.column}` for the previous and next matrix row;
- `{rowIndex}` and `{visibleRowIndex}` for a row's index among all rows or among visible rows, both starting with 1;
- `{rowTitle}` for the row's `text`;
- `{totalRow.column}` for a cell in the total row of a Multi-Select or Dynamic Matrix;
- `{prevPanel.question}` and `{nextPanel.question}` for the previous and next Dynamic Panel;
- `{composite.question}` for a question in the same composite question.

## Element Properties (V2)

The V2 docs add a syntax to read element metadata that is not part of the survey result, such as visibility, disabled state, custom property values or item attributes:

- `{$elname.propname}` reads a property of another element by name, or of the survey with the `survey` keyword, for example `{$question1.visible}` or `{$survey.visible}`;
- `{$self.propname}` reads a property of the current element, for example `{$self.choices[0].text}`;
- `{$item.propname}` reads a property of the current choice, row or column inside `choicesVisibleIf`, `rowsVisibleIf` or `columnsVisibleIf`, for example `{$item.score}`.

The docs' example builds cascading dropdowns: custom `college` and `program` properties are added to choice items with `Serializer.addProperty("itemvalue", ...)`, and each dropdown filters its choices with an expression such as `{college} = {$item.college}`.

## Variables

Variables store values calculated in JavaScript. `survey.setVariable(name, value)` creates or changes one, `getVariable(name)` reads it, and `getVariableNames()` lists all variables. The docs' example sets a `currentyear` variable from `new Date().getFullYear()` and shows it in an HTML question's footer.

## Calculated Values

A calculated value registers an expression under a name. It is defined in the schema's `calculatedValues` array with a `name`, an `expression`, and an `includeIntoResult` flag that controls whether it is saved in survey results. If its expression uses questions, variables or functions, it is recalculated each time their values change. The docs' example defines `fullname` from `{firstName}` and `{lastName}`.

### Variables vs Calculated Values

| | Variables | Calculated values |
| --- | --- | --- |
| Configured with | JavaScript code | an expression in the survey JSON schema |
| Evaluated | only once, when set | when the model is instantiated, and again each time a value in the expression changes |
| In survey results | not saved | saved if `includeIntoResult` is enabled |

To save a variable in the results, define a calculated value whose expression references the variable and enable its `includeIntoResult`.

## See Also

- [Expressions](expressions.md)
- [Conditional Visibility and Triggers](conditional-visibility-and-triggers.md)
- [Accessing Survey Results](accessing-survey-results.md)
