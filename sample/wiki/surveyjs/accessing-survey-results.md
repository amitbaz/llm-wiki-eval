# Accessing Survey Results

> Sources: SurveyJS Form Library docs (V1 branch), 2023-10-02; SurveyJS Form Library docs (V2 branch), 2026-03-25
> Raw: [Access Survey Results (V1)](../../raw/surveyjs/2023-10-02-access-survey-results-v1.md); [Access Survey Results (V2)](../../raw/surveyjs/2026-03-25-access-survey-results-v2.md)
> Updated: 2026-12-11

## Overview

SurveyJS exposes survey answers at two levels: individual question values, read and written through a question's `value` property or the survey's `getValue`/`setValue` methods, and full results, available as a JSON object through the survey's `data` property or as a flat array through `getPlainData()`. When the default format does not suit, results can be reshaped in a custom function, typically inside the `onComplete` handler. The V1 and V2 docs describe the same API; V2 only clarifies what `displayValue` holds.

## Individual Question Values

- A question's `value` property returns its current value, and assigning to it updates the value programmatically.
- The survey's `getValue(questionName)` and `setValue(questionName, newValue)` methods do the same by question name.
- To react to a value just before or right after it changes, handle the survey's `onValueChanging` or `onValueChanged` events. The `onValueChanging` handler receives the old and new value and can redefine the `value` argument to change what gets stored.

The docs' example uses a `rating` question named `nps_score` with `rateMin` 0 and `rateMax` 10, looked up with `survey.getQuestionByName("nps_score")`.

## Full Survey Results

The survey's `data` property holds a JSON object of answered questions, keyed by question name. Depending on the question type, a value can be a primitive, an array, or a nested object of sub-question values.

`getPlainData()` returns the results as an array of objects instead. Each object has:

- `name`, `title` and `value` of the question;
- `displayValue`, the question value as display text;
- `isNode`, which is `true` if the question contains more than one value;
- `data`, an array of the same structure with details about the values, present only when `isNode` is `true`.

The V2 docs describe `displayValue` as the display text associated with the question value in choice-based questions; the V1 docs describe it as the question value converted to a string.

## Modifying Survey Results

To store results in a different shape, convert them in a custom function. The docs' example handles `onComplete`, iterates over `survey.data`, looks up each question with `getQuestionByName`, and pushes `{ name, value, title, displayValue }` objects into an array to send to a web server.

## See Also

- [Storing Survey Results](storing-survey-results.md)
- [Dynamic Texts and Calculated Values](dynamic-texts.md)
