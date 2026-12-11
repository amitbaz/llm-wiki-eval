# Wiki evaluation report

Wiki: `sample (clean copy)`
Model: `claude-haiku-5-5`
Retrieval: full context (the whole text of each Raw Source)
Articles checked: 6
Run: 186 Claims, LLM calls: 418 (5,564,602 input, 74,050 output tokens), cost $0.5935, 678 s

## Summary

| Finding | Count |
| --- | --- |
| Unsupported Claim (Contradicted) | 3 |
| Unsupported Claim (Not Found) | 10 |

## Faithfulness Score per Article

Share of each Article's Claims that its linked Raw Sources support, worst first.

| Article | Faithfulness Score | Claims |
| --- | --- | --- |
| wiki/surveyjs/react-getting-started.md | 81% | 27 |
| wiki/surveyjs/accessing-survey-results.md | 89% | 27 |
| wiki/surveyjs/storing-survey-results.md | 93% | 28 |
| wiki/surveyjs/expressions.md | 96% | 50 |
| wiki/surveyjs/conditional-visibility-and-triggers.md | 97% | 35 |
| wiki/surveyjs/dynamic-texts.md | 100% | 19 |

## Findings

### wiki/surveyjs/accessing-survey-results.md

- **Unsupported Claim (Contradicted)** (line 9): Full results are available as a flat array through getPlainData().
  - Article text: "or as a flat array through `getPlainData()`"
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Not Found**. The context says getPlainData() returns an array of JavaScript objects, so the array part is supported. However, it does not describe the results as flat. Each object can contain a nested 'data' array with sub-values for multi-value questions (isNode is true), so the 'flat' characterization is not supported and is at least partly inconsistent with the described structure. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Contradicted**. The context says getPlainData() returns an array of JavaScript objects, but those objects can contain nested 'data' arrays when 'isNode' is true (questions with more than one value). The results are therefore not a flat array. A more accurate statement is that getPlainData() returns an array of objects, where multi-value questions include nested data. (Judged against the whole Raw Source.)
- **Unsupported Claim (Not Found)** (line 9): The V1 and V2 docs describe the same API.
  - Article text: "The V1 and V2 docs describe the same API"
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Not Found**. The retrieval context only covers the V1 branch of the SurveyJS docs (commit 945f22c6d88d7b4681a2f3b39e0426709e0845da). It contains no information about V2 docs or whether they describe the same API, so the claim cannot be confirmed or contradicted from the context. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Not Found**. The retrieval context is only from the V2 branch of the SurveyJS docs (commit 55430b8edd5d7bac132241aaa77088bfbf821df1). It says nothing about V1 documentation, so it cannot confirm or contradict that V1 and V2 describe the same API. (Judged against the whole Raw Source.)
- **Unsupported Claim (Contradicted)** (line 9): The V2 docs only clarify what displayValue holds.
  - Article text: "V2 only clarifies what `displayValue` holds"
  - `raw/surveyjs/2023-10-02-access-survey-results-v1.md`: **Not Found**. The retrieval context comes only from the V1 branch of the survey-library docs (commit 945f22c6). It says nothing about V2 docs, so the claim that V2 docs 'only clarify what displayValue holds' cannot be verified. The context does define displayValue as the question value converted to a string in the getPlainData structure, but it does not say what any other documentation version covers. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-03-25-access-survey-results-v2.md`: **Contradicted**. The context shows the document covers much more than displayValue. It explains how to access individual question values with the value property, getValue() and setValue(), and the onValueChanging and onValueChanged events. It also covers full survey results via the data property and getPlainData(), and how to modify results in a custom onComplete function. The claim that the docs only clarify displayValue is therefore contradicted. (Judged against the whole Raw Source.)

### wiki/surveyjs/conditional-visibility-and-triggers.md

- **Unsupported Claim (Not Found)** (line 9): The V1 and V2 docs describe the overview part identically.
  - Article text: "The V1 and V2 docs describe this part identically."
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context comes only from the V1 branch of the survey-library documentation (commit 945f22c6d88d7b4681a2f3b39e0426709e0845da). It contains no information about V2 docs, so the claim that V1 and V2 describe the overview part identically cannot be verified from the context. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The retrieval context only contains the V2 branch of the conditional logic documentation (commit 55430b8). It contains no V1 documentation and no overview section comparison, so the claim that V1 and V2 describe the overview identically cannot be verified from the context. (Judged against the whole Raw Source.)

### wiki/surveyjs/expressions.md

- **Unsupported Claim (Not Found)** (line 9): The V2 docs add a noneof operator, round and trunc functions, finer date intervals, and richer array functions.
  - Article text: "The V2 docs extend the language (a `noneof` operator, `round` and `trunc`, finer date intervals, richer array functions)"
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context comes from the V1 branch of the documentation (commit 945f22c6). It does not describe any V2 docs, so it neither confirms nor contradicts the claim that V2 adds a noneof operator, round and trunc functions, finer date intervals, or richer array functions. The context lists the V1 operators and built-in functions, which include no noneof operator, round, or trunc functions, but this only shows what V1 contains, not what V2 adds. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The context confirms the V2 docs include the noneof operator, round and trunc functions, date functions with hours, minutes and seconds intervals, and array functions such as sumInArray, maxInArray, minInArray, avgInArray and countInArray. However, it does not describe what was added compared with earlier versions, so the claim that these were newly added cannot be verified from the context. (Judged against the whole Raw Source.)
- **Unsupported Claim (Not Found)** (line 9): The V2 docs replace the custom-function registration API.
  - Article text: "replace the custom-function registration API"
  - `raw/surveyjs/2024-12-30-conditional-logic-and-dynamic-texts-v1.md`: **Not Found**. The retrieval context does not mention V2 docs or any replacement of the custom-function registration API. It is from the V1 branch and shows custom functions being registered via FunctionFactory.Instance.register(name, function), with no indication that this API was replaced in a later version. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-05-18-conditional-logic-and-dynamic-texts-v2.md`: **Not Found**. The retrieval context does not state that the V2 docs replace the custom-function registration API. It only documents the current approach, which uses registerFunction({ name, func }) to register custom functions, and it does not compare this with any earlier or replaced API. (Judged against the whole Raw Source.)

