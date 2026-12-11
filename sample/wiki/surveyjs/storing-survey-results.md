# Storing Survey Results

> Sources: SurveyJS Form Library docs (V1 branch), 2024-11-13; SurveyJS Form Library docs (V2 branch), 2025-03-05
> Raw: [Store Survey Results (V1)](../../raw/surveyjs/2024-11-13-store-survey-results-v1.md); [Store Survey Results (V2)](../../raw/surveyjs/2025-03-05-store-survey-results-v2.md)
> Updated: 2026-12-11

## Overview

Survey results are JSON objects. The client sends them to a server from the `onComplete` event, raised when the respondent clicks the Complete button, and how they are stored is entirely up to the backend. A NodeJS backend can clean results against the survey schema with `clearIncorrectValues(true)` before saving. The V1 docs also offer storage in the hosted SurveyJS Service; the V2 docs no longer do.

## Where Results Can Be Stored

The V1 docs give two options: your own database, or the SurveyJS Service. The V2 docs give only your own database and point to a separate help topic on backend integration.

> **Status: Disputed**
> The V1 docs (2024-11-13) say results can be stored "in your own database or in the SurveyJS Service". The V2 docs (2025-03-05) mention only your own database and drop the SurveyJS Service section.

## Sending Results From the Client

Handle `onComplete` and post `survey.data` (the results JSON) to your server. The handler's `options` object controls the saving messages shown to the respondent:

- `options.showSaveInProgress()` shows a "Saving..." message;
- `options.showSaveSuccess()` shows a success message;
- `options.showSaveError()` shows an error message;
- `options.clearSaveMessages()` clears all messages.

Each of the three `show…` methods accepts an optional string to display a custom message.

The two versions' examples use different transport code: the V1 example sends the results with `XMLHttpRequest` and treats status 200 as success, while the V2 example uses `fetch` and throws when `response.ok` is false.

## Validating Results on a NodeJS Server

On a NodeJS server you can check results before saving them: create a `SurveyModel` from the survey JSON schema, assign the received results to its `data`, and call `clearIncorrectValues(true)`. This deletes values that cannot be assigned to a question (such as choice options not listed in a `choices` array) and values that do not correspond to any question or calculated value. The cleaned results are then read back from `survey.data`.

## The SurveyJS Service (V1 Only)

The V1 docs describe the SurveyJS Service as a full-cycle survey solution that stores a survey's JSON schema and its results in SurveyJS's database. The docs present it as a demonstration only: SurveyJS takes no responsibility for misuse of sensitive data sent through it and strongly recommends your own database for real-world applications.

To use it:

1. Log in or register on the SurveyJS website and create a new survey.
2. Copy its Survey ID and Post ID into the survey's `surveyId` and `surveyPostId` properties.
3. Optionally enable `surveyShowDataSaving` to display saving progress and errors.

## See Also

- [Accessing Survey Results](accessing-survey-results.md)
- [Getting Started with SurveyJS in React](react-getting-started.md)
