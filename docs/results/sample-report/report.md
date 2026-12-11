# Wiki evaluation report

Wiki: `sample`
Model: `claude-haiku-5-5`
Retrieval: hybrid (best-matching passages of each Raw Source)
Articles checked: 6
Run: 142 Claims, LLM calls: 347 (734,911 input, 59,073 output tokens), cost $0.1030, 560 s

## Summary

| Finding | Count |
| --- | --- |
| Blended Contradiction | 2 |
| Unsupported Claim (Contradicted) | 2 |
| Unsupported Claim (Not Found) | 11 |

## Faithfulness Score per Article

Share of each Article's Claims that its linked Raw Sources support, worst first.

| Article | Faithfulness Score | Claims |
| --- | --- | --- |
| wiki/surveyjs/react-getting-started.md | 83% | 24 |
| wiki/surveyjs/dynamic-texts.md | 88% | 16 |
| wiki/surveyjs/accessing-survey-results.md | 90% | 29 |
| wiki/surveyjs/storing-survey-results.md | 90% | 30 |
| wiki/surveyjs/conditional-visibility-and-triggers.md | 95% | 22 |
| wiki/surveyjs/expressions.md | 100% | 21 |

## Findings

### wiki/surveyjs/accessing-survey-results.md

- **Unsupported Claim (Contradicted)** (line 9): Full survey results are available as a flat array through getPlainData().
  - Article text: "or as a flat array through `getPlainData()`"
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Contradicted**. The context says getPlainData() returns an array of JavaScript objects, not a flat list of values. Each object can contain a nested 'data' array with details about multiple values (present when 'isNode' is true), so the results are not fully flat. A more accurate statement is that getPlainData() returns an array of objects, some of which contain nested data arrays.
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

  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Not Found**. The context says getPlainData() returns survey results as an array of JavaScript objects, which matches the claim. However, the context describes each object as potentially containing nested 'data' arrays when 'isNode' is true, so the results are not strictly flat. The context does not describe them as 'full' results, so the word 'flat' is not supported.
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

- **Unsupported Claim (Not Found)** (line 9): The V1 and V2 docs describe the same API.
  - Article text: "The V1 and V2 docs describe the same API"
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Not Found**. The retrieval context only covers the V1 branch of the SurveyJS documentation (commit 945f22c6d88d7b4681a2f3b39e0426709e0845da). It does not mention V2 docs or compare any V2 API, so the claim that the two describe the same API cannot be confirmed or refuted from the context.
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

  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Not Found**. The retrieval context is only from the V2 branch of the docs (commit 55430b8edd5d7bac132241aaa77088bfbf821df1). It says nothing about V1 docs or whether they describe the same API, so the claim cannot be verified from the context.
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

