# Expressions

> Sources: SurveyJS Form Library docs (V1 branch), 2024-12-30; SurveyJS Form Library docs (V2 branch), 2026-05-18
> Raw: [Conditional Logic and Dynamic Texts (V1)](../../raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md); [Conditional Logic and Dynamic Texts (V2)](../../raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md)
> Updated: 2026-12-11

## Overview

Expressions add logic and calculations to a survey JSON schema and are evaluated and re-evaluated at runtime. They can reference question values, variables and calculated values, use operators, and call built-in or custom functions. The V2 docs extend the language (a `noneof` operator, `round` and `trunc`, finer date intervals, richer array functions), replace the custom-function registration API, add Promise-based async functions, and add expression validation.

## Expression Types

- **String**: evaluates to a string, for example `iif(age({birthdate}) >= 21, 'Adult', 'Minor')`.
- **Numeric**: evaluates to a number, for example `sum({total1}, {total2})`.
- **Boolean**: evaluates to `true` or `false`; widely used for [conditional logic](conditional-visibility-and-triggers.md).

## Operators

The expression engine is built on the PEG.js parser generator. Supported operators:

- `empty` / `notempty`: the value is (or is not) `undefined` or `null`.
- `||` / `or`, `&&` / `and`, `!` / `negate`: logical operators.
- `<`, `<=`, `>`, `>=` and their word forms `less`, `lessorequal`, `greater`, `greaterorequal`.
- `=` / `==` / `equal` and `!=` / `<>` / `notequal`: loose equality, which disregards type.
- `+`, `-`, `*`, `/`, `%`, and `^` / `power`: arithmetic.
- `*=` / `contains` / `contain` and `notcontains` / `notcontain`: whether the first value contains the second.
- `allof`: whether the first array includes all values of the second.
- `anyof`: whether a value is in an array.
- `#`: disables type conversion for a referenced value, as in `{#q1}`, so strings like `"true"` or `"123"` are not converted to Boolean or numeric values.

> **Status: Disputed**
> The V1 docs (2024-12-30) define `anyof` only as checking whether a value is present in an array. The V2 docs (2026-05-18) also let it compare two arrays, returning `true` if the first includes any value from the second, and add the opposite operator `noneof`.

The V2 docs note that comparison operations are case-sensitive.

## Built-In Functions

One expression can call several functions, and functions take arguments.

### Logic and State

- `iif(condition, valueIfTrue, valueIfFalse)` returns one of two values depending on the condition.
- `isContainerReady(nameOfPanelOrPage)` returns `true` if all questions in a panel or page have valid input; an empty value counts as valid if the question has no validators and is not required.
- `isDisplayMode()` returns `true` if the survey is in display or preview mode.

### Dates

- `age(birthdate)` returns the age for a birthdate, which should be a valid JavaScript Date.
- `currentDate()` returns the current date and time.
- `today(daysToAdd?)` returns the current date at 0 hours, 0 minutes, 0 seconds, optionally shifted by a number of days: `today(-1)` is yesterday and `today(1)` tomorrow.
- `year(date?)`, `month(date?)` (1 for January to 12 for December), `day(date?)` (1 to 31) and `weekday(date?)` (0 for Sunday to 6 for Saturday).
- `getDate(question)` converts a question value to a Date.
- `dateAdd(date, numberToAdd, interval)` adds or subtracts an amount of time from a date, and `dateDiff(fromDate, toDate, interval)` returns the difference between two dates; days are the default interval.

> **Status: Disputed**
> The V1 docs (2024-12-30) accept only `"days"`, `"months"` or `"years"` as the interval for `dateAdd` and `dateDiff` and count full days. The V2 docs (2026-05-18) also accept `"hours"`, `"minutes"` and `"seconds"`.

### Numbers

- `sum`, `max`, `min` and `avg` take any number of numbers and return their sum, maximum, minimum or average.
- The V2 docs add `round(num, precision?)` and `trunc(num, precision?)`, which round or truncate to a number of decimal places, or to an integer when `precision` is omitted. `trunc` also removes trailing zeroes in the decimal part.

### Arrays

`sumInArray`, `maxInArray`, `minInArray`, `avgInArray` and `countInArray` read a field from an array that holds the value of a Multi-Select Matrix, Dynamic Matrix or Dynamic Panel question, with an optional `filter` expression that limits which items count. `countInArray` returns the number of items whose field is neither `null` nor `undefined`. For example, `sumInArray({matrixdynamic}, 'total', {categoryId} = 1)` sums the `total` column over rows whose `categoryId` is 1.

> **Status: Disputed**
> The V1 docs (2024-12-30) define `maxInArray` and `minInArray` as `(question, dataFieldName, filter?)` returning a number. The V2 docs (2026-05-18) define them as `(question, valueField, returnFieldOrFilter?, filter?)`: when the third argument is a field name, they return that field's value from the item with the maximum or minimum, so they can return a string.

### Display Values and Properties

- `displayValue(questionName, value?)` returns a question's display text, or the display text for a given value. Inside a `setValueExpression`, also set `setValueIf` (for example `{my-dropdown-question} notempty`) so the expression is re-evaluated, because the question name passed to `displayValue` does not reference the question directly.
- `propertyValue(questionName, propertyName)` returns a property value of a question.

> **Status: Disputed**
> The V1 docs (2024-12-30) list `propertyValue` as a regular built-in function. The V2 docs (2026-05-18) mark it obsolete and point to the `$` syntax for [element properties](dynamic-texts.md#element-properties-v2) instead.

## Custom Functions

A custom function receives a single array-like parameter holding all passed arguments, so `myFunc({question1}, {question2})` is implemented as `function myFunc(params)` reading `params[0]` and `params[1]`. Inside the function, `this.survey` gives the survey instance, for example to look up a question whose name was passed as an argument.

The V1 docs register a custom function with `FunctionFactory.Instance.register("myFunc", myFunc)`.

> **Status: Disputed**
> The V1 docs (2024-12-30) register custom functions through `FunctionFactory.Instance.register(name, func)`. The V2 docs (2026-05-18) use `registerFunction({ name, func })` from `survey-core`.

### Asynchronous Functions

Functions that need time-consuming calculations or server requests can be asynchronous. A callback-style async function passes its result to `this.returnResult(value)`. In V1 an async function is registered by passing `true` as the third argument to `FunctionFactory.Instance.register`; in V2 by setting `isAsync: true` in `registerFunction`. The V2 docs also support async functions that return a `Promise` resolved with the result.

## Expression Validation (V2)

The V2 docs state that, starting with SurveyJS v2.5.7, `survey.validateExpressions(options)` checks a survey's expressions for four kinds of error: unknown variables (undefined variables or unknown question, panel or page names), unknown functions, semantic errors (valid syntax that always evaluates to the same value), and syntax errors. It returns an array of results, each naming the element and property that holds the invalid expression and the errors found. Passing `variables`, `functions` or `semantics` as `false` disables those checks; syntax errors are always validated.

## See Also

- [Dynamic Texts and Calculated Values](dynamic-texts.md)
- [Conditional Visibility and Triggers](conditional-visibility-and-triggers.md)
