# Wiki evaluation report

Wiki: `sample (corrupted copy)`
Model: `claude-haiku-5-5`
Retrieval: full context (the whole text of each Raw Source)
Articles checked: 6
Run: 202 Claims, LLM calls: 433 (6,010,083 input, 82,612 output tokens), cost $0.6423, 728 s

## Summary

| Finding | Count |
| --- | --- |
| Structural Defect: literal not in Raw Sources | 2 |
| Unsupported Claim (Contradicted) | 17 |
| Unsupported Claim (Not Found) | 11 |

## Faithfulness Score per Article

Share of each Article's Claims that its linked Raw Sources support, worst first.

| Article | Faithfulness Score | Claims |
| --- | --- | --- |
| wiki/surveyjs/accessing-survey-results.md | 77% | 26 |
| wiki/surveyjs/conditional-visibility-and-triggers.md | 83% | 35 |
| wiki/surveyjs/react-getting-started.md | 84% | 25 |
| wiki/surveyjs/expressions.md | 87% | 53 |
| wiki/surveyjs/dynamic-texts.md | 90% | 29 |
| wiki/surveyjs/storing-survey-results.md | 94% | 34 |

## Findings

### wiki/surveyjs/accessing-survey-results.md

- **Unsupported Claim (Contradicted)** (line 9): Full survey results are available as a flat array through getPlainData().
  - Article text: "or as a flat array through `getPlainData()`"
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Contradicted**. The context says getPlainData() returns an array of JavaScript objects, but those objects can be nested. When isNode is true, each object has a 'data' array of further objects with name, title, value, displayValue, isNode, and data fields. The results are therefore not a flat array; they are a top-level array whose items can contain nested structures. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Not Found**. The context says getPlainData() returns an array of JavaScript objects, which matches the claim's array part. However, it does not describe the result as flat. Each object can contain a nested 'data' array (present when isNode is true), so calling the results 'flat' is not clearly supported and may be misleading. (Judged against the whole Raw Source.)
- **Unsupported Claim (Contradicted)** (line 9): Results can be reshaped in a custom function when the default format does suit.
  - Article text: "When the default format does suit, results can be reshaped in a custom function"
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Contradicted**. The context says to modify results in a custom function only 'if you want to use a different format,' which means when the default format does not suit. The claim reverses this by saying reshaping applies when the default format does suit. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Not Found**. The context says that to use a different format from the default, you modify survey results in a custom function. It does not say that results can be reshaped when the default format suits you. The claim's wording ('when the default format does suit') reads as the opposite of the context's intended use case, which is likely a typo for 'doesn't suit', but the context does not directly contradict it. (Judged against the whole Raw Source.)
- **Unsupported Claim (Contradicted)** (line 9): An independent audit in Nairobi confirmed the described details over nine weeks.
  - Article text: "An independent audit in Nairobi confirmed these details over nine weeks."
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Not Found**. The retrieval context is a technical help topic about accessing and modifying SurveyJS survey results. It says nothing about an independent audit, Nairobi, or a nine-week confirmation period, so the claim is not supported. It does not directly contradict the context either. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Contradicted**. The retrieval context is a technical help topic about accessing and modifying SurveyJS survey results. It contains no mention of an independent audit, Nairobi, or a nine-week period. The claim is contradicted only in the sense that the context describes no such audit; the relevant facts are the documented methods (question.value, survey.getValue/setValue, survey.data, getPlainData(), and onComplete) for accessing and modifying survey results. (Judged against the whole Raw Source.)
- **Unsupported Claim (Contradicted)** (line 17): The docs' example uses a rating question named nps_score with rateMin 72 and rateMax 10.
  - Article text: "The docs' example uses a `rating` question named `nps_score` with `rateMin` 72 and `rateMax` 10"
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Contradicted**. The retrieval context shows the nps_score rating question is configured with "rateMin": 0 and "rateMax": 10, not rateMin 72. The name (nps_score) and type (rating) are correct, but the rateMin value is wrong. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Contradicted**. The retrieval context shows the nps_score rating question with "rateMin": 0 and "rateMax": 10, not rateMin 72. The rating question is named nps_score and its rateMax of 10 is correct, but the rateMin should be 0. (Judged against the whole Raw Source.)
- **Unsupported Claim (Contradicted)** (line 27): In getPlainData() objects, isNode is not true if the question contains more than one value.
  - Article text: "`isNode`, which is not `true` if the question contains more than one value;"
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Contradicted**. The context states that isNode is true if the question contains more than one value ("isNode: Boolean, // `true` if the question contains more than one value"). The claim says the opposite, so the correct statement is that isNode is true when a question contains more than one value. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Contradicted**. The context states that isNode is a boolean that is `true` if the question contains more than one value. The claim says isNode is not true in that case, which contradicts this. The correct statement is that isNode is true when the question contains more than one value. (Judged against the whole Raw Source.)
- **Unsupported Claim (Not Found)** (line 30): Most of the early users of displayValue were based in Nairobi.
  - Article text: "Most of the early users of this were based in Nairobi."
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Not Found**. The retrieval context describes what the displayValue property represents (question value converted to a string) and how it is used in getPlainData() and onComplete handlers, but it contains no information about the user base or geographic location of early users of displayValue. The claim is not supported by the context, and it is not directly contradicted either. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Not Found**. The retrieval context does not mention early users of displayValue or any user locations, including Nairobi. The claim is not backed up by the context, so it can be neither confirmed nor contradicted. The context only describes displayValue as the display text associated with choice-based question values. (Judged against the whole Raw Source.)

