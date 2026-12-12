# Our own comparison prompt for Comparative Claims, not DeepEval

A Comparative Claim is judged against all linked Raw Sources together. We first did this through the DeepEval hooks of [ADR 0002](0002-deepeval-judge-via-private-hooks.md), with one `truths` entry per Raw Source. On the 12 human-verified Comparative Claims of the sample, judged 5 times each with `claude-haiku-5-5`, three that are true often failed: 0, 2 and 3 of 5 came back Supported. DeepEval's prompt asks whether the context backs a claim up, so the judge would not count "only V1 has this" as support, and it could not tell which part of the Raw Sources a Claim such as "the docs describe this part identically" is about.

So these Claims have a prompt of their own in `judge/comparison.py`. It says that absence from a Raw Source given in full is evidence, and shows the Article passage the Claim came from. On the same test every Claim was Supported 5 of 5 times, but for one whose label calls it ambiguous (4 of 5), and 9 deliberately false Comparative Claims were never Supported. In a full run on the sample, all 28 Claims marked comparative came back Supported. All other Claims are still judged through DeepEval.

The Raw Sources come before the Claim and its passage, so that the provider can cache them for the next Comparative Claim. The measurements above were made with the Claim first.

## Consequences

There are two judges, so a change to what a Verdict means has to be made in both.
