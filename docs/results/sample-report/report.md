# Wiki evaluation report

Wiki: `sample`
Model: `claude-haiku-5-5`
Retrieval: hybrid (best-matching passages of each Raw Source)
Articles checked: 6
Run: 214 Claims, LLM calls: 414 (1,716,412 input, 73,746 output tokens), cost $0.2085, 646 s

## Summary

| Finding | Count |
| --- | --- |
| Blended Contradiction | 1 |
| Unsupported Claim (Contradicted) | 1 |
| Unsupported Claim (Not Found) | 1 |

## Faithfulness Score per Article

Share of each Article's Claims that its linked Raw Sources support, worst first.

| Article | Faithfulness Score | Claims |
| --- | --- | --- |
| wiki/surveyjs/accessing-survey-results.md | 96% | 28 |
| wiki/surveyjs/storing-survey-results.md | 97% | 32 |
| wiki/surveyjs/conditional-visibility-and-triggers.md | 100% | 33 |
| wiki/surveyjs/dynamic-texts.md | 100% | 37 |
| wiki/surveyjs/expressions.md | 100% | 57 |
| wiki/surveyjs/react-getting-started.md | 100% | 27 |

## Findings

### wiki/surveyjs/accessing-survey-results.md

- **Unsupported Claim (Contradicted)** (line 9): Full survey results are available as a flat array through getPlainData().
  - Article text: "or as a flat array through `getPlainData()`"
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Contradicted**. The context says getPlainData() returns an array of objects, but those objects are not entirely flat. Each object can contain a nested 'data' array (present when isNode is true) with its own name, title, value, displayValue, isNode, and data entries. A more accurate statement is that results are returned as an array of objects with nested details for multi-value questions.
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

  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Contradicted**. The context says getPlainData() returns an array of objects, but these objects can be nested. Questions with multiple values have isNode set to true and a nested data array, so the results are not a flat array.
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

  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Contradicted**. The retrieval context is from the V2 branch (commit 55430b8edd5d7bac132241aaa77088bfbf821df1), not V1, so the claim misidentifies the guide's version. Also, the visible portion of the context lists SurveyJS + Next.js and SurveyJS + Remix Quickstart Templates, and does not mention a SurveyJS + React Quickstart Template.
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
  - `raw/surveyjs/2024-11-13-store-survey-results-v1.md`: **Not Found**. The retrieval context covers only the V1 branch of the docs (commit 945f22c6). It says survey results can be stored in your own database or in the SurveyJS Service, but it says nothing about the V2 docs, so the claim about V2 cannot be verified from the context.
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

  - `raw/surveyjs/2025-03-05-store-survey-results-v2.md`: **Not Found**. The context states that survey results are JSON objects that you can store in your own database, but it does not say that this is the only storage option. The word 'only' is not supported by the retrieval context, so the claim is neither confirmed nor directly contradicted.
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

