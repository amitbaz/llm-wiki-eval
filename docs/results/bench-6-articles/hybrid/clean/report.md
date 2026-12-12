# Wiki evaluation report

Wiki: `sample (clean copy)`
Model: `claude-haiku-5-5`
Retrieval: hybrid (best-matching passages of each Raw Source)
Articles checked: 6
Run: 210 Claims, LLM calls: 432 (1,462,090 input, 78,627 output tokens), cost $0.1855, 682 s

## Summary

| Finding | Count |
| --- | --- |
| Blended Contradiction | 1 |
| Unsupported Claim (Contradicted) | 1 |
| Unsupported Claim (Not Found) | 3 |

## Faithfulness Score per Article

Share of each Article's Claims that its linked Raw Sources support, worst first.

| Article | Faithfulness Score | Claims |
| --- | --- | --- |
| wiki/surveyjs/accessing-survey-results.md | 96% | 28 |
| wiki/surveyjs/storing-survey-results.md | 97% | 29 |
| wiki/surveyjs/dynamic-texts.md | 97% | 36 |
| wiki/surveyjs/expressions.md | 98% | 60 |
| wiki/surveyjs/conditional-visibility-and-triggers.md | 100% | 30 |
| wiki/surveyjs/react-getting-started.md | 100% | 27 |

## Findings

### wiki/surveyjs/accessing-survey-results.md

- **Unsupported Claim (Contradicted)** (line 9): Full survey results are available as a flat array through getPlainData().
  - Article text: "or as a flat array through `getPlainData()`"
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Contradicted**. The context says getPlainData() returns an array of objects, but it is not flat. Each object can contain a nested 'data' array with details of its values when 'isNode' is true. A correct statement would be that survey results are available as an array of objects with nested data through getPlainData().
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

  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Not Found**. The context says getPlainData() returns an array of JavaScript objects, but it does not describe the array as flat. Each object can contain a nested 'data' array (present when isNode is true), so the structure is at least partly nested. The context does not confirm that the full results are a flat array.
    Raw evidence:

    > # Access Survey Results
    >
    > > Source: https://github.com/surveyjs/survey-library/blob/55430b8edd5d7bac132241aaa77088bfbf821df1/docs/access-and-modify-survey-results.md
    > > Collected: 2026-12-11
    > > Published: 2026-03-25
    > > Branch: V2 (commit 55430b8edd5d7bac132241aaa77088bfbf821df1)
    > > Licence: MIT License, Copyright (c) 2015-2025 Devsoft Baltic OÜ - http://surveyjs.io/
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
    >
    > - [Store Survey Results](/Documentation/Library?id=handle-survey-results-store)
    > - [Continue an Incomplete Survey](/Documentation/Library?id=handle-survey-results-continue-incomplete)
    > - [Merge Question Values](/Documentation/Library?id=design-survey-merge-question-values)


### wiki/surveyjs/dynamic-texts.md

