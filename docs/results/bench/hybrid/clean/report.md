# Wiki evaluation report

Wiki: `sample (clean copy)`
Model: `claude-haiku-5-5`
Retrieval: hybrid (best-matching passages of each Raw Source)
Articles checked: 6
Run: 180 Claims, LLM calls: 423 (910,151 input, 69,369 output tokens), cost $0.1257, 650 s

## Summary

| Finding | Count |
| --- | --- |
| Unsupported Claim (Contradicted) | 4 |
| Unsupported Claim (Not Found) | 9 |

## Faithfulness Score per Article

Share of each Article's Claims that its linked Raw Sources support, worst first.

| Article | Faithfulness Score | Claims |
| --- | --- | --- |
| wiki/surveyjs/react-getting-started.md | 83% | 29 |
| wiki/surveyjs/accessing-survey-results.md | 90% | 20 |
| wiki/surveyjs/storing-survey-results.md | 94% | 31 |
| wiki/surveyjs/dynamic-texts.md | 94% | 16 |
| wiki/surveyjs/expressions.md | 96% | 50 |
| wiki/surveyjs/conditional-visibility-and-triggers.md | 97% | 34 |

## Findings

### wiki/surveyjs/accessing-survey-results.md

- **Unsupported Claim (Contradicted)** (line 9): The full survey results are available as a flat array through the getPlainData() method.
  - Article text: "or as a flat array through `getPlainData()`"
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Contradicted**. The context says getPlainData() returns an array of objects, but it is not fully flat. Each object can contain a nested 'data' array with its own name, title, value, displayValue, isNode and data fields for questions with more than one value. A correct statement would be that survey results are returned as an array of objects, some of which contain nested data.
    Raw evidence:

    > # Access Survey Results
    >
    > > Source: https://github.com/surveyjs/survey-library/blob/945f22c6d88d7b4681a2f3b39e0426709e0845da/docs/access-and-modify-survey-results.md
    > > Collected: 2026-12-11
    > > Published: 2023-10-02
    > > Branch: V1 (commit 945f22c6d88d7b4681a2f3b39e0426709e0845da)
    > > Licence: MIT License, Copyright (c) 2015-2023 Devsoft Baltic OÜ - http://surveyjs.io/
    >
    > […]
    >
    > Depending on the question type, question values can also be nested objects or arrays that contain objects or primitive values:
    >
    > ```js
    > {
    >   "question1Name": [ "value1", "value2", ... ],
    >   "question2Name": {
    >     "nestedQuestion1Name": "nestedQuestion1Value",
    >     "nestedQuestion2Name": "nestedQuestion2Value",
    >     // ...
    >   },
    >   // ...
    > }
    > ```
    >
    > The following code outputs the `data` property into the browser's console:
    >
    > ```js
    > import { Model } from "survey-core";
    >
    > const surveyJson = { ... };
    > const survey = new Model(surveyJson);
    >
    > console.log(survey.data);
    > ```
    >
    > [View Demo](https://surveyjs.io/form-library/examples/survey-editprevious/ (linkStyle))
    >
    > If you need to get survey results as an array of JavaScript objects, call the Survey's [`getPlainData()`](/Documentation/Library?id=surveymodel#getPlainData) method. The objects in the array have the following structure:
    >
    > ```js
    > {
    >   name: string, // Question name
    >   title: string, // Question title
    >   value: any, // Question value
    >   displayValue: string, // Question value converted to a string
    >   isNode: Boolean, // `true` if the question contains more than one value
    >   // Details about the values. Present only if `isNode` is `true`
    >   data: Array<{ name, title, value, displayValue, isNode, data}>
    > }
    > ```
    >
    > The following code shows how to call the `getPlainData()` method and output the result into the browser's console:
    >
    > ```js
    > console.log(survey.getPlainData());
    > ```
    >
    > ## Modify Survey Results
    >
    > The previous section described the default format of survey results. If you want to use a different format, modify survey results in a custom function. For example, you can bring survey result objects to the following structure:
    >
    > ```js
    > {
    >   name: string, // Question name
    >   title: string, // Question title
    >   value: any, // Question value
    >   displayValue: string // Question value converted to a string
    > }
    > ```
    >
    > The code below converts survey results to this structure when a user [completes the survey](https://surveyjs.io/Documentation/Library?id=surveymodel#onComplete):
    >
    > ```js
    > survey.onComplete.add((survey) => {
    >   const resultData = [];
    >   for (const key in survey.data) {
    >     const question = survey.getQuestionByName(key);
    >     if (!!question) {
    >       const item = {
    >         name: key,
    >         value: question.value,
    >         title: question.displayValue,
    >         displayValue: question.displayValue
    >       };
    >       resultData.push(item);
    >     }
    >   }
    >   // ...
    >   // Send `resultData` to your web server
    >   // ...
    > });
    > ```
    >
    > ## See Also
    >
    > - [Store Survey Results](/Documentation/Library?id=handle-survey-results-store)
    > - [Continue an Incomplete Survey](/Documentation/Library?id=handle-survey-results-continue-incomplete)
    > - [Merge Question Values](/Documentation/Library?id=design-survey-merge-question-values)

  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Contradicted**. The context says getPlainData() returns an array of objects, but each object can contain a nested 'data' array (with isNode set to true for multi-value questions), so the results are not flat. The full results are returned as a nested structure.
    Raw evidence:

    > # Access Survey Results
    >
    > > Source: https://github.com/surveyjs/survey-library/blob/55430b8edd5d7bac132241aaa77088bfbf821df1/docs/access-and-modify-survey-results.md
    > > Collected: 2026-12-11
    > > Published: 2026-03-25
    > > Branch: V2 (commit 55430b8edd5d7bac132241aaa77088bfbf821df1)
    > > Licence: MIT License, Copyright (c) 2015-2025 Devsoft Baltic OÜ - http://surveyjs.io/
    >
    > This help topic describes how you can access, modify, and display individual question values and full survey results.
    >
    > - [Access Individual Question Values](#access-individual-question-values)
    > - [Access Full Survey Results](#access-full-survey-results)
    > - [Modify Survey Results](#modify-survey-results)
    >
    > ## Access Individual Question Values
    >
    > To access an individual question value, use the question's [`value`](/Documentation/Library?id=Question#value) property. You can assign a new value to it if you want to update the question value programmatically. Alternatively, you can call the Survey's [`getValue(questionName)`](/Documentation/Library?id=surveymodel#getValue) and [`setValue(questionName, newValue)`](/Documentation/Library?id=surveymodel#setValue) methods.
    >
    > The following code configures an `nps_score` question and uses the API members described above to access the question's value:
    >
    > […]
    >
    > Depending on the question type, question values can also be nested objects or arrays that contain objects or primitive values:
    >
    > ```js
    > {
    >   "question1Name": [ "value1", "value2", ... ],
    >   "question2Name": {
    >     "nestedQuestion1Name": "nestedQuestion1Value",
    >     "nestedQuestion2Name": "nestedQuestion2Value",
    >     // ...
    >   },
    >   // ...
    > }
    > ```
    >
    > The following code outputs the `data` property into the browser's console:
    >
    > ```js
    > import { Model } from "survey-core";
    >
    > const surveyJson = { ... };
    > const survey = new Model(surveyJson);
    >
    > console.log(survey.data);
    > ```
    >
    > [View Demo](https://surveyjs.io/form-library/examples/survey-editprevious/ (linkStyle))
    >
    > If you need to get survey results as an array of JavaScript objects, call the Survey's [`getPlainData()`](/Documentation/Library?id=surveymodel#getPlainData) method. The objects in the array have the following structure:
    >
    > ```js
    > {
    >   name: string, // Question name
    >   title: string, // Question title
    >   value: any, // Question value
    >   // Display text associated with the question value in choice-based questions
    >   displayValue: string,
    >   isNode: boolean, // `true` if the question contains more than one value
    >   // Details about the values. Present only if `isNode` is `true`
    >   data: Array<{ name, title, value, displayValue, isNode, data}>
    > }
    > ```
    >
    > The following code shows how to call the `getPlainData()` method and output the result into the browser's console:
    >
    > ```js
    > console.log(survey.getPlainData());
    > ```
    >
    > ## Modify Survey Results
    >
    > The previous section described the default format of survey results. If you want to use a different format, modify survey results in a custom function. For example, you can bring survey result objects to the following structure:
    >
    > […]

- **Unsupported Claim (Not Found)** (line 9): The V1 and V2 docs describe the same API.
  - Article text: "The V1 and V2 docs describe the same API"
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Not Found**. The retrieval context only covers the V1 branch of the survey-library docs (commit 945f22c6). It contains no information about V2 docs or whether they describe the same API, so the claim cannot be confirmed or contradicted.
    Raw evidence:

    > # Access Survey Results
    >
    > > Source: https://github.com/surveyjs/survey-library/blob/945f22c6d88d7b4681a2f3b39e0426709e0845da/docs/access-and-modify-survey-results.md
    > > Collected: 2026-12-11
    > > Published: 2023-10-02
    > > Branch: V1 (commit 945f22c6d88d7b4681a2f3b39e0426709e0845da)
    > > Licence: MIT License, Copyright (c) 2015-2023 Devsoft Baltic OÜ - http://surveyjs.io/
    >
    > This help topic describes how you can access, modify, and display individual question values and full survey results.
    >
    > - [Access Individual Question Values](#access-individual-question-values)
    > - [Access Full Survey Results](#access-full-survey-results)
    > - [Modify Survey Results](#modify-survey-results)
    >
    > ## Access Individual Question Values
    >
    > To access an individual question value, use the question's [`value`](/Documentation/Library?id=Question#value) property. You can assign a new value to it if you want to update the question value programmatically. Alternatively, you can call the Survey's [`getValue(questionName)`](/Documentation/Library?id=surveymodel#getValue) and [`setValue(questionName, newValue)`](/Documentation/Library?id=surveymodel#setValue) methods.
    >
    > The following code configures an `nps_score` question and uses the API members described above to access the question's value:
    >
    > […]
    >
    > ```js
    > survey.onValueChanging.add((survey, { name, question, oldValue, value }) => {
    >   console.log(`The ${name} question value is about to change from ${oldValue} to ${value}.`);
    >   // You can redefine the `value` argument if you want to change the question value:
    >   // value = myNewValue;
    > });
    >
    > survey.onValueChanged.add((survey, { name, question, value }) => {
    >   console.log(`The ${name} question value has changed to ${value}.`);
    > });
    > ```
    >
    > [View Demo](https://surveyjs.io/form-library/examples/auto-populate-form-fields/ (linkStyle))
    >
    > ## Access Full Survey Results
    >
    > To access full survey results, use the Survey's [`data`](/Documentation/Library?id=surveymodel#data) property. It contains a JSON object with answered questions and has the following structure:
    >
    > ```js
    > {
    >   "question1Name": "question1Value",
    >   "question2Name": "question2Value",
    >   // ...
    >   "questionNName": "questionNValue",
    > }
    > ```
    >
    > […]
    >
    > ```js
    > {
    >   name: string, // Question name
    >   title: string, // Question title
    >   value: any, // Question value
    >   displayValue: string, // Question value converted to a string
    >   isNode: Boolean, // `true` if the question contains more than one value
    >   // Details about the values. Present only if `isNode` is `true`
    >   data: Array<{ name, title, value, displayValue, isNode, data}>
    > }
    > ```
    >
    > The following code shows how to call the `getPlainData()` method and output the result into the browser's console:
    >
    > ```js
    > console.log(survey.getPlainData());
    > ```
    >
    > ## Modify Survey Results
    >
    > The previous section described the default format of survey results. If you want to use a different format, modify survey results in a custom function. For example, you can bring survey result objects to the following structure:
    >
    > ```js
    > {
    >   name: string, // Question name
    >   title: string, // Question title
    >   value: any, // Question value
    >   displayValue: string // Question value converted to a string
    > }
    > ```
    >
    > […]

  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Not Found**. The retrieval context comes only from the V2 branch (commit 55430b8edd5d7bac132241aaa77088bfbf821df1) and does not mention V1 documentation, so it cannot confirm or refute that the V1 and V2 docs describe the same API.
    Raw evidence:

    > # Access Survey Results
    >
    > > Source: https://github.com/surveyjs/survey-library/blob/55430b8edd5d7bac132241aaa77088bfbf821df1/docs/access-and-modify-survey-results.md
    > > Collected: 2026-12-11
    > > Published: 2026-03-25
    > > Branch: V2 (commit 55430b8edd5d7bac132241aaa77088bfbf821df1)
    > > Licence: MIT License, Copyright (c) 2015-2025 Devsoft Baltic OÜ - http://surveyjs.io/
    >
    > This help topic describes how you can access, modify, and display individual question values and full survey results.
    >
    > - [Access Individual Question Values](#access-individual-question-values)
    > - [Access Full Survey Results](#access-full-survey-results)
    > - [Modify Survey Results](#modify-survey-results)
    >
    > ## Access Individual Question Values
    >
    > To access an individual question value, use the question's [`value`](/Documentation/Library?id=Question#value) property. You can assign a new value to it if you want to update the question value programmatically. Alternatively, you can call the Survey's [`getValue(questionName)`](/Documentation/Library?id=surveymodel#getValue) and [`setValue(questionName, newValue)`](/Documentation/Library?id=surveymodel#setValue) methods.
    >
    > The following code configures an `nps_score` question and uses the API members described above to access the question's value:
    >
    > […]
    >
    > ```js
    > {
    >   name: string, // Question name
    >   title: string, // Question title
    >   value: any, // Question value
    >   // Display text associated with the question value in choice-based questions
    >   displayValue: string,
    >   isNode: boolean, // `true` if the question contains more than one value
    >   // Details about the values. Present only if `isNode` is `true`
    >   data: Array<{ name, title, value, displayValue, isNode, data}>
    > }
    > ```
    >
    > The following code shows how to call the `getPlainData()` method and output the result into the browser's console:
    >
    > ```js
    > console.log(survey.getPlainData());
    > ```
    >
    > ## Modify Survey Results
    >
    > The previous section described the default format of survey results. If you want to use a different format, modify survey results in a custom function. For example, you can bring survey result objects to the following structure:
    >
    > […]
    >
    > - [Store Survey Results](/Documentation/Library?id=handle-survey-results-store)
    > - [Continue an Incomplete Survey](/Documentation/Library?id=handle-survey-results-continue-incomplete)
    > - [Merge Question Values](/Documentation/Library?id=design-survey-merge-question-values)


### wiki/surveyjs/conditional-visibility-and-triggers.md

- **Unsupported Claim (Not Found)** (line 9): The V1 and V2 docs describe the overview conditional logic part identically.
  - Article text: "The V1 and V2 docs describe this part identically."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context only contains content from the V1 branch of the survey-library documentation (commit 945f22c). It contains no V2 documentation, so it cannot confirm that the V1 and V2 docs describe the overview conditional logic part identically.
    Raw evidence:

    > # Conditional Logic and Dynamic Texts
    >
    > > Source: https://github.com/surveyjs/survey-library/blob/945f22c6d88d7b4681a2f3b39e0426709e0845da/docs/design-survey-conditional-logic.md
    > > Collected: 2026-12-11
    > > Published: 2024-12-30
    > > Branch: V1 (commit 945f22c6d88d7b4681a2f3b39e0426709e0845da)
    > > Licence: MIT License, Copyright (c) 2015-2023 Devsoft Baltic OÜ - http://surveyjs.io/
    >
    > […]
    >
    >         <th>Action</th>
    >
    >       </tr>
    >
    >     </thead>
    >
    >     <tbody>
    >
    >       <tr>
    >
    >         <td rowspan="2" style="vertical-align:middle"><a href="/form-library/documentation/api-reference/matrix-table-question-model" class="v2-class---paragraph-link">Single-Select Matrix</a>, <a href="/form-library/documentation/api-reference/matrix-table-with-dropdown-list" class="v2-class---paragraph-link">Multi-Select Matrix</a>, <a href="/form-library/documentation/api-reference/dynamic-matrix-table-question-model" class="v2-class---paragraph-link">Dynamic Matrix</a></td>
    >
    >         <td><code>{row.columnname}</code></td>
    >
    >         <td>Accesses a cell in the same row.</td>
    >
    >       </tr>
    >
    >       <tr>
    >
    >         <td style="vertical-align:middle"><code>{rowName}</code></td>
    >
    >         <td>Accesses the row name (the <code>value</code> property within objects in the <a href="https://surveyjs.io/form-library/documentation/api-reference/matrix-table-with-dropdown-list#rows"><code>rows</code></a> array). Use this placeholder if you need to distinguish between matrix rows.</td>
    >
    >       </tr>
    >
    >       <tr>
    >
    >         <td rowspan="2" style="vertical-align:middle"><a href="/form-library/documentation/api-reference/dynamic-panel-model" class="v2-class---paragraph-link">Dynamic Panel</a></td>
    >
    >         <td><code>{panel.questionname}</code></td>
    >
    >         <td>Accesses a question within the same panel.</td>
    >
    >       </tr>
    >
    >       <tr>
    >
    >         <td style="vertical-align:middle"><code>{parentPanel.questionname}</code></td>
    >
    >         <td>Accesses a question within a parent Dynamic Panel.<br>Applies when one Dynamic Panel question is nested in another.</td>
    >
    >       </tr>
    >
    >     </tbody>
    >
    >   </table>
    >
    > </div>
    >
    > [View Demo](/Examples/Library?id=condition-dynamic (linkStyle))
    >
    > ### Variables
    >
    > […]
    >
    > | `notempty` | Returns `true` if the value is different from `undefined` and `null`. | `"{q1} notempty"` |
    >
    > | <code>&#124;&#124;</code> / `or` | Combines two or more conditions and returns `true` if *any* of them is `true`. | `"{q1} empty or {q2} empty"` |
    >
    > | `&&"` / `and`  | Combines two or more conditions and returns `true` if *all* of them are `true`. | `"{q1} empty and {q2} empty"` |
    >
    > | `!` / `negate` | Returns `true` if the condition returns `false`, and vice versa. | `!{q1}` |
    >
    > | `<=` / `lessorequal`  | Compares two values and returns `true` if the first is less or equal to the second. | `"{q1} <= 10"` |
    >
    > | `>=` / `greaterorequal`  | Compares two values and returns `true` if the first is greater or equal to the second. | `"{q1} >= 10"` |
    >
    > | `=` / `==` / `equal`  | Compares two values and returns `true` if they are loosely equal (that is, their type is disregarded). | `"{q1} = 10"` |
    >
    > […]

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The retrieval context only covers the V2 branch of the conditional logic documentation (commit 55430b8edd5d7bac132241aaa77088bfbf821df1). It contains no V1 documentation, so it cannot confirm whether the V1 and V2 docs describe the overview conditional logic part identically.
    Raw evidence:

    > # Conditional Logic and Dynamic Texts
    >
    > > Source: https://github.com/surveyjs/survey-library/blob/55430b8edd5d7bac132241aaa77088bfbf821df1/docs/design-survey-conditional-logic.md
    > > Collected: 2026-12-11
    > > Published: 2026-05-18
    > > Branch: V2 (commit 55430b8edd5d7bac132241aaa77088bfbf821df1)
    > > Licence: MIT License, Copyright (c) 2015-2025 Devsoft Baltic OÜ - http://surveyjs.io/
    >
    > […]
    >
    > <div class="v2-class---doc-table-container">
    >   <table class="v2-class---doc-table-container__table">
    >     <thead>
    >       <tr>
    >         <th>Question Type</th>
    >         <th>Syntax</th>
    >       </tr>
    >     </thead>
    >     <tbody>
    >       <tr>
    >         <td><a href="/Documentation/Library?id=questionmultipletextmodel">Multiple Textboxes</a></td>
    >         <td><code>{qid.itemid}</code></td>
    >       </tr>
    >       <tr>
    >         <td><a href="/Documentation/Library?id=questionmatrixmodel">Single-Select Matrix</a></td>
    >         <td><code>{maxtrixid.rowid}</code></td>
    >       </tr>
    >       <tr>
    >         <td rowspan="2" style="vertical-align:middle"><a href="/Documentation/Library?id=questionmatrixdropdownmodel">Multi-Select Matrix</a></td>
    >         <td><code>{maxtrixid.rowid.columnid}</code></td>
    >       </tr>
    >       <tr>
    >         <td><code>{maxtrixid-total.columnid}</code> (accesses a cell in the total row)</td>
    >       </tr>
    >     </tbody>
    >   </table>
    > </div>
    >
    > […]
    >
    > You can also use prefixes, such as `row`, `panel`, `parentPanel`, and `composite` to access a specific question or cell relative to the question you configure:
    >
    > <div class="v2-class---doc-table-container">
    >
    >   <table class="v2-class---doc-table-container__table">
    >
    >     <thead>
    >
    >       <tr>
    >
    >         <th>Question Type</th>
    >
    >         <th>Syntax</th>
    >
    >         <th>Action</th>
    >
    >       </tr>
    >
    >     </thead>
    >
    >     <tbody>
    >
    >       <tr>
    >
    >         <td rowspan="7" style="vertical-align:middle"><a href="/form-library/documentation/api-reference/matrix-table-question-model">Single-Select Matrix</a>, <a href="/form-library/documentation/api-reference/matrix-table-with-dropdown-list">Multi-Select Matrix</a>, <a href="/form-library/documentation/api-reference/dynamic-matrix-table-question-model">Dynamic Matrix</a></td>
    >
    >         <td><code>{row.columnid}</code></td>
    >
    >         <td>Accesses a cell in the same row.</td>
    >
    >       </tr>
    >
    >       <tr>
    >
    >         <td><code>{prevRow.columnid}</code></td>
    >
    > […]
    >
    > | `notempty` | Returns `true` if the value is different from `undefined` and `null`. | `"{q1} notempty"` |
    >
    > | <code>&#124;&#124;</code> / `or` | Combines two or more conditions and returns `true` if *any* of them is `true`. | `"{q1} empty or {q2} empty"` |
    >
    > | `&&` / `and`  | Combines two or more conditions and returns `true` if *all* of them are `true`. | `"{q1} empty and {q2} empty"` |
    >
    > | `!` / `negate` | Returns `true` if the condition returns `false`, and vice versa. | `!{q1}` |
    >
    > | `<=` / `lessorequal`  | Compares two values and returns `true` if the first is less or equal to the second. | `"{q1} <= 10"` |
    >
    > | `>=` / `greaterorequal`  | Compares two values and returns `true` if the first is greater or equal to the second. | `"{q1} >= 10"` |
    >
    > | `=` / `==` / `equal`  | Compares two values and returns `true` if they are loosely equal (that is, their type is disregarded). | `"{q1} = 10"` |
    >
    > […]


### wiki/surveyjs/dynamic-texts.md

- **Unsupported Claim (Not Found)** (line 23): The V2 docs add negative indexes counting from the end.
  - Article text: "The V2 docs add negative indexes counting from the end"
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context comes from the V1 branch of the docs and only describes zero-based indexes (e.g., {questionname[index]}). It says nothing about negative indexes or about V2 docs, so the claim can neither be confirmed nor directly contradicted by the context.
    Raw evidence:

    > # Conditional Logic and Dynamic Texts
    >
    > > Source: https://github.com/surveyjs/survey-library/blob/945f22c6d88d7b4681a2f3b39e0426709e0845da/docs/design-survey-conditional-logic.md
    > > Collected: 2026-12-11
    > > Published: 2024-12-30
    > > Branch: V1 (commit 945f22c6d88d7b4681a2f3b39e0426709e0845da)
    > > Licence: MIT License, Copyright (c) 2015-2023 Devsoft Baltic OÜ - http://surveyjs.io/
    >
    > […]
    >
    > In question types whose value is an array, you can use zero-based indexes to access a specific item, question, or cell:
    >
    > <div class="v2-class---doc-table-container">
    >
    >   <table class="v2-class---doc-table-container__table">
    >
    >     <thead>
    >
    >       <tr>
    >
    >         <th>Question Type</th>
    >
    >         <th>Syntax</th>
    >
    >       </tr>
    >
    >     </thead>
    >
    >     <tbody>
    >
    >       <tr>
    >
    >         <td><a href="https://surveyjs.io/form-library/documentation/api-reference/checkbox-question-model" class="v2-class---paragraph-link">Checkboxes</a>, <br><a href="https://surveyjs.io/form-library/documentation/api-reference/image-picker-question-model" class="v2-class---paragraph-link">Image Picker</a>, <br><a href="https://surveyjs.io/form-library/documentation/api-reference/multiple-text-entry-question-model" class="v2-class---paragraph-link">Multiple Textboxes</a>, <br><a href="https://surveyjs.io/form-library/documentation/api-reference/ranking-question-model" class="v2-class---paragraph-link">Ranking</a></td>
    >
    >         <td style="vertical-align:middle"><code>{questionname[index]}</code></td>
    >
    >       </tr>
    >
    >       <tr>
    >
    >         <td><a href="/Documentation/Library?id=questionpaneldynamicmodel" class="v2-class---paragraph-link">Dynamic Panel</a></td>
    >
    >         <td style="vertical-align:middle"><code>{dynamicpanelname[index].questionname}</code></td>
    >
    >       </tr>
    >
    >       <tr>
    >
    >         <td><a href="/Documentation/Library?id=questionmatrixdynamicmodel" class="v2-class---paragraph-link">Dynamic Matrix</a></td>
    >
    >         <td style="vertical-align:middle"><code>{dynamicmatrixname[rowindex].columnname}</code></td>
    >
    >       </tr>
    >
    >     </tbody>
    >
    >   </table>
    >
    > </div>
    >
    > You can also use prefixes, such as `row`, `panel`, and `parentPanel`, to access a specific question or cell relative to the question you configure:
    >
    > <div class="v2-class---doc-table-container">
    >
    >   <table class="v2-class---doc-table-container__table">
    >
    >     <thead>
    >
    >       <tr>
    >
    >         <th>Question Type</th>
    >
    >         <th>Syntax</th>
    >
    > […]
    >
    > You can also call the [`getVariableNames()`](https://surveyjs.io/Documentation/Library?id=surveymodel#getVariableNames) method to get a list of all available variables:
    >
    > ```js
    > console.log(survey.getVariableNames()); // Outputs [ "currentyear" ]
    > ```
    >
    > ### Calculated Values
    >
    > Calculated values allow you to register an [expression](#expressions) under a required name. If the expression includes [questions](#question-values), [variables](#variables), or [functions](#built-in-functions), it is recalculated each time their values are changed.
    >
    > To configure a calculated value, define the [`calculatedValues`](https://surveyjs.io/Documentation/Library?id=surveymodel#calculatedValues) array in the survey JSON schema. Each object in this array should contain the following fields:
    >
    > […]

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The retrieval context only states that question types with array values support zero-based indices to access items, questions, or matrix cells. It does not mention negative indexes or counting from the end, so the claim is neither supported nor directly contradicted.
    Raw evidence:

    > # Conditional Logic and Dynamic Texts
    >
    > > Source: https://github.com/surveyjs/survey-library/blob/55430b8edd5d7bac132241aaa77088bfbf821df1/docs/design-survey-conditional-logic.md
    > > Collected: 2026-12-11
    > > Published: 2026-05-18
    > > Branch: V2 (commit 55430b8edd5d7bac132241aaa77088bfbf821df1)
    > > Licence: MIT License, Copyright (c) 2015-2025 Devsoft Baltic OÜ - http://surveyjs.io/
    >
    > […]
    >
    > [View Demo](https://surveyjs.io/form-library/examples/use-and-represent-complex-questions-in-expressions/ (linkStyle))
    >
    > In question types whose value is an array, you can use zero-based indices to access a specific item, question, or matrix cell:
    >
    > <div class="v2-class---doc-table-container">
    >
    >   <table class="v2-class---doc-table-container__table">
    >
    >     <thead>
    >
    >       <tr>
    >
    >         <th>Question Type</th>
    >
    >         <th>Syntax</th>
    >
    >         <th>Description</th>
    >
    >       </tr>
    >
    >     </thead>
    >
    >     <tbody>
    >
    >       <tr>
    >
    > […]
    >
    >         <td>Accesses a cell in the previous row.</td>
    >
    >       </tr>
    >
    >       <tr>
    >
    >         <td><code>{nextRow.columnid}</code></td>
    >
    >         <td>Accesses a cell in the next row.</td>
    >
    >       </tr>
    >
    >       <tr>
    >
    >         <td style="vertical-align:middle"><code>{rowIndex}</code></td>
    >
    >         <td>Accesses the row index within the collection of <a href="https://surveyjs.io/form-library/documentation/api-reference/matrix-table-with-dropdown-list#rows">all rows</a>. Starts with 1.</td>
    >
    >       </tr>
    >
    >       <tr>
    >
    >         <td style="vertical-align:middle"><code>{visibleRowIndex}</code></td>
    >
    >         <td>Accesses the row index within the collection of <a href="https://surveyjs.io/form-library/documentation/api-reference/matrix-table-with-dropdown-list#visibleRows">visible rows</a>. Starts with 1.</td>
    >
    >       </tr>
    >
    >       <tr>
    >
    >         <td style="vertical-align:middle"><code>{rowName}</code></td>
    >
    > […]
    >
    > When called without arguments, the method validates all four error types. It returns an array of [`IExpressionValidationResult`](/form-library/documentation/iexpressionvalidationresult) objects. Each object contains the survey element and property name that hold the invalid expression, along with detailed error information.
    >
    > The following example validates survey expressions and determines whether an invalid expression belongs to a question, panel, page, or the survey itself:
    >
    > […]


### wiki/surveyjs/expressions.md

- **Unsupported Claim (Not Found)** (line 9): The V2 docs add a noneof operator, round and trunc functions, finer date intervals, richer array functions, replace the custom-function registration API, add Promise-based async functions, and add expression validation.
  - Article text: "The V2 docs extend the language (a `noneof` operator, `round` and `trunc`, finer date intervals, richer array functions), replace the custom-function registration API, add Promise-based async functions, and add expression validation."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context is from the V1 branch of the SurveyJS documentation (commit 945f22c6). It describes V1 expression functions such as iif, age, sum, and displayValue, but it says nothing about V2 docs, a noneof operator, round/trunc functions, finer date intervals, array functions, a changed custom-function registration API, Promise-based async functions, or expression validation. The claim is neither supported nor directly contradicted by the context, so it cannot be verified from it.
    Raw evidence:

    > # Conditional Logic and Dynamic Texts
    >
    > > Source: https://github.com/surveyjs/survey-library/blob/945f22c6d88d7b4681a2f3b39e0426709e0845da/docs/design-survey-conditional-logic.md
    > > Collected: 2026-12-11
    > > Published: 2024-12-30
    > > Branch: V1 (commit 945f22c6d88d7b4681a2f3b39e0426709e0845da)
    > > Licence: MIT License, Copyright (c) 2015-2023 Devsoft Baltic OÜ - http://surveyjs.io/
    >
    > […]
    >
    > > For questions with a specified [`valueName`](https://surveyjs.io/form-library/documentation/api-reference/question#valueName) property, use its value instead of the `name` value.
    >
    > In single- and multiple-selection question types (Dropdown, Checkbox, Radio Button Group, Tag Box, Image Picker), items can contain a display value in addition to a question value. In this case, placeholders are replaced with display values. If you want to use question values instead, disable the [`useDisplayValuesInDynamicTexts`](https://surveyjs.io/form-library/documentation/api-reference/question#useDisplayValuesInDynamicTexts) property.
    >
    > Certain question types can contain multiple values. Use a dot symbol to access a specific value (item or cell):
    >
    > <div class="v2-class---doc-table-container">
    >
    >   <table class="v2-class---doc-table-container__table">
    >
    >     <thead>
    >
    >       <tr>
    >
    >         <th>Question Type</th>
    >
    >         <th>Syntax</th>
    >
    >       </tr>
    >
    >     </thead>
    >
    >     <tbody>
    >
    >       <tr>
    >
    > […]
    >
    > In question types whose value is an array, you can use zero-based indexes to access a specific item, question, or cell:
    >
    > <div class="v2-class---doc-table-container">
    >
    >   <table class="v2-class---doc-table-container__table">
    >
    >     <thead>
    >
    >       <tr>
    >
    >         <th>Question Type</th>
    >
    >         <th>Syntax</th>
    >
    >       </tr>
    >
    >     </thead>
    >
    >     <tbody>
    >
    >       <tr>
    >
    >         <td><a href="https://surveyjs.io/form-library/documentation/api-reference/checkbox-question-model" class="v2-class---paragraph-link">Checkboxes</a>, <br><a href="https://surveyjs.io/form-library/documentation/api-reference/image-picker-question-model" class="v2-class---paragraph-link">Image Picker</a>, <br><a href="https://surveyjs.io/form-library/documentation/api-reference/multiple-text-entry-question-model" class="v2-class---paragraph-link">Multiple Textboxes</a>, <br><a href="https://surveyjs.io/form-library/documentation/api-reference/ranking-question-model" class="v2-class---paragraph-link">Ranking</a></td>
    >
    > […]
    >
    > - [`iif`](#iif)
    > - [`isContainerReady`](#iscontainerready)
    > - [`isDisplayMode`](#isdisplaymode)
    > - [`age`](#age)
    > - [`currentDate`](#currentdate)
    > - [`today`](#today)
    > - [`year`](#year)
    > - [`month`](#month)
    > - [`day`](#day)
    > - [`weekday`](#weekday)
    > - [`getDate`](#getdate)
    > - [`dateAdd`](#dateadd)
    > - [`dateDiff`](#datediff)
    > - [`sum`](#sum)
    > - [`max`](#max)
    > - [`min`](#min)
    > - [`avg`](#avg)
    > - [`sumInArray`](#suminarray)
    > - [`maxInArray`](#maxinarray)
    > - [`minInArray`](#mininarray)
    > - [`avgInArray`](#avginarray)
    > - [`countInArray`](#countinarray)
    > - [`displayValue`](#displayvalue)
    > - [`propertyValue`](#propertyvalue)
    >
    > If you do not find a required function in the list above, you can [implement a custom function](#custom-functions) with the required functionality.
    >
    > ---
    >
    > #### `iif`
    >
    > *Definition*: `iif(condition: expression, valueIfTrue: any, valueIfFalse: any): any`
    >
    > Returns the `valueIfTrue` value if the `condition` is truthy or the `valueIfFalse` value if the `condition` is falsy.
    >
    > […]

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The context confirms that the docs include round and trunc functions, Promise-based async functions, expression validation, and array functions such as sumInArray and maxInArray. It does not mention a noneof operator, finer date intervals, or a change history showing these were added in V2. It also does not say that the custom-function registration API was replaced. It only shows a registerFunction call, with no comparison to an earlier API, so these parts of the claim are not supported by the context.
    Raw evidence:

    > # Conditional Logic and Dynamic Texts
    >
    > > Source: https://github.com/surveyjs/survey-library/blob/55430b8edd5d7bac132241aaa77088bfbf821df1/docs/design-survey-conditional-logic.md
    > > Collected: 2026-12-11
    > > Published: 2026-05-18
    > > Branch: V2 (commit 55430b8edd5d7bac132241aaa77088bfbf821df1)
    > > Licence: MIT License, Copyright (c) 2015-2025 Devsoft Baltic OÜ - http://surveyjs.io/
    >
    > […]
    >
    > - [`iif`](#iif)
    > - [`isContainerReady`](#iscontainerready)
    > - [`isDisplayMode`](#isdisplaymode)
    > - [`age`](#age)
    > - [`currentDate`](#currentdate)
    > - [`today`](#today)
    > - [`year`](#year)
    > - [`month`](#month)
    > - [`day`](#day)
    > - [`weekday`](#weekday)
    > - [`getDate`](#getdate)
    > - [`dateAdd`](#dateadd)
    > - [`dateDiff`](#datediff)
    > - [`sum`](#sum)
    > - [`max`](#max)
    > - [`min`](#min)
    > - [`avg`](#avg)
    > - [`round`](#round)
    > - [`trunc`](#trunc)
    > - [`sumInArray`](#suminarray)
    > - [`maxInArray`](#maxinarray)
    > - [`minInArray`](#mininarray)
    > - [`avgInArray`](#avginarray)
    > - [`countInArray`](#countinarray)
    > - [`displayValue`](#displayvalue)
    > - [`propertyValue`](#propertyvalue)
    >
    > If you do not find a required function in the list above, you can [implement a custom function](#custom-functions) with the required functionality.
    >
    > ---
    >
    > #### `iif`
    >
    > *Definition*: `iif(condition: expression, valueIfTrue: any, valueIfFalse: any): any`
    >
    > […]
    >
    > Your custom function must accept only one array-like parameter that will contain all the passed arguments. For example, the following code passes two arguments to a custom function `myFunc`:
    >
    > ```js
    > "expression": "myFunc({question1}, {question2})"
    > ```
    >
    > However, the `myFunc` implementation must accept only one parameter&mdash;an array that contains all arguments:
    >
    > ```js
    > function myFunc(params) {
    >   let q1_value = params[0];
    >   let q2_value = params[1];
    >   // ...
    >   return someValue;
    > }
    > ```
    >
    > After you implement a custom function, you need to register it:
    >
    > ```js
    > import { registerFunction } from "survey-core";
    >
    > registerFunction({
    >   name: "myFunc",
    >   func: myFunc
    > });
    > ```
    >
    > For illustrative purposes, the code below shows the built-in `age` function implementation:
    >
    > […]
    >
    >     ```js
    >     function asyncFunc(params: any[]): any {
    >       setTimeout(() => {
    >         this.returnResult(yourValue);
    >       }, 100);
    >     }
    >     ```
    >
    > - Functions that return a `Promise`\
    > Resolve the promise with the computed value:
    >
    >     ```js
    >     async function asyncFunc(params: any[]): any {
    >       return new Promise((resolve) => {
    >         setTimeout(() => {
    >           resolve(yourValue);
    >         }, 100);
    >       });
    >     }
    >     ```
    >
    > After implementing an asynchronous function, register it and set the `isAsync` option to `true` to indicate that the function is asynchronous.
    >
    > ```js
    > import { registerFunction } from "survey-core";
    >
    > registerFunction({
    >   name: "asyncFunc",
    >   func: asyncFunc,
    >   isAsync: true
    > });
    > ```
    >
    > [View Demo](https://surveyjs.io/Examples/Library?id=questiontype-expression-async (linkStyle))
    >
    > ### Expression Validation
    >
    > […]

- **Unsupported Claim (Contradicted)** (line 32): In V2 docs, anyof can also compare two arrays, returning true if the first includes any value from the second, and the noneof operator is added.
  - Article text: "The V2 docs (2026-05-18) also let it compare two arrays, returning `true` if the first includes any value from the second, and add the opposite operator `noneof`."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Contradicted**. The context describes anyof as comparing a single value with an array and returning true if the value is present in the array, not comparing two arrays. Two-array comparison is described for allof, which returns true if the first array includes all values from the second. The context also does not mention a noneof operator. The document is from the V1 branch and does not describe V2.
    Raw evidence:

    > # Conditional Logic and Dynamic Texts
    >
    > > Source: https://github.com/surveyjs/survey-library/blob/945f22c6d88d7b4681a2f3b39e0426709e0845da/docs/design-survey-conditional-logic.md
    > > Collected: 2026-12-11
    > > Published: 2024-12-30
    > > Branch: V1 (commit 945f22c6d88d7b4681a2f3b39e0426709e0845da)
    > > Licence: MIT License, Copyright (c) 2015-2023 Devsoft Baltic OÜ - http://surveyjs.io/
    >
    > […]
    >
    > In question types whose value is an array, you can use zero-based indexes to access a specific item, question, or cell:
    >
    > <div class="v2-class---doc-table-container">
    >
    >   <table class="v2-class---doc-table-container__table">
    >
    >     <thead>
    >
    >       <tr>
    >
    >         <th>Question Type</th>
    >
    >         <th>Syntax</th>
    >
    >       </tr>
    >
    >     </thead>
    >
    >     <tbody>
    >
    >       <tr>
    >
    >         <td><a href="https://surveyjs.io/form-library/documentation/api-reference/checkbox-question-model" class="v2-class---paragraph-link">Checkboxes</a>, <br><a href="https://surveyjs.io/form-library/documentation/api-reference/image-picker-question-model" class="v2-class---paragraph-link">Image Picker</a>, <br><a href="https://surveyjs.io/form-library/documentation/api-reference/multiple-text-entry-question-model" class="v2-class---paragraph-link">Multiple Textboxes</a>, <br><a href="https://surveyjs.io/form-library/documentation/api-reference/ranking-question-model" class="v2-class---paragraph-link">Ranking</a></td>
    >
    > […]
    >
    > | `!=` / `<>` / `notequal`  | Compares two values and returns `true` if they are not loosely equal. | `"{q1} != 10"` |
    >
    > | `<` / `less`  | Compares two values and returns `true` if the first is less than the second. | `"{q1} < 10"` |
    >
    > | `>` / `greater`  | Compares two values and returns `true` if the first is greater than the second. | `"{q1} > 10"` |
    >
    > | `+`  | Adds up two values. | `"{q1} + {q2}"` |
    >
    > | `-`  | Subtracts the second value from the first. | `"{q1} - {q2}"` |
    >
    > | `*`  | Multiplies two values. | `"{q1} * {q2}"` |
    >
    > | `/`  | Divides the first value by the second. | `"{q1} / {q2}"` |
    >
    > | `%`  | Returns the remainder of the division of the first value by the second. | `"{q1} % {q2}"` |
    >
    > | `^` / `power`  | Raises the first value to the power of the second. | `"{q1} ^ {q2}"` |
    >
    > | `*=` / `contains` / `contain`  | Compares two values and returns `true` if the first value contains the second value within it. | `"{q1} contains 'abc'"` |
    >
    > | `notcontains` / `notcontain` | Compares two values and returns `true` if the first value doesn't contain the second value within it. | `"{q1} notcontains 'abc'"` |
    >
    > | `anyof` | Compares a value with an array of values and returns `true` if the value is present in the array. | `"{q1} anyof [ 'value1', 'value2', 'value3' ]"` |
    >
    > | `allof` | Compares two arrays and returns `true` if the first array includes all values from the second. | `"{q1} allof [ 'value1', 'value2', 'value3' ]"` |
    >
    > | `#` | Disables type conversion for a referenced value (e.g., string values `"true"`, `"false"`, `"123"` won't be converted to corresponding Boolean and numeric values). | `"{#q1}"` |
    >
    > ### Built-In Functions
    >
    > Functions allow you to perform additional calculations within an expression. One expression can contain multiple function calls.
    >
    > […]

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The context confirms that anyof can compare two arrays and returns true if the first array includes any value from the second. It also lists noneof as an operator in the same V2 table. However, the context does not say noneof was newly added, so that part of the claim is not supported.
    Raw evidence:

    > # Conditional Logic and Dynamic Texts
    >
    > > Source: https://github.com/surveyjs/survey-library/blob/55430b8edd5d7bac132241aaa77088bfbf821df1/docs/design-survey-conditional-logic.md
    > > Collected: 2026-12-11
    > > Published: 2026-05-18
    > > Branch: V2 (commit 55430b8edd5d7bac132241aaa77088bfbf821df1)
    > > Licence: MIT License, Copyright (c) 2015-2025 Devsoft Baltic OÜ - http://surveyjs.io/
    >
    > […]
    >
    > [View Demo](https://surveyjs.io/form-library/examples/use-and-represent-complex-questions-in-expressions/ (linkStyle))
    >
    > In question types whose value is an array, you can use zero-based indices to access a specific item, question, or matrix cell:
    >
    > <div class="v2-class---doc-table-container">
    >
    >   <table class="v2-class---doc-table-container__table">
    >
    >     <thead>
    >
    >       <tr>
    >
    >         <th>Question Type</th>
    >
    >         <th>Syntax</th>
    >
    >         <th>Description</th>
    >
    >       </tr>
    >
    >     </thead>
    >
    >     <tbody>
    >
    >       <tr>
    >
    > […]
    >
    > | `!=` / `<>` / `notequal`  | Compares two values and returns `true` if they are not loosely equal. | `"{q1} != 10"` |
    >
    > | `<` / `less`  | Compares two values and returns `true` if the first is less than the second. | `"{q1} < 10"` |
    >
    > | `>` / `greater`  | Compares two values and returns `true` if the first is greater than the second. | `"{q1} > 10"` |
    >
    > | `+`  | Adds up two values. | `"{q1} + {q2}"` |
    >
    > | `-`  | Subtracts the second value from the first. | `"{q1} - {q2}"` |
    >
    > | `*`  | Multiplies two values. | `"{q1} * {q2}"` |
    >
    > | `/`  | Divides the first value by the second. | `"{q1} / {q2}"` |
    >
    > | `%`  | Returns the remainder of the division of the first value by the second. | `"{q1} % {q2}"` |
    >
    > | `^` / `power`  | Raises the first value to the power of the second. | `"{q1} ^ {q2}"` |
    >
    > | `*=` / `contains` / `contain`  | Compares two values and returns `true` if the first value contains the second value within it. | `"{q1} contains 'abc'"` |
    >
    > | `notcontains` / `notcontain` | Compares two values and returns `true` if the first value doesn't contain the second value within it. | `"{q1} notcontains 'abc'"` |
    >
    > | `anyof` | Compares a value with an array of values and returns `true` if the value is present, or compares two arrays and returns `true` if the first array includes any value from the second. | `"{q1} anyof [ 'value1', 'value2', 'value3' ]"` |
    >
    > | `noneof` | Compares a value with an array of values and returns `true` if the value is absent, or compares two arrays and returns `true` if the first array includes none of the values from the second. | `"{q1} noneof [ 'value1', 'value2', 'value3' ]"` |
    >
    > | `allof` | Compares two arrays and returns `true` if the first array includes all values from the second. | `"{q1} allof [ 'value1', 'value2', 'value3' ]"` |
    >
    > […]


### wiki/surveyjs/react-getting-started.md

- **Unsupported Claim (Not Found)** (line 9): The V1 and V2 guides follow the same steps but disagree on the style sheet to import, on server-side rendering, and on the command that starts the app.
  - Article text: "The V1 and V2 guides follow the same steps but disagree on the style sheet to import, on server-side rendering, and on the command that starts the app."
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Not Found**. The retrieval context covers only the V1 guide (branch V1). It does not describe the V2 guide, so it cannot confirm or deny that the two guides disagree on server-side rendering or the start command. It only shows the V1 style sheet import (survey-core/defaultV2.min.css) and the V1 start command (npm run start), which do not establish a V2 comparison.
    Raw evidence:

    > # React Form Library
    >
    > > Source: https://github.com/surveyjs/survey-library/blob/945f22c6d88d7b4681a2f3b39e0426709e0845da/docs/get-started-react.md
    > > Collected: 2026-12-11
    > > Published: 2024-08-20
    > > Branch: V1 (commit 945f22c6d88d7b4681a2f3b39e0426709e0845da)
    > > Licence: MIT License, Copyright (c) 2015-2023 Devsoft Baltic OÜ - http://surveyjs.io/
    >
    > […]
    >
    > - [Install the `survey-react-ui` npm Package](#install-the-survey-react-npm-package)
    > - [Configure Styles](#configure-styles)
    > - [Create a Model](#create-a-model)
    > - [Render the Form](#render-the-form)
    > - [Handle Form Completion](#handle-form-completion)
    >
    > As a result, you will create a form displayed below:
    >
    > <iframe src="/proxy/github/code-examples/get-started-library/html-css-js/index.html"
    >     style="width:100%; border:0; border-radius: 4px; overflow:hidden;"
    > ></iframe>
    >
    > [View Full Code on GitHub](https://github.com/surveyjs/code-examples/tree/main/get-started-library/react (linkStyle))
    >
    > If you are looking for a quick-start application that includes all SurveyJS components, refer to the following GitHub repositories:
    >
    > […]
    >
    > ![Themes in SurveyJS Form Library](images/survey-library-themes.png)
    >
    > To add SurveyJS themes to your application, open the React component that will render your form or survey and import the Form Library style sheet:
    >
    > ```js
    > import 'survey-core/defaultV2.min.css';
    > ```
    >
    > This style sheet applies the Default theme. If you want to apply a different predefined theme or create a custom theme, refer to the following help topic for detailed instructions: [Themes & Styles](https://surveyjs.io/form-library/documentation/manage-default-themes-and-styles).
    >
    > > Previous to v1.9.100, SurveyJS also supplied the Modern theme, which is now obsolete. Please migrate to one of the predefined themes or create a custom theme.
    >
    > ## Create a Model
    >
    > A model describes the layout and contents of your survey. The simplest form model contains one or several questions without layout modifications.
    >
    > […]
    >
    > ```js
    > import { useCallback } from 'react';
    > // ...
    > function App() {
    >   const survey = new Model(surveyJson);
    >   const alertResults = useCallback((sender) => {
    >     const results = JSON.stringify(sender.data);
    >     alert(results);
    >   }, []);
    >
    >   survey.onComplete.add(alertResults);
    >
    >   return <Survey model={survey} />;
    > }
    > ```
    >
    > ![Get Started with SurveyJS - Survey Results](images/get-started-primitive-survey-alert.png)
    >
    > As you can see, form results are saved in a JSON object. Its properties correspond to the `name` property values of your questions in the model schema.
    >
    > To view the application, run `npm run start` in a command line and open [http://localhost:3000/](http://localhost:3000/) in your browser.
    >
    > <details>
    >     <summary>View Full Code</summary>
    >
    > […]

  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Not Found**. The retrieval context covers only the V2 branch of the React guide (commit 55430b8). It contains no V1 guide, so it cannot confirm that the V1 and V2 guides follow the same steps or differ on the style sheet, server-side rendering, or the start command. The context does state the V2 style sheet import (survey-core/survey-core.css) and that SurveyJS components do not support SSR, but it says nothing about the V1 guide or the start command.
    Raw evidence:

    > # React Form Library
    >
    > > Source: https://github.com/surveyjs/survey-library/blob/55430b8edd5d7bac132241aaa77088bfbf821df1/docs/get-started-react.md
    > > Collected: 2026-12-11
    > > Published: 2026-02-12
    > > Branch: V2 (commit 55430b8edd5d7bac132241aaa77088bfbf821df1)
    > > Licence: MIT License, Copyright (c) 2015-2025 Devsoft Baltic OÜ - http://surveyjs.io/
    >
    > […]
    >
    > - [Install the `survey-react-ui` npm Package](#install-the-survey-react-npm-package)
    > - [Configure Styles](#configure-styles)
    > - [Create a Model](#create-a-model)
    > - [Render the Form](#render-the-form)
    > - [Handle Form Completion](#handle-form-completion)
    >
    > As a result, you will create a form displayed below:
    >
    > <details>
    >   <summary>View Live Example</summary>
    >
    > <iframe src="/proxy/github/code-examples/get-started-library/html-css-js/index.html"
    >     style="width:100%; border:0; border-radius: 4px; overflow:hidden;"
    > ></iframe>
    >
    > </details>
    >
    > [View Full Code on GitHub](https://github.com/surveyjs/code-examples/tree/main/get-started-library/react (linkStyle))
    >
    > If you are looking for a quick-start application that includes all SurveyJS components, refer to the following GitHub repositories:
    >
    > […]
    >
    > To add SurveyJS themes to your application, create a React component that will render your form or survey and import the Form Library style sheet:
    >
    > ```js
    > // components/Survey.tsx
    > import 'survey-core/survey-core.css';
    > ```
    >
    > This style sheet applies the Default theme. If you want to apply a different predefined theme or create a custom theme, refer to the following help topic for detailed instructions:
    >
    > [Themes & Styles](https://surveyjs.io/form-library/documentation/manage-default-themes-and-styles (linkStyle))
    >
    > ## Create a Model
    >
    > A model describes the layout and contents of your survey. The simplest form model contains one or several questions without layout modifications.
    >
    > […]
    >
    > SurveyJS components do not support server-side rendering (SSR). If you are using [Next.js](https://nextjs.org) or another framework that has adopted React Server Components, you need to explicitly mark the React component that renders a SurveyJS component as client code using the ['use client'](https://react.dev/reference/react/use-client) directive.
    >
    > ```js
    > // components/Survey.tsx
    > 'use client'
    > // ...
    > import { Survey } from 'survey-react-ui';
    >
    > const surveyJson = { /* ... */ }
    >
    > export default function SurveyComponent() {
    >   const survey = new Model(surveyJson);
    >
    >   return <Survey model={survey} />;
    > }
    > ```
    >
    > The lack of SSR support may cause hydration errors if a SurveyJS component is pre-rendered on the server. To ensure against those errors, use dynamic imports with `ssr: false` for React components that render SurveyJS components. The following code shows how to do this in Next.js:
    >
    > […]

- **Unsupported Claim (Not Found)** (line 15): Both guides list quick-start templates for Next.js and Remix.
  - Article text: "Both guides list quick-start templates for Next.js and Remix;"
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Not Found**. The context shows only one guide, the React get-started page. It lists SurveyJS + Next.js and SurveyJS + Remix Quickstart Templates, so the Next.js and Remix part is supported. However, the context does not mention a second guide, so the claim that 'both guides' list these templates cannot be verified.
    Raw evidence:

    > # React Form Library
    >
    > > Source: https://github.com/surveyjs/survey-library/blob/945f22c6d88d7b4681a2f3b39e0426709e0845da/docs/get-started-react.md
    > > Collected: 2026-12-11
    > > Published: 2024-08-20
    > > Branch: V1 (commit 945f22c6d88d7b4681a2f3b39e0426709e0845da)
    > > Licence: MIT License, Copyright (c) 2015-2023 Devsoft Baltic OÜ - http://surveyjs.io/
    >
    > […]
    >
    > - [Install the `survey-react-ui` npm Package](#install-the-survey-react-npm-package)
    > - [Configure Styles](#configure-styles)
    > - [Create a Model](#create-a-model)
    > - [Render the Form](#render-the-form)
    > - [Handle Form Completion](#handle-form-completion)
    >
    > As a result, you will create a form displayed below:
    >
    > <iframe src="/proxy/github/code-examples/get-started-library/html-css-js/index.html"
    >     style="width:100%; border:0; border-radius: 4px; overflow:hidden;"
    > ></iframe>
    >
    > [View Full Code on GitHub](https://github.com/surveyjs/code-examples/tree/main/get-started-library/react (linkStyle))
    >
    > If you are looking for a quick-start application that includes all SurveyJS components, refer to the following GitHub repositories:
    >
    > - <a href="https://github.com/surveyjs/surveyjs_react_quickstart" target="_blank">SurveyJS + React Quickstart Template</a>
    > - <a href="https://github.com/surveyjs/surveyjs-nextjs" target="_blank">SurveyJS + Next.js Quickstart Template</a>
    > - <a href="https://github.com/surveyjs/surveyjs-remix" target="_blank">SurveyJS + Remix Quickstart Template</a>
    >
    > ## Install the `survey-react-ui` npm Package
    >
    > SurveyJS Form Library for React consists of two npm packages: [`survey-core`](https://www.npmjs.com/package/survey-core) (platform-independent code) and [`survey-react-ui`](https://www.npmjs.com/package/survey-react-ui) (rendering code). Run the following command to install `survey-react-ui`. The `survey-core` package will be installed automatically as a dependency.
    >
    > ```cmd
    > npm install survey-react-ui --save
    > ```
    >
    > ## Configure Styles
    >
    > SurveyJS Form Library is shipped with several predefined themes illustrated below and a flexible theme customization mechanism based on CSS variables.
    >
    > […]
    >
    > ```js
    > // Uncomment the following line if you are using Next.js:
    > // 'use client'
    >
    > import { useCallback } from 'react';
    >
    > import 'survey-core/defaultV2.min.css';
    > import { Model } from 'survey-core';
    > import { Survey } from 'survey-react-ui';
    >
    > const surveyJson = {
    >   elements: [{
    >     name: "FirstName",
    >     title: "Enter your first name:",
    >     type: "text"
    >   }, {
    >     name: "LastName",
    >     title: "Enter your last name:",
    >     type: "text"
    >   }]
    > };
    >
    > function App() {
    >   const survey = new Model(surveyJson);
    >   const alertResults = useCallback((sender) => {
    >     const results = JSON.stringify(sender.data);
    >     alert(results);
    >   }, []);
    >
    >   survey.onComplete.add(alertResults);
    >
    >   return <Survey model={survey} />;
    > }
    >
    > export default App;
    > ```
    > </details>
    >
    > [View Full Code on GitHub](https://github.com/surveyjs/code-examples/tree/main/get-started-library/react (linkStyle))
    >
    > ## Further Reading
    >
    > […]

  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Not Found**. The context shows only one guide, the React form library guide, which lists the SurveyJS + Next.js and SurveyJS + Remix Quickstart Templates. It does not mention or describe a second guide, so the claim that 'both guides' list these templates cannot be verified from the context. The claim is not directly contradicted, but a more accurate statement would be that the React guide lists both templates.
    Raw evidence:

    > # React Form Library
    >
    > > Source: https://github.com/surveyjs/survey-library/blob/55430b8edd5d7bac132241aaa77088bfbf821df1/docs/get-started-react.md
    > > Collected: 2026-12-11
    > > Published: 2026-02-12
    > > Branch: V2 (commit 55430b8edd5d7bac132241aaa77088bfbf821df1)
    > > Licence: MIT License, Copyright (c) 2015-2025 Devsoft Baltic OÜ - http://surveyjs.io/
    >
    > […]
    >
    > - [Install the `survey-react-ui` npm Package](#install-the-survey-react-npm-package)
    > - [Configure Styles](#configure-styles)
    > - [Create a Model](#create-a-model)
    > - [Render the Form](#render-the-form)
    > - [Handle Form Completion](#handle-form-completion)
    >
    > As a result, you will create a form displayed below:
    >
    > <details>
    >   <summary>View Live Example</summary>
    >
    > <iframe src="/proxy/github/code-examples/get-started-library/html-css-js/index.html"
    >     style="width:100%; border:0; border-radius: 4px; overflow:hidden;"
    > ></iframe>
    >
    > </details>
    >
    > [View Full Code on GitHub](https://github.com/surveyjs/code-examples/tree/main/get-started-library/react (linkStyle))
    >
    > If you are looking for a quick-start application that includes all SurveyJS components, refer to the following GitHub repositories:
    >
    > - <a href="https://github.com/surveyjs/surveyjs-nextjs" target="_blank">SurveyJS + Next.js Quickstart Template</a>
    > - <a href="https://github.com/surveyjs/surveyjs-remix" target="_blank">SurveyJS + Remix Quickstart Template</a>
    >
    > ## Install the `survey-react-ui` npm Package
    >
    > SurveyJS Form Library for React consists of two npm packages: [`survey-core`](https://www.npmjs.com/package/survey-core) (platform-independent code) and [`survey-react-ui`](https://www.npmjs.com/package/survey-react-ui) (rendering code). Run the following command to install `survey-react-ui`. The `survey-core` package will be installed automatically as a dependency.
    >
    > ```cmd
    > npm install survey-react-ui --save
    > ```
    >
    > ## Configure Styles
    >
    > SurveyJS Form Library is shipped with several predefined themes illustrated below and a flexible theme customization mechanism based on CSS variables.
    >
    > <img src="images/survey-library-themes.png" alt="Themes in SurveyJS Form Library" width="1544" height="820">
    >
    > […]
    >
    > [View Full Code on GitHub](https://github.com/surveyjs/code-examples/tree/main/get-started-library/react (linkStyle))
    >
    > ## Further Reading
    >
    > - [Create a Simple Survey](https://surveyjs.io/Documentation/Library?id=design-survey-create-a-simple-survey)
    > - [Create a Multi-Page Survey](https://surveyjs.io/Documentation/Library?id=design-survey-create-a-multi-page-survey)
    > - [Create a Quiz](https://surveyjs.io/Documentation/Library?id=design-survey-create-a-quiz)

- **Unsupported Claim (Not Found)** (line 15): The V1 guide also lists a SurveyJS + React Quickstart Template, which the V2 guide no longer mentions.
  - Article text: "the V1 guide also lists a SurveyJS + React Quickstart Template, which the V2 guide no longer mentions."
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Not Found**. The context confirms that the V1 guide (branch V1) lists the SurveyJS + React Quickstart Template. However, it contains no information about a V2 guide, so the claim that the V2 guide no longer mentions the template cannot be verified from the context.
    Raw evidence:

    > # React Form Library
    >
    > > Source: https://github.com/surveyjs/survey-library/blob/945f22c6d88d7b4681a2f3b39e0426709e0845da/docs/get-started-react.md
    > > Collected: 2026-12-11
    > > Published: 2024-08-20
    > > Branch: V1 (commit 945f22c6d88d7b4681a2f3b39e0426709e0845da)
    > > Licence: MIT License, Copyright (c) 2015-2023 Devsoft Baltic OÜ - http://surveyjs.io/
    >
    > […]
    >
    > - <a href="https://github.com/surveyjs/surveyjs_react_quickstart" target="_blank">SurveyJS + React Quickstart Template</a>
    > - <a href="https://github.com/surveyjs/surveyjs-nextjs" target="_blank">SurveyJS + Next.js Quickstart Template</a>
    > - <a href="https://github.com/surveyjs/surveyjs-remix" target="_blank">SurveyJS + Remix Quickstart Template</a>
    >
    > ## Install the `survey-react-ui` npm Package
    >
    > SurveyJS Form Library for React consists of two npm packages: [`survey-core`](https://www.npmjs.com/package/survey-core) (platform-independent code) and [`survey-react-ui`](https://www.npmjs.com/package/survey-react-ui) (rendering code). Run the following command to install `survey-react-ui`. The `survey-core` package will be installed automatically as a dependency.
    >
    > ```cmd
    > npm install survey-react-ui --save
    > ```
    >
    > ## Configure Styles
    >
    > SurveyJS Form Library is shipped with several predefined themes illustrated below and a flexible theme customization mechanism based on CSS variables.
    >
    > […]
    >
    > > If you are using [Next.js](https://nextjs.org) or another framework that [has adopted React Server Components](https://react.dev/learn/start-a-new-react-project#bleeding-edge-react-frameworks), you need to explicitly mark the React component that renders a SurveyJS component as client code using the ['use client'](https://react.dev/reference/react/use-client) directive.
    >
    > ```js
    > // Uncomment the following line if you are using Next.js:
    > // 'use client'
    >
    > import { Survey } from 'survey-react-ui';
    > // ...
    > const surveyJson = { ... };
    >
    > function App() {
    >   const survey = new Model(surveyJson);
    >
    >   return <Survey model={survey} />;
    > }
    > ```
    >
    > If you replicate the code correctly, you should see the following form:
    >
    > ![Get Started with SurveyJS - Primitive Survey](images/get-started-primitive-survey.png)
    >
    > <details>
    >     <summary>View Full Code</summary>
    >
    > […]
    >
    > ```js
    > // Uncomment the following line if you are using Next.js:
    > // 'use client'
    >
    > import { useCallback } from 'react';
    >
    > import 'survey-core/defaultV2.min.css';
    > import { Model } from 'survey-core';
    > import { Survey } from 'survey-react-ui';
    >
    > const surveyJson = {
    >   elements: [{
    >     name: "FirstName",
    >     title: "Enter your first name:",
    >     type: "text"
    >   }, {
    >     name: "LastName",
    >     title: "Enter your last name:",
    >     type: "text"
    >   }]
    > };
    >
    > function App() {
    >   const survey = new Model(surveyJson);
    >   const alertResults = useCallback((sender) => {
    >     const results = JSON.stringify(sender.data);
    >     alert(results);
    >   }, []);
    >
    >   survey.onComplete.add(alertResults);
    >
    >   return <Survey model={survey} />;
    > }
    >
    > export default App;
    > ```
    > </details>
    >
    > [View Full Code on GitHub](https://github.com/surveyjs/code-examples/tree/main/get-started-library/react (linkStyle))
    >
    > ## Further Reading
    >
    > […]

  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Not Found**. The retrieval context only covers the V2 branch of the React get-started guide. It does not mention a V1 guide, so the claim that V1 lists a SurveyJS + React Quickstart Template cannot be verified. The V2 guide lists only the SurveyJS + Next.js and SurveyJS + Remix Quickstart Templates, which is consistent with the claim that V2 does not mention a React template, but this does not confirm the V1 part.
    Raw evidence:

    > # React Form Library
    >
    > > Source: https://github.com/surveyjs/survey-library/blob/55430b8edd5d7bac132241aaa77088bfbf821df1/docs/get-started-react.md
    > > Collected: 2026-12-11
    > > Published: 2026-02-12
    > > Branch: V2 (commit 55430b8edd5d7bac132241aaa77088bfbf821df1)
    > > Licence: MIT License, Copyright (c) 2015-2025 Devsoft Baltic OÜ - http://surveyjs.io/
    >
    > SurveyJS Form Library for React is a client-side component that uses JSON objects to render dynamic forms in React applications and send submission data to a database for storage. These JSON objects contain key-value pairs representing various aspects of a form, including descriptions of each form field, instructions on how to organize form fields on the page, and how the form should behave in response to user interactions, such as submitting data, validating input, and displaying error messages. By loading the JSON schemas that define form layout and content, the rendering Form Library dynamically generates the corresponding HTML elements and displays them on a web page.
    >
    > This step-by-step tutorial will help you get started with the SurveyJS Form Library in a React application. To add a form to your React application, follow the steps below:
    >
    > - [Install the `survey-react-ui` npm Package](#install-the-survey-react-npm-package)
    > - [Configure Styles](#configure-styles)
    > - [Create a Model](#create-a-model)
    > - [Render the Form](#render-the-form)
    > - [Handle Form Completion](#handle-form-completion)
    >
    > As a result, you will create a form displayed below:
    >
    > <details>
    >   <summary>View Live Example</summary>
    >
    > <iframe src="/proxy/github/code-examples/get-started-library/html-css-js/index.html"
    >     style="width:100%; border:0; border-radius: 4px; overflow:hidden;"
    > ></iframe>
    >
    > </details>
    >
    > [View Full Code on GitHub](https://github.com/surveyjs/code-examples/tree/main/get-started-library/react (linkStyle))
    >
    > If you are looking for a quick-start application that includes all SurveyJS components, refer to the following GitHub repositories:
    >
    > - <a href="https://github.com/surveyjs/surveyjs-nextjs" target="_blank">SurveyJS + Next.js Quickstart Template</a>
    > - <a href="https://github.com/surveyjs/surveyjs-remix" target="_blank">SurveyJS + Remix Quickstart Template</a>
    >
    > ## Install the `survey-react-ui` npm Package
    >
    > SurveyJS Form Library for React consists of two npm packages: [`survey-core`](https://www.npmjs.com/package/survey-core) (platform-independent code) and [`survey-react-ui`](https://www.npmjs.com/package/survey-react-ui) (rendering code). Run the following command to install `survey-react-ui`. The `survey-core` package will be installed automatically as a dependency.
    >
    > ```cmd
    > npm install survey-react-ui --save
    > ```
    >
    > ## Configure Styles
    >
    > SurveyJS Form Library is shipped with several predefined themes illustrated below and a flexible theme customization mechanism based on CSS variables.
    >
    > <img src="images/survey-library-themes.png" alt="Themes in SurveyJS Form Library" width="1544" height="820">
    >
    > […]

- **Unsupported Claim (Contradicted)** (line 24): The V2 guide imports survey-core/survey-core.css instead of the V1 style sheet.
  - Article text: "The V2 guide (2026-02-12) imports `survey-core/survey-core.css` instead."
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Contradicted**. The retrieval context shows the guide imports 'survey-core/defaultV2.min.css' (the Default theme style sheet), not 'survey-core/survey-core.css'. The context is also from the V1 branch of the documentation, so it does not describe a V2 guide.
    Raw evidence:

    > # React Form Library
    >
    > > Source: https://github.com/surveyjs/survey-library/blob/945f22c6d88d7b4681a2f3b39e0426709e0845da/docs/get-started-react.md
    > > Collected: 2026-12-11
    > > Published: 2024-08-20
    > > Branch: V1 (commit 945f22c6d88d7b4681a2f3b39e0426709e0845da)
    > > Licence: MIT License, Copyright (c) 2015-2023 Devsoft Baltic OÜ - http://surveyjs.io/
    >
    > […]
    >
    > ![Themes in SurveyJS Form Library](images/survey-library-themes.png)
    >
    > To add SurveyJS themes to your application, open the React component that will render your form or survey and import the Form Library style sheet:
    >
    > ```js
    > import 'survey-core/defaultV2.min.css';
    > ```
    >
    > This style sheet applies the Default theme. If you want to apply a different predefined theme or create a custom theme, refer to the following help topic for detailed instructions: [Themes & Styles](https://surveyjs.io/form-library/documentation/manage-default-themes-and-styles).
    >
    > > Previous to v1.9.100, SurveyJS also supplied the Modern theme, which is now obsolete. Please migrate to one of the predefined themes or create a custom theme.
    >
    > ## Create a Model
    >
    > A model describes the layout and contents of your survey. The simplest form model contains one or several questions without layout modifications.
    >
    > […]
    >
    > ```js
    > import { ..., Model } from 'survey-core';
    > // ...
    > function App() {
    >   const survey = new Model(surveyJson);
    >
    >   return ... ;
    > }
    > ```
    >
    > <details>
    >     <summary>View Full Code</summary>
    >
    > ```js
    > import 'survey-core/defaultV2.min.css';
    > import { Model } from 'survey-core';
    >
    > const surveyJson = {
    >   elements: [{
    >     name: "FirstName",
    >     title: "Enter your first name:",
    >     type: "text"
    >   }, {
    >     name: "LastName",
    >     title: "Enter your last name:",
    >     type: "text"
    >   }]
    > };
    >
    > function App() {
    >   const survey = new Model(surveyJson);
    >
    >   return ...;
    > }
    >
    > export default App;
    > ```
    > </details>
    >
    > <a id="render-the-survey"></a>
    >
    > ## Render the Form
    >
    > To render a form, import the `Survey` component, add it to the template, and pass the model instance you created in the previous step to the component's `model` attribute, as shown below.
    >
    > […]
    >
    > ```js
    > // Uncomment the following line if you are using Next.js:
    > // 'use client'
    >
    > import 'survey-core/defaultV2.min.css';
    > import { Model } from 'survey-core';
    > import { Survey } from 'survey-react-ui';
    >
    > const surveyJson = {
    >   elements: [{
    >     name: "FirstName",
    >     title: "Enter your first name:",
    >     type: "text"
    >   }, {
    >     name: "LastName",
    >     title: "Enter your last name:",
    >     type: "text"
    >   }]
    > };
    >
    > function App() {
    >   const survey = new Model(surveyJson);
    >
    >   return <Survey model={survey} />;
    > }
    >
    > export default App;
    > ```
    > </details>
    >
    > <a id="handle-survey-completion"></a>
    >
    > ## Handle Form Completion
    >
    > […]

  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Not Found**. The context confirms that the V2 guide (branch V2) imports 'survey-core/survey-core.css', but it says nothing about a V1 style sheet or any comparison to V1, so the 'instead of the V1 style sheet' part is not supported by the retrieval context.
    Raw evidence:

    > # React Form Library
    >
    > > Source: https://github.com/surveyjs/survey-library/blob/55430b8edd5d7bac132241aaa77088bfbf821df1/docs/get-started-react.md
    > > Collected: 2026-12-11
    > > Published: 2026-02-12
    > > Branch: V2 (commit 55430b8edd5d7bac132241aaa77088bfbf821df1)
    > > Licence: MIT License, Copyright (c) 2015-2025 Devsoft Baltic OÜ - http://surveyjs.io/
    >
    > […]
    >
    > To add SurveyJS themes to your application, create a React component that will render your form or survey and import the Form Library style sheet:
    >
    > ```js
    > // components/Survey.tsx
    > import 'survey-core/survey-core.css';
    > ```
    >
    > This style sheet applies the Default theme. If you want to apply a different predefined theme or create a custom theme, refer to the following help topic for detailed instructions:
    >
    > [Themes & Styles](https://surveyjs.io/form-library/documentation/manage-default-themes-and-styles (linkStyle))
    >
    > ## Create a Model
    >
    > A model describes the layout and contents of your survey. The simplest form model contains one or several questions without layout modifications.
    >
    > […]
    >
    > ```js
    > // components/Survey.tsx
    > import { Model } from 'survey-core';
    >
    > const surveyJson = { /* ... */ }
    >
    > export default function SurveyComponent() {
    >   const survey = new Model(surveyJson);
    >
    >   return "...";
    > }
    > ```
    >
    > <details>
    >     <summary>View Full Code</summary>
    >
    > ```js
    > // components/Survey.tsx
    > import 'survey-core/survey-core.css';
    > import { Model } from 'survey-core';
    >
    > const surveyJson = {
    >   elements: [{
    >     name: "FirstName",
    >     title: "Enter your first name:",
    >     type: "text"
    >   }, {
    >     name: "LastName",
    >     title: "Enter your last name:",
    >     type: "text"
    >   }]
    > };
    >
    > export default function SurveyComponent() {
    >   const survey = new Model(surveyJson);
    >
    >   return "...";
    > }
    > ```
    > </details>
    >
    > <a id="render-the-survey"></a>
    >
    > ## Render the Form
    >
    > To render a form, import the `Survey` component, add it to the template, and pass the model instance you created in the previous step to the component's `model` attribute, as shown below.
    >
    > […]
    >
    > ```js
    > // components/Survey.tsx
    > 'use client'
    >
    > import { useCallback } from 'react';
    > import 'survey-core/survey-core.css';
    > import { Model } from 'survey-core';
    > import { Survey } from 'survey-react-ui';
    >
    > const surveyJson = {
    >   elements: [{
    >     name: "FirstName",
    >     title: "Enter your first name:",
    >     type: "text"
    >   }, {
    >     name: "LastName",
    >     title: "Enter your last name:",
    >     type: "text"
    >   }]
    > };
    >
    > export default function SurveyComponent() {
    >   const survey = new Model(surveyJson);
    >   const alertResults = useCallback((survey: Model) => {
    >     const results = JSON.stringify(survey.data);
    >     alert(results);
    >   }, []);
    >
    >   survey.onComplete.add(alertResults);
    >
    >   return <Survey model={survey} />;
    > }
    > ```
    >
    > ```js
    > // survey/page.tsx
    > import dynamic from 'next/dynamic';
    >
    > const SurveyComponent = dynamic(() => import("@/components/Survey"), {
    >   ssr: false
    > });
    >
    > export default function Survey() {
    >   return (
    >     <SurveyComponent />
    >   );
    > }
    > ```
    >
    > </details>
    >
    > […]

- **Unsupported Claim (Contradicted)** (line 39): The V1 guide only requires the 'use client' directive.
  - Article text: "The V1 guide (2024-08-20) only requires the `'use client'` directive."
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Contradicted**. The context contradicts the claim that the guide only requires the 'use client' directive. The 'use client' directive applies only when using Next.js or another framework that has adopted React Server Components. The guide also requires importing the Form Library style sheet ('survey-core/defaultV2.min.css'), creating a Model from a survey JSON, and rendering the Survey component with that model.
    Raw evidence:

    > # React Form Library
    >
    > > Source: https://github.com/surveyjs/survey-library/blob/945f22c6d88d7b4681a2f3b39e0426709e0845da/docs/get-started-react.md
    > > Collected: 2026-12-11
    > > Published: 2024-08-20
    > > Branch: V1 (commit 945f22c6d88d7b4681a2f3b39e0426709e0845da)
    > > Licence: MIT License, Copyright (c) 2015-2023 Devsoft Baltic OÜ - http://surveyjs.io/
    >
    > […]
    >
    > ![Themes in SurveyJS Form Library](images/survey-library-themes.png)
    >
    > To add SurveyJS themes to your application, open the React component that will render your form or survey and import the Form Library style sheet:
    >
    > ```js
    > import 'survey-core/defaultV2.min.css';
    > ```
    >
    > This style sheet applies the Default theme. If you want to apply a different predefined theme or create a custom theme, refer to the following help topic for detailed instructions: [Themes & Styles](https://surveyjs.io/form-library/documentation/manage-default-themes-and-styles).
    >
    > > Previous to v1.9.100, SurveyJS also supplied the Modern theme, which is now obsolete. Please migrate to one of the predefined themes or create a custom theme.
    >
    > ## Create a Model
    >
    > A model describes the layout and contents of your survey. The simplest form model contains one or several questions without layout modifications.
    >
    > […]
    >
    > > If you are using [Next.js](https://nextjs.org) or another framework that [has adopted React Server Components](https://react.dev/learn/start-a-new-react-project#bleeding-edge-react-frameworks), you need to explicitly mark the React component that renders a SurveyJS component as client code using the ['use client'](https://react.dev/reference/react/use-client) directive.
    >
    > ```js
    > // Uncomment the following line if you are using Next.js:
    > // 'use client'
    >
    > import { Survey } from 'survey-react-ui';
    > // ...
    > const surveyJson = { ... };
    >
    > function App() {
    >   const survey = new Model(surveyJson);
    >
    >   return <Survey model={survey} />;
    > }
    > ```
    >
    > If you replicate the code correctly, you should see the following form:
    >
    > ![Get Started with SurveyJS - Primitive Survey](images/get-started-primitive-survey.png)
    >
    > <details>
    >     <summary>View Full Code</summary>
    >
    > ```js
    > // Uncomment the following line if you are using Next.js:
    > // 'use client'
    >
    > import 'survey-core/defaultV2.min.css';
    > import { Model } from 'survey-core';
    > import { Survey } from 'survey-react-ui';
    >
    > const surveyJson = {
    >   elements: [{
    >     name: "FirstName",
    >     title: "Enter your first name:",
    >     type: "text"
    >   }, {
    >     name: "LastName",
    >     title: "Enter your last name:",
    >     type: "text"
    >   }]
    > };
    >
    > function App() {
    >   const survey = new Model(surveyJson);
    >
    >   return <Survey model={survey} />;
    > }
    >
    > export default App;
    > ```
    > </details>
    >
    > <a id="handle-survey-completion"></a>
    >
    > ## Handle Form Completion
    >
    > […]

  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Not Found**. The retrieval context comes from the V2 branch of the guide and says nothing about a V1 guide. It also does not support 'only': for Next.js it requires the 'use client' directive and additionally recommends dynamic imports with ssr: false to avoid hydration errors.
    Raw evidence:

    > # React Form Library
    >
    > > Source: https://github.com/surveyjs/survey-library/blob/55430b8edd5d7bac132241aaa77088bfbf821df1/docs/get-started-react.md
    > > Collected: 2026-12-11
    > > Published: 2026-02-12
    > > Branch: V2 (commit 55430b8edd5d7bac132241aaa77088bfbf821df1)
    > > Licence: MIT License, Copyright (c) 2015-2025 Devsoft Baltic OÜ - http://surveyjs.io/
    >
    > […]
    >
    > SurveyJS components do not support server-side rendering (SSR). If you are using [Next.js](https://nextjs.org) or another framework that has adopted React Server Components, you need to explicitly mark the React component that renders a SurveyJS component as client code using the ['use client'](https://react.dev/reference/react/use-client) directive.
    >
    > ```js
    > // components/Survey.tsx
    > 'use client'
    > // ...
    > import { Survey } from 'survey-react-ui';
    >
    > const surveyJson = { /* ... */ }
    >
    > export default function SurveyComponent() {
    >   const survey = new Model(surveyJson);
    >
    >   return <Survey model={survey} />;
    > }
    > ```
    >
    > The lack of SSR support may cause hydration errors if a SurveyJS component is pre-rendered on the server. To ensure against those errors, use dynamic imports with `ssr: false` for React components that render SurveyJS components. The following code shows how to do this in Next.js:
    >
    > ```js
    > // survey/page.tsx
    > import dynamic from 'next/dynamic';
    >
    > const SurveyComponent = dynamic(() => import("@/components/Survey"), {
    >   ssr: false
    > });
    >
    > export default function Survey() {
    >   return (
    >     <SurveyComponent />
    >   );
    > }
    > ```
    >
    > If you replicate the code correctly, you should see the following form:
    >
    > <img src="images/get-started-primitive-survey.png" alt="Get Started with SurveyJS - Simple Survey" width="772" height="513">
    >
    > <details>
    >     <summary>View Full Code</summary>
    >
    > ```js
    > // components/Survey.tsx
    > 'use client'
    >
    > import 'survey-core/survey-core.css';
    > import { Model } from 'survey-core';
    > import { Survey } from 'survey-react-ui';
    >
    > const surveyJson = {
    >   elements: [{
    >     name: "FirstName",
    >     title: "Enter your first name:",
    >     type: "text"
    >   }, {
    >     name: "LastName",
    >     title: "Enter your last name:",
    >     type: "text"
    >   }]
    > };
    >
    > export default function SurveyComponent() {
    >   const survey = new Model(surveyJson);
    >
    >   return <Survey model={survey} />;
    > }
    > ```
    >
    > […]
    >
    > ```js
    > // components/Survey.tsx
    > 'use client'
    >
    > import { useCallback } from 'react';
    > import 'survey-core/survey-core.css';
    > import { Model } from 'survey-core';
    > import { Survey } from 'survey-react-ui';
    >
    > const surveyJson = {
    >   elements: [{
    >     name: "FirstName",
    >     title: "Enter your first name:",
    >     type: "text"
    >   }, {
    >     name: "LastName",
    >     title: "Enter your last name:",
    >     type: "text"
    >   }]
    > };
    >
    > export default function SurveyComponent() {
    >   const survey = new Model(surveyJson);
    >   const alertResults = useCallback((survey: Model) => {
    >     const results = JSON.stringify(survey.data);
    >     alert(results);
    >   }, []);
    >
    >   survey.onComplete.add(alertResults);
    >
    >   return <Survey model={survey} />;
    > }
    > ```
    >
    > ```js
    > // survey/page.tsx
    > import dynamic from 'next/dynamic';
    >
    > const SurveyComponent = dynamic(() => import("@/components/Survey"), {
    >   ssr: false
    > });
    >
    > export default function Survey() {
    >   return (
    >     <SurveyComponent />
    >   );
    > }
    > ```
    >
    > </details>
    >
    > […]


### wiki/surveyjs/storing-survey-results.md

- **Unsupported Claim (Not Found)** (line 9): The V2 docs no longer offer storage of results in the SurveyJS Service.
  - Article text: "the V2 docs no longer do"
  - `raw/surveyjs/2024-11-13-store-survey-results-v1.md`: **Not Found**. The retrieval context covers only the V1 branch of the docs (commit 945f22c6). It describes storing survey results in the SurveyJS Service as current functionality, but it says nothing about V2 docs or whether V2 dropped that feature, so the claim is not supported or contradicted by the context.
    Raw evidence:

    > # Store Survey Results
    >
    > > Source: https://github.com/surveyjs/survey-library/blob/945f22c6d88d7b4681a2f3b39e0426709e0845da/docs/how-to-store-survey-results.md
    > > Collected: 2026-12-11
    > > Published: 2024-11-13
    > > Branch: V1 (commit 945f22c6d88d7b4681a2f3b39e0426709e0845da)
    > > Licence: MIT License, Copyright (c) 2015-2023 Devsoft Baltic OÜ - http://surveyjs.io/
    >
    > Survey results are JSON objects that you can store in your own database or in the SurveyJS Service.
    >
    > - [Store Survey Results in Your Own Database](#store-survey-results-in-your-own-database)
    > - [Store Survey Results in the SurveyJS Service](#store-survey-results-in-the-surveyjs-service)
    >
    > ## Store Survey Results in Your Own Database
    >
    > To store survey results in your own database, handle the [`onComplete`](https://surveyjs.io/Documentation/Library?id=surveymodel#onComplete) event raised in response to a click on the Complete button. The following code shows how to use this event to send survey results to your server:
    >
    > […]
    >
    > The `onComplete` event handler only sends survey results in JSON format to your server. The way you store them fully depends on your backend.
    >
    > If you are running a NodeJS server, you can check survey results before saving them. On the server, create a `SurveyModel` and call its [`clearIncorrectValues(true)`](https://surveyjs.io/form-library/documentation/api-reference/survey-data-model#clearIncorrectValues) method. This method verifies a survey result JSON object against the survey JSON schema and deletes property values that cannot be assigned to a question (such as choice options unlisted in a `choices` array) and property values that do not correspond to any question or [calculated value](https://surveyjs.io/form-library/documentation/design-survey/conditional-logic#calculated-values).
    >
    > ```js
    > // Server-side code for a NodeJS backend
    > import { Model } from "survey-core";
    >
    > const surveyJson = { ... };
    > const survey = new Model(surveyJson);
    >
    > survey.data = initialSurveyResultJson;
    > survey.clearIncorrectValues(true);
    >
    > const correctSurveyResultJson = survey.data;
    > ```
    >
    > ## Store Survey Results in the SurveyJS Service
    >
    > SurveyJS Service is a full-cycle survey solution. The service allows you to create a survey and store its JSON schema in our database. You can also load surveys from the database, display them to your clients, and send the results back to the service for storage and analysis.
    >
    > > SurveyJS Service is meant as a demonstration of what you can build with SurveyJS products. SurveyJS assumes no responsibility for any consequence of misusing or violating any sensitive data communicated via the service. In real-world applications, we strongly recommend storing survey results and JSON schemas [in your own database](#store-survey-results-in-your-own-database).
    >
    > […]

  - `raw/surveyjs/2025-03-05-store-survey-results-v2.md`: **Not Found**. The retrieval context does not mention the SurveyJS Service or whether storage of results in it is offered or discontinued. It only states that survey results are JSON objects that can be stored in your own database, and that the way they are stored depends on your backend. The claim cannot be confirmed or contradicted from the provided context.
    Raw evidence:

    > # Store Survey Results
    >
    > > Source: https://github.com/surveyjs/survey-library/blob/55430b8edd5d7bac132241aaa77088bfbf821df1/docs/how-to-store-survey-results.md
    > > Collected: 2026-12-11
    > > Published: 2025-03-05
    > > Branch: V2 (commit 55430b8edd5d7bac132241aaa77088bfbf821df1)
    > > Licence: MIT License, Copyright (c) 2015-2025 Devsoft Baltic OÜ - http://surveyjs.io/
    >
    > Survey results are JSON objects that you can store in your own database. For information on backend architecture for SurveyJS integration, refer to the following help topic:
    >
    > [Integrate SurveyJS Libraries with Backend](https://surveyjs.io/documentation/backend-integration#server-side-implementation (linkStyle))
    >
    > On the client side, handle the [`onComplete`](https://surveyjs.io/Documentation/Library?id=surveymodel#onComplete) event raised in response to a click on the Complete button to send survey results to your server:
    >
    > […]
    >
    > The `onComplete` event handler only sends survey results in JSON format to your server. The way you store them fully depends on your backend.
    >
    > If you are running a NodeJS server, you can check survey results before saving them. On the server, create a `SurveyModel` and call its [`clearIncorrectValues(true)`](https://surveyjs.io/form-library/documentation/api-reference/survey-data-model#clearIncorrectValues) method. This method verifies a survey result JSON object against the survey JSON schema and deletes property values that cannot be assigned to a question (such as choice options unlisted in a `choices` array) and property values that do not correspond to any question or [calculated value](https://surveyjs.io/form-library/documentation/design-survey/conditional-logic#calculated-values).
    >
    > ```js
    > // Server-side code for a NodeJS backend
    > import { Model } from "survey-core";
    >
    > const surveyJson = { ... };
    > const survey = new Model(surveyJson);
    >
    > survey.data = initialSurveyResultJson;
    > survey.clearIncorrectValues(true);
    >
    > const correctSurveyResultJson = survey.data;
    > ```
    >
    > ## See Also
    >
    > - [Access Survey Results](/Documentation/Library?id=handle-survey-results-access)
    > - [Continue an Incomplete Survey](/Documentation/Library?id=handle-survey-results-continue-incomplete)
    > - [Merge Question Values](/Documentation/Library?id=design-survey-merge-question-values)

- **Unsupported Claim (Not Found)** (line 13): The V2 docs give only your own database as a storage option.
  - Article text: "The V2 docs give only your own database"
  - `raw/surveyjs/2024-11-13-store-survey-results-v1.md`: **Not Found**. The retrieval context covers only the V1 branch of the docs and says nothing about V2. It does not support the claim about V2. For V1, the context describes two storage options, your own database and the SurveyJS Service, so the claim's 'only your own database' wording does not match V1, though it does not directly contradict anything about V2.
    Raw evidence:

    > # Store Survey Results
    >
    > > Source: https://github.com/surveyjs/survey-library/blob/945f22c6d88d7b4681a2f3b39e0426709e0845da/docs/how-to-store-survey-results.md
    > > Collected: 2026-12-11
    > > Published: 2024-11-13
    > > Branch: V1 (commit 945f22c6d88d7b4681a2f3b39e0426709e0845da)
    > > Licence: MIT License, Copyright (c) 2015-2023 Devsoft Baltic OÜ - http://surveyjs.io/
    >
    > Survey results are JSON objects that you can store in your own database or in the SurveyJS Service.
    >
    > - [Store Survey Results in Your Own Database](#store-survey-results-in-your-own-database)
    > - [Store Survey Results in the SurveyJS Service](#store-survey-results-in-the-surveyjs-service)
    >
    > ## Store Survey Results in Your Own Database
    >
    > To store survey results in your own database, handle the [`onComplete`](https://surveyjs.io/Documentation/Library?id=surveymodel#onComplete) event raised in response to a click on the Complete button. The following code shows how to use this event to send survey results to your server:
    >
    > […]
    >
    > The `onComplete` event handler only sends survey results in JSON format to your server. The way you store them fully depends on your backend.
    >
    > If you are running a NodeJS server, you can check survey results before saving them. On the server, create a `SurveyModel` and call its [`clearIncorrectValues(true)`](https://surveyjs.io/form-library/documentation/api-reference/survey-data-model#clearIncorrectValues) method. This method verifies a survey result JSON object against the survey JSON schema and deletes property values that cannot be assigned to a question (such as choice options unlisted in a `choices` array) and property values that do not correspond to any question or [calculated value](https://surveyjs.io/form-library/documentation/design-survey/conditional-logic#calculated-values).
    >
    > ```js
    > // Server-side code for a NodeJS backend
    > import { Model } from "survey-core";
    >
    > const surveyJson = { ... };
    > const survey = new Model(surveyJson);
    >
    > survey.data = initialSurveyResultJson;
    > survey.clearIncorrectValues(true);
    >
    > const correctSurveyResultJson = survey.data;
    > ```
    >
    > ## Store Survey Results in the SurveyJS Service
    >
    > SurveyJS Service is a full-cycle survey solution. The service allows you to create a survey and store its JSON schema in our database. You can also load surveys from the database, display them to your clients, and send the results back to the service for storage and analysis.
    >
    > > SurveyJS Service is meant as a demonstration of what you can build with SurveyJS products. SurveyJS assumes no responsibility for any consequence of misusing or violating any sensitive data communicated via the service. In real-world applications, we strongly recommend storing survey results and JSON schemas [in your own database](#store-survey-results-in-your-own-database).
    >
    > […]

  - `raw/surveyjs/2025-03-05-store-survey-results-v2.md`: **Not Found**. The context says survey results are JSON objects that you can store in your own database and that the way you store them depends on your backend. It does not say your own database is the only storage option, so the 'only' claim is not backed up by the context, though it does not directly contradict it.
    Raw evidence:

    > # Store Survey Results
    >
    > > Source: https://github.com/surveyjs/survey-library/blob/55430b8edd5d7bac132241aaa77088bfbf821df1/docs/how-to-store-survey-results.md
    > > Collected: 2026-12-11
    > > Published: 2025-03-05
    > > Branch: V2 (commit 55430b8edd5d7bac132241aaa77088bfbf821df1)
    > > Licence: MIT License, Copyright (c) 2015-2025 Devsoft Baltic OÜ - http://surveyjs.io/
    >
    > Survey results are JSON objects that you can store in your own database. For information on backend architecture for SurveyJS integration, refer to the following help topic:
    >
    > [Integrate SurveyJS Libraries with Backend](https://surveyjs.io/documentation/backend-integration#server-side-implementation (linkStyle))
    >
    > On the client side, handle the [`onComplete`](https://surveyjs.io/Documentation/Library?id=surveymodel#onComplete) event raised in response to a click on the Complete button to send survey results to your server:
    >
    > […]
    >
    > The `onComplete` event handler only sends survey results in JSON format to your server. The way you store them fully depends on your backend.
    >
    > If you are running a NodeJS server, you can check survey results before saving them. On the server, create a `SurveyModel` and call its [`clearIncorrectValues(true)`](https://surveyjs.io/form-library/documentation/api-reference/survey-data-model#clearIncorrectValues) method. This method verifies a survey result JSON object against the survey JSON schema and deletes property values that cannot be assigned to a question (such as choice options unlisted in a `choices` array) and property values that do not correspond to any question or [calculated value](https://surveyjs.io/form-library/documentation/design-survey/conditional-logic#calculated-values).
    >
    > ```js
    > // Server-side code for a NodeJS backend
    > import { Model } from "survey-core";
    >
    > const surveyJson = { ... };
    > const survey = new Model(surveyJson);
    >
    > survey.data = initialSurveyResultJson;
    > survey.clearIncorrectValues(true);
    >
    > const correctSurveyResultJson = survey.data;
    > ```
    >
    > ## See Also
    >
    > - [Access Survey Results](/Documentation/Library?id=handle-survey-results-access)
    > - [Continue an Incomplete Survey](/Documentation/Library?id=handle-survey-results-continue-incomplete)
    > - [Merge Question Values](/Documentation/Library?id=design-survey-merge-question-values)

