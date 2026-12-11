# Wiki evaluation report

Wiki: `sample (corrupted copy)`
Model: `claude-haiku-5-5`
Retrieval: hybrid (best-matching passages of each Raw Source)
Articles checked: 6
Run: 154 Claims, LLM calls: 402 (845,245 input, 69,303 output tokens), cost $0.1192, 636 s

## Summary

| Finding | Count |
| --- | --- |
| Blended Contradiction | 1 |
| Structural Defect: literal not in Raw Sources | 2 |
| Unsupported Claim (Contradicted) | 16 |
| Unsupported Claim (Not Found) | 15 |

## Faithfulness Score per Article

Share of each Article's Claims that its linked Raw Sources support, worst first.

| Article | Faithfulness Score | Claims |
| --- | --- | --- |
| wiki/surveyjs/react-getting-started.md | 70% | 27 |
| wiki/surveyjs/accessing-survey-results.md | 71% | 24 |
| wiki/surveyjs/dynamic-texts.md | 79% | 19 |
| wiki/surveyjs/conditional-visibility-and-triggers.md | 82% | 40 |
| wiki/surveyjs/expressions.md | 88% | 16 |
| wiki/surveyjs/storing-survey-results.md | 89% | 28 |

## Findings

### wiki/surveyjs/accessing-survey-results.md

- **Unsupported Claim (Contradicted)** (line 9): Full survey results are available as a flat array through getPlainData().
  - Article text: "or as a flat array through `getPlainData()`"
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Contradicted**. The context says getPlainData() returns an array of objects, but it is not entirely flat. For questions with multiple values (isNode is true), each object contains a nested 'data' array with further objects. A more accurate statement is that results are returned as an array of objects, with nested data for multi-value questions.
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

  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Contradicted**. The context says getPlainData() returns an array of objects, but those objects can be nested. Questions with multiple values have isNode set to true and include a nested 'data' array of sub-objects. The results are therefore not a flat structure. A more accurate statement is that getPlainData() returns an array of objects, where multi-value questions contain nested data arrays.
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
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Not Found**. The retrieval context only covers the V1 branch of the documentation (commit 945f22c6). It does not mention V2 docs or compare any V2 API, so the claim that V1 and V2 describe the same API cannot be confirmed or contradicted from the context.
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

  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Not Found**. The retrieval context only describes the V2 branch of the documentation (commit 55430b8edd5d7bac132241aaa77088bfbf821df1). It contains no information about V1 docs, so it cannot confirm or contradict that V1 and V2 describe the same API.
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
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Not Found**. The retrieval context is the V1 branch of the SurveyJS docs and says nothing about V2 documentation, so the claim cannot be verified against it. The context also does not limit itself to clarifying displayValue: it describes the question's value, displayValue, isNode, and data properties, and the plain-data and onComplete result-structure examples.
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

  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Contradicted**. The context does not limit the docs to clarifying displayValue. It also explains the question's value property, getValue(questionName) and setValue(questionName, newValue) methods, the isNode and data fields, the getPlainData() method, and how to modify survey results in the onComplete handler.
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

- **Unsupported Claim (Not Found)** (line 9): An independent audit in Nairobi confirmed these details over nine weeks.
  - Article text: "An independent audit in Nairobi confirmed these details over nine weeks."
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Not Found**. The retrieval context is documentation about accessing and modifying SurveyJS survey results. It says nothing about an independent audit, Nairobi, or a nine-week confirmation period, so the claim is not supported, but it does not directly contradict the context. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Not Found**. The retrieval context is a technical help topic about accessing and modifying SurveyJS survey results. It contains no information about an independent audit, Nairobi, or a nine-week confirmation period, so the claim is neither supported nor directly contradicted by the context. (Judged against the whole Raw Source.)
- **Unsupported Claim (Contradicted)** (line 17): The docs' example uses a rating question named nps_score with rateMin 72 and rateMax 10.
  - Article text: "uses a `rating` question named `nps_score` with `rateMin` 72 and `rateMax` 10"
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Contradicted**. The retrieval context shows the example rating question 'nps_score' with "rateMin": 0 and "rateMax": 10, not rateMin 72. The rateMax value of 10 is correct.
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
    > ```js
    > import { Model } from "survey-core";
    >
    > const surveyJson = {
    >   "elements": [{
    >     "type": "rating",
    >     "name": "nps_score",
    >     "title": "On a scale of zero to ten, how likely are you to recommend our product to a friend or colleague?",
    >     "rateMin": 0,
    >     "rateMax": 10,
    >   }]
    > };
    > const survey = new Model(surveyJson);
    > const npsQuestion = survey.getQuestionByName("nps_score");
    >
    > console.log(npsQuestion.value);
    > // ===== or =====
    > // console.log(survey.getValue("nps_score"));
    >
    > npsQuestion.value = 10;
    > // ===== or =====
    > // console.log(survey.setValue("nps_score", 10));
    > ```
    >
    > If you need to access an individual question value before or immediately after it is changed, handle the Survey's [`onValueChanging`](/Documentation/Library?id=surveymodel#onValueChanging) or [`onValueChanged`](/Documentation/Library?id=surveymodel#onValueChanged) events:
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

  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Contradicted**. The retrieval context shows the nps_score rating question is configured with "rateMin": 0 and "rateMax": 10, not rateMin 72. The rateMax value of 10 is correct, but the rateMin value is wrong.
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
    > ```js
    > import { Model } from "survey-core";
    >
    > const surveyJson = {
    >   "elements": [{
    >     "type": "rating",
    >     "name": "nps_score",
    >     "title": "On a scale of zero to ten, how likely are you to recommend our product to a friend or colleague?",
    >     "rateMin": 0,
    >     "rateMax": 10,
    >   }]
    > };
    > const survey = new Model(surveyJson);
    > const npsQuestion = survey.getQuestionByName("nps_score");
    >
    > console.log(npsQuestion.value);
    > // ===== or =====
    > // console.log(survey.getValue("nps_score"));
    >
    > npsQuestion.value = 10;
    > // ===== or =====
    > // console.log(survey.setValue("nps_score", 10));
    > ```
    >
    > If you need to access an individual question value before or immediately after it is changed, handle the Survey's [`onValueChanging`](/Documentation/Library?id=surveymodel#onValueChanging) or [`onValueChanged`](/Documentation/Library?id=surveymodel#onValueChanged) events:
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

- **Unsupported Claim (Contradicted)** (line 27): The isNode field is not true if the question contains more than one value.
  - Article text: "which is not `true` if the question contains more than one value"
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Contradicted**. The context states that isNode is `true` if the question contains more than one value. The claim says the opposite. The correct statement is that isNode is true when the question contains more than one value.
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

  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Contradicted**. The context states that isNode is `true` if the question contains more than one value ("isNode: boolean, // `true` if the question contains more than one value"). The claim says the opposite, so the correct statement is that isNode is true when a question has multiple values.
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

- **Unsupported Claim (Not Found)** (line 30): Most of the early users of this were based in Nairobi.
  - Article text: "Most of the early users of this were based in Nairobi."
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Not Found**. The retrieval context is a documentation page on accessing and modifying SurveyJS survey results. It says nothing about who the early users of this were or where they were based, so the claim is not supported or contradicted by the context.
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
    > ```js
    > import { Model } from "survey-core";
    >
    > const surveyJson = {
    >   "elements": [{
    >     "type": "rating",
    >     "name": "nps_score",
    >     "title": "On a scale of zero to ten, how likely are you to recommend our product to a friend or colleague?",
    >     "rateMin": 0,
    >     "rateMax": 10,
    >   }]
    > };
    > const survey = new Model(surveyJson);
    > const npsQuestion = survey.getQuestionByName("nps_score");
    >
    > console.log(npsQuestion.value);
    > // ===== or =====
    > // console.log(survey.getValue("nps_score"));
    >
    > npsQuestion.value = 10;
    > // ===== or =====
    > // console.log(survey.setValue("nps_score", 10));
    > ```
    >
    > If you need to access an individual question value before or immediately after it is changed, handle the Survey's [`onValueChanging`](/Documentation/Library?id=surveymodel#onValueChanging) or [`onValueChanged`](/Documentation/Library?id=surveymodel#onValueChanged) events:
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

  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Not Found**. The retrieval context is a documentation page about SurveyJS survey results (getPlainData(), onComplete handling, result data structure). It contains no information about early users or their locations, so the claim is not supported or contradicted by the context.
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
    > - [Store Survey Results](/Documentation/Library?id=handle-survey-results-store)
    > - [Continue an Incomplete Survey](/Documentation/Library?id=handle-survey-results-continue-incomplete)
    > - [Merge Question Values](/Documentation/Library?id=design-survey-merge-question-values)


### wiki/surveyjs/conditional-visibility-and-triggers.md

