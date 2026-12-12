# Knowledge Base Index

## surveyjs

SurveyJS Form Library: setup, survey results, dynamic texts, expressions and conditional logic, compiled from the V1 and V2 docs.

| Article | Summary | Updated |
|---------|---------|---------|
| [Accessing Survey Results](surveyjs/accessing-survey-results.md) | Reading and changing question values and full results (`data`, `getPlainData()`) | 2026-12-11 |
| [Storing Survey Results](surveyjs/storing-survey-results.md) | Sending results to your server from `onComplete`, cleaning them on NodeJS; V1-only SurveyJS Service | 2026-12-11 |
| [Getting Started with SurveyJS in React](surveyjs/react-getting-started.md) | Installing, styling, modelling and rendering a form in React; V1 vs V2 differences | 2026-12-11 |
| [Dynamic Texts and Calculated Values](surveyjs/dynamic-texts.md) | Placeholders for question values, variables, calculated values and element properties | 2026-12-11 |
| [Expressions](surveyjs/expressions.md) | Operators, built-in and custom functions, expression validation; V1 vs V2 differences | 2026-12-11 |
| [Conditional Visibility and Triggers](surveyjs/conditional-visibility-and-triggers.md) | `visibleIf`/`enableIf`/`requiredIf`, item visibility, and survey triggers | 2026-12-11 |

## earthquakes

How earthquakes work, how they are measured, and what can and cannot be predicted, compiled from U.S. Geological Survey pages.

| Article | Summary | Updated |
|---------|---------|---------|
| [Earthquake Early Warning](earthquakes/earthquake-early-warning.md) | Earthquake early warning detects an earthquake that has already started and alerts people and systems before the shaking reaches them, typically seconds to tens of seconds ahead | 2026-12-12 |
| [Earthquake Magnitude](earthquakes/earthquake-magnitude.md) | Magnitude is the size of an earthquake at its source, so each earthquake has one magnitude, unlike shaking intensity, which varies from place to place | 2026-12-12 |
| [Earthquake Prediction and Forecasting](earthquakes/earthquake-prediction-and-forecasting.md) | No scientist has ever predicted a major earthquake, and the USGS does not expect to know how in the foreseeable future | 2026-12-12 |
| [Earthquake Triggers and Myths](earthquakes/earthquake-triggers-and-myths.md) | Weather, time of day and the planets do not make earthquakes noticeably more or less likely | 2026-12-12 |
| [Foreshocks, Aftershocks and Swarms](earthquakes/foreshocks-aftershocks-and-swarms.md) | Earthquakes often come in sequences | 2026-12-12 |
| [Induced Earthquakes](earthquakes/induced-earthquakes.md) | Human activity can cause earthquakes, mainly by injecting fluid underground | 2026-12-12 |
| [Shaking Intensity](earthquakes/shaking-intensity.md) | Intensity measures how strongly an earthquake shook a particular place, judged by its effects on people, structures and the landscape | 2026-12-12 |
| [What Causes Earthquakes](earthquakes/what-causes-earthquakes.md) | An earthquake is caused by a sudden slip on a fault | 2026-12-12 |

## monetary-policy

The Federal Reserve's interest rate decisions and strategy, compiled from FOMC statements and transcripts of the Chair's press conferences.