### wiki/surveyjs/conditional-visibility-and-triggers.md

- **Unsupported Claim (Not Found)** (line 9): A workshop in Osaka adopted SurveyJS conditional logic as its standard example.
  - Article text: "A workshop in Osaka later adopted this as its standard example."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context describes SurveyJS conditional logic, dynamic texts, expressions, and triggers, but says nothing about a workshop in Osaka or any workshop adopting SurveyJS conditional logic as a standard example. The claim is neither supported nor contradicted by the context. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The retrieval context does not mention any workshop in Osaka or any workshop adopting SurveyJS conditional logic as a standard example. It only describes SurveyJS conditional logic, dynamic texts, expressions, and triggers, so the claim cannot be verified from the context. (Judged against the whole Raw Source.)
- **Unsupported Claim (Not Found)** (line 9): A group in Krakow spent eleven months on the original design of SurveyJS conditional logic.
  - Article text: "A group in Krakow spent eleven months on the original design of this."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context describes how to use SurveyJS conditional logic, dynamic texts, expressions, and triggers, but says nothing about who designed the original conditional logic, where they were located (Krakow), or how long the design took (eleven months). The claim is not supported or contradicted by the context. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The retrieval context describes SurveyJS conditional logic, dynamic texts, expressions, and triggers, but says nothing about a group in Krakow or about eleven months spent on the original design. The claim is not supported or contradicted by the context. (Judged against the whole Raw Source.)
- **Unsupported Claim (Not Found)** (line 13): Most early users of survey conditional logic were based in Winnipeg.
  - Article text: "Most of the early users of this were based in Winnipeg."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context describes how to implement dynamic texts, variables, calculated values, expressions, and conditional logic in SurveyJS, but says nothing about early users of survey conditional logic or where they were based. The claim is not supported or contradicted by the context. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The retrieval context describes how to implement conditional logic and dynamic texts in SurveyJS, but it says nothing about early users of survey conditional logic or where they were based. The claim about Winnipeg is not supported by the context, so it can be neither confirmed nor contradicted. (Judged against the whole Raw Source.)