- **Unsupported Claim (Contradicted)** (line 9): The V2 docs only clarify what displayValue holds.
  - Article text: "V2 only clarifies what `displayValue` holds"
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Not Found**. The retrieval context comes from the V1 branch of the survey-library docs (commit 945f22c6). It says nothing about V2 docs, so the claim cannot be verified. The context does describe displayValue as the question value converted to a string, but it does not establish that V2 docs only clarify displayValue.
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

  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Contradicted**. The retrieval context does not say the docs only clarify displayValue. It also explains other members, including the question's name, title, value, isNode and data properties, the getValue(questionName) and setValue(questionName, newValue) methods, and the getPlainData() method.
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
    > ```js
    > {
    >   name: string, // Question name
    >   title: string, // Question title
    >   value: any, // Question value
    >   // Display text associated with the question value in choice-based questions
    >   displayValue: string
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
    > […]

- **Blended Contradiction** (line 34): The docs' example iterates over survey.data.
  - Article text: "iterates over `survey.data`"
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Supported**. The passage supports the Claim.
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
    > […]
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

  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Contradicted**. The context shows the example only calls console.log(survey.data) to output the entire data object to the browser console. It does not iterate over survey.data.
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
    > […]
    >
    > - [Store Survey Results](/Documentation/Library?id=handle-survey-results-store)
    > - [Continue an Incomplete Survey](/Documentation/Library?id=handle-survey-results-continue-incomplete)
    > - [Merge Question Values](/Documentation/Library?id=design-survey-merge-question-values)

  - No `Status: Disputed` block marks the disagreement.

### wiki/surveyjs/conditional-visibility-and-triggers.md

- **Unsupported Claim (Not Found)** (line 9): The V1 and V2 docs describe the overview part identically
  - Article text: "The V1 and V2 docs describe this part identically."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context only covers the V1 branch of the conditional logic documentation (commit 945f22c6d88d7b4681a2f3b39e0426709e0845da). It contains no V2 documentation and no overview section to compare against, so the claim that V1 and V2 describe the overview part identically cannot be confirmed or contradicted from the context.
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
    > Expressions can include question names, variables, and calculated values (described in the [Dynamic Texts](#dynamic-texts) section). Plus, expressions can use [built-in](#built-in-functions) and [custom functions](#custom-functions).
    >
    > ### Supported Operators
    >
    > The SurveyJS expression engine is built upon the <a href="https://github.com/pegjs/pegjs" target="_blank">PEG.js</a> parser generator. The following table gives a brief overview of operators that you can use within expressions. For a detailed look at the grammar rules used by the expression parser, refer to the [`survey-library`](https://github.com/surveyjs/survey-library/blob/master/packages/survey-core/src/expressions/grammar.pegjs) GitHub repository.
    >
    > | Operator | Description | Expression example |
    >
    > | -------- | ----------- | ------------------ |
    >
    > | `empty` | Returns `true` if the value is `undefined` or `null`. | `"{q1} empty"` |
    >
    > […]

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The retrieval context only covers the V2 branch of the conditional logic documentation (commit 55430b8edd5d7bac132241aaa77088bfbf821df1). It contains no information about V1 docs or any comparison between V1 and V2 overview sections, so the claim cannot be verified from the context.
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
    >           "placeholder": "Select program...",
    >
    >           "startWithNewLine": false
    >
    >         },
    >
    >         {
    >
    >           "type": "dropdown",
    >
    >           "name": "course",
    >
    >           "title": "Course or subject taken",
    >
    >           "choices": [
    >
    >             { "value": "ds", "text": "Data Structures", "program": "bsc_cs" },
    >
    >             { "value": "os", "text": "Operating Systems", "program": "bsc_cs" },
    >
    >             { "value": "algorithms", "text": "Algorithms", "program": "bsc_cs" },
    >
    >             { "value": "quantum_phy", "text": "Quantum Physics", "program": "bsc_phy" },
    >
    >             { "value": "optics", "text": "Optics", "program": "bsc_phy" },
    >
    >             { "value": "thermo", "text": "Thermodynamics", "program": "bsc_phy" },
    >
    >             { "value": "organic_chem", "text": "Organic Chemistry", "program": "bsc_chem" },
    >
    >             { "value": "inorganic_chem", "text": "Inorganic Chemistry", "program": "bsc_chem" },
    >
    > […]
    >
    > Expressions can include question names, variables, and calculated values (described in the [Dynamic Texts](#dynamic-texts) section). Plus, expressions can use [built-in](#built-in-functions) and [custom functions](#custom-functions).
    >
    > ### Supported Operators
    >
    > The SurveyJS expression engine is built upon the <a href="https://github.com/pegjs/pegjs" target="_blank">PEG.js</a> parser generator. The following table gives a brief overview of operators that you can use within expressions. For a detailed look at the grammar rules used by the expression parser, refer to the [`survey-library`](https://github.com/surveyjs/survey-library/blob/70ed9d8cb5a0672cd5d106dabba9b1ef35cc8186/packages/survey-core/src/expressions/grammar.pegjs) GitHub repository.
    >
    > | Operator | Description | Expression example |
    >
    > | -------- | ----------- | ------------------ |
    >
    > | `empty` | Returns `true` if the value is `undefined` or `null`. | `"{q1} empty"` |
    >
    > […]


### wiki/surveyjs/dynamic-texts.md

- **Unsupported Claim (Not Found)** (line 9): A placeholder can name a question value, a variable set from JavaScript, or a calculated value defined in the survey JSON schema.
  - Article text: "A placeholder can name a question value, a variable set from JavaScript, or a calculated value defined in the survey JSON schema"
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The context only states that a placeholder references a question's value by wrapping the question's name in curly brackets. It does not say that placeholders can reference variables set from JavaScript or calculated values defined in the survey JSON schema, so those parts of the claim are not supported by the context.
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
    > To use a question value as a placeholder, specify the question's [`name`](https://surveyjs.io/Documentation/Library?id=Question#name) in curly brackets. The name will be replaced with the question value. For instance, the following example defines two [Single-Line Input](https://surveyjs.io/Documentation/Library?id=questiontextmodel) questions: First Name and Last Name. An [HTML](https://surveyjs.io/Documentation/Library?id=questionhtmlmodel) question uses their `name` property to reference them and display their values:
    >
    > ```js
    > const surveyJson = {
    >   "elements": [
    >     { "name": "firstName", "type": "text", "title": "First Name", "defaultValue": "John" },
    >     { "name": "lastName", "type": "text", "title": "Last Name", "defaultValue": "Smith" },
    >     {
    >       "name": "greetings",
    >       "type": "html",
    >       "html": "<p>Hello, {firstName} {lastName}!</p>"
    >     }
    >   ]
    > };
    > ```
    >
    > […]
    >
    > Variables and calculated values are both used to perform custom calculations within a survey. However, they also have a number of important differences. The following table compares variables with calculated values across multiple criteria:
    >
    > | Criteria | Variables | Calculated values |
    > |--------- | --------- | ----------------- |
    > | Configuration | Configured using JavaScript code | Configured using an expression in the survey JSON schema |
    > | Evaluation / Re-evaluation | Evaluated only once&mdash;when set | Evaluated when the survey model is instantiated and re-evaluated each time dynamic values within the expression are changed |
    > | Inclusion in survey results | Aren't saved in survey results but can be (see below) | Saved in survey results if the `includeIntoResult` property is enabled |
    >
    > […]
    >
    > ```js
    > const surveyJson = {
    >   "elements": [{
    >     "name": "billingAddress",
    >     // ...
    >   }, {
    >     "name": "shippingAddress",
    >     // ...
    >   }, {
    >     "name": "sameAsBilling",
    >     "choices": [ "Yes", "No" ]
    >     // ...
    >   }],
    >   "triggers": [{
    >     "type": "copyvalue",
    >     "expression": "{sameAsBilling} = 'Yes'",
    >     "fromName": "billingAddress",
    >     "setToName": "shippingAddress"
    >   }]
    > }
    > ```
    >
    > > You can use the [`setValueExpression`](/form-library/documentation/api-reference/question#setValueExpression) and [`setValueIf`](/form-library/documentation/api-reference/question#setValueIf) properties as an alternative.
    >
    > ---
    >
    > ### `runexpression`
    >
    > If the `expression` is `true`, the trigger runs another expression specified by the `runExpression` property. You can also save the result of `runExpression` as a question value. For this, assign the question's name to the `setToName` property.
    >
    > ---
    >
    > ### `skip`
    >
    > […]

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The context only states that a question's name in curly brackets is used as a placeholder and replaced with that question's value. It does not say placeholders can reference variables set from JavaScript or calculated values, so those parts of the claim are not supported by the context. The context does not directly contradict them either.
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
    > To use a question value as a placeholder, specify the question's [`name`](https://surveyjs.io/Documentation/Library?id=Question#name) in curly brackets. The name will be replaced with the question value. For instance, the following example defines two [Single-Line Input](https://surveyjs.io/Documentation/Library?id=questiontextmodel) questions: First Name and Last Name. An [HTML](https://surveyjs.io/Documentation/Library?id=questionhtmlmodel) question uses their `name` property to reference them and display their values:
    >
    > ```js
    > const surveyJson = {
    >   "elements": [
    >     { "name": "firstName", "type": "text", "title": "First Name", "defaultValue": "John" },
    >     { "name": "lastName", "type": "text", "title": "Last Name", "defaultValue": "Smith" },
    >     {
    >       "name": "greetings",
    >       "type": "html",
    >       "html": "<p>Hello, {firstName} {lastName}!</p>"
    >     }
    >   ]
    > };
    > ```
    >
    > […]
    >
    > Variables and calculated values are both used to perform custom calculations within a survey. However, they also have a number of important differences. The following table compares variables with calculated values across multiple criteria:
    >
    > | Criteria | Variables | Calculated values |
    > |--------- | --------- | ----------------- |
    > | Configuration | Configured using JavaScript code | Configured using an expression in the survey JSON schema |
    > | Evaluation / Re-evaluation | Evaluated only once&mdash;when set | Evaluated when the survey model is instantiated and re-evaluated each time dynamic values within the expression are changed |
    > | Inclusion in survey results | Aren't saved in survey results but can be (see below) | Saved in survey results if the `includeIntoResult` property is enabled |
    >
    > […]
    >
    > ```js
    > const surveyJson = {
    >   "elements": [{
    >     "name": "billingAddress",
    >     // ...
    >   }, {
    >     "name": "shippingAddress",
    >     // ...
    >   }, {
    >     "name": "sameAsBilling",
    >     "choices": [ "Yes", "No" ]
    >     // ...
    >   }],
    >   "triggers": [{
    >     "type": "copyvalue",
    >     "expression": "{sameAsBilling} = 'Yes'",
    >     "fromName": "billingAddress",
    >     "setToName": "shippingAddress"
    >   }]
    > }
    > ```
    >
    > > You can use the [`setValueExpression`](/form-library/documentation/api-reference/question#setValueExpression) and [`setValueIf`](/form-library/documentation/api-reference/question#setValueIf) properties as an alternative.
    >
    > ---
    >
    > ### `runexpression`
    >
    > If the `expression` is `true`, the trigger runs another expression specified by the `runExpression` property. You can also save the result of `runExpression` as a question value. For this, assign the question's name to the `setToName` property.
    >
    > ---
    >
    > ### `skip`
    >
    > […]

- **Unsupported Claim (Not Found)** (line 9): The V2 version of the SurveyJS docs adds placeholders that read element properties with a $ prefix.
  - Article text: "V2 adds placeholders that read element properties with a `$` prefix"
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context is from the V1 branch of the SurveyJS docs and says nothing about a V2 version or about placeholders that read element properties with a $ prefix. The context describes placeholder prefixes such as row, panel, and parentPanel, but none of them use a $ prefix. The claim is not supported by the context, and the context does not directly contradict it.
    Raw evidence:

    > # Conditional Logic and Dynamic Texts
    >
    > > Source: https://github.com/surveyjs/survey-library/blob/945f22c6d88d7b4681a2f3b39e0426709e0845da/docs/design-survey-conditional-logic.md
    > > Collected: 2026-12-11
    > > Published: 2024-12-30
    > > Branch: V1 (commit 945f22c6d88d7b4681a2f3b39e0426709e0845da)
    > > Licence: MIT License, Copyright (c) 2015-2023 Devsoft Baltic OÜ - http://surveyjs.io/
    >
    > This help topic describes how to implement custom conditional logic and add dynamic texts to your survey.
    >
    > ## Dynamic Texts
    >
    > Survey UI texts support placeholders whose values are computed at runtime to make the texts dynamic. Placeholders can be used in the following places:
    >
    > - Titles and descriptions of surveys, pages, panels, and questions
    > - Properties that accept HTML markup ([`completedHtml`](https://surveyjs.io/Documentation/Library?id=surveymodel#completedHtml), [`loadingHtml`](https://surveyjs.io/Documentation/Library?id=surveymodel#loadingHtml), etc.)
    > - [Expressions](#expressions)
    >
    > You can use the following values as placeholders:
    >
    > - [Question Values](#question-values)
    > - [Variables](#variables)
    > - [Calculated Values](#calculated-values)
    >
    > ### Question Values
    >
    > To use a question value as a placeholder, specify the question's [`name`](https://surveyjs.io/Documentation/Library?id=Question#name) in curly brackets. The name will be replaced with the question value. For instance, the following example defines two [Single-Line Input](https://surveyjs.io/Documentation/Library?id=questiontextmodel) questions: First Name and Last Name. An [HTML](https://surveyjs.io/Documentation/Library?id=questionhtmlmodel) question uses their `name` property to reference them and display their values:
    >
    > ```js
    > const surveyJson = {
    >   "elements": [
    >     { "name": "firstName", "type": "text", "title": "First Name", "defaultValue": "John" },
    >     { "name": "lastName", "type": "text", "title": "Last Name", "defaultValue": "Smith" },
    >     {
    >       "name": "greetings",
    >       "type": "html",
    >       "html": "<p>Hello, {firstName} {lastName}!</p>"
    >     }
    >   ]
    > };
    > ```
    >
    > […]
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

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The context says the propertyValue() function is obsolete and that the dollar sign ($) should be used to access property values instead, with details in the Element Properties section. It does not say that the V2 docs 'add' placeholders, and it does not describe $-prefixed placeholders as a V2 addition. The claim is only partly supported, so it cannot be confirmed or contradicted from the context.
    Raw evidence:

    > # Conditional Logic and Dynamic Texts
    >
    > > Source: https://github.com/surveyjs/survey-library/blob/55430b8edd5d7bac132241aaa77088bfbf821df1/docs/design-survey-conditional-logic.md
    > > Collected: 2026-12-11
    > > Published: 2026-05-18
    > > Branch: V2 (commit 55430b8edd5d7bac132241aaa77088bfbf821df1)
    > > Licence: MIT License, Copyright (c) 2015-2025 Devsoft Baltic OÜ - http://surveyjs.io/
    >
    > This help topic describes how to implement custom conditional logic and add dynamic texts to your survey.
    >
    > ## Dynamic Texts
    >
    > Survey UI texts support placeholders whose values are computed at runtime to make the texts dynamic. Placeholders can be used in the following places:
    >
    > - Titles and descriptions of surveys, pages, panels, and questions
    > - Properties that accept HTML markup ([`completedHtml`](https://surveyjs.io/Documentation/Library?id=surveymodel#completedHtml), [`loadingHtml`](https://surveyjs.io/Documentation/Library?id=surveymodel#loadingHtml), etc.)
    > - [Expressions](#expressions)
    >
    > You can use the following values as placeholders:
    >
    > - [Question Values](#question-values)
    > - [Variables](#variables)
    > - [Calculated Values](#calculated-values)
    >
    > ### Question Values
    >
    > To use a question value as a placeholder, specify the question's [`name`](https://surveyjs.io/Documentation/Library?id=Question#name) in curly brackets. The name will be replaced with the question value. For instance, the following example defines two [Single-Line Input](https://surveyjs.io/Documentation/Library?id=questiontextmodel) questions: First Name and Last Name. An [HTML](https://surveyjs.io/Documentation/Library?id=questionhtmlmodel) question uses their `name` property to reference them and display their values:
    >
    > ```js
    > const surveyJson = {
    >   "elements": [
    >     { "name": "firstName", "type": "text", "title": "First Name", "defaultValue": "John" },
    >     { "name": "lastName", "type": "text", "title": "Last Name", "defaultValue": "Smith" },
    >     {
    >       "name": "greetings",
    >       "type": "html",
    >       "html": "<p>Hello, {firstName} {lastName}!</p>"
    >     }
    >   ]
    > };
    > ```
    >
    > […]
    >
    > > This function is obsolete. Use the dollar sign (`$`) to access property values instead. For details, see the [Element Properties](#element-properties) section.
    >
    > *Definition*: `propertyValue(questionName: string, propertyName: string): any`
    >
    > Returns the value of a property specified for a given question. Supports questions nested within panels or matrices.
    >
    > *Example*: `"expression": "propertyValue('question1', 'visible')"`
    >
    > [View Source Code](https://github.com/surveyjs/survey-library/blob/70ed9d8cb5a0672cd5d106dabba9b1ef35cc8186/packages/survey-core/src/functionsfactory.ts#L641-L657 (linkStyle))
    >
    > ### Custom Functions
    >
    > In addition to [built-in functions](#built-in-functions), expressions can use custom functions. They allow you to extend the functionality of your survey.
    >
    > #### Implement a Custom Function
    >
    > […]


### wiki/surveyjs/react-getting-started.md

- **Unsupported Claim (Not Found)** (line 9): Adding a form takes five steps: installing the survey-react-ui package, importing a style sheet, creating a model from a JSON schema, rendering it with the Survey component, and handling completion in onComplete.
  - Article text: "Adding a form takes five steps: install the `survey-react-ui` package, import a style sheet, create a model from a JSON schema, render it with the `Survey` component, and handle completion in `onComplete`."
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Not Found**. The context lists five steps that match the claim's overall structure: install the survey-react-ui npm package, configure styles, create a model, render the form, and handle form completion. However, the context does not confirm the specific details in the claim, such as importing a style sheet, rendering with the Survey component, or handling completion in onComplete. The context is also truncated after the 'Configure Styles' section, so these details cannot be verified.
    Raw evidence:

    > # React Form Library
    >
    > > Source: https://github.com/surveyjs/survey-library/blob/945f22c6d88d7b4681a2f3b39e0426709e0845da/docs/get-started-react.md
    > > Collected: 2026-12-11
    > > Published: 2024-08-20
    > > Branch: V1 (commit 945f22c6d88d7b4681a2f3b39e0426709e0845da)
    > > Licence: MIT License, Copyright (c) 2015-2023 Devsoft Baltic OÜ - http://surveyjs.io/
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

  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Not Found**. The context confirms the tutorial has five steps: installing the survey-react-ui npm package, configuring styles, creating a model, rendering the form, and handling form completion. However, the visible context does not describe the specifics in the claim, such as importing a style sheet, creating the model from a JSON schema via the Survey component, or handling completion in onComplete. These details are not contradicted, but they are not backed up by the provided context.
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

- **Unsupported Claim (Not Found)** (line 9): The V1 and V2 guides follow the same steps but disagree on the style sheet to import, on server-side rendering, and on the command that starts the app.
  - Article text: "The V1 and V2 guides follow the same steps but disagree on the style sheet to import, on server-side rendering, and on the command that starts the app."
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Not Found**. The retrieval context covers only the V1 branch of the React guide. It says nothing about a V2 guide, its style sheet import, its server-side rendering instructions, or its start command, so the claim that the two guides disagree on these points cannot be verified from the context.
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

  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Not Found**. The retrieval context only covers the V2 React guide (commit 55430b8, Branch V2). It says nothing about a V1 guide, its style sheet, its server-side rendering guidance, or its start command, so the claim that V1 and V2 disagree on these points cannot be verified. The context does state that SurveyJS components do not support SSR and that the app runs with `npm run dev`, but these describe V2 only.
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
    > […]
    >
    > ```js
    > // components/Survey.tsx
    > // ...
    > import { useCallback } from 'react';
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
    > <img src="images/get-started-primitive-survey-alert.png" alt="Get Started with SurveyJS - Survey Results" width="772" height="516">
    >
    > As you can see, form results are saved in a JSON object. Its properties correspond to the `name` property values of your questions in the model schema.
    >
    > To view the application, run `npm run dev` in a command line and open [http://localhost:3000/](http://localhost:3000/) in your browser.
    >
    > <details>
    >     <summary>View Full Code</summary>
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

- **Unsupported Claim (Not Found)** (line 15): Both guides list quick-start templates for Next.js and Remix.
  - Article text: "Both guides list quick-start templates for Next.js and Remix"
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Not Found**. The context lists SurveyJS Next.js and Remix Quickstart Templates, so that part is supported. However, the context comes from a single document (get-started-react.md) and does not mention two separate guides, so the 'both guides' part cannot be verified. It does not directly contradict the claim.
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

  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Not Found**. The retrieval context comes from a single document, the React Form Library get-started guide, and it does list SurveyJS + Next.js and SurveyJS + Remix Quickstart Templates. However, nothing in the context refers to a second guide, so the claim that 'both guides' list these templates cannot be verified and is not directly contradicted. A supported version would be: The React guide lists quick-start templates for Next.js and Remix.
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

- **Blended Contradiction** (line 15): The V1 guide also lists a SurveyJS + React Quickstart Template.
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

  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Contradicted**. The retrieval context states the source is the V2 branch (commit 55430b8edd5d7bac132241aaa77088bfbf821df1), not V1. The guide also lists SurveyJS + Next.js and SurveyJS + Remix Quickstart Templates, not a generic SurveyJS + React Quickstart Template.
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
- **Unsupported Claim (Not Found)** (line 15): The V2 guide no longer mentions the SurveyJS + React Quickstart Template.
  - Article text: "which the V2 guide no longer mentions"
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Not Found**. The retrieval context is from the V1 branch (commit 945f22c6) and does list the 'SurveyJS + React Quickstart Template' link. It says nothing about the V2 guide, so it neither confirms nor directly contradicts the claim that the V2 guide no longer mentions the template.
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

  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Not Found**. The retrieval context does not state whether the V2 guide mentions a SurveyJS + React Quickstart Template. The visible portion lists only the Next.js and Remix Quickstart Templates, but the context is truncated ([…]), and nothing indicates that a React template was removed or that the guide no longer mentions one. The claim's 'no longer' implies a change the context does not support.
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


### wiki/surveyjs/storing-survey-results.md

- **Unsupported Claim (Not Found)** (line 9): The V2 docs no longer offer storage of results in the SurveyJS Service.
  - Article text: "the V2 docs no longer do."
  - `raw/surveyjs/2024-11-13-store-survey-results-v1.md`: **Not Found**. The retrieval context comes from the V1 branch docs and says nothing about V2 docs. It states that the SurveyJS Service allows users to store survey results and JSON schemas, but it does not say whether V2 docs remove that option, so the claim cannot be confirmed or contradicted from the context.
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

  - `raw/surveyjs/2025-03-05-store-survey-results-v2.md`: **Not Found**. The retrieval context does not mention the SurveyJS Service or whether it offers or has stopped offering result storage. It only says survey results are JSON objects to be stored in the user's own database and that the storage method 'fully depends on your backend'. The claim is not supported by the context, but it does not directly contradict it.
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

- **Unsupported Claim (Not Found)** (line 13): The V2 docs give only your own database as a storage option and point to a separate help topic on backend integration.
  - Article text: "The V2 docs give only your own database and point to a separate help topic on backend integration."
  - `raw/surveyjs/2024-11-13-store-survey-results-v1.md`: **Not Found**. The retrieval context covers only the V1 branch of the docs (commit 945f22c6). It does not describe V2 docs at all. For V1, the page lists two storage options, your own database and the SurveyJS Service, not only your own database, and it does not mention a separate backend integration help topic. The claim about V2 cannot be verified from this context.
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
    >
    > [View Demo](https://surveyjs.io/form-library/examples/service-send/ (linkStyle))
    >
    > ## See Also
    >
    > - [Access Survey Results](/Documentation/Library?id=handle-survey-results-access)
    > - [Continue an Incomplete Survey](/Documentation/Library?id=handle-survey-results-continue-incomplete)
    > - [Merge Question Values](/Documentation/Library?id=design-survey-merge-question-values)

  - `raw/surveyjs/2025-03-05-store-survey-results-v2.md`: **Not Found**. The context does say survey results can be stored in your own database and points to a separate backend integration help topic, but it does not say this is the only storage option. It states that 'the way you store them fully depends on your backend,' so the word 'only' is not supported by the context.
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

- **Unsupported Claim (Not Found)** (line 29): The two versions' examples use different transport code.
  - Article text: "The two versions' examples use different transport code"
  - `raw/surveyjs/2024-11-13-store-survey-results-v1.md`: **Not Found**. The retrieval context does not show two versions' examples to compare. It shows one client-side example that sends results with XMLHttpRequest (POST) and a separate server-side NodeJS example that uses survey.clearIncorrectValues. It only identifies the branch as V1, so the claim about differing transport code across two versions cannot be verified.
    Raw evidence:

    > # Store Survey Results
    >
    > > Source: https://github.com/surveyjs/survey-library/blob/945f22c6d88d7b4681a2f3b39e0426709e0845da/docs/how-to-store-survey-results.md
    > > Collected: 2026-12-11
    > > Published: 2024-11-13
    > > Branch: V1 (commit 945f22c6d88d7b4681a2f3b39e0426709e0845da)
    > > Licence: MIT License, Copyright (c) 2015-2023 Devsoft Baltic OÜ - http://surveyjs.io/
    >
    > […]
    >
    > ```js
    > import { Model } from "survey-core";
    >
    > const surveyJson = { ... };
    >
    > const survey = new Model(surveyJson);
    > survey.onComplete.add(function (sender, options) {
    >   // Display the "Saving..." message (pass a string value to display a custom message)
    >   options.showSaveInProgress();
    >   const xhr = new XMLHttpRequest();
    >   xhr.open("POST", "your/server/url");
    >   xhr.setRequestHeader("Content-Type", "application/json; charset=utf-8");
    >   xhr.onload = xhr.onerror = function () {
    >     if (xhr.status == 200) {
    >       // Display the "Success" message (pass a string value to display a custom message)
    >       options.showSaveSuccess();
    >       // Alternatively, you can clear all messages:
    >       // options.clearSaveMessages();
    >     } else {
    >       // Display the "Error" message (pass a string value to display a custom message)
    >       options.showSaveError();
    >     }
    >   };
    >   xhr.send(JSON.stringify(sender.data));
    > });
    > ```
    >
    > […]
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
    >
    > [View Demo](https://surveyjs.io/form-library/examples/service-send/ (linkStyle))
    >
    > ## See Also
    >
    > - [Access Survey Results](/Documentation/Library?id=handle-survey-results-access)
    > - [Continue an Incomplete Survey](/Documentation/Library?id=handle-survey-results-continue-incomplete)
    > - [Merge Question Values](/Documentation/Library?id=design-survey-merge-question-values)

  - `raw/surveyjs/2025-03-05-store-survey-results-v2.md`: **Not Found**. The retrieval context does not mention two versions or compare their examples. It shows only one client-side example that sends results with fetch() and one server-side NodeJS example that uses survey.clearIncorrectValues(true). Whether different transport code exists across versions cannot be determined from the context.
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
    > ```js
    > import { Model } from "survey-core";
    >
    > const surveyJson = { ... };
    >
    > const survey = new Model(surveyJson);
    > survey.onComplete.add((survey, options) => {
    >   options.showSaveInProgress();
    >   const dataObj = { postId: surveyPostId, surveyResult: resultAsStr };
    >   const dataStr = JSON.stringify(dataObj);
    >   const headers = new Headers({ "Content-Type": "application/json; charset=utf-8" });
    >   fetch(surveyServiceUrl + "/post/", {
    >     method: "POST",
    >     body: dataStr,
    >     headers: headers
    >   }).then(response => {
    >     if (!response.ok) {
    >       throw new Error("Could not post the survey results");
    >     }
    >     // Display the "Success" message (pass a string value to display a custom message)
    >     options.showSaveSuccess();
    >     // Alternatively, you can clear all messages:
    >     // options.clearSaveMessages();
    >   }).catch(error => {
    >     // Display the "Error" message (pass a string value to display a custom message)
    >     options.showSaveError();
    >     console.log(error);
    >   });
    > });
    > ```
    >
    > […]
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

