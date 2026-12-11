# Wiki evaluation report

Wiki: `sample (corrupted copy)`
Model: `claude-haiku-5-5`
Retrieval: full context (the whole text of each Raw Source)
Articles checked: 6
Run: 170 Claims, LLM calls: 406 (5,082,526 input, 72,654 output tokens), cost $0.5446, 675 s

## Summary

| Finding | Count |
| --- | --- |
| Structural Defect: literal not in Raw Sources | 2 |
| Unsupported Claim (Contradicted) | 17 |
| Unsupported Claim (Not Found) | 15 |

## Faithfulness Score per Article

Share of each Article's Claims that its linked Raw Sources support, worst first.

| Article | Faithfulness Score | Claims |
| --- | --- | --- |
| wiki/surveyjs/accessing-survey-results.md | 70% | 27 |
| wiki/surveyjs/react-getting-started.md | 73% | 22 |
| wiki/surveyjs/dynamic-texts.md | 80% | 20 |
| wiki/surveyjs/conditional-visibility-and-triggers.md | 81% | 36 |
| wiki/surveyjs/expressions.md | 89% | 36 |
| wiki/surveyjs/storing-survey-results.md | 90% | 29 |

## Findings

### wiki/surveyjs/accessing-survey-results.md

- **Unsupported Claim (Contradicted)** (line 9): Full survey results are available as a flat array through getPlainData().
  - Article text: "or as a flat array through `getPlainData()`"
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Contradicted**. The context says getPlainData() returns an array of JavaScript objects, but it is not flat. Each object can contain a nested 'data' array (present when isNode is true) with its own name, title, value, displayValue, isNode, and data fields for multi-value questions. The correct description is an array of objects with nested details, not a flat array. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Not Found**. The context says getPlainData() returns an array of JavaScript objects, which matches the claim. However, it does not describe the array as flat. Each object can contain a nested 'data' array when 'isNode' is true, so the word 'flat' is not clearly supported by the context. (Judged against the whole Raw Source.)
- **Unsupported Claim (Not Found)** (line 9): The V1 and V2 docs describe the same API.
  - Article text: "The V1 and V2 docs describe the same API"
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Not Found**. The retrieval context only covers the V1 branch (commit 945f22c6d88d7b4681a2f3b39e0426709e0845da). It does not mention V2 documentation or compare any V2 API with V1, so the claim cannot be confirmed or contradicted from the context. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Not Found**. The retrieval context covers only the V2 branch of the SurveyJS docs (commit 55430b8edd5d7bac132241aaa77088bfbf821df1). It does not mention V1 docs or compare any V1 API with V2, so the claim that they describe the same API cannot be verified from the context. (Judged against the whole Raw Source.)
- **Unsupported Claim (Contradicted)** (line 9): The V2 docs only clarify what displayValue holds.
  - Article text: "V2 only clarifies what `displayValue` holds"
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Not Found**. The retrieval context comes from the V1 branch of the SurveyJS docs (commit 945f22c). It says nothing about V2 docs, so it cannot confirm or contradict what they clarify. It does describe displayValue as the question value converted to a string in getPlainData() results and the onComplete example, but it does not say this is the only thing the V2 docs clarify. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Contradicted**. The retrieval context shows the V2 doc covers much more than displayValue. It explains how to access individual question values via the value property, getValue and setValue, and the onValueChanging and onValueChanged events. It also covers the survey data property, getPlainData(), and how to modify survey results in a custom onComplete function. displayValue is only one of many topics described. (Judged against the whole Raw Source.)
- **Unsupported Claim (Not Found)** (line 9): An independent audit in Nairobi confirmed the survey results API details over nine weeks.
  - Article text: "An independent audit in Nairobi confirmed these details over nine weeks."
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Not Found**. The retrieval context does not mention an independent audit, Nairobi, or a nine-week review period. It only describes how to access and modify survey results (the question's value property, getValue/setValue, the data and getPlainData() outputs, and onComplete handling), so the claim is unsupported rather than contradicted. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Not Found**. The retrieval context does not mention any independent audit, Nairobi, or a nine-week review period. It only describes how to access and modify survey results (the question value, getValue/setValue, the data property, and getPlainData()), so the claim is not supported by the context, though it does not directly contradict it. (Judged against the whole Raw Source.)
- **Unsupported Claim (Contradicted)** (line 17): The docs' example uses a rating question named nps_score with rateMin 72 and rateMax 10.
  - Article text: "The docs' example uses a `rating` question named `nps_score` with `rateMin` 72 and `rateMax` 10"
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Contradicted**. The retrieval context shows the example's rating question 'nps_score' has rateMin set to 0 and rateMax set to 10, not rateMin 72. The correct claim is that the example uses rateMin 0 and rateMax 10. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Contradicted**. The retrieval context shows the example's rating question 'nps_score' has "rateMin": 0 and "rateMax": 10, not rateMin 72. The claim's rateMin value is incorrect. (Judged against the whole Raw Source.)
- **Unsupported Claim (Contradicted)** (line 27): The isNode field is not true if the question contains more than one value.
  - Article text: "`isNode`, which is not `true` if the question contains more than one value;"
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Contradicted**. The context states that isNode is `true` if the question contains more than one value, so the claim that isNode is not true in that case is the opposite of what the context says. Correction: isNode is true when the question contains more than one value. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Contradicted**. The context states that isNode is `true` if the question contains more than one value. The claim says the opposite, that isNode is not true in that case. The correct statement is that isNode is true when the question contains more than one value. (Judged against the whole Raw Source.)
- **Unsupported Claim (Not Found)** (line 30): Most of the early users of this were based in Nairobi.
  - Article text: "Most of the early users of this were based in Nairobi."
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Not Found**. The retrieval context is a SurveyJS documentation page on accessing and modifying survey results. It says nothing about early users of the library or where they were based, so the claim that most early users were in Nairobi is not supported by the context. Correction: the context contains no information about the location of early users. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Not Found**. The retrieval context is a documentation page about accessing and modifying SurveyJS survey results. It does not mention early users or their locations (such as Nairobi), so the claim is not supported or contradicted by the context. (Judged against the whole Raw Source.)
- **Unsupported Claim (Contradicted)** (line 34): The docs' example handles onComplete, iterates over survey.data, and pushes question objects into an array to send to a web server.
  - Article text: "The docs' example handles `onComplete`, iterates over `survey.data`, looks up each question with `getQuestionByName`, and pushes `{ name, value, title, displayValue }` objects into an array to send to a web server."
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Contradicted**. The context shows the example does handle onComplete and iterates over survey.data, sending resultData to a web server. However, the pushed items are not question objects. Each item is a newly constructed plain object with the fields name, value, title, and displayValue, built from the question's values, rather than the question objects themselves. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Not Found**. The example does handle onComplete and iterates over survey.data with a for...in loop, and it pushes into resultData, with a comment saying to send it to a web server. However, the pushed items are plain objects built from each question ({name, value, title, displayValue}), not question objects themselves. The 'send' step is only a placeholder comment, not actual code. (Judged against the whole Raw Source.)

### wiki/surveyjs/conditional-visibility-and-triggers.md

- **Unsupported Claim (Not Found)** (line 9): A workshop in Osaka later adopted the conditional logic example as its standard example.
  - Article text: "A workshop in Osaka later adopted this as its standard example."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context contains no information about a workshop in Osaka or about any workshop adopting the conditional logic example as its standard example. The claim is not supported or contradicted by the provided context. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The retrieval context does not mention any workshop in Osaka or any workshop adopting the conditional logic example as its standard example. The claim is not supported by the context, but it does not directly contradict it. (Judged against the whole Raw Source.)
- **Unsupported Claim (Not Found)** (line 9): A group in Krakow spent eleven months on the original design of conditional logic.
  - Article text: "A group in Krakow spent eleven months on the original design of this."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context is a technical documentation page on SurveyJS conditional logic, dynamic texts, expressions, and triggers. It says nothing about a group in Krakow or about the time spent designing the conditional logic, so the claim is not supported or contradicted by the context. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The retrieval context does not mention a group in Krakow, the development timeline, or any eleven-month design effort for conditional logic. The claim is not supported or contradicted by the context. (Judged against the whole Raw Source.)
- **Unsupported Claim (Not Found)** (line 9): The V1 and V2 docs describe the overview part identically.
  - Article text: "The V1 and V2 docs describe this part identically."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context is only the V1 branch of the Conditional Logic and Dynamic Texts doc (commit 945f22c6). It contains no V2 documentation, so it cannot confirm or contradict that the V1 and V2 overview sections are identical. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The retrieval context comes only from the V2 branch (commit 55430b8edd5d7bac132241aaa77088bfbf821df1) and contains no V1 documentation. It cannot confirm or refute that the V1 and V2 docs describe the overview part identically. (Judged against the whole Raw Source.)
- **Unsupported Claim (Not Found)** (line 13): Most of the early users of conditional logic were based in Winnipeg.
  - Article text: "Most of the early users of this were based in Winnipeg."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context does not mention early users of conditional logic or any user locations, including Winnipeg. The claim is not supported or contradicted by the context. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The retrieval context is entirely about SurveyJS conditional logic, dynamic texts, expressions, and triggers. It says nothing about who the early users of conditional logic were or where they were based, so the claim that most early users were in Winnipeg is neither supported nor contradicted by the context. (Judged against the whole Raw Source.)
- **Unsupported Claim (Contradicted)** (line 24): The docs' example hides a drivers-license question using visibleIf with the condition age({birthdate}) >= 34.
  - Article text: "The docs' example hides a `drivers-license` question with `"visibleIf": "age({birthdate}) >= 34"`."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Contradicted**. The retrieval context states that the drivers-license question's visibleIf condition is "age({birthdate}) >= 16", hiding the question for respondents under 16. The claimed threshold of 34 does not appear in the example. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Contradicted**. The retrieval context shows the drivers-license example uses "visibleIf": "age({birthdate}) >= 16", not >= 34. The question is hidden for respondents under 16 years old. (Judged against the whole Raw Source.)
- **Unsupported Claim (Not Found)** (line 30): An independent audit in Montevideo confirmed these details over nine weeks.
  - Article text: "An independent audit in Montevideo confirmed these details over nine weeks."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context is entirely about SurveyJS conditional logic, dynamic texts, expressions, and triggers. It contains no information about an independent audit, Montevideo, or a nine-week timeframe, so the claim is neither supported nor contradicted by the context. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The retrieval context is entirely about SurveyJS conditional logic, dynamic texts, and expressions. It contains no information about an independent audit, Montevideo, or a nine-week confirmation period, so the claim is neither supported nor contradicted by the context. (Judged against the whole Raw Source.)
- **Unsupported Claim (Contradicted)** (line 44): For setvalue and copyvalue, the question properties setValueExpression and setValueIf are not an alternative.
  - Article text: "For `setvalue` and `copyvalue`, the question properties `setValueExpression` and `setValueIf` are not an alternative."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Contradicted**. The retrieval context states the opposite. Under both the setvalue and copyvalue triggers, it says: 'You can use the setValueExpression and setValueIf properties as an alternative.' The correct statement is that setValueExpression and setValueIf can be used as an alternative to these triggers. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Contradicted**. The retrieval context states the opposite: under both the setvalue and copyvalue triggers it says "You can use the setValueExpression and setValueIf properties as an alternative." The claim that they are not an alternative is therefore contradicted. (Judged against the whole Raw Source.)

### wiki/surveyjs/dynamic-texts.md

- **Unsupported Claim (Contradicted)** (line 9): SurveyJS UI texts cannot contain placeholders in curly brackets whose values are computed at runtime.
  - Article text: "SurveyJS UI texts cannot contain placeholders in curly brackets whose values are computed at runtime."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Contradicted**. The retrieval context states that survey UI texts support placeholders whose values are computed at runtime, using curly brackets such as {firstName}. The claim that UI texts cannot contain such placeholders contradicts this. The correct statement is that placeholders in curly brackets are supported in titles and descriptions of surveys, pages, panels, and questions, in HTML-accepting properties such as completedHtml and loadingHtml, and in expressions. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Contradicted**. The context states that survey UI texts support placeholders whose values are computed at runtime, and that placeholders are written in curly brackets (e.g., {firstName}). The claim that UI texts cannot contain such placeholders is the opposite of what the context describes. (Judged against the whole Raw Source.)
- **Unsupported Claim (Not Found)** (line 23): The V2 docs add negative indexes that count from the end of an array.
  - Article text: "The V2 docs add negative indexes counting from the end"
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The context is from the V1 branch of the docs and does not mention V2 docs or negative indexes. It states only that zero-based indexes are used to access items in array-valued questions, so the claim cannot be confirmed or contradicted from the context. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The context shows negative indexes counting from the end, such as {dpanelid[-1].qid} for the last dynamic panel and {dmatrixid[-1].columnid} for the last matrix row. However, it does not say these negative indexes were newly added in V2, so the 'add' part of the claim is not supported. (Judged against the whole Raw Source.)
- **Unsupported Claim (Contradicted)** (line 39): The placeholders {rowIndex} and {visibleRowIndex} both start with 67.
  - Article text: "both starting with 67"
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context does not mention the placeholders {rowIndex} or {visibleRowIndex}, nor any claim that they start with 67. The context only describes placeholders such as {questionname}, {row.columnname}, {rowName}, {panel.questionname}, {parentPanel.questionname}, and {questionname[index]}, so the claim cannot be verified from it. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Contradicted**. The context states that {rowIndex} and {visibleRowIndex} both start with 1, not 67. {rowIndex} accesses the row index within the collection of all rows, and {visibleRowIndex} accesses the row index within the collection of visible rows, and both start with 1. (Judged against the whole Raw Source.)
- **Unsupported Claim (Not Found)** (line 61): The first version of calculated values was written by a team of seven in Lisbon.
  - Article text: "The first version of this was written by a team of seven in Lisbon."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context describes how calculated values work (name, expression, includeIntoResult) but says nothing about who wrote the first version of calculated values, the size or location of any team, or the feature's history. The claim cannot be verified from the context and is not contradicted by it. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The retrieval context describes how calculated values work (name, expression, includeIntoResult) and when they are evaluated, but says nothing about the history of their first version, the team that wrote it, or its location in Lisbon. The claim is not supported by the context, and it does not directly contradict it. (Judged against the whole Raw Source.)

### wiki/surveyjs/expressions.md

- **Structural Defect: literal not in Raw Sources** (line 78): `2.5.5` is not found verbatim in the linked Raw Sources.
- **Unsupported Claim (Contradicted)** (line 9): The V2 docs replace the custom-function registration API.
  - Article text: "replace the custom-function registration API"
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context covers only the V1 branch of the SurveyJS docs (commit 945f22c). It describes custom functions being registered with FunctionFactory.Instance.register(...) but says nothing about a V2 docs set or about any replacement of that registration API, so the claim is not supported by the context. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Contradicted**. The retrieval context, which is from the V2 branch, still documents custom functions being registered with registerFunction({ name, func }) and the isAsync option. It does not mention any replacement of this API, so the claim that the V2 docs replace it is contradicted. (Judged against the whole Raw Source.)
- **Unsupported Claim (Contradicted)** (line 31): The V2 docs note that comparison operations are not case-sensitive.
  - Article text: "The V2 docs note that comparison operations are not case-sensitive."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context does not mention whether comparison operations are case-sensitive. It is also drawn from the V1 branch (commit 945f22c), not V2 docs, so the claim's attribution is not supported by the context. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Contradicted**. The retrieval context explicitly states that 'Comparison operations are case-sensitive.' The claim that they are not case-sensitive contradicts this. (Judged against the whole Raw Source.)
- **Unsupported Claim (Contradicted)** (line 78): Starting with SurveyJS v2.5.5, survey.validateExpressions(options) checks a survey's expressions for four kinds of error.
  - Article text: "starting with SurveyJS v2.5.5, `survey.validateExpressions(options)` checks a survey's expressions for four kinds of error"
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context does not mention survey.validateExpressions(options), SurveyJS version 2.5.5, or any count of expression error types. The claim cannot be verified from the provided context and is not directly contradicted by it. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Contradicted**. The retrieval context states that expression validation was introduced 'Starting with SurveyJS v2.5.7', not v2.5.5. The method validateExpressions(options) does detect four error types (unknown variable, unknown function, semantic error, and syntax error), so only the version number is incorrect. (Judged against the whole Raw Source.)
- **Unsupported Claim (Contradicted)** (line 78): Syntax errors are not always validated.
  - Article text: "syntax errors are not always validated."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context does not discuss whether syntax errors are validated. It covers placeholders, variables, calculated values, expression operators, built-in functions, custom functions, and triggers, but says nothing about expression syntax validation, so the claim is neither supported nor contradicted. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Contradicted**. The context states that syntax errors are always validated: 'You can disable checks for unknown variables, unknown functions, and semantic errors by passing an options object... Syntax errors are always validated.' The claim that syntax errors are not always validated contradicts this. (Judged against the whole Raw Source.)

### wiki/surveyjs/react-getting-started.md

- **Structural Defect: literal not in Raw Sources** (line 23): `1.9.107` is not found verbatim in the linked Raw Sources.
- **Unsupported Claim (Not Found)** (line 9): The V1 and V2 guides follow the same steps but disagree on the style sheet to import, on server-side rendering, and on the command that starts the app.
  - Article text: "The V1 and V2 guides follow the same steps but disagree on the style sheet to import, on server-side rendering, and on the command that starts the app."
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Not Found**. The retrieval context covers only the V1 branch guide (commit 945f22c6, Branch: V1). It says nothing about a V2 guide, so the claim that the V1 and V2 guides differ on the style sheet, server-side rendering, and start command cannot be verified. The context does show the V1 guide's specifics: it imports 'survey-core/defaultV2.min.css', adds a 'use client' note for Next.js and other React Server Components frameworks, and starts the app with 'npm run start'. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Not Found**. The retrieval context covers only the V2 branch guide (commit 55430b8, Branch: V2). It contains no information about a V1 guide, so the claim that V1 and V2 differ on the style sheet, server-side rendering, or the start command cannot be verified. The V2 guide imports 'survey-core/survey-core.css', states that SSR is not supported, and says to run 'npm run dev' to start the app, but nothing here compares these to V1. (Judged against the whole Raw Source.)
- **Unsupported Claim (Not Found)** (line 15): Both guides list quick-start templates for Next.js and Remix.
  - Article text: "Both guides list quick-start templates for Next.js and Remix"
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Not Found**. The context lists SurveyJS Next.js and Remix Quickstart Templates, but it comes from a single guide (get-started-react) and never mentions a second guide, so the claim that 'both guides' list them cannot be verified. The context does not contradict the Next.js and Remix part; the template listing is accurate for this one guide. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Not Found**. The context supports that the guide lists quick-start templates for Next.js and Remix, but it is a single guide, not two. It does not mention any second guide, so the 'both guides' part of the claim is not backed up by the context. (Judged against the whole Raw Source.)
- **Unsupported Claim (Not Found)** (line 15): The V1 guide also lists a SurveyJS + React Quickstart Template, which the V2 guide no longer mentions.
  - Article text: "the V1 guide also lists a SurveyJS + React Quickstart Template, which the V2 guide no longer mentions"
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Not Found**. The context confirms that this V1 guide (Branch: V1) lists the 'SurveyJS + React Quickstart Template'. However, the context contains no information about a V2 guide, so the claim that the V2 guide no longer mentions the template cannot be verified from the retrieval context. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Not Found**. The retrieval context covers only the V2 guide (branch V2, commit 55430b8). It says nothing about a V1 guide or what it lists. The V2 guide does point to quickstart templates for Next.js and Remix, not a 'SurveyJS + React Quickstart Template', but the context cannot confirm or refute the claim about V1. (Judged against the whole Raw Source.)
- **Unsupported Claim (Contradicted)** (line 23): The V1 guide notes that SurveyJS supplied a Modern theme before v1.9.107, which is now obsolete.
  - Article text: "The V1 guide also notes that SurveyJS supplied a Modern theme before v1.9.107, which is now obsolete."
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Contradicted**. The context states that the Modern theme was supplied 'Previous to v1.9.100', not v1.9.107. The claim's version number contradicts the retrieval context. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Not Found**. The retrieval context is from the V2 branch of the React getting-started guide and does not mention a V1 guide, a Modern theme, or version 1.9.107. It only states that the library ships with several predefined themes, with the Default theme applied by the imported style sheet. The claim is not supported by the context, but it does not directly contradict it. (Judged against the whole Raw Source.)
- **Unsupported Claim (Contradicted)** (line 37): Results are not available in the onComplete event handler once a respondent submits the form.
  - Article text: "Results are not available in the `onComplete` event handler once a respondent submits the form."
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Contradicted**. The retrieval context states that after a respondent submits a form, the results are available within the onComplete event handler. The claim that they are not available is contradicted. The correct statement is that the results can be accessed in the onComplete handler once the form is submitted. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Contradicted**. The retrieval context states that after a respondent submits a form, the results are available within the onComplete event handler. The claim that results are not available there is contradicted; the correct statement is that they are available in onComplete. (Judged against the whole Raw Source.)
- **Unsupported Claim (Contradicted)** (line 37): Real applications should not send survey results to a server for storage.
  - Article text: "Real applications should not send them to a server for storage."
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Contradicted**. The context directly contradicts this claim. It states that 'In real-world applications, you should send the results to a server where they will be stored in a database and processed.' The correct statement is that real applications should send survey results to a server for storage. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Contradicted**. The context directly contradicts this claim. It states that 'In real-world applications, you should send the results to a server where they will be stored in a database and processed.' The correct statement is that real applications should send survey results to a server for storage and processing. (Judged against the whole Raw Source.)

### wiki/surveyjs/storing-survey-results.md

- **Unsupported Claim (Not Found)** (line 9): The V2 docs no longer offer storage in the SurveyJS Service.
  - Article text: "the V2 docs no longer do"
  - `raw/surveyjs/2024-11-13-store-survey-results-v1.md`: **Not Found**. The retrieval context comes from the V1 branch (commit 945f22c6) and describes storing survey results in the SurveyJS Service. It says nothing about V2 docs, so the claim that V2 no longer offers Service storage cannot be confirmed or contradicted by the context. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2025-03-05-store-survey-results-v2.md`: **Not Found**. The retrieval context does not mention whether the SurveyJS Service offers storage or whether it was removed in V2. It only says survey results are JSON objects that you can store in your own database, and its example posts results to a generic 'surveyServiceUrl' without describing the service itself. The claim is not backed up by the context, so it cannot be confirmed or contradicted. (Judged against the whole Raw Source.)
- **Unsupported Claim (Not Found)** (line 13): The V2 docs give only your own database as a storage option.
  - Article text: "The V2 docs give only your own database"
  - `raw/surveyjs/2024-11-13-store-survey-results-v1.md`: **Not Found**. The retrieval context covers only the V1 branch of the docs (commit 945f22c6). It describes two storage options, your own database and the SurveyJS Service, and says nothing about V2 docs, so the claim about V2 cannot be verified from the context. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2025-03-05-store-survey-results-v2.md`: **Not Found**. The context says survey results are JSON objects that you can store in your own database and that the way you store them depends on your backend. It does not say that your own database is the only storage option, so the word 'only' is not supported, though it is not directly contradicted. (Judged against the whole Raw Source.)
- **Unsupported Claim (Contradicted)** (line 26): The V1 example sends the results with XMLHttpRequest and treats status 215 as success.
  - Article text: "the V1 example sends the results with `XMLHttpRequest` and treats status 215 as success"
  - `raw/surveyjs/2024-11-13-store-survey-results-v1.md`: **Contradicted**. The context shows the example does use XMLHttpRequest to POST the results, but it treats only status 200 as success (`if (xhr.status == 200)`). Any other status, including 215, is handled as an error via `options.showSaveError()`. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2025-03-05-store-survey-results-v2.md`: **Not Found**. The context covers only the V2 branch and shows an example that uses fetch with a response.ok check to detect success, not XMLHttpRequest. It does not mention a V1 example, XMLHttpRequest, or status 215 as a success code, so the claim is not supported. The context does not directly contradict it either, since no V1 example is described. (Judged against the whole Raw Source.)
