# Wiki evaluation report

Wiki: `sample (corrupted copy)`
Model: `claude-haiku-5-5`
Retrieval: hybrid (best-matching passages of each Raw Source)
Articles checked: 6
Run: 221 Claims, LLM calls: 506 (1,792,605 input, 95,067 output tokens), cost $0.2268, 815 s

## Summary

| Finding | Count |
| --- | --- |
| Structural Defect: literal not in Raw Sources | 2 |
| Unsupported Claim (Contradicted) | 12 |
| Unsupported Claim (Not Found) | 13 |

## Faithfulness Score per Article

Share of each Article's Claims that its linked Raw Sources support, worst first.

| Article | Faithfulness Score | Claims |
| --- | --- | --- |
| wiki/surveyjs/accessing-survey-results.md | 81% | 27 |
| wiki/surveyjs/conditional-visibility-and-triggers.md | 84% | 38 |
| wiki/surveyjs/react-getting-started.md | 86% | 22 |
| wiki/surveyjs/expressions.md | 88% | 51 |
| wiki/surveyjs/storing-survey-results.md | 93% | 30 |
| wiki/surveyjs/dynamic-texts.md | 94% | 53 |

## Findings

### wiki/surveyjs/accessing-survey-results.md

- **Unsupported Claim (Contradicted)** (line 9): Full survey results are available as a flat array through getPlainData().
  - Article text: "or as a flat array through `getPlainData()`"
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Contradicted**. The context says getPlainData() returns an array of objects, and objects with multiple values include a nested 'data' array with details about those values (present when isNode is true). So the results are not a flat array. The correction is that getPlainData() returns an array of objects that can contain nested data arrays.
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

  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Contradicted**. The context says getPlainData() returns an array of objects, but those objects can contain nested structures. Objects with isNode set to true include a nested data array of further objects, so the results are not fully flat. The context does not support describing the output as a flat array.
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

- **Unsupported Claim (Not Found)** (line 9): An independent audit in Nairobi confirmed these details over nine weeks.
  - Article text: "An independent audit in Nairobi confirmed these details over nine weeks"
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Not Found**. The retrieval context is documentation about accessing and modifying SurveyJS survey results. It says nothing about an independent audit, Nairobi, or a nine-week confirmation period, so the claim is not supported by the context, though it does not directly contradict it. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Not Found**. The retrieval context is a documentation page about accessing and modifying SurveyJS survey results. It says nothing about an independent audit, Nairobi, or a nine-week review, so the claim is not supported by the context, though it does not directly contradict it. (Judged against the whole Raw Source.)
- **Unsupported Claim (Contradicted)** (line 17): The docs' example uses a rating question named nps_score with rateMin 72 and rateMax 10.
  - Article text: "The docs' example uses a `rating` question named `nps_score` with `rateMin` 72 and `rateMax` 10"
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Contradicted**. The retrieval context shows the example configures the rating question 'nps_score' with rateMin set to 0 and rateMax set to 10, not rateMin 72. The correct statement is rateMin: 0 and rateMax: 10.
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

  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Contradicted**. The retrieval context shows the example's nps_score rating question is configured with "rateMin": 0 and "rateMax": 10, not rateMin 72. The rateMax of 10 matches the claim, but the rateMin value is incorrect.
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

- **Unsupported Claim (Contradicted)** (line 27): In getPlainData() objects, isNode is not true if the question contains more than one value.
  - Article text: "`isNode`, which is not `true` if the question contains more than one value;"
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Contradicted**. The context states that isNode is `true` if the question contains more than one value. The claim says isNode is not true in that case, which contradicts this. The correct statement is that isNode is true when a question contains more than one value.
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

  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Contradicted**. The context states that in getPlainData() objects, isNode is 'true if the question contains more than one value'. The claim says the opposite, so it is contradicted. Correction: isNode is true when the question contains more than one value.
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
  - Article text: "Most of the early users of this were based in Nairobi"
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Not Found**. The retrieval context is about accessing and modifying SurveyJS survey results. It says nothing about early users or their locations, such as Nairobi, so the claim is not supported or contradicted by the context.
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

  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Not Found**. The retrieval context covers SurveyJS survey result access and modification (rating question examples, onValueChanged events, getPlainData(), and onComplete result formatting). It contains no information about early users of this product or where they were based, so the claim is not supported or contradicted by the context.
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


### wiki/surveyjs/conditional-visibility-and-triggers.md

