# Judge test

Wiki: `sample`
Model: `claude-haiku-5-5`

## Labeled Claims

Each Labeled Claim was given to the judge as it is, against the whole text of the Raw Sources its Article links to.

- Unsupported Claims caught: 1 of 1 (100%)
- Supported Claims passed: 19 of 20 (95%)
- Caught as the wrong kind: 1 Contradicted judged Not Found, 0 Not Found judged Contradicted
- Disagreements: 2

### Disagreements

#### 1. Full survey results are available as a flat array through getPlainData().

- Where: wiki/surveyjs/accessing-survey-results.md, line 9
- Article text: "as a flat array through `getPlainData()`"
- Label: **Contradicted**. getPlainData() does return an array, but both docs show that it is not flat: when a question has more than one value, its object holds a data array of further objects with the same structure. Neither doc calls the array flat.
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: "// Details about the values. Present only if `isNode` is `true`
  data: Array<{ name, title, value, displayValue, isNode, data}>"
  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: "// Details about the values. Present only if `isNode` is `true`
  data: Array<{ name, title, value, displayValue, isNode, data}>"
- Judge: **Not Found**
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Not Found**. The context says getPlainData() returns an array of JavaScript objects, which matches the claim. However, the context also shows that each object can contain nested 'data' arrays when isNode is true, so describing the results as 'flat' is not fully supported. The correct description is an array of objects that may nest sub-values.
  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Not Found**. The context confirms that getPlainData() returns an array of JavaScript objects, but it does not describe the array as 'flat'. Each object can contain a nested 'data' array (present when 'isNode' is true), so the 'flat' characterization is not supported by the context.

#### 2. The V2 docs give only your own database as a place to store survey results.

- Where: wiki/surveyjs/storing-survey-results.md, line 13
- Article text: "The V2 docs give only your own database"
- Label: **Supported**. The V2 docs name no other place. Not marked as a Comparative Claim, although issue #27 lists it as one: the V2 docs alone settle it, without the V1 docs.
  - `raw/surveyjs/2025-03-05-store-survey-results-v2.md`: "Survey results are JSON objects that you can store in your own database."
- Judge: **Not Found**
  - `raw/surveyjs/2024-11-13-store-survey-results-v1.md`: **Not Found**. The retrieval context covers only the V1 branch of the docs (commit 945f22c6). It says survey results can be stored in your own database or in the SurveyJS Service, but it says nothing about V2 docs, so the claim about V2 cannot be verified from the context. The V1 content does list two storage options, so the claim does not match the V1 documentation.
  - `raw/surveyjs/2025-03-05-store-survey-results-v2.md`: **Not Found**. The context says survey results are JSON objects that you can store in your own database, and that how you store them depends on your backend. It does not say your own database is the only place to store results, so the word 'only' is not supported by the context. A correction would be: the docs say results can be stored in your own database, and the storage method depends on your backend.

### Raw Sources

#### raw/surveyjs/2023-10-02-access-survey-results-v1.md

````
# Access Survey Results

> Source: https://github.com/surveyjs/survey-library/blob/945f22c6d88d7b4681a2f3b39e0426709e0845da/docs/access-and-modify-survey-results.md
> Collected: 2026-12-11
> Published: 2023-10-02
> Branch: V1 (commit 945f22c6d88d7b4681a2f3b39e0426709e0845da)
> Licence: MIT License, Copyright (c) 2015-2023 Devsoft Baltic OÜ - http://surveyjs.io/

This help topic describes how you can access, modify, and display individual question values and full survey results.