### wiki/surveyjs/react-getting-started.md

- **Unsupported Claim (Not Found)** (line 9): The V1 and V2 guides follow the same steps but disagree on the style sheet to import, on server-side rendering, and on the command that starts the app.
  - Article text: "The V1 and V2 guides follow the same steps but disagree on the style sheet to import, on server-side rendering, and on the command that starts the app."
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Not Found**. The retrieval context covers only the V1 React guide (branch V1, commit 945f22c6). It contains no information about a V2 guide, so the claims that the two guides share the same steps and differ on the style sheet, server-side rendering, and start command cannot be verified. The context does state the V1 style sheet as 'survey-core/defaultV2.min.css' and that Next.js users need 'use client', and it gives 'npm run start' as the start command, but these cannot be compared against a V2 guide that is not in the context. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Not Found**. The retrieval context covers only the V2 branch of the React guide (commit 55430b8edd5d7bac132241aaa77088bfbf821df1) and contains no V1 guide. It cannot confirm or refute that the V1 and V2 guides share steps or differ on the style sheet, SSR, or start command. It does state that the V2 guide imports 'survey-core/survey-core.css', notes that SurveyJS components do not support SSR, and says to run 'npm run dev' to start the app, but these facts alone do not establish any V1 comparison. (Judged against the whole Raw Source.)
- **Unsupported Claim (Not Found)** (line 15): Both guides list quick-start templates for Next.js and Remix.
  - Article text: "Both guides list quick-start templates for Next.js and Remix;"
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Not Found**. The context contains only one guide (the React Form Library get-started tutorial). It does list quick-start templates for Next.js and Remix, but nothing in the context describes a second guide, so the claim that 'both guides' list these templates cannot be verified. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Not Found**. The context lists the SurveyJS + Next.js Quickstart Template and the SurveyJS + Remix Quickstart Template, but it comes from a single document (the React get-started guide). It does not mention a second guide, so the claim that 'both guides' list these templates is not supported. A supported version would be: the React get-started guide lists quick-start templates for Next.js and Remix. (Judged against the whole Raw Source.)
- **Unsupported Claim (Not Found)** (line 15): The V1 guide also lists a SurveyJS + React Quickstart Template, which the V2 guide no longer mentions.
  - Article text: "the V1 guide also lists a SurveyJS + React Quickstart Template, which the V2 guide no longer mentions."
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Not Found**. The context confirms that the V1 guide (Branch: V1) lists the 'SurveyJS + React Quickstart Template'. However, the context contains no information about a V2 guide, so the claim that the V2 guide no longer mentions the template cannot be verified from the retrieval context. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Not Found**. The retrieval context covers only the V2 branch of the guide (commit 55430b8). It says nothing about a V1 guide, so the claim that V1 lists a SurveyJS + React Quickstart Template cannot be verified. The context does show that the V2 guide mentions Next.js and Remix quickstart templates and no React quickstart template, which is consistent with the second part of the claim, but it does not directly support the comparison with V1. (Judged against the whole Raw Source.)
- **Unsupported Claim (Contradicted)** (line 24): The V2 guide imports survey-core/survey-core.css instead of survey-core/defaultV2.min.css.
  - Article text: "The V2 guide (2026-02-12) imports `survey-core/survey-core.css` instead."
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Contradicted**. The retrieval context states that the guide imports 'survey-core/defaultV2.min.css' ("import 'survey-core/defaultV2.min.css';"), not 'survey-core/survey-core.css'. The context does not mention a 'survey-core/survey-core.css' import. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Not Found**. The context confirms that the guide imports 'survey-core/survey-core.css' and states that this style sheet applies the Default theme. However, the context never mentions 'survey-core/defaultV2.min.css' or contrasts it with the imported file, so the 'instead of' comparison is not supported by the retrieval context. (Judged against the whole Raw Source.)
- **Unsupported Claim (Not Found)** (line 39): The V1 guide only requires the 'use client' directive for server-side rendering.
  - Article text: "The V1 guide (2024-08-20) only requires the `'use client'` directive."
  - `raw/surveyjs/2024-08-20-react-form-library-v1.md`: **Not Found**. The context does not say the 'use client' directive is required 'only' for server-side rendering. It says it is needed when using Next.js or another framework that has adopted React Server Components, so the claim's scope is not supported. The context does not mention server-side rendering as the condition for the directive. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2026-02-12-react-form-library-v2.md`: **Not Found**. The retrieval context comes from the V2 branch of the guide and says nothing about a V1 guide. It does say SurveyJS components do not support SSR and that the 'use client' directive is needed when using Next.js or another framework that adopts React Server Components. The claim that V1 requires 'use client' only for server-side rendering cannot be verified from this context. (Judged against the whole Raw Source.)