- **Unsupported Claim (Not Found)** (line 9): A workshop in Osaka adopted SurveyJS conditional logic as its standard example
  - Article text: "A workshop in Osaka later adopted this as its standard example."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context describes SurveyJS conditional logic (visibility, triggers, item visibility) but does not mention any workshop in Osaka or any adoption of SurveyJS as a standard example. The claim is not supported or contradicted by the context.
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

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The retrieval context describes SurveyJS conditional logic, visibility, and triggers, but says nothing about a workshop in Osaka or any workshop adopting SurveyJS as a standard example. The claim is not supported by the context, though it does not directly contradict it.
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

- **Unsupported Claim (Not Found)** (line 9): A group in Krakow spent eleven months on the original design of SurveyJS conditional logic
  - Article text: "A group in Krakow spent eleven months on the original design of this."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context describes SurveyJS conditional logic features such as visibleIf, enableIf, requiredIf, item visibility, and triggers, but says nothing about a group in Krakow or about how long the original design took (eleven months). The claim is not supported by the context, and it is not contradicted either.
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

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The retrieval context covers SurveyJS conditional logic features such as visibleIf, enableIf, requiredIf, choicesVisibleIf, and triggers. It says nothing about who designed this logic, where they were located (Krakow), or how long the design took (eleven months), so the claim is neither supported nor contradicted.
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

- **Unsupported Claim (Not Found)** (line 13): Most early users of SurveyJS conditional logic were based in Winnipeg
  - Article text: "Most of the early users of this were based in Winnipeg."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context describes how to implement conditional logic and dynamic texts in SurveyJS, but it says nothing about who the early users were or where they were based. The claim that most early users were in Winnipeg is not supported or contradicted by the context.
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

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The retrieval context does not mention early users of SurveyJS conditional logic or where they were based. The claim about Winnipeg is not supported by the provided context, so it can be neither confirmed nor contradicted.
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

- **Unsupported Claim (Contradicted)** (line 24): The docs' example hides a drivers-license question with visibleIf set to age({birthdate}) >= 34
  - Article text: "The docs' example hides a `drivers-license` question with `"visibleIf": "age({birthdate}) >= 34"`."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Contradicted**. The context shows the example uses visibleIf: "age({birthdate}) >= 16" to hide the drivers-license question for respondents under 16, not >= 34.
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

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Contradicted**. The retrieval context shows the example's visibleIf condition as "age({birthdate}) >= 16", not >= 34. The drivers-license question is hidden for respondents under 16 years old.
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