| Article | Summary | Updated |
|---------|---------|---------|
| [The December 2024 Rate Cut](monetary-policy/december-2024-rate-cut.md) | On December 18, 2024 the FOMC cut its policy rate by ¼ percentage point, to 4¼-4½ percent, and signaled that further cuts would come more slowly | 2026-12-12 |
| [Federal Funds Rate Decisions](monetary-policy/federal-funds-rate-decisions.md) | The Federal Open Market Committee (FOMC) sets a target range for the federal funds rate | 2026-12-12 |
| [Inflation in 2024](monetary-policy/inflation-in-2024.md) | By late 2024 inflation was far below its peak but still above the Fed's 2 percent goal, and progress had slowed | 2026-12-12 |
| [The Labor Market in 2024](monetary-policy/labor-market-in-2024.md) | The U.S. labor market cooled during 2024 from an overheated state to one the Fed still called solid | 2026-12-12 |
| [Longer-Run Goals and Strategy](monetary-policy/longer-run-goals-and-strategy.md) | The FOMC publishes a statement of its longer-run goals and strategy, first adopted on January 24, 2012 and reviewed each January | 2026-12-12 |
| [The Neutral Rate](monetary-policy/neutral-rate.md) | The neutral rate is the level of the policy rate that neither restrains nor stimulates the economy | 2026-12-12 |
| [The September 2024 Rate Cut](monetary-policy/september-2024-rate-cut.md) | On September 18, 2024 the FOMC lowered its policy rate by ½ percentage point, to 4¾ percent to 5 percent | 2026-12-12 |

## mars-analog

NASA's CHAPEA simulated Mars missions, compiled from NASA articles and podcast transcripts.

| Article | Summary | Updated |
|---------|---------|---------|
| [CHAPEA Mission 2](mars-analog/chapea-mission-2.md) | CHAPEA Mission 2 was NASA's second 378-day simulated Mars mission | 2026-12-12 |
| [The CHAPEA Program](mars-analog/chapea-program.md) | CHAPEA (Crew Health and Performance Exploration Analog) is a series of NASA missions that simulate year-long stays on Mars | 2026-12-12 |
| [Communication Delay](mars-analog/communication-delay.md) | Signals between Earth and Mars take minutes to arrive, so a Mars crew cannot talk with mission control in real time | 2026-12-12 |
| [Life in the Habitat](mars-analog/life-in-the-habitat.md) | The crew of CHAPEA Mission 2 described their days before, during and after a year in a simulated Mars habitat | 2026-12-12 |
| [The Mars Dune Alpha Habitat](mars-analog/mars-dune-alpha-habitat.md) | Mars Dune Alpha is the 3D-printed habitat where CHAPEA crews live | 2026-12-12 |
| [Selecting an Analog Crew](mars-analog/selecting-an-analog-crew.md) | NASA chose the crew for CHAPEA Mission 2 much as it chooses astronauts, with educational and medical requirements and testing at Johnson Space Center | 2026-12-12 |

## python-packaging

Standards for Python packaging, compiled from Python Enhancement Proposals (PEPs).

| Article | Summary | Updated |
|---------|---------|---------|
| [Build System Requirements](python-packaging/build-system-requirements.md) | PEP 518 introduced `pyproject.toml`, a file in which a project lists what must be installed before its build system can run | 2026-12-12 |
| [Declaring Dependencies](python-packaging/declaring-dependencies.md) | Python has several standard places to declare dependencies, each for a different purpose: what a package needs to run, what it needs to build, what its developers need, and what a single script needs | 2026-12-12 |
| [License Metadata](python-packaging/license-metadata.md) | PEP 639 gives Python packages one precise way to state their license: an SPDX license expression, such as `MIT AND (Apache-2.0 OR BSD-2-Clause)`, with the license texts shipped alongside | 2026-12-12 |
| [The Package Index API](python-packaging/package-index-api.md) | Installers such as pip find packages through the "simple" repository API, named after PyPI's base URL, `https://pypi.org/simple/`. PEP 503 documented it as a set of HTML pages | 2026-12-12 |
| [Project Metadata in pyproject.toml](python-packaging/project-metadata.md) | PEP 621 defines the `[project]` table of `pyproject.toml`, where a project records its core metadata, such as its name, version and dependencies, in a form every build back-end understands | 2026-12-12 |
| [The Wheel Format](python-packaging/wheel-format.md) | A wheel is a ZIP archive with the extension `.whl` that holds a Python package almost exactly as it will be installed | 2026-12-12 |