### wiki/surveyjs/storing-survey-results.md

- **Unsupported Claim (Not Found)** (line 9): The V2 docs no longer offer storage in the SurveyJS Service.
  - Article text: "the V2 docs no longer do."
  - `raw/surveyjs/2024-11-13-store-survey-results-v1.md`: **Not Found**. The retrieval context only covers the V1 branch of the documentation (commit 945f22c6). It states that survey results can be stored in the SurveyJS Service, but it says nothing about V2 docs, so the claim about V2 cannot be verified or contradicted from the context. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2025-03-05-store-survey-results-v2.md`: **Not Found**. The retrieval context does not mention a SurveyJS Service or whether storage in it is offered or removed. It only states that survey results are JSON objects to be stored in your own database, and that the storage method depends on your backend. (Judged against the whole Raw Source.)
- **Unsupported Claim (Not Found)** (line 13): The V2 docs give only your own database as a storage option.
  - Article text: "The V2 docs give only your own database"
  - `raw/surveyjs/2024-11-13-store-survey-results-v1.md`: **Not Found**. The retrieval context is from the V1 branch of the docs, not V2, so it cannot confirm or refute what the V2 docs say. The V1 docs do describe two storage options, your own database and the SurveyJS Service, which does not support the claim that only your own database is offered, but that comparison is with V1 rather than V2. (Judged against the whole Raw Source.)
  - `raw/surveyjs/2025-03-05-store-survey-results-v2.md`: **Not Found**. The context says survey results are JSON objects that you can store in your own database and that how they are stored 'fully depends on your backend,' but it never states that your own database is the only storage option. The word 'only' is not supported by the context, though it is not directly contradicted either. (Judged against the whole Raw Source.)
