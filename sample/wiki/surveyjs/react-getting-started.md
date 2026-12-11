# Getting Started with SurveyJS in React

> Sources: SurveyJS Form Library docs (V1 branch), 2024-08-20; SurveyJS Form Library docs (V2 branch), 2026-02-12
> Raw: [React Form Library (V1)](../../raw/surveyjs/2024-08-20-react-form-library-v1.md); [React Form Library (V2)](../../raw/surveyjs/2026-02-12-react-form-library-v2.md)
> Updated: 2026-12-11

## Overview

SurveyJS Form Library for React renders dynamic forms from JSON schemas in React applications. Adding a form takes five steps: install the `survey-react-ui` package, import a style sheet, create a model from a JSON schema, render it with the `Survey` component, and handle completion in `onComplete`. The V1 and V2 guides follow the same steps but disagree on the style sheet to import, on server-side rendering, and on the command that starts the app.

## Packages

The library consists of two npm packages: `survey-core`, the platform-independent code, and `survey-react-ui`, the rendering code. Installing `survey-react-ui` with `npm install survey-react-ui --save` installs `survey-core` automatically as a dependency.

Both guides list quick-start templates for Next.js and Remix; the V1 guide also lists a SurveyJS + React Quickstart Template, which the V2 guide no longer mentions.

## Styles

The library ships with several predefined themes and a theme customization mechanism based on CSS variables. Importing the Form Library style sheet applies the Default theme.

The V1 guide imports `survey-core/defaultV2.min.css`.

> **Status: Disputed**
> The V1 guide (2024-08-20) imports the style sheet `survey-core/defaultV2.min.css`. The V2 guide (2026-02-12) imports `survey-core/survey-core.css` instead.

The V1 guide also notes that SurveyJS supplied a Modern theme before v1.9.100, which is now obsolete.

## Model

A model describes the layout and contents of a survey and is specified by a model schema, a JSON object. The guides' example declares two `text` questions, `FirstName` and `LastName`, each with a `title` (shown on screen) and a `name` (used to identify the question in code). Passing the schema to the `Model` constructor from `survey-core` creates the model instance used for rendering.

## Rendering

Import the `Survey` component from `survey-react-ui` and pass the model instance to its `model` attribute: `<Survey model={survey} />`.

With Next.js or another framework that has adopted React Server Components, the component that renders a SurveyJS component must be marked as client code with the `'use client'` directive.

> **Status: Disputed**
> The V1 guide (2024-08-20) only requires the `'use client'` directive. The V2 guide (2026-02-12) states that "SurveyJS components do not support server-side rendering (SSR)", warns that pre-rendering on the server may cause hydration errors, and recommends loading the survey component with a dynamic import and `ssr: false` (in Next.js, `dynamic` from `next/dynamic`).

## Handling Completion

Results are available in the `onComplete` event handler once a respondent submits the form. Real applications should send them to a server for storage. The guides show how to add a user ID to the results with `survey.setValue("userId", userId)` before posting `survey.data` with `fetch`. The tutorial itself only shows the results in an alert dialog. The results JSON object's properties correspond to the questions' `name` values.

To view the application, run the start command and open `http://localhost:3000/` in a browser.

> **Status: Disputed**
> The V1 guide (2024-08-20) starts the app with `npm run start`. The V2 guide (2026-02-12) uses `npm run dev`.

## See Also

- [Storing Survey Results](storing-survey-results.md)
- [Accessing Survey Results](accessing-survey-results.md)