- **Unsupported Claim (Not Found)** (line 41): The {totalRow.column} prefix accesses a cell in the total row of a Multi-Select or Dynamic Matrix.
  - Article text: "`{totalRow.column}` for a cell in the total row of a Multi-Select or Dynamic Matrix"
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context does not mention a {totalRow.column} prefix. It only describes {row.columnname}, which accesses a cell in the same row, and the visible portion of the table is truncated, so the claim about accessing a total row cannot be confirmed or contradicted.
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
    > […]
    >
    > Returns the sum of numbers taken from a specified data field. This data field is searched in an array that contains a user response to a [Multi-Select Matrix](https://surveyjs.io/form-library/examples/multi-select-matrix-question/), [Dynamic Matrix](https://surveyjs.io/form-library/examples/dynamic-matrix-add-new-rows/), or [Dynamic Panel](/form-library/examples/duplicate-group-of-fields-in-form/) question. The optional `filter` parameter defines a rule according to which values are included in the calculation.
    >
    > The following code sums up values from a `"total"` matrix column but includes only the rows where a `"categoryId"` column equals 1:
    >
    > *Example*: `"expression": "sumInArray({matrixdynamic}, 'total', {categoryId} = 1)"`
    >
    > [View Source Code](https://github.com/surveyjs/survey-library/blob/68eb0054dc83d2f45a6daa1042bf7440c8faf007/src/functionsfactory.ts#L164-L171 (linkStyle))
    >
    > ---
    >
    > #### `maxInArray`
    >
    > […]
    >
    > [View Source Code](https://github.com/surveyjs/survey-library/blob/68eb0054dc83d2f45a6daa1042bf7440c8faf007/src/functionsfactory.ts#L198-L203 (linkStyle))
    >
    > ---
    >
    > #### `countInArray`
    >
    > *Definition*: `countInArray(question: expression, dataFieldName: string, filter?: expression): number`
    >
    > Returns the total number of array items in which a specified data field has a value other than `null` or `undefined`. This data field is searched in an array that contains a user response to a [Multi-Select Matrix](https://surveyjs.io/form-library/examples/multi-select-matrix-question/), [Dynamic Matrix](https://surveyjs.io/form-library/examples/dynamic-matrix-add-new-rows/), or [Dynamic Panel](/form-library/examples/duplicate-group-of-fields-in-form/) question.
    >
    > The following code finds the total number of matrix rows with a `"quantity"` column value greater than zero but includes only the rows where a `"categoryId"` column equals 1.:
    >
    > […]

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The context shows that {maxtrixid-total.columnid} accesses a cell in the total row of a Multi-Select Matrix, but it does not mention a '{totalRow.column}' prefix. The context also does not mention Dynamic Matrix total-row access, and it lists 'row', 'panel', 'parentPanel', and 'composite' as the prefixes for relative access. The claim is therefore only partly supported and cannot be confirmed as written.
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
    > [View Source Code](https://github.com/surveyjs/survey-library/blob/70ed9d8cb5a0672cd5d106dabba9b1ef35cc8186/packages/survey-core/src/functionsfactory.ts#L292-L305 (linkStyle))
    >
    > ---
    >
    > #### `sumInArray`
    >
    > *Definition*: `sumInArray(question: expression, dataFieldName: string, filter?: expression): number`
    >
    > Returns the sum of numbers taken from a specified data field. This data field is searched in an array that contains a user response to a [Multi-Select Matrix](https://surveyjs.io/form-library/examples/multi-select-matrix-question/), [Dynamic Matrix](https://surveyjs.io/form-library/examples/dynamic-matrix-add-new-rows/), or [Dynamic Panel](/form-library/examples/duplicate-group-of-fields-in-form/) question. The optional `filter` parameter defines a rule according to which values are included in the calculation.
    >
    > The following code sums up values from a `"total"` matrix column but includes only the rows where a `"categoryId"` column equals 1:
    >
    > […]


### wiki/surveyjs/expressions.md

- **Unsupported Claim (Not Found)** (line 65): The sumInArray, maxInArray, minInArray, avgInArray and countInArray functions read a field from an array that holds the value of a Multi-Select Matrix, Dynamic Matrix or Dynamic Panel question.
  - Article text: "read a field from an array that holds the value of a Multi-Select Matrix, Dynamic Matrix or Dynamic Panel question"
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The context confirms that sumInArray and countInArray read a data field from an array holding a Multi-Select Matrix, Dynamic Matrix, or Dynamic Panel response. The context does not show the descriptions of maxInArray, minInArray, or avgInArray (those sections are truncated), so the claim is not fully backed up for those three functions.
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
    >
    > Returns the sum of numbers taken from a specified data field. This data field is searched in an array that contains a user response to a [Multi-Select Matrix](https://surveyjs.io/form-library/examples/multi-select-matrix-question/), [Dynamic Matrix](https://surveyjs.io/form-library/examples/dynamic-matrix-add-new-rows/), or [Dynamic Panel](/form-library/examples/duplicate-group-of-fields-in-form/) question. The optional `filter` parameter defines a rule according to which values are included in the calculation.
    >
    > The following code sums up values from a `"total"` matrix column but includes only the rows where a `"categoryId"` column equals 1:
    >
    > *Example*: `"expression": "sumInArray({matrixdynamic}, 'total', {categoryId} = 1)"`
    >
    > [View Source Code](https://github.com/surveyjs/survey-library/blob/68eb0054dc83d2f45a6daa1042bf7440c8faf007/src/functionsfactory.ts#L164-L171 (linkStyle))
    >
    > ---
    >
    > #### `maxInArray`
    >
    > […]
    >
    > [View Source Code](https://github.com/surveyjs/survey-library/blob/68eb0054dc83d2f45a6daa1042bf7440c8faf007/src/functionsfactory.ts#L198-L203 (linkStyle))
    >
    > ---
    >
    > #### `countInArray`
    >
    > *Definition*: `countInArray(question: expression, dataFieldName: string, filter?: expression): number`
    >
    > Returns the total number of array items in which a specified data field has a value other than `null` or `undefined`. This data field is searched in an array that contains a user response to a [Multi-Select Matrix](https://surveyjs.io/form-library/examples/multi-select-matrix-question/), [Dynamic Matrix](https://surveyjs.io/form-library/examples/dynamic-matrix-add-new-rows/), or [Dynamic Panel](/form-library/examples/duplicate-group-of-fields-in-form/) question.
    >
    > The following code finds the total number of matrix rows with a `"quantity"` column value greater than zero but includes only the rows where a `"categoryId"` column equals 1.:
    >
    > […]

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The context supports this for maxInArray and avgInArray, which are described as reading a value field from an array that holds a Multi-Select Matrix, Dynamic Matrix, or Dynamic Panel response. The excerpt does not describe sumInArray, minInArray, or countInArray, so the claim about those three is not confirmed. The context also says the array is 'typically' such a response, not always.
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
    > *Example*: `"expression": "sumInArray({matrixdynamic}, 'total', {categoryId} = 1)"`
    >
    > [View Source Code](https://github.com/surveyjs/survey-library/blob/70ed9d8cb5a0672cd5d106dabba9b1ef35cc8186/packages/survey-core/src/functionsfactory.ts#L367-L375 (linkStyle))
    >
    > ---
    >
    > #### `maxInArray`
    >
    > *Definition*: `maxInArray(question: expression, valueField: string, returnFieldOrFilter?: string | expression, filter?: expression): number | string`
    >
    > Returns the maximum numeric value from a specified field within an array. The array is typically the response value of a [Multi-Select Matrix](https://surveyjs.io/form-library/examples/multi-select-matrix-question/), [Dynamic Matrix](https://surveyjs.io/form-library/examples/dynamic-matrix-add-new-rows/), or [Dynamic Panel](/form-library/examples/duplicate-group-of-fields-in-form/) question.
    >
    > […]
    >
    > [View Source Code](https://github.com/surveyjs/survey-library/blob/70ed9d8cb5a0672cd5d106dabba9b1ef35cc8186/packages/survey-core/src/functionsfactory.ts#L377-L384 (linkStyle))
    >
    > ---
    >
    > #### `avgInArray`
    >
    > *Definition*: `avgInArray(question: expression, valueField: string, filter?: expression): number`
    >
    > Returns the average of numbers taken from a specified value field. This value field is searched in an array that contains a user response to a [Multi-Select Matrix](https://surveyjs.io/form-library/examples/multi-select-matrix-question/), [Dynamic Matrix](https://surveyjs.io/form-library/examples/dynamic-matrix-add-new-rows/), or [Dynamic Panel](/form-library/examples/duplicate-group-of-fields-in-form/) question. The optional `filter` parameter defines a rule according to which values are included in the calculation.
    >
    > The following code finds an average of values within a `"quantity"` matrix column, excluding zeroes:
    >
    > […]


### wiki/surveyjs/react-getting-started.md

- **Blended Contradiction** (line 15): The V1 guide lists a SurveyJS + React Quickstart Template.
  - Article text: "the V1 guide also lists a SurveyJS + React Quickstart Template"
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Supported**. The passage supports the Claim.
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
    > […]

  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Contradicted**. The retrieval context states the guide is from the V2 branch (commit 55430b8edd5d7bac132241aaa77088bfbf821df1), not V1. The quickstart templates it lists are SurveyJS + Next.js and SurveyJS + Remix, and no SurveyJS + React Quickstart Template appears in the visible content. A correct statement would be that the V2 guide lists the Next.js and Remix Quickstart Templates.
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
    >
    > [View Full Code on GitHub](https://github.com/surveyjs/code-examples/tree/main/get-started-library/react (linkStyle))
    >
    > ## Further Reading
    >
    > - [Create a Simple Survey](https://surveyjs.io/Documentation/Library?id=design-survey-create-a-simple-survey)
    > - [Create a Multi-Page Survey](https://surveyjs.io/Documentation/Library?id=design-survey-create-a-multi-page-survey)
    > - [Create a Quiz](https://surveyjs.io/Documentation/Library?id=design-survey-create-a-quiz)

  - No `Status: Disputed` block marks the disagreement.

### wiki/surveyjs/storing-survey-results.md

- **Unsupported Claim (Not Found)** (line 13): The V2 docs give only your own database as a storage option.
  - Article text: "The V2 docs give only your own database"
  - `raw/surveyjs/2024-11-13-store-survey-results-v1.md`: **Not Found**. The retrieval context covers only the V1 branch of the docs (commit 945f22c6d88d7b4681a2f3b39e0426709e0845da). It says nothing about V2 docs, so the claim cannot be verified. The V1 docs do not support the 'only your own database' part: they describe two storage options, storing results in your own database and in the SurveyJS Service.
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

  - `raw/surveyjs/2025-03-05-store-survey-results-v2.md`: **Not Found**. The context says survey results are JSON objects that you can store in your own database and that 'the way you store them fully depends on your backend.' It does not state that your own database is the only storage option, so the word 'only' is not backed up by the context, and the context does not directly contradict it either. The docs describe storage as depending on the backend, without limiting it to one option.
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