- **Unsupported Claim (Not Found)** (line 9): A workshop in Osaka later adopted SurveyJS conditional logic as its standard example.
  - Article text: "A workshop in Osaka later adopted this as its standard example."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context describes SurveyJS conditional logic and dynamic texts, but it does not mention a workshop in Osaka or any workshop adopting SurveyJS conditional logic as a standard example. The claim is not supported by the context, so it can be neither confirmed nor contradicted.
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
    > Functions can accept arguments. For example, the following expression shows the built-in [`age`](#age) and [`iif`](#iif) functions. `age` accepts the value of a `birthdate` question. `iif` accepts three arguments: a condition, a value to return when the condition is truthy, and a value to return when the condition is falsy.
    >
    > ```js
    > "expression": "iif(age({birthdate}) >= 21, 'Adult', 'Minor')"
    > ```
    >
    > The following built-in functions are available:
    >
    > […]
    >
    > ```js
    > const surveyJson = {
    >   "elements": [{
    >     "name": "installed",
    >     "choices": ["Google Chrome", "Microsoft Edge", "Firefox", "Internet Explorer", "Safari", "Opera"],
    >     // ...
    >   }, {
    >     "name": "default",
    >     "choicesFromQuestion": "installed",
    >     "choicesFromQuestionMode": "selected"
    >     // ...
    >   }, {
    >     "name": "secondChoice",
    >     "choicesFromQuestion": "installed",
    >     "choicesFromQuestionMode": "selected",
    >     "choicesVisibleIf": "{item} != {default}",
    >     // ...
    >   }]
    > }
    > ```
    >
    > ## Conditional Survey Logic (Triggers)
    >
    > Triggers allow you to implement additional logic that isn't related to [read-only or required state or visibility](#conditional-visibility). Each trigger is associated with an expression and an action. A survey re-evaluates this expression each time values used in it are changed. If the expression returns `true`, the survey performs the associated action.
    >
    > The following triggers are available:
    >
    > - [`complete`](#complete)
    > - [`setvalue`](#setvalue)
    > - [`copyvalue`](#copyvalue)
    > - [`runexpression`](#runexpression)
    > - [`skip`](#skip)
    >
    > ---
    >
    > ### `complete`
    >
    > Completes the survey. The `expression` is evaluated only when a user switches to the next page.
    >
    > In the following code, a trigger completes the survey if the `"age"` question on this page has a value under 18:
    >
    > ```js
    > const surveyJson = {
    >   "elements": [{
    >     "name": "age",
    >     // ...
    >   }],
    >   "triggers": [
    >     { "type": "complete", "expression": "{age} < 18" }
    >   ]
    > }
    > ```
    >
    > [View Demo](https://surveyjs.io/form-library/examples/add-skip-logic-to-survey/ (linkStyle))
    >
    > ---
    >
    > ### `setvalue`
    >
    > Sets a specified value to a given question. The `setValue` property specifies the value; the `setToName` property specifies the question name.
    >
    > In the following code, triggers are used to set the `"ageType"` value to `"minor"` or `"adult"` based on the `"age"` question value:
    >
    > […]

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The retrieval context describes SurveyJS conditional logic and dynamic texts (triggers such as complete, setvalue, copyvalue, runexpression, and skip) but says nothing about a workshop in Osaka or any workshop adopting it as a standard example. The claim is not supported by the context, but it does not directly contradict it.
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
    > […]
    >
    > ```js
    > const surveyJson = {
    >   "elements": [{
    >     "name": "installed",
    >     "choices": ["Google Chrome", "Microsoft Edge", "Firefox", "Internet Explorer", "Safari", "Opera"],
    >     // ...
    >   }, {
    >     "name": "default",
    >     "choicesFromQuestion": "installed",
    >     "choicesFromQuestionMode": "selected"
    >     // ...
    >   }, {
    >     "name": "secondChoice",
    >     "choicesFromQuestion": "installed",
    >     "choicesFromQuestionMode": "selected",
    >     "choicesVisibleIf": "{item} != {default}",
    >     // ...
    >   }]
    > }
    > ```
    >
    > ## Conditional Survey Logic (Triggers)
    >
    > Triggers allow you to implement additional logic that isn't related to [read-only or required state or visibility](#conditional-visibility). Each trigger is associated with an expression and an action. A survey re-evaluates this expression each time values used in it are changed. If the expression returns `true`, the survey performs the associated action.
    >
    > The following triggers are available:
    >
    > - [`complete`](#complete)
    > - [`setvalue`](#setvalue)
    > - [`copyvalue`](#copyvalue)
    > - [`runexpression`](#runexpression)
    > - [`skip`](#skip)
    >
    > ---
    >
    > ### `complete`
    >
    > Completes the survey. The `expression` is evaluated only when a user switches to the next page.
    >
    > In the following code, a trigger completes the survey if the `"age"` question on this page has a value under 18:
    >
    > ```js
    > const surveyJson = {
    >   "elements": [{
    >     "name": "age",
    >     // ...
    >   }],
    >   "triggers": [
    >     { "type": "complete", "expression": "{age} < 18" }
    >   ]
    > }
    > ```
    >
    > [View Demo](https://surveyjs.io/form-library/examples/add-skip-logic-to-survey/ (linkStyle))
    >
    > ---
    >
    > ### `setvalue`
    >
    > Sets a specified value to a given question. The `setValue` property specifies the value; the `setToName` property specifies the question name.
    >
    > In the following code, triggers are used to set the `"ageType"` value to `"minor"` or `"adult"` based on the `"age"` question value:
    >
    > […]

- **Unsupported Claim (Not Found)** (line 9): A group in Krakow spent eleven months on the original design of SurveyJS conditional logic.
  - Article text: "A group in Krakow spent eleven months on the original design of this."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context describes SurveyJS conditional logic (visibleIf, enableIf, requiredIf, item visibility, and triggers) and includes source metadata, but it says nothing about a group in Krakow or about how long the original design took. The claim is not supported by the context, though it does not directly contradict it.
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
    > You should use different properties to specify the visibility of [questions](#question-visibility) and [items (choices, rows, columns)](#item-visibility-choices-columns-rows).
    >
    > ### Question Visibility
    >
    > Assign Boolean expressions to the [`visibleIf`](https://surveyjs.io/Documentation/Library?id=Question#visibleIf), [`enableIf`](https://surveyjs.io/Documentation/Library?id=Question#enableIf), and [`requiredIf`](https://surveyjs.io/Documentation/Library?id=Question#requiredIf) properties of questions, panels, and pages. In the following example, the `visibleIf` property is used to hide the `drivers-license` question for respondents under 16 years old:
    >
    > ```js
    > const surveyJson = {
    >   "elements": [{
    >     "name": "birthdate"
    >   }, {
    >     "name": "drivers-license",
    >     "title": "Have you got a driver's license?",
    >     "visibleIf": "age({birthdate}) >= 16"
    >   }]
    > }
    > ```
    >
    > If you do not specify the `visibleIf`, `enableIf`, and `requiredIf` properties, an element's state depends on the [`isVisible`](/Documentation/Library?id=Question#isVisible), [`isReadOnly`](/Documentation/Library?id=Question#isReadOnly), and [`isRequired`](/Documentation/Library?id=Question#isRequired) properties. You can specify them at design time or use them to get or set the current state at runtime. If you set one of these properties for a panel or page, all nested questions inherit the setting.
    >
    > [View Demo](https://surveyjs.io/form-library/examples/implement-conditional-logic-to-change-question-visibility/ (linkStyle))
    >
    > ### Item Visibility (Choices, Columns, Rows)
    >
    > SurveyJS allows you to control available choices, columns, and rows based on previous answers.
    >
    > #### Specify Visibility Conditions for Individual Items
    >
    > […]
    >
    > ```js
    > const surveyJson = {
    >   "elements": [{
    >     "name": "installed",
    >     "choices": ["Google Chrome", "Microsoft Edge", "Firefox", "Internet Explorer", "Safari", "Opera"],
    >     // ...
    >   }, {
    >     "name": "default",
    >     "choicesFromQuestion": "installed",
    >     "choicesFromQuestionMode": "selected"
    >     // ...
    >   }, {
    >     "name": "secondChoice",
    >     "choicesFromQuestion": "installed",
    >     "choicesFromQuestionMode": "selected",
    >     "choicesVisibleIf": "{item} != {default}",
    >     // ...
    >   }]
    > }
    > ```
    >
    > ## Conditional Survey Logic (Triggers)
    >
    > Triggers allow you to implement additional logic that isn't related to [read-only or required state or visibility](#conditional-visibility). Each trigger is associated with an expression and an action. A survey re-evaluates this expression each time values used in it are changed. If the expression returns `true`, the survey performs the associated action.
    >
    > The following triggers are available:
    >
    > […]

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The retrieval context describes SurveyJS conditional logic features (visibleIf, enableIf, requiredIf, choicesVisibleIf, triggers) and their documentation, but says nothing about a group in Krakow, its duration of eleven months, or who designed the original conditional logic. The claim is not supported or contradicted by the context.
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
    > You should use different properties to specify the visibility of [questions](#question-visibility) and [items (choices, rows, columns)](#item-visibility-choices-columns-rows).
    >
    > ### Question Visibility
    >
    > Assign Boolean expressions to the [`visibleIf`](https://surveyjs.io/Documentation/Library?id=Question#visibleIf), [`enableIf`](https://surveyjs.io/Documentation/Library?id=Question#enableIf), and [`requiredIf`](https://surveyjs.io/Documentation/Library?id=Question#requiredIf) properties of questions, panels, and pages. In the following example, the `visibleIf` property is used to hide the `drivers-license` question for respondents under 16 years old:
    >
    > ```js
    > const surveyJson = {
    >   "elements": [{
    >     "name": "birthdate"
    >   }, {
    >     "name": "drivers-license",
    >     "title": "Have you got a driver's license?",
    >     "visibleIf": "age({birthdate}) >= 16"
    >   }]
    > }
    > ```
    >
    > If you do not specify the `visibleIf`, `enableIf`, and `requiredIf` properties, an element's state depends on the [`isVisible`](/Documentation/Library?id=Question#isVisible), [`isReadOnly`](/Documentation/Library?id=Question#isReadOnly), and [`isRequired`](/Documentation/Library?id=Question#isRequired) properties. You can specify them at design time or use them to get or set the current state at runtime. If you set one of these properties for a panel or page, all nested questions inherit the setting.
    >
    > [View Demo](https://surveyjs.io/form-library/examples/implement-conditional-logic-to-change-question-visibility/ (linkStyle))
    >
    > ### Item Visibility (Choices, Columns, Rows)
    >
    > SurveyJS allows you to control available choices, columns, and rows based on previous answers.
    >
    > #### Specify Visibility Conditions for Individual Items
    >
    > […]
    >
    > ```js
    > const surveyJson = {
    >   "elements": [{
    >     "name": "installed",
    >     "choices": ["Google Chrome", "Microsoft Edge", "Firefox", "Internet Explorer", "Safari", "Opera"],
    >     // ...
    >   }, {
    >     "name": "default",
    >     "choicesFromQuestion": "installed",
    >     "choicesFromQuestionMode": "selected"
    >     // ...
    >   }, {
    >     "name": "secondChoice",
    >     "choicesFromQuestion": "installed",
    >     "choicesFromQuestionMode": "selected",
    >     "choicesVisibleIf": "{item} != {default}",
    >     // ...
    >   }]
    > }
    > ```
    >
    > ## Conditional Survey Logic (Triggers)
    >
    > Triggers allow you to implement additional logic that isn't related to [read-only or required state or visibility](#conditional-visibility). Each trigger is associated with an expression and an action. A survey re-evaluates this expression each time values used in it are changed. If the expression returns `true`, the survey performs the associated action.
    >
    > The following triggers are available:
    >
    > […]

- **Unsupported Claim (Not Found)** (line 9): The V1 and V2 docs describe the overview part of conditional logic identically.
  - Article text: "The V1 and V2 docs describe this part identically."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context only comes from the V1 branch (commit 945f22c6d88d7b4681a2f3b39e0426709e0845da) and contains no information about the V2 docs, so it cannot confirm that the two versions describe the overview part of conditional logic identically.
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

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The retrieval context only contains the V2 branch of the conditional logic documentation (commit 55430b8). It contains no V1 documentation, so it cannot confirm or contradict that the V1 and V2 docs describe the overview part identically.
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

- **Unsupported Claim (Not Found)** (line 13): Most of the early users of expression-based conditions were based in Winnipeg.
  - Article text: "Most of the early users of this were based in Winnipeg."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context does not mention early users of expression-based conditions or where they were based. It covers calculated values, expression operators, and a full-name example, so the claim about Winnipeg is unsupported by the context.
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
    > - `name` - A name that identifies the calculated value.
    > - `expression` - An expression that returns the calculated value.
    > - `includeIntoResult` - A Boolean property that specifies whether to include the calculated value in survey results.
    >
    > The following code shows how to calculate a full name value based on the first and last names:
    >
    > ```js
    > const surveyJson = {
    >   "elements": [
    >     { "name": "firstName", "type": "text", "title": "First Name", "defaultValue": "John" },
    >     { "name": "lastName", "type": "text", "title": "Last Name", "defaultValue": "Smith" },
    >     {
    >       "name": "greetings",
    >       "type": "html",
    >       "html": "<p>Hello, {fullname}!</p>"
    >     }
    >   ],
    >   "calculatedValues": [{
    >     "name": "fullname",
    >     "expression": "{firstName} +  ' ' + {lastName}"
    >   }]
    > };
    > ```
    >
    > [View Demo](https://surveyjs.io/form-library/examples/custom-variables-for-background-form-calculations/ (linkStyle))
    >
    > <div id="variables-vs-question-values"></div>
    >
    > ### Variables vs Calculated Values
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
    >
    > [View Source Code](https://github.com/surveyjs/survey-library/blob/54b8acc0b19fcad282d5306e3124cf89e9ab4fa9/src/functionsfactory.ts#L390-L396 (linkStyle))
    >
    > […]

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The retrieval context does not mention early users of expression-based conditions or where they were based. It only describes the SurveyJS expression engine, its operators, and calculated values, so the claim cannot be confirmed or contradicted.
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
    > - `name` - A name that identifies the calculated value.
    > - `expression` - An expression that returns the calculated value.
    > - `includeIntoResult` - A Boolean property that specifies whether to include the calculated value in survey results.
    >
    > The following code shows how to calculate a full name value based on the first and last names:
    >
    > ```js
    > const surveyJson = {
    >   "elements": [
    >     { "name": "firstName", "type": "text", "title": "First Name", "defaultValue": "John" },
    >     { "name": "lastName", "type": "text", "title": "Last Name", "defaultValue": "Smith" },
    >     {
    >       "name": "greetings",
    >       "type": "html",
    >       "html": "<p>Hello, {fullname}!</p>"
    >     }
    >   ],
    >   "calculatedValues": [{
    >     "name": "fullname",
    >     "expression": "{firstName} +  ' ' + {lastName}"
    >   }]
    > };
    > ```
    >
    > [View Demo](https://surveyjs.io/form-library/examples/custom-variables-for-background-form-calculations/ (linkStyle))
    >
    > <div id="variables-vs-question-values"></div>
    >
    > ### Variables vs Calculated Values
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

- **Unsupported Claim (Contradicted)** (line 24): The docs' example hides a drivers-license question with the visibleIf expression age({birthdate}) >= 34.
  - Article text: "The docs' example hides a `drivers-license` question with `"visibleIf": "age({birthdate}) >= 34"`"
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Contradicted**. The retrieval context states that the example's visibleIf expression is "age({birthdate}) >= 16", not ">= 34". The drivers-license question is hidden for respondents under 16 years old.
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
    > ```js
    > import { FunctionFactory } from "survey-core";
    >
    > // Accepts a birthdate and returns the current age in full years
    > function age(params: any[]): any {
    >   if (!params && params.length < 1) return null;
    >   if (!params[0]) return null;
    >   var birthDate = new Date(params[0]);
    >   var today = new Date();
    >   var age = today.getFullYear() - birthDate.getFullYear();
    >   var m = today.getMonth() - birthDate.getMonth();
    >   if (m < 0 || (m === 0 && today.getDate() < birthDate.getDate())) {
    >     age -= age > 0 ? 1 : 0;
    >   }
    >   return age;
    > }
    > // Register the `age` function under the `age` alias
    > FunctionFactory.Instance.register("age", age);
    > ```
    >
    > [View Source Code](https://github.com/surveyjs/survey-library/blob/68eb0054dc83d2f45a6daa1042bf7440c8faf007/src/functionsfactory.ts#L218-L230 (linkStyle))
    > [View Demo](https://surveyjs.io/form-library/examples/condition-customfunctions/ (linkStyle))
    >
    > #### Access Survey Elements Within a Custom Function
    >
    > […]
    >
    > | Expression | Description |
    > | ---------- | ----------- |
    > | `"{age} >= 21"` | Evaluates to `true` if the `"age"` question has a value of 21 or higher. |
    > | `"({rank1} + {rank2} + {rank3}) > 21 and {isLoyal} = 'yes'"` | The `or` and `and` operators combine two or more conditions. |
    > | `"{name} notempty"` | Evaluates to `true` if the `"name"` question has any value. |
    > | `"{name} empty"`| Evaluates to `true` if the `"name"` question has no value. |
    > | `"{speakinglanguages} = ['English', 'Spanish']"` | Evaluates to `true` if strictly English and Spanish are selected in the `"speakinglanguages"` question. If one of the languages is not selected or other languages are selected too, the expression evaluates to `false`. |
    > | `"{speakinglanguages} contains 'Spanish'"` | Evaluates to `true` if Spanish is selected. Other languages may or may not be selected. |
    > | `"age({birthdate}) >= 21"` | Evaluates to `true` if the `age` function returns 21 or higher. |
    >
    > You should use different properties to specify the visibility of [questions](#question-visibility) and [items (choices, rows, columns)](#item-visibility-choices-columns-rows).
    >
    > ### Question Visibility
    >
    > Assign Boolean expressions to the [`visibleIf`](https://surveyjs.io/Documentation/Library?id=Question#visibleIf), [`enableIf`](https://surveyjs.io/Documentation/Library?id=Question#enableIf), and [`requiredIf`](https://surveyjs.io/Documentation/Library?id=Question#requiredIf) properties of questions, panels, and pages. In the following example, the `visibleIf` property is used to hide the `drivers-license` question for respondents under 16 years old:
    >
    > ```js
    > const surveyJson = {
    >   "elements": [{
    >     "name": "birthdate"
    >   }, {
    >     "name": "drivers-license",
    >     "title": "Have you got a driver's license?",
    >     "visibleIf": "age({birthdate}) >= 16"
    >   }]
    > }
    > ```
    >
    > […]

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Contradicted**. The retrieval context shows the visibleIf expression in the example is age({birthdate}) >= 16, not >= 34. The drivers-license question is hidden for respondents under 16 years old.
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
    > Returns `true` if the survey is in display or preview mode.
    >
    > *Example*: `"expression": "isDisplayMode()"`
    >
    > [View Source Code](https://github.com/surveyjs/survey-library/blob/70ed9d8cb5a0672cd5d106dabba9b1ef35cc8186/packages/survey-core/src/functionsfactory.ts#L520-L523 (linkStyle))
    >
    > ---
    >
    > #### `age`
    >
    > *Definition*: `age(birthdate: any): number`
    >
    > Returns age according to a given birthdate. The date argument (which is typically taken from a question) should be defined as a valid [JavaScript Date](https://www.w3schools.com/jsref/jsref_obj_date.asp).
    >
    > *Example*: `"expression": "age({birthdate})"`
    >
    > [View Source Code](https://github.com/surveyjs/survey-library/blob/70ed9d8cb5a0672cd5d106dabba9b1ef35cc8186/packages/survey-core/src/functionsfactory.ts#L439-L443 (linkStyle))
    >
    > ---
    >
    > #### `currentDate`
    >
    > *Definition*: `currentDate(): Date`
    >
    > Returns the current date and time.
    >
    > *Example*: `"expression": "currentDate()"`
    >
    > […]
    >
    > ```js
    > import { registerFunction } from "survey-core";
    >
    > // Accepts a birthdate and returns the current age in full years
    > function age(params: any[]): any {
    >   if (!params && params.length < 1) return null;
    >   if (!params[0]) return null;
    >   var birthDate = new Date(params[0]);
    >   var today = new Date();
    >   var age = today.getFullYear() - birthDate.getFullYear();
    >   var m = today.getMonth() - birthDate.getMonth();
    >   if (m < 0 || (m === 0 && today.getDate() < birthDate.getDate())) {
    >     age -= age > 0 ? 1 : 0;
    >   }
    >   return age;
    > }
    > // Register the `age` function under the `age` alias
    > registerFunction({ name: "age", func: age });
    > ```
    >
    > [View Demo](https://surveyjs.io/form-library/examples/condition-customfunctions/ (linkStyle))
    >
    > #### Access Survey Elements Within a Custom Function
    >
    > […]
    >
    > You should use different properties to specify the visibility of [questions](#question-visibility) and [items (choices, rows, columns)](#item-visibility-choices-columns-rows).
    >
    > ### Question Visibility
    >
    > Assign Boolean expressions to the [`visibleIf`](https://surveyjs.io/Documentation/Library?id=Question#visibleIf), [`enableIf`](https://surveyjs.io/Documentation/Library?id=Question#enableIf), and [`requiredIf`](https://surveyjs.io/Documentation/Library?id=Question#requiredIf) properties of questions, panels, and pages. In the following example, the `visibleIf` property is used to hide the `drivers-license` question for respondents under 16 years old:
    >
    > ```js
    > const surveyJson = {
    >   "elements": [{
    >     "name": "birthdate"
    >   }, {
    >     "name": "drivers-license",
    >     "title": "Have you got a driver's license?",
    >     "visibleIf": "age({birthdate}) >= 16"
    >   }]
    > }
    > ```
    >
    > […]

- **Unsupported Claim (Not Found)** (line 30): An independent audit in Montevideo confirmed these item visibility details over nine weeks.
  - Article text: "An independent audit in Montevideo confirmed these details over nine weeks."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context describes how item visibility is configured with visibleIf in SurveyJS, but says nothing about an independent audit, Montevideo, or a nine-week confirmation period. The claim is not supported by the context, though it does not directly contradict it.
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
    > You should use different properties to specify the visibility of [questions](#question-visibility) and [items (choices, rows, columns)](#item-visibility-choices-columns-rows).
    >
    > ### Question Visibility
    >
    > Assign Boolean expressions to the [`visibleIf`](https://surveyjs.io/Documentation/Library?id=Question#visibleIf), [`enableIf`](https://surveyjs.io/Documentation/Library?id=Question#enableIf), and [`requiredIf`](https://surveyjs.io/Documentation/Library?id=Question#requiredIf) properties of questions, panels, and pages. In the following example, the `visibleIf` property is used to hide the `drivers-license` question for respondents under 16 years old:
    >
    > ```js
    > const surveyJson = {
    >   "elements": [{
    >     "name": "birthdate"
    >   }, {
    >     "name": "drivers-license",
    >     "title": "Have you got a driver's license?",
    >     "visibleIf": "age({birthdate}) >= 16"
    >   }]
    > }
    > ```
    >
    > […]
    >
    > Individual items (choices, columns, rows) can be configured with objects. Each object can have a `visibleIf` property that accepts an expression. When the expression evaluates to `true`, the associated item becomes visible.
    >
    > In the following code, the `SMS` and `WhatsApp` choices are visible only if a user has entered their phone number:
    >
    > ```js
    > const surveyJson = {
    >   "elements": [{
    >     "name": "Contacts"
    >     "choices": [
    >       "Email",
    >       { "value": "SMS", "visibleIf": "{phone} notempty" },
    >       { "value": "WhatsApp", "visibleIf": "{phone} notempty" }
    >     ]
    >   },
    >   // ...
    >   ]
    > }
    > ```
    >
    > [View Demo](https://surveyjs.io/Examples/Library?id=condition-choicesVisibleIf (linkStyle))
    >
    > This technique has one drawback: if a question contains many items, you have to copy the same expression into every item that should have dynamic visibility. If that is your case, use the technique described in the next topic.
    >
    > #### Combine Visibility Conditions
    >
    > […]

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The retrieval context describes SurveyJS conditional logic, expression functions, and visibility properties (visibleIf, enableIf, requiredIf). It says nothing about an independent audit in Montevideo, nor about any audit confirming item visibility details over nine weeks. The claim is not supported by the context, so it cannot be verified from it.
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
    > ```js
    > // ...
    > // Omitted: `SurveyModel` creation
    > // ...
    >
    > // Validate syntax errors only
    > const results = survey.validateExpressions({
    >   variables: false,
    >   functions: false,
    >   semantics: false
    > });
    > ```
    >
    > ## Conditional Visibility
    >
    > You can specify whether an individual survey element is visible, read-only, or required based on a condition. This functionality is built upon Boolean expressions. Such expressions evaluate to `true` or `false`.
    >
    > A survey parses and runs all expressions on startup. If a Boolean expression evaluates to `false`, the corresponding element becomes invisible (or read-only, or optional); if it evaluates to `true`, the element becomes visible (or enabled, or required). After any value used in an expression changes, the survey re-evaluates this expression.
    >
    > The table below shows examples of Boolean expressions. For a full list of operators available within expressions, refer to the [Supported Operators](#supported-operators) section.
    >
    > […]
    >
    > You should use different properties to specify the visibility of [questions](#question-visibility) and [items (choices, rows, columns)](#item-visibility-choices-columns-rows).
    >
    > ### Question Visibility
    >
    > Assign Boolean expressions to the [`visibleIf`](https://surveyjs.io/Documentation/Library?id=Question#visibleIf), [`enableIf`](https://surveyjs.io/Documentation/Library?id=Question#enableIf), and [`requiredIf`](https://surveyjs.io/Documentation/Library?id=Question#requiredIf) properties of questions, panels, and pages. In the following example, the `visibleIf` property is used to hide the `drivers-license` question for respondents under 16 years old:
    >
    > ```js
    > const surveyJson = {
    >   "elements": [{
    >     "name": "birthdate"
    >   }, {
    >     "name": "drivers-license",
    >     "title": "Have you got a driver's license?",
    >     "visibleIf": "age({birthdate}) >= 16"
    >   }]
    > }
    > ```
    >
    > […]

- **Unsupported Claim (Contradicted)** (line 44): For setvalue and copyvalue, the question properties setValueExpression and setValueIf are not an alternative.
  - Article text: "For `setvalue` and `copyvalue`, the question properties `setValueExpression` and `setValueIf` are not an alternative"
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Contradicted**. The context directly contradicts this claim. For both the setvalue and copyvalue triggers, the documentation states: 'You can use the setValueExpression and setValueIf properties as an alternative.'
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
    > > When using the `displayValue` function within a [`setValueExpression`](https://surveyjs.io/form-library/documentation/api-reference/question#setValueExpression), specify the [`setValueIf`](https://surveyjs.io/form-library/documentation/api-reference/question#setValueIf) expression as well. This requirement stems from the fact that the `setValueExpression` is reevaluated only when `setValueIf` is `true` or once the value of a referenced question is changed. Although you do pass a question name to the `displayValue` function, this name is only used to access the question within JavaScript code and doesn't directly reference it. To trigger the reevaluation in this case, define the `setValueIf` expression as follows:
    > >
    > > ```js
    > > "setValueExpression": "displayValue('my-dropdown-question')",
    > > "setValueIf": "{my-dropdown-question} notempty"
    > > ```
    >
    > ---
    >
    > #### `propertyValue`
    >
    > *Definition*: `propertyValue(questionName: string, propertyName: string): any`
    >
    > […]
    >
    > ```js
    > const surveyJson = {
    >   "elements": [{
    >     "name": "age",
    >     // ...
    >   }, {
    >     "name": "ageType",
    >     // ...
    >   }],
    >   "triggers": [{
    >     "type": "setvalue",
    >     "expression": "{age} < 18",
    >     "setToName": "ageType",
    >     "setValue": "minor"
    >   }, {
    >     "type": "setvalue",
    >     "expression": "{age} >= 18",
    >     "setToName": "ageType",
    >     "setValue": "adult"
    >   }]
    > }
    > ```
    >
    > > You can use the [`setValueExpression`](/form-library/documentation/api-reference/question#setValueExpression) and [`setValueIf`](/form-library/documentation/api-reference/question#setValueIf) properties as an alternative.
    >
    > ---
    >
    > ### `copyvalue`
    >
    > Copies a value from one question to another. The `fromName` property specifies the source question; the `setToName` property specifies the target question.
    >
    > In the following code, a trigger copies the `"billingAddress"` question value into the `"shippingAddress"` question if the `"sameAsBilling"` question is `Yes`:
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

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Contradicted**. The context states that for both the setvalue and copyvalue triggers, 'You can use the setValueExpression and setValueIf properties as an alternative.' The claim that they are not an alternative directly contradicts this.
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
    > > When using the `displayValue` function within a [`setValueExpression`](https://surveyjs.io/form-library/documentation/api-reference/question#setValueExpression), specify the [`setValueIf`](https://surveyjs.io/form-library/documentation/api-reference/question#setValueIf) expression as well. This requirement stems from the fact that the `setValueExpression` is reevaluated only when `setValueIf` is `true` or once the value of a referenced question is changed. Although you do pass a question name to the `displayValue` function, this name is only used to access the question within JavaScript code and doesn't directly reference it. To trigger the reevaluation in this case, define the `setValueIf` expression as follows:
    > >
    > > ```js
    > > "setValueExpression": "displayValue('my-dropdown-question')",
    > > "setValueIf": "{my-dropdown-question} notempty"
    > > ```
    >
    > ---
    >
    > #### `propertyValue`
    >
    > […]
    >
    > ```js
    > const surveyJson = {
    >   "elements": [{
    >     "name": "age",
    >     // ...
    >   }, {
    >     "name": "ageType",
    >     // ...
    >   }],
    >   "triggers": [{
    >     "type": "setvalue",
    >     "expression": "{age} < 18",
    >     "setToName": "ageType",
    >     "setValue": "minor"
    >   }, {
    >     "type": "setvalue",
    >     "expression": "{age} >= 18",
    >     "setToName": "ageType",
    >     "setValue": "adult"
    >   }]
    > }
    > ```
    >
    > > You can use the [`setValueExpression`](/form-library/documentation/api-reference/question#setValueExpression) and [`setValueIf`](/form-library/documentation/api-reference/question#setValueIf) properties as an alternative.
    >
    > ---
    >
    > ### `copyvalue`
    >
    > Copies a value from one question to another. The `fromName` property specifies the source question; the `setToName` property specifies the target question.
    >
    > In the following code, a trigger copies the `"billingAddress"` question value into the `"shippingAddress"` question if the `"sameAsBilling"` question is `Yes`:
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


### wiki/surveyjs/dynamic-texts.md

- **Unsupported Claim (Contradicted)** (line 9): SurveyJS UI texts cannot contain placeholders in curly brackets whose values are computed at runtime.
  - Article text: "SurveyJS UI texts cannot contain placeholders in curly brackets whose values are computed at runtime."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Contradicted**. The retrieval context states that survey UI texts support placeholders whose values are computed at runtime to make the texts dynamic. The claim that UI texts cannot contain such placeholders is contradicted; placeholders in curly brackets are explicitly supported in titles, descriptions, HTML-accepting properties, and expressions.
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

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Contradicted**. The context states that survey UI texts support placeholders whose values are computed at runtime to make the texts dynamic, so placeholders in curly brackets with runtime-computed values are supported, not prohibited.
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
    >             "Medical College",
    >
    >             "Fine Arts College"
    >
    >           ]
    >
    >         },
    >
    >         {
    >
    >           "type": "dropdown",
    >
    >           "name": "program",
    >
    >           "title": "Program and specialization",
    >
    >           "choices": [
    >
    >             { "value": "bsc_cs", "text": "B.Sc - Computer Science", "college": "Science College" },
    >
    >             { "value": "bsc_phy", "text": "B.Sc - Physics", "college": "Science College" },
    >
    >             { "value": "bsc_chem", "text": "B.Sc - Chemistry", "college": "Science College" },
    >
    >             { "value": "btech_cse", "text": "B.Tech - Computer Science & Engineering", "college": "Engineering College" },
    >
    >             { "value": "btech_mech", "text": "B.Tech - Mechanical Engineering", "college": "Engineering College" },
    >
    >             { "value": "btech_civil", "text": "B.Tech - Civil Engineering", "college": "Engineering College" },
    >
    >             { "value": "bba", "text": "BBA - Bachelor of Business Administration", "college": "Management College" },
    >
    > […]

- **Unsupported Claim (Contradicted)** (line 21): The placeholder {matrix.row} is used for a Single-Select Matrix.
  - Article text: "`{matrix.row}` for a Single-Select Matrix"
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Contradicted**. The context does not list {matrix.row} as a placeholder. For a Single-Select Matrix, the context gives {row.columnname}, which accesses a cell in the same row, and {questionname.rowname}, which is listed under the Single-Select Matrix entry in the first table. The correct placeholders are therefore {row.columnname} or {questionname.rowname}.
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
    >         <td><a href="/Documentation/Library?id=questionmultipletextmodel" class="v2-class---paragraph-link">Multiple Textboxes</a></td>
    >
    >         <td><code>{questionname.itemname}</code></td>
    >
    >       </tr>
    >
    >       <tr>
    >
    >         <td><a href="/Documentation/Library?id=questionmatrixmodel" class="v2-class---paragraph-link">Single-Select Matrix</a></td>
    >
    >         <td><code>{questionname.rowname}</code></td>
    >
    >       </tr>
    >
    >       <tr>
    >
    >         <td rowspan="2" style="vertical-align:middle"><a href="/Documentation/Library?id=questionmatrixdropdownmodel" class="v2-class---paragraph-link">Multi-Select Matrix</a></td>
    >
    >         <td><code>{questionname.rowname.columnname}</code></td>
    >
    >       </tr>
    >
    >       <tr>
    >
    >         <td><code>{questionname-total.columnname}</code> (accesses a cell in the total row)</td>
    >
    >       </tr>
    >
    >     </tbody>
    >
    >   </table>
    >
    > </div>
    >
    > [View Demo](https://surveyjs.io/form-library/examples/use-and-represent-complex-questions-in-expressions/ (linkStyle))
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

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The context does not mention a {matrix.row} placeholder. For Single-Select Matrix, it documents {maxtrixid.rowid} (matrix ID plus row ID) and the prefixed {row.columnid}, which accesses a cell in the same row. The claim is not supported by the context, but it does not directly contradict it.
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
    >         <td>Accesses the row name (the <code>value</code> property within objects in the <a href="https://surveyjs.io/form-library/documentation/api-reference/matrix-table-with-dropdown-list#rows"><code>rows</code></a> array). Use this placeholder if you need to distinguish between matrix rows.</td>
    >
    >       </tr>
    >
    >       <tr>
    >
    >         <td style="vertical-align:middle"><code>{rowTitle}</code></td>
    >
    >         <td>Accesses the row title (the <code>text</code> property within objects in the <a href="https://surveyjs.io/form-library/documentation/api-reference/matrix-table-with-dropdown-list#rows"><code>rows</code></a> array).</td>
    >
    >       </tr>
    >
    >       <tr>
    >
    >         <td style="vertical-align:middle"><a href="/form-library/documentation/api-reference/matrix-table-with-dropdown-list">Multi-Select Matrix</a>, <a href="/form-library/documentation/api-reference/dynamic-matrix-table-question-model">Dynamic Matrix</a></td>
    >
    >         <td><code>{totalRow.columnid}</code></td>
    >
    > […]

- **Unsupported Claim (Contradicted)** (line 39): The rowIndex and visibleRowIndex prefixes both start counting at 67.
  - Article text: "`{rowIndex}` and `{visibleRowIndex}` for a row's index among all rows or among visible rows, both starting with 67"
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context does not mention 'rowIndex' or 'visibleRowIndex' or state where their counting starts. It only lists the 'row', 'panel', and 'parentPanel' prefixes and shows index-based syntax such as {dynamicmatrixname[rowindex].columnname}. The claim that both start counting at 67 is not supported by the context, and the context does not directly contradict it. Indexes in such syntax typically start at 0, but the context does not say so.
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

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Contradicted**. The retrieval context states that both {rowIndex} and {visibleRowIndex} start with 1, not 67. {rowIndex} accesses the row index within all rows, and {visibleRowIndex} accesses the row index within visible rows, and both start counting at 1.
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
    >         <td>Accesses the row name (the <code>value</code> property within objects in the <a href="https://surveyjs.io/form-library/documentation/api-reference/matrix-table-with-dropdown-list#rows"><code>rows</code></a> array). Use this placeholder if you need to distinguish between matrix rows.</td>
    >
    >       </tr>
    >
    >       <tr>
    >
    >         <td style="vertical-align:middle"><code>{rowTitle}</code></td>
    >
    >         <td>Accesses the row title (the <code>text</code> property within objects in the <a href="https://surveyjs.io/form-library/documentation/api-reference/matrix-table-with-dropdown-list#rows"><code>rows</code></a> array).</td>
    >
    >       </tr>
    >
    >       <tr>
    >
    >         <td style="vertical-align:middle"><a href="/form-library/documentation/api-reference/matrix-table-with-dropdown-list">Multi-Select Matrix</a>, <a href="/form-library/documentation/api-reference/dynamic-matrix-table-question-model">Dynamic Matrix</a></td>
    >
    >         <td><code>{totalRow.columnid}</code></td>
    >
    > […]
    >
    > For example, the following code uses item-level properties to implement cascading dropdowns. The `"program"` dropdown filters items based on the selected college, and the `"course"` dropdown filters items based on the selected program. Both filters use `{$item.propname}` to access item attributes defined through custom properties.
    >
    > <details>
    >   <summary>View Code Example</summary>
    >
    > ```js
    >
    > import { Serializer } from " survey-core";
    >
    > Serializer.addProperty("itemvalue", { name: "college" });
    >
    > Serializer.addProperty("itemvalue", { name: "program" });
    >
    > const surveyJson = {
    >
    >   "title": "STUDENT FEEDBACK ON CLASSROOM TEACHING",
    >
    >   "pages": [
    >
    >     {
    >
    >       "name": "intro",
    >
    >       "elements": [
    >
    >         {
    >
    >           "type": "dropdown",
    >
    >           "name": "college",
    >
    >           "title": "Select your college",
    >
    >           "placeholder": "Select college...",
    >
    >           "choices": [
    >
    >             "Science College",
    >
    >             "Engineering College",
    >
    >             "Management College",
    >
    > […]

- **Unsupported Claim (Not Found)** (line 61): The first version of the calculated values feature was written by a team of seven in Lisbon.
  - Article text: "The first version of this was written by a team of seven in Lisbon."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context describes calculated values, how they are configured and re-evaluated, and how they differ from variables. It says nothing about who wrote the first version of the feature, how many people were on the team, or where they worked, so the claim cannot be verified from the context.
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

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The retrieval context covers SurveyJS conditional logic, expressions, operators, and dynamic texts, but says nothing about who wrote the first version of the calculated values feature, the size of the team, or where they worked (Lisbon). The claim is not supported by the context, and the context does not contradict it.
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
    >             "Medical College",
    >
    >             "Fine Arts College"
    >
    >           ]
    >
    >         },
    >
    >         {
    >
    >           "type": "dropdown",
    >
    >           "name": "program",
    >
    >           "title": "Program and specialization",
    >
    >           "choices": [
    >
    >             { "value": "bsc_cs", "text": "B.Sc - Computer Science", "college": "Science College" },
    >
    >             { "value": "bsc_phy", "text": "B.Sc - Physics", "college": "Science College" },
    >
    >             { "value": "bsc_chem", "text": "B.Sc - Chemistry", "college": "Science College" },
    >
    >             { "value": "btech_cse", "text": "B.Tech - Computer Science & Engineering", "college": "Engineering College" },
    >
    >             { "value": "btech_mech", "text": "B.Tech - Mechanical Engineering", "college": "Engineering College" },
    >
    >             { "value": "btech_civil", "text": "B.Tech - Civil Engineering", "college": "Engineering College" },
    >
    >             { "value": "bba", "text": "BBA - Bachelor of Business Administration", "college": "Management College" },
    >
    > […]
    >
    >             { "value": "physical_chem", "text": "Physical Chemistry", "program": "bsc_chem" },
    >
    >             { "value": "oop", "text": "Object-Oriented Programming", "program": "btech_cse" },
    >
    >             { "value": "networks", "text": "Computer Networks", "program": "btech_cse" },
    >
    >             { "value": "ai", "text": "Artificial Intelligence", "program": "btech_cse" },
    >
    >             { "value": "thermo_mech", "text": "Thermodynamics", "program": "btech_mech" },
    >
    >             { "value": "fluid_mech", "text": "Fluid Mechanics", "program": "btech_mech" },
    >
    >             { "value": "machine_design", "text": "Machine Design", "program": "btech_mech" },
    >
    >             { "value": "structural", "text": "Structural Engineering", "program": "btech_civil" },
    >
    >             { "value": "surveying", "text": "Surveying", "program": "btech_civil" },
    >
    >             { "value": "geotech", "text": "Geotechnical Engineering", "program": "btech_civil" },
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


### wiki/surveyjs/expressions.md

- **Structural Defect: literal not in Raw Sources** (line 78): `2.5.5` is not found verbatim in the linked Raw Sources.
- **Unsupported Claim (Contradicted)** (line 31): The V2 docs note that comparison operations in expressions are not case-sensitive.
  - Article text: "The V2 docs note that comparison operations are not case-sensitive."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context comes from the V1 branch of the documentation and says nothing about whether comparison operations in expressions are case-sensitive, so the claim is not supported. The claim also refers to V2 docs, while the context is V1 (commit 945f22c6d88d7b4681a2f3b39e0426709e0845da).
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

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Contradicted**. The retrieval context explicitly states that comparison operations are case-sensitive ("> Comparison operations are case-sensitive."), so the claim that they are not case-sensitive is contradicted.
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
    >
    > | `#` | Disables type conversion for a referenced value (e.g., string values `"true"`, `"false"`, `"123"` won't be converted to corresponding Boolean and numeric values). | `"{#q1}"` |
    >
    > > Comparison operations are case-sensitive.
    >
    > ### Built-In Functions
    >
    > Functions allow you to perform additional calculations within an expression. One expression can contain multiple function calls.
    >
    > Functions can accept arguments. For example, the following expression shows the built-in [`age`](#age) and [`iif`](#iif) functions. `age` accepts the value of a `birthdate` question. `iif` accepts three arguments: a condition, a value to return when the condition is truthy, and a value to return when the condition is falsy.
    >
    > ```js
    > "expression": "iif(age({birthdate}) >= 21, 'Adult', 'Minor')"
    > ```
    >
    > The following built-in functions are available:
    >
    > […]

- **Unsupported Claim (Contradicted)** (line 78): The V2 docs state that survey.validateExpressions(options) checks a survey's expressions for four kinds of error, starting with SurveyJS v2.5.5.
  - Article text: "starting with SurveyJS v2.5.5, `survey.validateExpressions(options)` checks a survey's expressions for four kinds of error"
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context is from the V1 branch of the SurveyJS documentation and says nothing about survey.validateExpressions(options), four kinds of error, or a v2.5.5 starting version. The claim is not supported by the context, and the context does not contradict it either.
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
    > SurveyJS supports the following expression types:
    >
    > - String expression
    >   An expression that evaluates to a string value. The following string expression evaluates to `"Adult"` if the [`age`](#age) function returns a value of 21 or higher; otherwise, the expression evaluates to `"Minor"`:
    >
    >     ```js
    >     "expression": "iif(age({birthdate}) >= 21, 'Adult', 'Minor')"
    >     ```
    >
    > - Numeric expression
    >   An expression that evaluates to a number. The following numeric expression evaluates to the sum of the `total1` and `total2` question values:
    >
    >     ```js
    >     "expression": "sum({total1}, {total2})"
    >     ```
    >
    > - Boolean expression
    >   An expression that evaluates to `true` or `false`. Boolean expressions are widely used to implement conditional logic. Refer to the following help topic for more information: [Conditional Visibility](#conditional-visibility).
    >
    > […]

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Contradicted**. The context states that expression validation via validateExpressions(options) starts with SurveyJS v2.5.7, not v2.5.5. The claim's other details (four error types, validateExpressions method) are supported.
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
    > Starting with SurveyJS v2.5.7, expressions can be validated using the [`validateExpressions(options)`](/form-library/documentation/api-reference/survey-data-model#validateExpressions) method.
    >
    > This method detects the following types of errors:
    >
    > - Unknown variable\
    > The expression references an undefined variable or an unknown question, panel, or page name.
    >
    > - Unknown function\
    > The expression references an unregistered function.
    >
    > - Semantic error\
    > The expression is syntactically valid but has no meaningful effect because it always evaluates to the same value.
    >
    > - Syntax error\
    > The expression contains invalid syntax, such as unmatched parentheses, missing operands, or invalid operators.
    >
    > When called without arguments, the method validates all four error types. It returns an array of [`IExpressionValidationResult`](/form-library/documentation/iexpressionvalidationresult) objects. Each object contains the survey element and property name that hold the invalid expression, along with detailed error information.
    >
    > The following example validates survey expressions and determines whether an invalid expression belongs to a question, panel, page, or the survey itself:
    >
    > ```js
    > // ...
    > // Omitted: `SurveyModel` creation
    > // ...
    > const results = survey.validateExpressions();
    > results.forEach(result => {
    >   let element = result.obj;
    >   const propertyName = result.propertyName;
    >   const errors = result.errors;
    >
    >   while (
    >     !element.isQuestion &&
    >     !element.isPanel &&
    >     !element.isPage &&
    >     !element.isSurvey
    >   ) {
    >     element = element.getOwner();
    >   }
    >   const elementName = element.name || "survey";
    >
    >   // Example: log validation errors
    >   console.warn(
    >     `Expression error in "${elementName}", property "${propertyName}":`,
    >     errors
    >   );
    > });
    > ```
    >
    > You can disable checks for unknown variables, unknown functions, and semantic errors by passing an `options` object with the `variables`, `functions`, or `semantics` property set to `false`. Syntax errors are always validated.
    >
    > […]


### wiki/surveyjs/react-getting-started.md

- **Structural Defect: literal not in Raw Sources** (line 23): `1.9.107` is not found verbatim in the linked Raw Sources.
- **Unsupported Claim (Not Found)** (line 9): The V1 and V2 guides follow the same steps but disagree on the style sheet to import, on server-side rendering, and on the command that starts the app.
  - Article text: "The V1 and V2 guides follow the same steps but disagree on the style sheet to import, on server-side rendering, and on the command that starts the app."
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Not Found**. The retrieval context is only the V1 React get-started guide. It states the V1 style sheet import (survey-core/defaultV2.min.css), the 'use client' note for Next.js server components, and the start command (npm run start). It contains nothing about a V2 guide, so the claim that the V1 and V2 guides differ on these points cannot be verified from the context.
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

  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Not Found**. The retrieval context covers only the V2 branch of the React guide. It contains no V1 guide, so it cannot confirm or contradict the claimed differences in style sheet import, server-side rendering, or the start command. The context does state that SurveyJS components do not support SSR and that the app is started with `npm run dev`, but it does not compare these to a V1 guide.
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

- **Unsupported Claim (Not Found)** (line 15): Both guides list quick-start templates for Next.js and Remix.
  - Article text: "Both guides list quick-start templates for Next.js and Remix"
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Not Found**. The context supports that the guide lists quick-start templates for Next.js and Remix (alongside React), but it comes from a single guide, 'Get Started with React'. It contains no information about a second guide, so the claim that 'both guides' list these templates cannot be verified.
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

  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Not Found**. The context shows a single guide (the React Form Library get-started doc) that lists the SurveyJS + Next.js and SurveyJS + Remix Quickstart Templates. It does not mention a second guide, so the claim that 'both guides' list these templates is not supported, though the template listing itself is accurate.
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

  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Contradicted**. The retrieval context is from the V2 branch (commit 55430b8edd5d7bac132241aaa77088bfbf821df1), not V1. The quickstart templates it lists are 'SurveyJS + Next.js Quickstart Template' and 'SurveyJS + Remix Quickstart Template'. It does not list a SurveyJS + React Quickstart Template. A corrected claim would be: The V2 guide lists SurveyJS + Next.js and SurveyJS + Remix Quickstart Templates.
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
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Not Found**. The retrieval context is the V1 branch of the React get-started guide (commit 945f22c6). It lists the SurveyJS + React Quickstart Template, but says nothing about a V2 guide, so the claim that the V2 guide no longer mentions the template cannot be confirmed or contradicted from this context.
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

  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Not Found**. The context does not mention a SurveyJS + React Quickstart Template. It lists only the SurveyJS + Next.js and SurveyJS + Remix Quickstart Templates. However, the context contains no information about earlier versions of the guide, so the claim that it 'no longer' mentions the React template cannot be verified.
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

- **Unsupported Claim (Not Found)** (line 19): The first version of the library's styling mechanism was written by a team of seven in Bergen.
  - Article text: "The first version of this was written by a team of seven in Bergen."
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Not Found**. The retrieval context does not mention who wrote the first version of the library's styling mechanism, how many people were on the team, or where they were located (Bergen). The claim is not supported or contradicted by the provided context. The context only states that the library ships with predefined themes, uses a CSS-variable-based customization mechanism, and that the Modern theme was supplied before v1.9.100 and is now obsolete.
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

  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Not Found**. The retrieval context does not mention who wrote the first version of the library's styling mechanism, how many people were on the team, or where they were located (Bergen). The context only describes the npm packages, the predefined themes, and CSS-variable-based theme customization, so the claim cannot be verified from it.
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
    > [View Full Code on GitHub](https://github.com/surveyjs/code-examples/tree/main/get-started-library/react (linkStyle))
    >
    > ## Further Reading
    >
    > - [Create a Simple Survey](https://surveyjs.io/Documentation/Library?id=design-survey-create-a-simple-survey)
    > - [Create a Multi-Page Survey](https://surveyjs.io/Documentation/Library?id=design-survey-create-a-multi-page-survey)
    > - [Create a Quiz](https://surveyjs.io/Documentation/Library?id=design-survey-create-a-quiz)

- **Unsupported Claim (Contradicted)** (line 23): SurveyJS supplied a Modern theme before v1.9.107.
  - Article text: "SurveyJS supplied a Modern theme before v1.9.107"
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Contradicted**. The context says SurveyJS supplied the Modern theme 'Previous to v1.9.100', not before v1.9.107. The correct statement is that the Modern theme was supplied before v1.9.100 and is now obsolete.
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
    > After a respondent submits a form, the results are available within the [`onComplete`](https://surveyjs.io/Documentation/Library?id=surveymodel#onComplete) event handler. In real-world applications, you should send the results to a server where they will be stored in a database and processed. If your application has a user identification system, you can add the user ID to the survey results before sending them to the server:
    >
    > […]

  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Not Found**. The retrieval context states only that SurveyJS Form Library ships with several predefined themes and a CSS-variable-based customization mechanism. It does not mention a Modern theme or any version number such as v1.9.107, so the claim is not supported or contradicted by the context.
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
    > <a id="handle-survey-completion"></a>
    >
    > ## Handle Form Completion
    >
    > After a respondent submits a form, the results are available within the [`onComplete`](https://surveyjs.io/Documentation/Library?id=surveymodel#onComplete) event handler. In real-world applications, you should send the results to a server where they will be stored in a database and processed. If your application has a user identification system, you can add the user ID to the survey results before sending them to the server:
    >
    > […]

- **Unsupported Claim (Contradicted)** (line 23): The Modern theme supplied by SurveyJS before v1.9.107 is now obsolete.
  - Article text: "which is now obsolete"
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Contradicted**. The context says the Modern theme was supplied by SurveyJS previous to v1.9.100, not v1.9.107. The claim that it was supplied before v1.9.107 conflicts with that version number. The correction is that the Modern theme was supplied before v1.9.100 and is now obsolete.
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

  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Not Found**. The retrieval context only states that SurveyJS ships with several predefined themes and a CSS-variable-based customization mechanism. It does not mention a 'Modern' theme, any version number such as v1.9.107, or whether any theme is obsolete, so the claim cannot be verified from the context.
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
    > <a id="handle-survey-completion"></a>
    >
    > ## Handle Form Completion
    >
    > After a respondent submits a form, the results are available within the [`onComplete`](https://surveyjs.io/Documentation/Library?id=surveymodel#onComplete) event handler. In real-world applications, you should send the results to a server where they will be stored in a database and processed. If your application has a user identification system, you can add the user ID to the survey results before sending them to the server:
    >
    > […]

- **Unsupported Claim (Contradicted)** (line 37): Results are not available in the onComplete event handler once a respondent submits the form.
  - Article text: "Results are not available in the `onComplete` event handler once a respondent submits the form."
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Contradicted**. The retrieval context states that after a respondent submits a form, the results are available within the onComplete event handler. The claim that results are not available there contradicts this.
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
    > After a respondent submits a form, the results are available within the [`onComplete`](https://surveyjs.io/Documentation/Library?id=surveymodel#onComplete) event handler. In real-world applications, you should send the results to a server where they will be stored in a database and processed. If your application has a user identification system, you can add the user ID to the survey results before sending them to the server:
    >
    > ```js
    > import { useCallback } from 'react';
    > // ...
    > const SURVEY_ID = 1;
    >
    > function App() {
    >   const survey = new Model(surveyJson);
    >   const surveyComplete = useCallback((survey) => {
    >     const userId = /* ... Getting the user ID ... */
    >     survey.setValue("userId", userId);
    >
    >     saveSurveyResults(
    >       "https://your-web-service.com/" + SURVEY_ID,
    >       survey.data
    >     )
    >   }, []);
    >
    >   survey.onComplete.add(surveyComplete);
    >
    >   return <Survey model={survey} />;
    > }
    >
    > function saveSurveyResults(url, json) {
    >   fetch(url, {
    >     method: 'POST',
    >     headers: {
    >       'Content-Type': 'application/json;charset=UTF-8'
    >     },
    >     body: JSON.stringify(json)
    >   })
    >   .then(response => {
    >     if (response.ok) {
    >       // Handle success
    >     } else {
    >       // Handle error
    >     }
    >   })
    >   .catch(error => {
    >     // Handle error
    >   });
    > }
    > ```
    >
    > In this tutorial, the results are simply output in an alert dialog:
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

  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Contradicted**. The retrieval context states that after a respondent submits a form, the results are available within the onComplete event handler. The claim is contradicted; the correct fact is that results are available in onComplete once the form is submitted.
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
    > <a id="handle-survey-completion"></a>
    >
    > ## Handle Form Completion
    >
    > After a respondent submits a form, the results are available within the [`onComplete`](https://surveyjs.io/Documentation/Library?id=surveymodel#onComplete) event handler. In real-world applications, you should send the results to a server where they will be stored in a database and processed. If your application has a user identification system, you can add the user ID to the survey results before sending them to the server:
    >
    > ```js
    > // components/Survey.tsx
    > // ...
    > import { useCallback } from 'react';
    >
    > const SURVEY_ID = 1;
    >
    > export default function SurveyComponent() {
    >   const survey = new Model(surveyJson);
    >   const surveyComplete = useCallback((survey: Model) => {
    >     const userId = /* ... Getting the user ID ... */
    >     survey.setValue("userId", userId);
    >
    >     saveSurveyResults(
    >       "https://your-web-service.com/" + SURVEY_ID,
    >       survey.data
    >     )
    >   }, []);
    >
    >   survey.onComplete.add(surveyComplete);
    >
    >   return <Survey model={survey} />;
    > }
    >
    > function saveSurveyResults(url: string, json: object) {
    >   fetch(url, {
    >     method: 'POST',
    >     headers: {
    >       'Content-Type': 'application/json;charset=UTF-8'
    >     },
    >     body: JSON.stringify(json)
    >   })
    >   .then(response => {
    >     if (response.ok) {
    >       // Handle success
    >     } else {
    >       // Handle error
    >     }
    >   })
    >   .catch(error => {
    >     // Handle error
    >   });
    > }
    > ```
    >
    > In this tutorial, the results are simply output in an alert dialog:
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

- **Unsupported Claim (Contradicted)** (line 37): Real applications should not send results to a server for storage.
  - Article text: "Real applications should not send them to a server for storage."
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Contradicted**. The retrieval context states that in real-world applications, the results should be sent to a server where they will be stored in a database and processed, which directly contradicts the claim that real applications should not send results to a server for storage.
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
    > After a respondent submits a form, the results are available within the [`onComplete`](https://surveyjs.io/Documentation/Library?id=surveymodel#onComplete) event handler. In real-world applications, you should send the results to a server where they will be stored in a database and processed. If your application has a user identification system, you can add the user ID to the survey results before sending them to the server:
    >
    > […]

  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Contradicted**. The context directly contradicts this claim. It states that 'In real-world applications, you should send the results to a server where they will be stored in a database and processed.' The correct statement is that real applications should send form results to a server for storage and processing.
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
    > <a id="handle-survey-completion"></a>
    >
    > ## Handle Form Completion
    >
    > After a respondent submits a form, the results are available within the [`onComplete`](https://surveyjs.io/Documentation/Library?id=surveymodel#onComplete) event handler. In real-world applications, you should send the results to a server where they will be stored in a database and processed. If your application has a user identification system, you can add the user ID to the survey results before sending them to the server:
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


### wiki/surveyjs/storing-survey-results.md

- **Unsupported Claim (Not Found)** (line 9): The V2 docs no longer offer storage in the SurveyJS Service.
  - Article text: "the V2 docs no longer do."
  - `raw/surveyjs/2024-11-13-store-survey-results-v1.md`: **Not Found**. The retrieval context comes from the V1 branch of the docs (commit 945f22c6) and says nothing about V2 docs or whether V2 offers SurveyJS Service storage. It only states that survey results can be stored in the SurveyJS Service, so the claim about V2 is not supported or contradicted by the context.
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

  - `raw/surveyjs/2025-03-05-store-survey-results-v2.md`: **Not Found**. The retrieval context does not mention the SurveyJS Service or any change in storage options between versions. It only states that survey results are JSON objects to be stored in the user's own database, and that the way they are stored depends on the backend. The claim cannot be verified from the context, so it is neither supported nor contradicted.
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
  - `raw/surveyjs/2024-11-13-store-survey-results-v1.md`: **Not Found**. The retrieval context covers only the V1 branch of the documentation (commit 945f22c6d88d7b4681a2f3b39e0426709e0845da), so it says nothing about V2 docs. It does state that survey results can be stored in your own database or in the SurveyJS Service, with a separate See Also link for access and continuation topics. It does not mention a separate help topic on backend integration, so the claim cannot be verified from the context.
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

  - `raw/surveyjs/2025-03-05-store-survey-results-v2.md`: **Not Found**. The context says survey results are JSON objects that you can store in your own database and links to a separate backend integration help topic, which matches the claim. However, it does not say that your own database is the only storage option. It states that 'the way you store them fully depends on your backend', which leaves other storage approaches open, so the word 'only' is not supported by the context.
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

- **Unsupported Claim (Contradicted)** (line 26): The V1 example sends the results with XMLHttpRequest and treats status 215 as success.
  - Article text: "the V1 example sends the results with `XMLHttpRequest` and treats status 215 as success"
  - `raw/surveyjs/2024-11-13-store-survey-results-v1.md`: **Contradicted**. The context shows the example sends results with XMLHttpRequest, which matches the first part of the claim. However, it treats only status 200 as success (if (xhr.status == 200) calls options.showSaveSuccess()), not status 215. Any other status, including 215, leads to options.showSaveError().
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
    > [View Demo](https://surveyjs.io/form-library/examples/service-send/ (linkStyle))
    >
    > ## See Also
    >
    > - [Access Survey Results](/Documentation/Library?id=handle-survey-results-access)
    > - [Continue an Incomplete Survey](/Documentation/Library?id=handle-survey-results-continue-incomplete)
    > - [Merge Question Values](/Documentation/Library?id=design-survey-merge-question-values)

  - `raw/surveyjs/2025-03-05-store-survey-results-v2.md`: **Not Found**. The retrieval context covers only the V2 branch and does not mention a V1 example. The only client-side example shown uses fetch, not XMLHttpRequest, and treats success as response.ok rather than a status code of 215. The claim about a V1 example using XMLHttpRequest and status 215 is therefore not supported by the context.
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
    > The `onComplete` event handler only sends survey results in JSON format to your server. The way you store them fully depends on your backend.
    >
    > If you are running a NodeJS server, you can check survey results before saving them. On the server, create a `SurveyModel` and call its [`clearIncorrectValues(true)`](https://surveyjs.io/form-library/documentation/api-reference/survey-data-model#clearIncorrectValues) method. This method verifies a survey result JSON object against the survey JSON schema and deletes property values that cannot be assigned to a question (such as choice options unlisted in a `choices` array) and property values that do not correspond to any question or [calculated value](https://surveyjs.io/form-library/documentation/design-survey/conditional-logic#calculated-values).
    >
    > […]