- [Access Individual Question Values](#access-individual-question-values)
- [Access Full Survey Results](#access-full-survey-results)
- [Modify Survey Results](#modify-survey-results)

## Access Individual Question Values

To access an individual question value, use the question's [`value`](/Documentation/Library?id=Question#value) property. You can assign a new value to it if you want to update the question value programmatically. Alternatively, you can call the Survey's [`getValue(questionName)`](/Documentation/Library?id=surveymodel#getValue) and [`setValue(questionName, newValue)`](/Documentation/Library?id=surveymodel#setValue) methods.

The following code configures an `nps_score` question and uses the API members described above to access the question's value:

```js
import { Model } from "survey-core";

const surveyJson = {
  "elements": [{
    "type": "rating",
    "name": "nps_score",
    "title": "On a scale of zero to ten, how likely are you to recommend our product to a friend or colleague?",
    "rateMin": 0,
    "rateMax": 10,
  }]
};
const survey = new Model(surveyJson);
const npsQuestion = survey.getQuestionByName("nps_score");

console.log(npsQuestion.value);
// ===== or =====
// console.log(survey.getValue("nps_score"));

npsQuestion.value = 10;
// ===== or =====
// console.log(survey.setValue("nps_score", 10));
```

If you need to access an individual question value before or immediately after it is changed, handle the Survey's [`onValueChanging`](/Documentation/Library?id=surveymodel#onValueChanging) or [`onValueChanged`](/Documentation/Library?id=surveymodel#onValueChanged) events:

```js
survey.onValueChanging.add((survey, { name, question, oldValue, value }) => {
  console.log(`The ${name} question value is about to change from ${oldValue} to ${value}.`);
  // You can redefine the `value` argument if you want to change the question value:
  // value = myNewValue;
});

survey.onValueChanged.add((survey, { name, question, value }) => {
  console.log(`The ${name} question value has changed to ${value}.`);
});
```

[View Demo](https://surveyjs.io/form-library/examples/auto-populate-form-fields/ (linkStyle))

## Access Full Survey Results

To access full survey results, use the Survey's [`data`](/Documentation/Library?id=surveymodel#data) property. It contains a JSON object with answered questions and has the following structure:

```js
{
  "question1Name": "question1Value",
  "question2Name": "question2Value",
  // ...
  "questionNName": "questionNValue",
}
```

Depending on the question type, question values can also be nested objects or arrays that contain objects or primitive values:

```js
{
  "question1Name": [ "value1", "value2", ... ],
  "question2Name": {
    "nestedQuestion1Name": "nestedQuestion1Value",
    "nestedQuestion2Name": "nestedQuestion2Value",
    // ...
  },
  // ...
}
```

The following code outputs the `data` property into the browser's console:

```js
import { Model } from "survey-core";

const surveyJson = { ... };
const survey = new Model(surveyJson);

console.log(survey.data);
```

[View Demo](https://surveyjs.io/form-library/examples/survey-editprevious/ (linkStyle))

If you need to get survey results as an array of JavaScript objects, call the Survey's [`getPlainData()`](/Documentation/Library?id=surveymodel#getPlainData) method. The objects in the array have the following structure:

```js
{
  name: string, // Question name
  title: string, // Question title
  value: any, // Question value
  displayValue: string, // Question value converted to a string
  isNode: Boolean, // `true` if the question contains more than one value
  // Details about the values. Present only if `isNode` is `true`
  data: Array<{ name, title, value, displayValue, isNode, data}>
}
```

The following code shows how to call the `getPlainData()` method and output the result into the browser's console:

```js
console.log(survey.getPlainData());
```

## Modify Survey Results

The previous section described the default format of survey results. If you want to use a different format, modify survey results in a custom function. For example, you can bring survey result objects to the following structure:

```js
{
  name: string, // Question name
  title: string, // Question title
  value: any, // Question value
  displayValue: string // Question value converted to a string
}
```

The code below converts survey results to this structure when a user [completes the survey](https://surveyjs.io/Documentation/Library?id=surveymodel#onComplete):

```js
survey.onComplete.add((survey) => {
  const resultData = [];
  for (const key in survey.data) {
    const question = survey.getQuestionByName(key);
    if (!!question) {
      const item = {
        name: key,
        value: question.value,
        title: question.displayValue,
        displayValue: question.displayValue
      };
      resultData.push(item);
    }
  }
  // ...
  // Send `resultData` to your web server
  // ...
});
```

## See Also

- [Store Survey Results](/Documentation/Library?id=handle-survey-results-store)
- [Continue an Incomplete Survey](/Documentation/Library?id=handle-survey-results-continue-incomplete)
- [Merge Question Values](/Documentation/Library?id=design-survey-merge-question-values)
````

#### raw/surveyjs/2026-03-25-access-survey-results-v2.md

````
# Access Survey Results

> Source: https://github.com/surveyjs/survey-library/blob/55430b8edd5d7bac132241aaa77088bfbf821df1/docs/access-and-modify-survey-results.md
> Collected: 2026-12-11
> Published: 2026-03-25
> Branch: V2 (commit 55430b8edd5d7bac132241aaa77088bfbf821df1)
> Licence: MIT License, Copyright (c) 2015-2025 Devsoft Baltic OÜ - http://surveyjs.io/

This help topic describes how you can access, modify, and display individual question values and full survey results.

- [Access Individual Question Values](#access-individual-question-values)
- [Access Full Survey Results](#access-full-survey-results)
- [Modify Survey Results](#modify-survey-results)

## Access Individual Question Values

To access an individual question value, use the question's [`value`](/Documentation/Library?id=Question#value) property. You can assign a new value to it if you want to update the question value programmatically. Alternatively, you can call the Survey's [`getValue(questionName)`](/Documentation/Library?id=surveymodel#getValue) and [`setValue(questionName, newValue)`](/Documentation/Library?id=surveymodel#setValue) methods.

The following code configures an `nps_score` question and uses the API members described above to access the question's value:

```js
import { Model } from "survey-core";

const surveyJson = {
  "elements": [{
    "type": "rating",
    "name": "nps_score",
    "title": "On a scale of zero to ten, how likely are you to recommend our product to a friend or colleague?",
    "rateMin": 0,
    "rateMax": 10,
  }]
};
const survey = new Model(surveyJson);
const npsQuestion = survey.getQuestionByName("nps_score");

console.log(npsQuestion.value);
// ===== or =====
// console.log(survey.getValue("nps_score"));

npsQuestion.value = 10;
// ===== or =====
// console.log(survey.setValue("nps_score", 10));
```

If you need to access an individual question value before or immediately after it is changed, handle the Survey's [`onValueChanging`](/Documentation/Library?id=surveymodel#onValueChanging) or [`onValueChanged`](/Documentation/Library?id=surveymodel#onValueChanged) events:

```js
survey.onValueChanging.add((survey, { name, question, oldValue, value }) => {
  console.log(`The ${name} question value is about to change from ${oldValue} to ${value}.`);
  // You can redefine the `value` argument if you want to change the question value:
  // value = myNewValue;
});

survey.onValueChanged.add((survey, { name, question, value }) => {
  console.log(`The ${name} question value has changed to ${value}.`);
});
```

[View Demo](https://surveyjs.io/form-library/examples/auto-populate-form-fields/ (linkStyle))

## Access Full Survey Results

To access full survey results, use the Survey's [`data`](/Documentation/Library?id=surveymodel#data) property. It contains a JSON object with answered questions and has the following structure:

```js
{
  "question1Name": "question1Value",
  "question2Name": "question2Value",
  // ...
  "questionNName": "questionNValue",
}
```

Depending on the question type, question values can also be nested objects or arrays that contain objects or primitive values:

```js
{
  "question1Name": [ "value1", "value2", ... ],
  "question2Name": {
    "nestedQuestion1Name": "nestedQuestion1Value",
    "nestedQuestion2Name": "nestedQuestion2Value",
    // ...
  },
  // ...
}
```

The following code outputs the `data` property into the browser's console:

```js
import { Model } from "survey-core";

const surveyJson = { ... };
const survey = new Model(surveyJson);

console.log(survey.data);
```

[View Demo](https://surveyjs.io/form-library/examples/survey-editprevious/ (linkStyle))

If you need to get survey results as an array of JavaScript objects, call the Survey's [`getPlainData()`](/Documentation/Library?id=surveymodel#getPlainData) method. The objects in the array have the following structure:

```js
{
  name: string, // Question name
  title: string, // Question title
  value: any, // Question value
  // Display text associated with the question value in choice-based questions
  displayValue: string,
  isNode: boolean, // `true` if the question contains more than one value
  // Details about the values. Present only if `isNode` is `true`
  data: Array<{ name, title, value, displayValue, isNode, data}>
}
```

The following code shows how to call the `getPlainData()` method and output the result into the browser's console:

```js
console.log(survey.getPlainData());
```

## Modify Survey Results

The previous section described the default format of survey results. If you want to use a different format, modify survey results in a custom function. For example, you can bring survey result objects to the following structure:

```js
{
  name: string, // Question name
  title: string, // Question title
  value: any, // Question value
  // Display text associated with the question value in choice-based questions
  displayValue: string
}
```

The code below converts survey results to this structure when a user [completes the survey](https://surveyjs.io/Documentation/Library?id=surveymodel#onComplete):

```js
survey.onComplete.add((survey) => {
  const resultData = [];
  for (const key in survey.data) {
    const question = survey.getQuestionByName(key);
    if (!!question) {
      const item = {
        name: key,
        value: question.value,
        title: question.displayValue,
        displayValue: question.displayValue
      };
      resultData.push(item);
    }
  }
  // ...
  // Send `resultData` to your web server
  // ...
});
```

## See Also

- [Store Survey Results](/Documentation/Library?id=handle-survey-results-store)
- [Continue an Incomplete Survey](/Documentation/Library?id=handle-survey-results-continue-incomplete)
- [Merge Question Values](/Documentation/Library?id=design-survey-merge-question-values)
````

#### raw/surveyjs/2024-11-13-store-survey-results-v1.md

````
# Store Survey Results

> Source: https://github.com/surveyjs/survey-library/blob/945f22c6d88d7b4681a2f3b39e0426709e0845da/docs/how-to-store-survey-results.md
> Collected: 2026-12-11
> Published: 2024-11-13
> Branch: V1 (commit 945f22c6d88d7b4681a2f3b39e0426709e0845da)
> Licence: MIT License, Copyright (c) 2015-2023 Devsoft Baltic OÜ - http://surveyjs.io/

Survey results are JSON objects that you can store in your own database or in the SurveyJS Service.

- [Store Survey Results in Your Own Database](#store-survey-results-in-your-own-database)
- [Store Survey Results in the SurveyJS Service](#store-survey-results-in-the-surveyjs-service)

## Store Survey Results in Your Own Database

To store survey results in your own database, handle the [`onComplete`](https://surveyjs.io/Documentation/Library?id=surveymodel#onComplete) event raised in response to a click on the Complete button. The following code shows how to use this event to send survey results to your server:

```js
import { Model } from "survey-core";

const surveyJson = { ... };

const survey = new Model(surveyJson);
survey.onComplete.add(function (sender, options) {
  // Display the "Saving..." message (pass a string value to display a custom message)
  options.showSaveInProgress();
  const xhr = new XMLHttpRequest();
  xhr.open("POST", "your/server/url");
  xhr.setRequestHeader("Content-Type", "application/json; charset=utf-8");
  xhr.onload = xhr.onerror = function () {
    if (xhr.status == 200) {
      // Display the "Success" message (pass a string value to display a custom message)
      options.showSaveSuccess();
      // Alternatively, you can clear all messages:
      // options.clearSaveMessages();
    } else {
      // Display the "Error" message (pass a string value to display a custom message)
      options.showSaveError();
    }
  };
  xhr.send(JSON.stringify(sender.data));
});
```

The `onComplete` event handler only sends survey results in JSON format to your server. The way you store them fully depends on your backend.

If you are running a NodeJS server, you can check survey results before saving them. On the server, create a `SurveyModel` and call its [`clearIncorrectValues(true)`](https://surveyjs.io/form-library/documentation/api-reference/survey-data-model#clearIncorrectValues) method. This method verifies a survey result JSON object against the survey JSON schema and deletes property values that cannot be assigned to a question (such as choice options unlisted in a `choices` array) and property values that do not correspond to any question or [calculated value](https://surveyjs.io/form-library/documentation/design-survey/conditional-logic#calculated-values).

```js
// Server-side code for a NodeJS backend
import { Model } from "survey-core";

const surveyJson = { ... };
const survey = new Model(surveyJson);

survey.data = initialSurveyResultJson;
survey.clearIncorrectValues(true);

const correctSurveyResultJson = survey.data;
```

## Store Survey Results in the SurveyJS Service

SurveyJS Service is a full-cycle survey solution. The service allows you to create a survey and store its JSON schema in our database. You can also load surveys from the database, display them to your clients, and send the results back to the service for storage and analysis.

> SurveyJS Service is meant as a demonstration of what you can build with SurveyJS products. SurveyJS assumes no responsibility for any consequence of misusing or violating any sensitive data communicated via the service. In real-world applications, we strongly recommend storing survey results and JSON schemas [in your own database](#store-survey-results-in-your-own-database).

Follow the steps below to start using the SurveyJS Service:

1. [Log in or register](https://surveyjs.io/Account/Login) on the SurveyJS website.
1. [Create a new survey](https://surveyjs.io/Service/MySurveys).
1. Copy the Survey ID and Post ID:
    <img src="images/survey-get-postid.png" alt="Survey ID and Post ID" width="929" height="736">
1. Assign the IDs to the [`surveyId`](https://surveyjs.io/Documentation/Library?id=surveymodel#surveyId) and [`surveyPostId`](https://surveyjs.io/Documentation/Library?id=surveymodel#surveyPostId) properties:
    ```js
    const surveyJson = {
      "surveyId": "9b5f68e0-3be3-4695-85e6-919354159006",
      "surveyPostId": "dfce82b1-c081-45fe-b13e-fb2bd2977cc7"
    }
    ```
1. *(Optional)* Enable the [`surveyShowDataSaving`](https://surveyjs.io/Documentation/Library?id=surveymodel#surveyShowDataSaving) property to display saving progress and errors:
    ```js
    const surveyJson = {
      // ...
      "surveyShowDataSaving": true
    }
    ```

[View Demo](https://surveyjs.io/form-library/examples/service-send/ (linkStyle))

## See Also

- [Access Survey Results](/Documentation/Library?id=handle-survey-results-access)
- [Continue an Incomplete Survey](/Documentation/Library?id=handle-survey-results-continue-incomplete)
- [Merge Question Values](/Documentation/Library?id=design-survey-merge-question-values)
````

#### raw/surveyjs/2025-03-05-store-survey-results-v2.md

````
# Store Survey Results

> Source: https://github.com/surveyjs/survey-library/blob/55430b8edd5d7bac132241aaa77088bfbf821df1/docs/how-to-store-survey-results.md
> Collected: 2026-12-11
> Published: 2025-03-05
> Branch: V2 (commit 55430b8edd5d7bac132241aaa77088bfbf821df1)
> Licence: MIT License, Copyright (c) 2015-2025 Devsoft Baltic OÜ - http://surveyjs.io/

Survey results are JSON objects that you can store in your own database. For information on backend architecture for SurveyJS integration, refer to the following help topic:

[Integrate SurveyJS Libraries with Backend](https://surveyjs.io/documentation/backend-integration#server-side-implementation (linkStyle))

On the client side, handle the [`onComplete`](https://surveyjs.io/Documentation/Library?id=surveymodel#onComplete) event raised in response to a click on the Complete button to send survey results to your server:

```js
import { Model } from "survey-core";

const surveyJson = { ... };

const survey = new Model(surveyJson);
survey.onComplete.add((survey, options) => {
  options.showSaveInProgress();
  const dataObj = { postId: surveyPostId, surveyResult: resultAsStr };
  const dataStr = JSON.stringify(dataObj);
  const headers = new Headers({ "Content-Type": "application/json; charset=utf-8" });
  fetch(surveyServiceUrl + "/post/", {
    method: "POST",
    body: dataStr,
    headers: headers
  }).then(response => {
    if (!response.ok) {
      throw new Error("Could not post the survey results");
    }
    // Display the "Success" message (pass a string value to display a custom message)
    options.showSaveSuccess();
    // Alternatively, you can clear all messages:
    // options.clearSaveMessages();
  }).catch(error => {
    // Display the "Error" message (pass a string value to display a custom message)
    options.showSaveError();
    console.log(error);
  });
});
```

The `onComplete` event handler only sends survey results in JSON format to your server. The way you store them fully depends on your backend.

If you are running a NodeJS server, you can check survey results before saving them. On the server, create a `SurveyModel` and call its [`clearIncorrectValues(true)`](https://surveyjs.io/form-library/documentation/api-reference/survey-data-model#clearIncorrectValues) method. This method verifies a survey result JSON object against the survey JSON schema and deletes property values that cannot be assigned to a question (such as choice options unlisted in a `choices` array) and property values that do not correspond to any question or [calculated value](https://surveyjs.io/form-library/documentation/design-survey/conditional-logic#calculated-values).

```js
// Server-side code for a NodeJS backend
import { Model } from "survey-core";

const surveyJson = { ... };
const survey = new Model(surveyJson);

survey.data = initialSurveyResultJson;
survey.clearIncorrectValues(true);

const correctSurveyResultJson = survey.data;
```

## See Also

- [Access Survey Results](/Documentation/Library?id=handle-survey-results-access)
- [Continue an Incomplete Survey](/Documentation/Library?id=handle-survey-results-continue-incomplete)
- [Merge Question Values](/Documentation/Library?id=design-survey-merge-question-values)
````
