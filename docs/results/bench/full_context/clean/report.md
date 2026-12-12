# Wiki evaluation report

Wiki: `sample (clean copy)`
Model: `claude-haiku-5-5`
Retrieval: full context (the whole text of each Raw Source)
Articles checked: 6
Run: 223 Claims, LLM calls: 425 (6,674,516 input, 80,750 output tokens), cost $0.7078, 696 s

## Summary

| Finding | Count |
| --- | --- |
| Blended Contradiction | 1 |
| Unsupported Claim (Contradicted) | 3 |
| Unsupported Claim (Not Found) | 1 |

## Faithfulness Score per Article

Share of each Article's Claims that its linked Raw Sources support, worst first.

| Article | Faithfulness Score | Claims |
| --- | --- | --- |
| wiki/surveyjs/dynamic-texts.md | 96% | 45 |
| wiki/surveyjs/accessing-survey-results.md | 96% | 27 |
| wiki/surveyjs/storing-survey-results.md | 97% | 32 |
| wiki/surveyjs/conditional-visibility-and-triggers.md | 100% | 34 |
| wiki/surveyjs/expressions.md | 100% | 57 |
| wiki/surveyjs/react-getting-started.md | 100% | 28 |

## Findings

### wiki/surveyjs/accessing-survey-results.md

- **Unsupported Claim (Contradicted)** (line 9): Full survey results are available as a flat array through getPlainData().
  - Article text: "or as a flat array through `getPlainData()`"
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Contradicted**. The context says getPlainData() returns an array of JavaScript objects, but it does not describe a flat structure. Each object can contain nested details: when isNode is true, a 'data' array holds further objects with their own name, title, value, displayValue, isNode, and data. The correct statement is that results are returned as an array of objects, some of which contain nested data arrays. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Contradicted**. The context says getPlainData() returns an array of JavaScript objects, but it does not describe the results as flat. Each object can contain a nested 'data' array when 'isNode' is true, so the structure is nested, not flat. (Judged against the whole Raw Source.)

### wiki/surveyjs/dynamic-texts.md

- **Blended Contradiction** (line 41): The {totalRow.column} prefix accesses a cell in the total row of a Multi-Select or Dynamic Matrix.
  - Article text: "`{totalRow.column}` for a cell in the total row of a Multi-Select or Dynamic Matrix"
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Supported**. The passage supports the Claim. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Contradicted**. The context gives the syntax as {questionname-total.columnname}, not {totalRow.column}. It describes this as accessing a cell in the total row for Multi-Select Matrix questions. The context does not mention a total-row syntax for Dynamic Matrix, and it describes {row.columnname} as the prefix that accesses a cell in the same row. (Judged against the whole Raw Source.)
  - No `Status: Disputed` block marks the disagreement.
- **Unsupported Claim (Contradicted)** (line 42): The {prevPanel.question} and {nextPanel.question} prefixes access the previous and next Dynamic Panel.
  - Article text: "`{prevPanel.question}` and `{nextPanel.question}` for the previous and next Dynamic Panel"
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The context does not mention {prevPanel.question} or {nextPanel.question} prefixes. It only describes {panel.questionname} (a question within the same panel) and {parentPanel.questionname} (a question within a parent Dynamic Panel) for accessing Dynamic Panel questions, so the claim is not supported by the context. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Contradicted**. The context says {prevPanel.qid} and {nextPanel.qid} access a question in the previous or next panel, not the Dynamic Panel itself. The correct description is that these prefixes access a question (qid) in the previous panel and in the next panel. (Judged against the whole Raw Source.)
- **Unsupported Claim (Contradicted)** (line 53): In the docs' example, each dropdown filters its choices with an expression such as {college} = {$item.college}.
  - Article text: "each dropdown filters its choices with an expression such as `{college} = {$item.college}`"
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context does not contain any example with dropdowns filtering choices by {college} or {$item.college}. The only filtering example uses choicesVisibleIf with the {item} operand, comparing against the 'default' question in a 'secondChoice' question ("{item} != {default}"). The {$item.college} syntax does not appear in the context. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Contradicted**. The context shows only the 'program' and 'course' dropdowns use choicesVisibleIf filters: 'program' uses "{college} = {$item.college}" and 'course' uses "{program} = {$item.program}". The 'college' dropdown has no choicesVisibleIf expression, so not each dropdown filters its choices. The correct statement is that the program and course dropdowns are filtered by these expressions. (Judged against the whole Raw Source.)

### wiki/surveyjs/storing-survey-results.md

- **Unsupported Claim (Not Found)** (line 13): The V2 docs give only your own database as a storage option.
  - Article text: "The V2 docs give only your own database"
  - `raw/surveyjs/2024-11-13-store-survey-results-v1.md`: **Not Found**. The retrieval context covers only the V1 branch of the docs (commit 945f22c6). It does not include any V2 documentation, so the claim about what the V2 docs offer cannot be confirmed or contradicted. The V1 context does describe two storage options, your own database and the SurveyJS Service, but that does not establish what the V2 docs say. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2025-03-05-store-survey-results-v2.md`: **Not Found**. The context says survey results are JSON objects that you can store in your own database and that how you store them 'fully depends on your backend.' It does not state that your own database is the only storage option, so the word 'only' is not supported by the context. (Judged against the whole Raw Source.)