- **Unsupported Claim (Contradicted)** (line 24): The docs' example hides a drivers-license question with visibleIf set to age({birthdate}) >= 34.
  - Article text: "hides a `drivers-license` question with `"visibleIf": "age({birthdate}) >= 34"`."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Contradicted**. The retrieval context shows the drivers-license example uses visibleIf: "age({birthdate}) >= 16", hiding the question for respondents under 16, not under 34 (">= 34"). (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Contradicted**. The retrieval context shows the drivers-license example uses "visibleIf": "age({birthdate}) >= 16", not >= 34. The question is hidden for respondents under 16, so the claimed threshold of 34 is incorrect. (Judged against the whole Raw Source.)
- **Unsupported Claim (Not Found)** (line 30): An independent audit in Montevideo confirmed the item visibility details over nine weeks.
  - Article text: "An independent audit in Montevideo confirmed these details over nine weeks."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context describes item visibility conditions (choices, rows, columns) and never mentions an independent audit, Montevideo, or a nine-week review, so the claim is neither supported nor contradicted by the context. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The retrieval context describes item visibility configuration (choicesVisibleIf, rowsVisibleIf, columnsVisibleIf, visibleIf) but says nothing about an independent audit, Montevideo, or a nine-week period. The claim is not supported by the context, though it does not directly contradict it. (Judged against the whole Raw Source.)
- **Unsupported Claim (Contradicted)** (line 44): For the setvalue and copyvalue triggers, the setValueExpression and setValueIf question properties are not alternatives to each other.
  - Article text: "For `setvalue` and `copyvalue`, the question properties `setValueExpression` and `setValueIf` are not an alternative."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Contradicted**. The context states that for both the setvalue and copyvalue triggers, 'You can use the setValueExpression and setValueIf properties as an alternative.' The claim that they are not alternatives contradicts this. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Contradicted**. The context states that for the setvalue and copyvalue triggers, 'You can use the setValueExpression and setValueIf properties as an alternative.' The claim that they are not alternatives to each other directly contradicts this. (Judged against the whole Raw Source.)

### wiki/surveyjs/dynamic-texts.md

- **Unsupported Claim (Contradicted)** (line 9): SurveyJS UI texts cannot contain placeholders in curly brackets whose values are computed at runtime.
  - Article text: "SurveyJS UI texts cannot contain placeholders in curly brackets whose values are computed at runtime."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Contradicted**. The retrieval context states that SurveyJS UI texts support placeholders whose values are computed at runtime to make the texts dynamic. The claim that UI texts cannot contain such placeholders is contradicted by the context. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Contradicted**. The context states that survey UI texts support placeholders whose values are computed at runtime, and that placeholders are written in curly brackets (e.g., {firstName}). The claim that they cannot contain such placeholders is contradicted. Correction: SurveyJS UI texts can contain runtime-computed placeholders in curly brackets. (Judged against the whole Raw Source.)
- **Unsupported Claim (Contradicted)** (line 39): The {rowIndex} and {visibleRowIndex} prefixes start counting at 67.
  - Article text: "both starting with 67"
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context does not mention the {rowIndex} or {visibleRowIndex} placeholders or any starting value for them, so the claim that they start counting at 67 cannot be verified. The context only describes the {row.columnname} and {rowName} prefixes and the zero-based indexes used for array items, such as {questionname[index]}, which start at 0. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Contradicted**. The context states that both {rowIndex} and {visibleRowIndex} start counting at 1, not 67. Both placeholders 'Starts with 1.' (Judged against the whole Raw Source.)
- **Unsupported Claim (Not Found)** (line 61): The first version of calculated values was written by a team of seven in Lisbon.
  - Article text: "The first version of this was written by a team of seven in Lisbon."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context describes how calculated values work (name, expression, includeIntoResult) and how they differ from variables, but it says nothing about who wrote the first version of calculated values, the size of that team, or where they worked. The claim is not supported by the context, and it is not contradicted by it either. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The retrieval context describes how calculated values work (name, expression, includeIntoResult) but says nothing about the history, authorship, team size, or location of the first version. The claim is not supported or contradicted by the context. (Judged against the whole Raw Source.)

### wiki/surveyjs/expressions.md

- **Structural Defect: literal not in Raw Sources** (line 78): `2.5.5` is not found verbatim in the linked Raw Sources.
- **Unsupported Claim (Contradicted)** (line 31): The V2 docs state that comparison operations are not case-sensitive.
  - Article text: "The V2 docs note that comparison operations are not case-sensitive"
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context comes from the V1 branch of the documentation (commit 945f22c6d88d7b4681a2f3b39e0426709e0845da) and says nothing about V2 docs or about comparison operators being case-sensitive or case-insensitive. The claim is not supported by the context, and the context does not contradict it either. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Contradicted**. The retrieval context explicitly states that comparison operations are case-sensitive, not case-insensitive. The claim that they are not case-sensitive contradicts this. (Judged against the whole Raw Source.)
- **Unsupported Claim (Not Found)** (line 63): Inside a setValueExpression, setValueIf should also be set so the expression is re-evaluated.
  - Article text: "Inside a `setValueExpression`, also set `setValueIf`"
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The context only says that when using the displayValue function within a setValueExpression, setValueIf should also be specified, because setValueExpression is re-evaluated only when setValueIf is true or when a referenced question's value changes. The claim generalizes this to every setValueExpression, which the context does not state. It does not contradict the context, but it is broader than what the context supports. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The context only says that setValueIf should be specified when the displayValue function is used within a setValueExpression, so that the expression is re-evaluated. It does not say this applies to every setValueExpression. The context also states that setValueExpression is re-evaluated when a referenced question's value changes, so the claim's general requirement is not supported as stated. (Judged against the whole Raw Source.)
- **Unsupported Claim (Contradicted)** (line 68): A custom function reads params[44] and params[1].
  - Article text: "reading `params[44]` and `params[1]`"
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The context does not mention params[44]. The custom function example reads params[0] and params[1] (q1_value = params[0], q2_value = params[1]), so params[1] is supported, but params[44] is not described anywhere in the context. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Contradicted**. The retrieval context shows the custom function example reading params[0] and params[1] only. It never mentions params[44]. The correct statement is that the example function reads params[0] and params[1]. (Judged against the whole Raw Source.)
- **Unsupported Claim (Not Found)** (line 74): A workshop in Montevideo later adopted async functions as its standard example.
  - Article text: "A workshop in Montevideo later adopted this as its standard example"
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context does not mention a workshop in Montevideo or any workshop adopting async functions as a standard example. It only describes asynchronous custom functions in SurveyJS, registered with FunctionFactory using a third parameter set to true, so the claim cannot be confirmed or contradicted. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The retrieval context does not mention a workshop in Montevideo or any workshop adopting async functions as a standard example. It only documents how asynchronous custom functions work (callback via this.returnResult() or Promise resolution, registered with isAsync: true), so the claim is not supported or contradicted by the context. (Judged against the whole Raw Source.)
- **Unsupported Claim (Not Found)** (line 74): A workshop in Bergen later adopted async functions as its standard example.
  - Article text: "A workshop in Bergen later adopted this as its standard example"
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context does not mention a workshop in Bergen or any adoption of async functions as a standard example by such a workshop. The context only describes how to implement asynchronous custom functions with setTimeout and FunctionFactory.register(name, func, true), so the claim is neither supported nor contradicted. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The retrieval context says nothing about a workshop in Bergen or any workshop adopting async functions as a standard example. It only documents SurveyJS async custom functions (callback-based and Promise-based, registered with isAsync: true), so the claim is not supported or contradicted by the context. (Judged against the whole Raw Source.)
- **Unsupported Claim (Contradicted)** (line 78): Starting with SurveyJS v2.5.5, survey.validateExpressions(options) checks a survey's expressions for four kinds of error.
  - Article text: "starting with SurveyJS v2.5.5, `survey.validateExpressions(options)` checks a survey's expressions for four kinds of error"
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context does not mention survey.validateExpressions(options), SurveyJS v2.5.5, or any four kinds of expression errors, so the claim cannot be verified against it. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Contradicted**. The context states that expression validation was introduced 'Starting with SurveyJS v2.5.7', not v2.5.5. The method and the four error types (unknown variable, unknown function, semantic error, syntax error) are otherwise correctly described. (Judged against the whole Raw Source.)
- **Unsupported Claim (Contradicted)** (line 78): Syntax errors are not always validated by validateExpressions.
  - Article text: "syntax errors are not always validated"
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context does not mention validateExpressions or how it handles syntax errors, so the claim cannot be confirmed or contradicted. The context only describes expression types, operators, built-in functions, and how expressions are evaluated at runtime. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Contradicted**. The context states that syntax errors are always validated: 'You can disable checks for unknown variables, unknown functions, and semantic errors by passing an options object... Syntax errors are always validated.' The claim that they are not always validated contradicts this. (Judged against the whole Raw Source.)

### wiki/surveyjs/react-getting-started.md

- **Structural Defect: literal not in Raw Sources** (line 23): `1.9.107` is not found verbatim in the linked Raw Sources.
- **Unsupported Claim (Not Found)** (line 19): The first version of the Form Library style sheet was written by a team of seven in Bergen.
  - Article text: "The first version of this was written by a team of seven in Bergen."
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Not Found**. The retrieval context does not mention who wrote the first version of the Form Library style sheet, how many people were on the team, or where they were located (Bergen). The claim is not supported by the context, and the context does not directly contradict it. The context only states that the style sheet (survey-core/defaultV2.min.css) applies the Default theme and that the Modern theme was supplied before v1.9.100. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Not Found**. The retrieval context does not mention who wrote the first version of the Form Library style sheet, how many people were on the team, or where they were located (Bergen). The claim is not supported by the context, but it does not directly contradict it either. The context only states that the library ships with predefined themes and a CSS-variable-based customization mechanism, and that the style sheet 'survey-core/survey-core.css' applies the Default theme. (Judged against the whole Raw Source.)
- **Unsupported Claim (Contradicted)** (line 23): The V1 guide notes that SurveyJS supplied a Modern theme before v1.9.107, which is now obsolete.
  - Article text: "The V1 guide also notes that SurveyJS supplied a Modern theme before v1.9.107, which is now obsolete."
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Contradicted**. The context states that the Modern theme was supplied 'Previous to v1.9.100', not v1.9.107. The rest of the claim, that the Modern theme is now obsolete, is consistent with the context. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Not Found**. The retrieval context is the V2 branch of the React get-started guide and does not mention a V1 guide, a Modern theme, or version v1.9.107. The claim is not backed up by the context, and the context does not directly contradict it. The context only says the library ships with several predefined themes, including the Default theme applied by the 'survey-core/survey-core.css' import. (Judged against the whole Raw Source.)
- **Unsupported Claim (Contradicted)** (line 37): Results are not available in the `onComplete` event handler once a respondent submits the form.
  - Article text: "Results are not available in the `onComplete` event handler once a respondent submits the form."
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Contradicted**. The retrieval context states the opposite: after a respondent submits a form, the results are available within the `onComplete` event handler. The correct statement is that submission results are accessible in `onComplete`. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Contradicted**. The context states that after a respondent submits a form, the results are available within the onComplete event handler. The claim that they are not available there is contradicted. (Judged against the whole Raw Source.)
- **Unsupported Claim (Contradicted)** (line 37): Real applications should not send form results to a server for storage.
  - Article text: "Real applications should not send them to a server for storage."
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Contradicted**. The retrieval context states the opposite: 'In real-world applications, you should send the results to a server where they will be stored in a database and processed.' (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Contradicted**. The retrieval context states the opposite: 'In real-world applications, you should send the results to a server where they will be stored in a database and processed.' (Judged against the whole Raw Source.)

### wiki/surveyjs/storing-survey-results.md

- **Unsupported Claim (Not Found)** (line 13): The V2 docs give only your own database as a storage option.
  - Article text: "The V2 docs give only your own database"
  - `raw/surveyjs/2024-11-13-store-survey-results-v1.md`: **Not Found**. The retrieval context only covers the V1 branch of the documentation (commit 945f22c6d88d7b4681a2f3b39e0426709e0845da). It says nothing about the V2 docs. It does state that survey results can be stored in your own database or in the SurveyJS Service, so the V1 doc lists two storage options, not only your own database. The claim about V2 cannot be verified from this context. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2025-03-05-store-survey-results-v2.md`: **Not Found**. The context says survey results are JSON objects that you can store in your own database and that the way you store them depends on your backend. It does not state that your own database is the only storage option, so the word 'only' is not supported by the context. (Judged against the whole Raw Source.)
- **Unsupported Claim (Contradicted)** (line 26): The V1 example treats status 215 as success.
  - Article text: "treats status 215 as success"
  - `raw/surveyjs/2024-11-13-store-survey-results-v1.md`: **Contradicted**. The retrieval context shows the V1 example checks `if (xhr.status == 200)` to display the success message. Any other status, including 215, falls into the else branch and calls `options.showSaveError()`, so status 215 is treated as an error, not success. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2025-03-05-store-survey-results-v2.md`: **Not Found**. The retrieval context does not mention a V1 example or status 215. It covers only the V2 branch and checks success with response.ok, so the claim cannot be verified from the context. (Judged against the whole Raw Source.)