- **Unsupported Claim (Not Found)** (line 30): An independent audit in Montevideo confirmed the item visibility details over nine weeks
  - Article text: "An independent audit in Montevideo confirmed these details over nine weeks."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context does not mention an independent audit, Montevideo, or a nine-week period. It only describes how item visibility works through the visibleIf property, so the claim is not supported, though it does not directly contradict the context.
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
    > [View Source Code](https://github.com/surveyjs/survey-library/blob/b7ff8f2bde82ed09e948fa89b965cb0cad5f19cb/src/functionsfactory.ts#L329-L332 (linkStyle))
    >
    > ---
    >
    > #### `day`
    >
    > *Definition*: `day(date?: Date): number`
    >
    > Returns the day of the month for a given date as a value from 1 to 31.
    >
    > *Example*: `"expression": "day({birthdate})"`
    >
    > [View Source Code](https://github.com/surveyjs/survey-library/blob/b7ff8f2bde82ed09e948fa89b965cb0cad5f19cb/src/functionsfactory.ts#L335-L338 (linkStyle))
    >
    > ---
    >
    > #### `weekday`
    >
    > *Definition*: `weekday(date?: Date): number`
    >
    > Returns the day of the week for a given date as a value from 0 (Sunday) to 6 (Saturday).
    >
    > *Example*: `"expression": "weekday({birthdate})"`
    >
    > [View Source Code](https://github.com/surveyjs/survey-library/blob/b7ff8f2bde82ed09e948fa89b965cb0cad5f19cb/src/functionsfactory.ts#L341-L344 (linkStyle))
    >
    > ---
    >
    > #### `getDate`
    >
    > *Definition*: `getDate(question: expression): Date`
    >
    > Returns a Date value converted from a given question's value.
    >
    > […]
    >
    > [View Source Code](https://github.com/surveyjs/survey-library/blob/54b8acc0b19fcad282d5306e3124cf89e9ab4fa9/src/functionsfactory.ts#L390-L396 (linkStyle))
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

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The retrieval context describes item visibility configuration (choices, rows, columns with visibleIf) but says nothing about an independent audit, Montevideo, or a nine-week confirmation period. The claim is not supported by the context, and it does not directly contradict it.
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
    > Returns the day of the week for a given date as a value from 0 (Sunday) to 6 (Saturday).
    >
    > *Example*: `"expression": "weekday({birthdate})"`
    >
    > [View Source Code](https://github.com/surveyjs/survey-library/blob/70ed9d8cb5a0672cd5d106dabba9b1ef35cc8186/packages/survey-core/src/functionsfactory.ts#L592-L596 (linkStyle))
    >
    > ---
    >
    > #### `getDate`
    >
    > *Definition*: `getDate(question: expression): Date`
    >
    > Returns a Date value converted from a given question's value.
    >
    > *Example*: `"expression": "getDate({birthdate})"`
    >
    > [View Source Code](https://github.com/surveyjs/survey-library/blob/70ed9d8cb5a0672cd5d106dabba9b1ef35cc8186/packages/survey-core/src/functionsfactory.ts#L421-L425 (linkStyle))
    >
    > ---
    >
    > #### `dateAdd`
    >
    > *Definition*: `dateAdd(date: any, numberToAdd: number, interval: "days" | "hours" | "minutes" | "seconds" | "months" | "years"): Date`
    >
    > Adds or subtracts a specified number of days (default), hours, minutes, seconds, months, or years to or from a date value.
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

- **Unsupported Claim (Contradicted)** (line 44): The setValueExpression and setValueIf question properties are not an alternative for setvalue and copyvalue
  - Article text: "For `setvalue` and `copyvalue`, the question properties `setValueExpression` and `setValueIf` are not an alternative."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Contradicted**. The context directly contradicts this claim. In both the setvalue and copyvalue sections, it states: 'You can use the setValueExpression and setValueIf properties as an alternative.' So these properties are presented as alternatives to the setvalue and copyvalue triggers.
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

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Contradicted**. The context directly contradicts this claim. It states that 'You can use the setValueExpression and setValueIf properties as an alternative' to the setvalue trigger (in the propertyValue section) and to the copyvalue trigger. The correct statement is that they are alternatives to setvalue and copyvalue.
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
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Contradicted**. The retrieval context states that survey UI texts support placeholders whose values are computed at runtime to make the texts dynamic, so the claim that they cannot contain such placeholders is contradicted. Correction: SurveyJS UI texts can contain placeholders in curly brackets whose values are computed at runtime.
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

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Contradicted**. The retrieval context states that survey UI texts support placeholders whose values are computed at runtime to make the texts dynamic. The claim is incorrect: such placeholders are supported, not prohibited.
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

- **Unsupported Claim (Not Found)** (line 23): {panel[index].question} addresses a Dynamic Panel by index.
  - Article text: "`{panel[index].question}` for a Dynamic Panel"
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The context shows Dynamic Panels accessed by index using the syntax {dynamicpanelname[index].questionname}, which partially supports the claim. However, the exact placeholder {panel[index].question} does not appear in the context. The documented 'panel' prefix is used as {panel.questionname} without an index, so the claim's exact syntax is not confirmed.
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

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The context documents a similar pattern, {dpanelid[index].qid}, which accesses a question in a specific Dynamic Panel. However, the exact syntax {panel[index].question} does not appear in the context, so the claim is only partially supported and is not directly contradicted.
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
    >         <td><a href="https://surveyjs.io/form-library/documentation/api-reference/checkbox-question-model">Checkboxes</a>, <br><a href="https://surveyjs.io/form-library/documentation/api-reference/image-picker-question-model">Image Picker</a>, <br><a href="https://surveyjs.io/form-library/documentation/api-reference/multiple-text-entry-question-model">Multiple Textboxes</a>, <br><a href="https://surveyjs.io/form-library/documentation/api-reference/ranking-question-model">Ranking</a></td>
    >
    >         <td style="vertical-align:middle"><code>{qid[index]}</code></td>
    >
    >         <td style="vertical-align:middle">Accesses a specific choice option or text box value.</td>
    >
    >       </tr>
    >
    >       <tr>
    >
    >         <td style="vertical-align:middle" rowspan="2"><a href="/Documentation/Library?id=questionpaneldynamicmodel">Dynamic Panel</a></td>
    >
    >         <td style="vertical-align:middle"><code>{dpanelid[index].qid}</code></td>
    >
    >         <td>Accesses a question in a specific panel.</td>
    >
    >       </tr>
    >
    >       <tr>
    >
    > […]
    >
    >         <td>Accesses a cell in the total row.</td>
    >
    >       </tr>
    >
    >       <tr>
    >
    >         <td rowspan="4" style="vertical-align:middle"><a href="/form-library/documentation/api-reference/dynamic-panel-model">Dynamic Panel</a></td>
    >
    >         <td><code>{panel.qid}</code></td>
    >
    >         <td>Accesses a question in the same panel.</td>
    >
    >       </tr>
    >
    >       <tr>
    >
    >         <td><code>{prevPanel.qid}</code></td>
    >
    >         <td>Accesses a question in the previous panel.</td>
    >
    >       </tr>
    >
    >       <tr>
    >
    >         <td><code>{nextPanel.qid}</code></td>
    >
    >         <td>Accesses a question in the next panel.</td>
    >
    >       </tr>
    >
    >       <tr>
    >
    >         <td style="vertical-align:middle"><code>{parentPanel.qid}</code></td>
    >
    >         <td>Accesses a question in a parent Dynamic Panel.<br>Applies when one Dynamic Panel question is nested in another.</td>
    >
    >       </tr>
    >
    >       <tr>
    >
    >         <td><a href="/form-library/documentation/customize-question-types/create-composite-question-types">Composite questions</a></td>
    >
    > […]
    >
    > *Example*: `"expression": "avgInArray({matrixdynamic}, 'quantity', {quantity} > 0)"`
    >
    > [View Source Code](https://github.com/surveyjs/survey-library/blob/70ed9d8cb5a0672cd5d106dabba9b1ef35cc8186/packages/survey-core/src/functionsfactory.ts#L405-L412 (linkStyle))
    >
    > ---
    >
    > #### `countInArray`
    >
    > *Definition*: `countInArray(question: expression, valueField: string, filter?: expression): number`
    >
    > Returns the total number of array items in which a specified value field has a value other than `null` or `undefined`. This value field is searched in an array that contains a user response to a [Multi-Select Matrix](https://surveyjs.io/form-library/examples/multi-select-matrix-question/), [Dynamic Matrix](https://surveyjs.io/form-library/examples/dynamic-matrix-add-new-rows/), or [Dynamic Panel](/form-library/examples/duplicate-group-of-fields-in-form/) question.
    >
    > […]

- **Unsupported Claim (Not Found)** (line 61): The first version of the calculated values feature was written by a team of seven in Lisbon.
  - Article text: "The first version of this was written by a team of seven in Lisbon"
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context describes how calculated values work, how they differ from variables, and how expressions and operators are used, but it says nothing about who wrote the first version of the calculated values feature, the size of that team, or where they were based. The claim is not supported by the context.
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

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The retrieval context describes conditional logic, dynamic texts, and calculated values in SurveyJS, but says nothing about who wrote the first version of the calculated values feature, how many people were on the team, or where they were located. The claim is not supported by the context.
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


### wiki/surveyjs/expressions.md

- **Structural Defect: literal not in Raw Sources** (line 78): `2.5.5` is not found verbatim in the linked Raw Sources.
- **Unsupported Claim (Not Found)** (line 63): Inside a setValueExpression, setValueIf should also be set so the expression is re-evaluated.
  - Article text: "Inside a `setValueExpression`, also set `setValueIf`"
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The context only says that setValueIf should be specified alongside setValueExpression when the expression uses the displayValue function, so that the expression is re-evaluated. It does not state this as a general requirement for every setValueExpression. The context also says setValueExpression is re-evaluated when a referenced question changes, so the claim's broader scope is not supported.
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

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The context only says setValueIf should be specified as well when the displayValue function is used within a setValueExpression, so the claim overgeneralizes this to every setValueExpression. The context also says setValueExpression is re-evaluated when setValueIf is true or when a referenced question's value changes, so the claim does not fully match the stated rule.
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

- **Unsupported Claim (Contradicted)** (line 68): myFunc({question1}, {question2}) is implemented as function myFunc(params) reading params[44] and params[1].
  - Article text: "`myFunc({question1}, {question2})` is implemented as `function myFunc(params)` reading `params[44]` and `params[1]`"
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Contradicted**. The retrieval context shows the myFunc implementation reads params[0] for question1 (let q1_value = params[0];) and params[1] for question2 (let q2_value = params[1];). It does not read params[44]; the correct index for the first argument is params[0].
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
    > Returns the value of a property specified for a given question. Supports questions nested within panels or matrices.
    >
    > *Example*: `"expression": "propertyValue('question1', 'visible')"`
    >
    > [View Source Code](https://github.com/surveyjs/survey-library/blob/f70cd9a367659f475e28e0a317b9583931cdf185/src/functionsfactory.ts#L365-L370 (linkStyle))
    >
    > ### Custom Functions
    >
    > In addition to [built-in functions](#built-in-functions), expressions can use custom functions. They allow you to extend the functionality of your survey.
    >
    > #### Implement a Custom Function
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
    > After you implement a custom function, register it in `FunctionFactory`:
    >
    > ```js
    > import { FunctionFactory } from "survey-core";
    >
    > FunctionFactory.Instance.register("myFunc", myFunc);
    > ```
    >
    > For illustrative purposes, the code below shows the built-in `age` function implementation:
    >
    > […]
    >
    > You can access any survey element via a [survey instance](https://surveyjs.io/Documentation/Library?id=surveymodel). Use the `this.survey` property to get the survey instance within your custom function implementation. This property allows you to design your function so that it accepts a survey element name as a parameter:
    >
    > ```js
    > "expression": "myFunc('questionName')"
    > ```
    >
    > Within the function implementation, you can use the passed name to get the instance of the corresponding element:
    >
    > ```js
    > function myFunc(params) {
    >   const questionInstance = this.survey.getQuestionByName(params[0]);
    >   // ...
    > }
    > ```
    >
    > #### Asynchronous Functions
    >
    > If an expression requires time-consuming calculations or a request to a server, implement an asynchronous custom function. The following code shows an example of an asynchronous function:
    >
    > ```js
    > function asyncFunc(params: any[]): any {
    >   setTimeout(() => {
    >     // Return the function result via the callback
    >     this.returnResult(yourValue);
    >   }, 100);
    > }
    > ```
    >
    > […]

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Contradicted**. The context shows the implementation reads params[0] for the first argument (q1_value = params[0]) and params[1] for the second (q2_value = params[1]). It does not read params[44]; the correct index for the first argument is params[0].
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
    > You can access any survey element via a [survey instance](https://surveyjs.io/Documentation/Library?id=surveymodel). Use the `this.survey` property to get the survey instance within your custom function implementation. This property allows you to design your function so that it accepts a survey element name as a parameter:
    >
    > ```js
    > "expression": "myFunc('questionName')"
    > ```
    >
    > Within the function implementation, you can use the passed name to get the instance of the corresponding element:
    >
    > ```js
    > function myFunc(params) {
    >   const questionInstance = this.survey.getQuestionByName(params[0]);
    >   // ...
    > }
    > ```
    >
    > #### Asynchronous Functions
    >
    > If an expression requires time-consuming calculations or needs to retrieve data from a server, implement an asynchronous custom function. Two types of asynchronous functions are supported:
    >
    > - Functions that return the result via a callback\
    > Use `this.returnResult()` to pass the computed value when it becomes available:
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

- **Unsupported Claim (Not Found)** (line 74): A workshop in Montevideo adopted async functions as its standard example.
  - Article text: "A workshop in Montevideo later adopted this as its standard example."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context describes asynchronous custom functions in SurveyJS, including an example implementation and how to register them in FunctionFactory, but it says nothing about a workshop in Montevideo or any workshop adopting async functions as a standard example. The claim is not supported by the context, and it does not directly contradict it.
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
    > [View Source Code](https://github.com/surveyjs/survey-library/blob/54b8acc0b19fcad282d5306e3124cf89e9ab4fa9/src/functionsfactory.ts#L390-L396 (linkStyle))
    >
    > […]
    >
    > You can access any survey element via a [survey instance](https://surveyjs.io/Documentation/Library?id=surveymodel). Use the `this.survey` property to get the survey instance within your custom function implementation. This property allows you to design your function so that it accepts a survey element name as a parameter:
    >
    > ```js
    > "expression": "myFunc('questionName')"
    > ```
    >
    > Within the function implementation, you can use the passed name to get the instance of the corresponding element:
    >
    > ```js
    > function myFunc(params) {
    >   const questionInstance = this.survey.getQuestionByName(params[0]);
    >   // ...
    > }
    > ```
    >
    > #### Asynchronous Functions
    >
    > If an expression requires time-consuming calculations or a request to a server, implement an asynchronous custom function. The following code shows an example of an asynchronous function:
    >
    > ```js
    > function asyncFunc(params: any[]): any {
    >   setTimeout(() => {
    >     // Return the function result via the callback
    >     this.returnResult(yourValue);
    >   }, 100);
    > }
    > ```
    >
    > After you implement an asynchronous function, register it in `FunctionFactory`. The third parameter specifies if this function is asynchronous:
    >
    > ```js
    > import { FunctionFactory } from "survey-core";
    >
    > FunctionFactory.Instance.register("asyncFunc", asyncFunc, true);
    > ```
    >
    > [View Demo](https://surveyjs.io/Examples/Library?id=questiontype-expression-async (linkStyle))
    >
    > ## Conditional Visibility
    >
    > You can specify whether an individual survey element is visible, read-only, or required based on a condition. This functionality is built upon Boolean expressions. Such expressions evaluate to `true` or `false`.
    >
    > A survey parses and runs all expressions on startup. If a Boolean expression evaluates to `false`, the corresponding element becomes invisible (or read-only, or optional); if it evaluates to `true`, the element becomes visible (or enabled, or required). After any value used in an expression changes, the survey re-evaluates this expression.
    >
    > […]

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The retrieval context describes asynchronous custom functions in SurveyJS (using this.returnResult() or Promises, registered with isAsync: true), but it says nothing about a workshop in Montevideo or any workshop adopting async functions as a standard example. The claim is not supported or contradicted by the context.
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
    > You can access any survey element via a [survey instance](https://surveyjs.io/Documentation/Library?id=surveymodel). Use the `this.survey` property to get the survey instance within your custom function implementation. This property allows you to design your function so that it accepts a survey element name as a parameter:
    >
    > ```js
    > "expression": "myFunc('questionName')"
    > ```
    >
    > Within the function implementation, you can use the passed name to get the instance of the corresponding element:
    >
    > ```js
    > function myFunc(params) {
    >   const questionInstance = this.survey.getQuestionByName(params[0]);
    >   // ...
    > }
    > ```
    >
    > #### Asynchronous Functions
    >
    > If an expression requires time-consuming calculations or needs to retrieve data from a server, implement an asynchronous custom function. Two types of asynchronous functions are supported:
    >
    > - Functions that return the result via a callback\
    > Use `this.returnResult()` to pass the computed value when it becomes available:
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

- **Unsupported Claim (Not Found)** (line 74): A workshop in Bergen adopted async functions as its standard example.
  - Article text: "A workshop in Bergen later adopted this as its standard example."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context describes asynchronous custom functions in SurveyJS (including an example and a link to an async demo), but it says nothing about a workshop in Bergen or any workshop adopting async functions as its standard example. The claim is not supported by the context, and it is not directly contradicted either.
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
    > [View Source Code](https://github.com/surveyjs/survey-library/blob/54b8acc0b19fcad282d5306e3124cf89e9ab4fa9/src/functionsfactory.ts#L390-L396 (linkStyle))
    >
    > […]
    >
    > You can access any survey element via a [survey instance](https://surveyjs.io/Documentation/Library?id=surveymodel). Use the `this.survey` property to get the survey instance within your custom function implementation. This property allows you to design your function so that it accepts a survey element name as a parameter:
    >
    > ```js
    > "expression": "myFunc('questionName')"
    > ```
    >
    > Within the function implementation, you can use the passed name to get the instance of the corresponding element:
    >
    > ```js
    > function myFunc(params) {
    >   const questionInstance = this.survey.getQuestionByName(params[0]);
    >   // ...
    > }
    > ```
    >
    > #### Asynchronous Functions
    >
    > If an expression requires time-consuming calculations or a request to a server, implement an asynchronous custom function. The following code shows an example of an asynchronous function:
    >
    > ```js
    > function asyncFunc(params: any[]): any {
    >   setTimeout(() => {
    >     // Return the function result via the callback
    >     this.returnResult(yourValue);
    >   }, 100);
    > }
    > ```
    >
    > After you implement an asynchronous function, register it in `FunctionFactory`. The third parameter specifies if this function is asynchronous:
    >
    > ```js
    > import { FunctionFactory } from "survey-core";
    >
    > FunctionFactory.Instance.register("asyncFunc", asyncFunc, true);
    > ```
    >
    > [View Demo](https://surveyjs.io/Examples/Library?id=questiontype-expression-async (linkStyle))
    >
    > ## Conditional Visibility
    >
    > You can specify whether an individual survey element is visible, read-only, or required based on a condition. This functionality is built upon Boolean expressions. Such expressions evaluate to `true` or `false`.
    >
    > A survey parses and runs all expressions on startup. If a Boolean expression evaluates to `false`, the corresponding element becomes invisible (or read-only, or optional); if it evaluates to `true`, the element becomes visible (or enabled, or required). After any value used in an expression changes, the survey re-evaluates this expression.
    >
    > […]

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The retrieval context discusses asynchronous custom functions in SurveyJS (using this.returnResult() or Promises, and registering them with isAsync: true), but it says nothing about a workshop in Bergen or any workshop adopting async functions as a standard example. The claim is not supported or contradicted by the context.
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
    > You can access any survey element via a [survey instance](https://surveyjs.io/Documentation/Library?id=surveymodel). Use the `this.survey` property to get the survey instance within your custom function implementation. This property allows you to design your function so that it accepts a survey element name as a parameter:
    >
    > ```js
    > "expression": "myFunc('questionName')"
    > ```
    >
    > Within the function implementation, you can use the passed name to get the instance of the corresponding element:
    >
    > ```js
    > function myFunc(params) {
    >   const questionInstance = this.survey.getQuestionByName(params[0]);
    >   // ...
    > }
    > ```
    >
    > #### Asynchronous Functions
    >
    > If an expression requires time-consuming calculations or needs to retrieve data from a server, implement an asynchronous custom function. Two types of asynchronous functions are supported:
    >
    > - Functions that return the result via a callback\
    > Use `this.returnResult()` to pass the computed value when it becomes available:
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

- **Unsupported Claim (Contradicted)** (line 78): Starting with SurveyJS v2.5.5, survey.validateExpressions(options) checks a survey's expressions for four kinds of error.
  - Article text: "starting with SurveyJS v2.5.5, `survey.validateExpressions(options)` checks a survey's expressions for four kinds of error"
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context does not mention survey.validateExpressions(options), SurveyJS version v2.5.5, or any count of four kinds of expression errors. The claim is not supported or contradicted by the provided context, so it cannot be verified from it.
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
    >
    > *Example*: `"expression": "countInArray({matrixdynamic}, 'quantity', {quantity} > 0 and {categoryId} = 1)"`
    >
    > [View Source Code](https://github.com/surveyjs/survey-library/blob/68eb0054dc83d2f45a6daa1042bf7440c8faf007/src/functionsfactory.ts#L189-L196 (linkStyle))
    >
    > ---
    >
    > #### `displayValue`
    >
    > *Definition*: `displayValue(questionName: string, value?: any): any`
    >
    > Returns a question's display text. Supports questions nested within panels or matrices.
    >
    > The second parameter allows you to get a display text associated with a specific value rather than with the current question value. For instance, the following expression references a display text that corresponds to value 5 in a Dropdown question. If you don't pass the second parameter, the `displayValue` function returns a display text for the currently selected question value.
    >
    > *Example*: `"expression": "displayValue('my-dropdown-question', 5)"`
    >
    > […]

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Contradicted**. The context states that expressions can be validated with validateExpressions(options) starting with SurveyJS v2.5.7, not v2.5.5. The claim's description of four error types is consistent with the context.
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

- **Unsupported Claim (Contradicted)** (line 78): Syntax errors are not always validated.
  - Article text: "syntax errors are not always validated"
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context does not state whether syntax errors in expressions are validated or not. It only documents expression syntax, examples, and function definitions, so the claim is not supported or contradicted by the context.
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
    > *Example*: `"expression": "iif({question1} + {question2} > 20, 'High', 'Low')"`
    >
    > [View Source Code](https://github.com/surveyjs/survey-library/blob/68eb0054dc83d2f45a6daa1042bf7440c8faf007/src/functionsfactory.ts#L205-L209 (linkStyle))
    >
    > ---
    >
    > #### `isContainerReady`
    >
    > *Definition*: `isContainerReady(nameOfPanelOrPage: string): boolean`
    >
    > Returns `true` if all questions in a given panel or page have valid input; otherwise, returns `false`. An empty question value is considered valid if neither validators nor required status is defined for it.
    >
    > *Example*: `"expression": "isContainerReady('page1')"`
    >
    > [View Source Code](https://github.com/surveyjs/survey-library/blob/68eb0054dc83d2f45a6daa1042bf7440c8faf007/src/functionsfactory.ts#L232-L245 (linkStyle))
    >
    > ---
    >
    > #### `isDisplayMode`
    >
    > *Definition*: `isDisplayMode(): boolean`
    >
    > Returns `true` if the survey is in display or preview mode.
    >
    > *Example*: `"expression": "isDisplayMode()"`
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
    > […]

  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Contradicted**. The context states that syntax errors are always validated. The method's options can disable checks for unknown variables, unknown functions, and semantic errors, but syntax errors are always validated.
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
- **Unsupported Claim (Not Found)** (line 19): The first version of the SurveyJS theme system was written by a team of seven in Bergen.
  - Article text: "The first version of this was written by a team of seven in Bergen."
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Not Found**. The retrieval context does not mention who wrote the first version of the SurveyJS theme system, the team size, or Bergen. It only notes that SurveyJS shipped several predefined themes, including the Default theme, that the Modern theme became obsolete before v1.9.100, and that the library is licensed by Devsoft Baltic OÜ. The claim cannot be verified from the context.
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

  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Not Found**. The retrieval context describes the SurveyJS Form Library's installation, predefined themes, and CSS-variable-based customization, but says nothing about who wrote the first version of the theme system, how many people were on the team, or where they worked (Bergen). The claim is not supported by the context, and it does not directly contradict it.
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

- **Unsupported Claim (Contradicted)** (line 23): The V1 guide notes that SurveyJS supplied a Modern theme before v1.9.107.
  - Article text: "The V1 guide also notes that SurveyJS supplied a Modern theme before v1.9.107"
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Contradicted**. The context states that the Modern theme was supplied 'Previous to v1.9.100', not before v1.9.107. The correct version cutoff is v1.9.100.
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
    > - [Create a Simple Survey](https://surveyjs.io/Documentation/Library?id=design-survey-create-a-simple-survey)
    > - [Create a Multi-Page Survey](https://surveyjs.io/Documentation/Library?id=design-survey-create-a-multi-page-survey)
    > - [Create a Quiz](https://surveyjs.io/Documentation/Library?id=design-survey-create-a-quiz)

  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Not Found**. The retrieval context is the V2 branch of the React getting-started guide and says nothing about a V1 guide, a Modern theme, or a version number such as v1.9.107. It only states that the library ships with several predefined themes and a CSS-variable customization mechanism. The claim is not backed up by the context, and it cannot be confirmed or contradicted from it.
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
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Contradicted**. The retrieval context states that after a respondent submits a form, the results are available within the onComplete event handler. The claim contradicts this; the correction is that results are available in the onComplete event handler once the form is submitted.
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

  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Contradicted**. The retrieval context states that after a respondent submits a form, the results are available within the onComplete event handler. The claim that results are not available in onComplete is contradicted; the correct statement is that results are available within the onComplete event handler once the form is submitted.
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


### wiki/surveyjs/storing-survey-results.md

- **Unsupported Claim (Not Found)** (line 13): The V2 docs give only your own database as a storage option.
  - Article text: "The V2 docs give only your own database"
  - `raw/surveyjs/2024-11-13-store-survey-results-v1.md`: **Not Found**. The retrieval context covers only the V1 branch of the documentation (commit 945f22c6). It says nothing about V2 docs, so the claim cannot be verified. The V1 document does list two storage options, your own database and the SurveyJS Service, so the claim does not match the version that is provided.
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

  - `raw/surveyjs/2025-03-05-store-survey-results-v2.md`: **Not Found**. The context says survey results are JSON objects that you can store in your own database and that 'the way you store them fully depends on your backend.' It does not state that your own database is the only storage option, so the word 'only' is not supported by the context.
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
  - `raw/surveyjs/2024-11-13-store-survey-results-v1.md`: **Contradicted**. The context shows the example sends results with XMLHttpRequest, which is correct, but it treats only status 200 as success (`if (xhr.status == 200)`). Any other status, including 215, is handled as an error and calls `options.showSaveError()`.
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

  - `raw/surveyjs/2025-03-05-store-survey-results-v2.md`: **Not Found**. The retrieval context covers only the V2 branch example, which uses fetch with a POST request and checks response.ok, and does not mention a V1 example, XMLHttpRequest, or status code 215. The claim cannot be verified from the context, so the context neither supports nor directly contradicts it.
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

