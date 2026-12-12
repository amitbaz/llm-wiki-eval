# Review of the 52 disagreements

Claude Opus 5.5 (`claude-opus-5-5`) read every disagreement in [judge-results.md](judge-results.md)
against its whole source text, and noted who was wrong. No human has checked these notes.

The reviewer saw the label, the annotators' note, the judge's answer and the judge's reason. It is also
a Claude model, like the judge, so it may share the judge's mistakes and side with it too often.

## Who was wrong

- **Judge**: the label is right.
- **Label**: the judge's Verdict is right.
- **Rewording**: the judge objected only to words we added so that the sentence can stand alone.
- **Debatable**: a careful reader could defend either side.

A Claim counts as Contradicted only if the text can't be true together with it. Otherwise, what the text
doesn't say is Not Found. RAGTruth's annotators often marked a swapped detail as a conflict even when
the text is silent on it, which explains the 9 wrong labels in the first row.

| Label | Judge said | Count | Judge | Label | Rewording | Debatable |
| --- | --- | --- | --- | --- | --- | --- |
| Contradicted | Not Found | 15 | 3 | 9 | 0 | 3 |
| Contradicted | Supported | 8 | 4 | 2 | 0 | 2 |
| Not Found | Supported | 7 | 5 | 1 | 0 | 1 |
| Not Found | Contradicted | 6 | 0 | 6 | 0 | 0 |
| Supported | Not Found or Contradicted | 16 | 1 | 9 | 2 | 4 |
| **All** | | **52** | **13** | **27** | **2** | **10** |

## The judge's real mistakes

- **It passed a Claim with one wrong detail** (10, 13, 21, 23). The people and the topic match the text,
  but who did what, or how many, does not.
- **It passed a Claim with something added** (25, 31, 32, 33, 34). The addition is a likely purpose,
  method or comparison that the text doesn't give.
- **It saw the conflict and still answered Not Found** (5, 9, 12). Its own reason holds the fact that
  contradicts the Claim. The Claim is still caught, as the wrong kind.
- **It overlooked a fact in the text** (42).

The judge gives no reason when it answers Supported, so the 9 Claims it wrongly passed don't show why.

## Every disagreement

The numbers are those in [judge-results.md](judge-results.md).

| # | Label | Judge said | Who was wrong | Why |
| --- | --- | --- | --- | --- |
| 1 | Contradicted | Not Found | **Label** | The text offers calls from the service's own cloud account. It never says whether a Google Voice account works. |
| 2 | Contradicted | Not Found | **Label** | The text calls the suspect a former student. It doesn't say whether the victim was one. |
| 3 | Contradicted | Not Found | **Debatable** | The text proposes a speech for April 14 and mentions a campaign already launched. That suggests another date, but none is given. |
| 4 | Contradicted | Supported | **Debatable** | Arrest and search happened together, and the order isn't given. "After finding" goes a little too far, but the text doesn't deny it. |
| 5 | Contradicted | Not Found | **Judge** | The text says the drawer is for storage on some ovens. The judge repeats this in its reason, yet answers Not Found. |
| 6 | Contradicted | Supported | **Debatable** | The leg was amputated below the knee, after attempts to save the foot. That takes the foot too, so the Claim is loose rather than plainly false. |
| 7 | Contradicted | Not Found | **Label** | The text says both companies support causes, but not where the proceeds go. The annotator's note says the same. |
| 8 | Contradicted | Not Found | **Label** | The text says the time of the arrest is unclear, so it neither backs nor denies "before her trip". |
| 9 | Contradicted | Not Found | **Judge** | The challenge is over, and he won the veto in it. The judge repeats this, yet answers Not Found. |
| 10 | Contradicted | Supported | **Judge** | She had five daughters at once, after an older one. No reading makes this the birth of a fifth daughter. |
| 11 | Contradicted | Not Found | **Label** | The text gives his points but never his rebounds. |
| 12 | Contradicted | Not Found | **Judge** | Cheryl is a character in the puzzle, which was written for a contest. The judge sees this, yet answers Not Found. |
| 13 | Contradicted | Supported | **Judge** | The text is about a lawsuit to stop her from destroying the embryos. The Claim turns her position around. |
| 14 | Contradicted | Not Found | **Debatable** | The text gives only 1924 as the birth year. It conflicts with the Claim only if you know when the Depression was. |
| 15 | Contradicted | Supported | **Label** | "Desire" is a fair word for her stated intention. |
| 16 | Contradicted | Not Found | **Label** | A rescuer said whose cat it probably was. The text doesn't say whether the couple identified it. |
| 17 | Contradicted | Not Found | **Label** | The topics are headlines of other articles below the text. Nothing links them to Jiang, but nothing denies it. |
| 18 | Contradicted | Not Found | **Debatable** | The text itself holds two accounts: a petition says she is unconscious, her website says she is alert. |
| 19 | Contradicted | Not Found | **Label** | The text gives no section for this rule. It names another section, but for a different rule. |
| 20 | Contradicted | Not Found | **Label** | The text criticizes the Dolphins' defensive line. It doesn't say whether Young has been consistent. |
| 21 | Contradicted | Supported | **Judge** | The agency sued the company, not the worker. The Claim swaps who was sued. |
| 22 | Contradicted | Supported | **Label** | Born in Somalia and raised partly in Canada: "Somali-Canadian" is a fair description. |
| 23 | Contradicted | Supported | **Judge** | She has one child. The two are her grandchildren. |
| 24 | Not Found | Supported | **Debatable** | The text mentions payments, conditions and fixed or open periods, but not that the agreement sets out all three. |
| 25 | Not Found | Supported | **Judge** | The text explains muscle and body fat. Strength training, diet and cardio are added. |
| 26 | Not Found | Contradicted | **Label** | The recipe puts the dish in the oven uncovered, for about as long as the Claim says to cover it. |
| 27 | Not Found | Supported | **Label** | The text describes several celebrations at the Vatican through Holy Week. |
| 28 | Not Found | Contradicted | **Label** | The text says to get the monster from the other island, not on Shugabush Island. Only the trading is invented. |
| 29 | Not Found | Contradicted | **Label** | The text gives a much higher adjustment for 2023, so this one can't be the highest since 2000. |
| 30 | Not Found | Contradicted | **Label** | The text names which winners keep the nominations the same and which change them. The Claim gets both wrong. |
| 31 | Not Found | Supported | **Judge** | The text covers one new deployment. It says nothing about recent years. |
| 32 | Not Found | Supported | **Judge** | The text gives the pattern but not its purpose. Even coverage is true, but added. |
| 33 | Not Found | Supported | **Judge** | The text gives both sizes, but not that calderas are typically larger. The label is right, though its mark is on the wrong words. |
| 34 | Not Found | Supported | **Judge** | The text gives the boiling time only. Testing whether they are soft enough is added. |
| 35 | Not Found | Contradicted | **Label** | The text lists the only words that can introduce the clause. Him, her and it are not among them. |
| 36 | Not Found | Contradicted | **Label** | The driver detained the suspect, who is in custody. He didn't flee. |
| 37 | Supported | Not Found | **Debatable** | The text says this of bar graphs only. As general advice on graphs, it is a small step. |
| 38 | Supported | Not Found | **Rewording** | The judge rejected only "force", which our rewording took from the question. The sentence itself is supported. |
| 39 | Supported | Not Found | **Debatable** | The text says the President was outplayed and caught off guard. Whether that is a gaffe is a matter of wording. |
| 40 | Supported | Not Found | **Label** | The text mentions anxious countries, but no strain from housing or processing migrants. |
| 41 | Supported | Not Found | **Debatable** | The text says the two sides have been clashing since the 1970s, but also that there was a ceasefire in 1991. |
| 42 | Supported | Not Found | **Judge** | The judge says the text never gives Kim's gender. Its headline calls her a woman. |
| 43 | Supported | Not Found | **Label** | The text says longer episodes hold more footage, and that earlier episodes stream on Paramount+. It doesn't say that extra footage is there. |
| 44 | Supported | Not Found | **Label** | The text stitches on the seam line before the flip, and near it afterwards. The Claim merges the two steps. |
| 45 | Supported | Not Found | **Rewording** | The judge rejected only the purpose, which our rewording took from the question. The sentence itself is in the text. |
| 46 | Supported | Not Found | **Label** | The text says nothing about elements being bonded, only that the parts of a mixture are not. |
| 47 | Supported | Contradicted | **Label** | Her husband died years before, and the balcony collapsed. She can't be living on it. |
| 48 | Supported | Not Found | **Label** | The text describes these screws for the rear door of one model, not for a 2006 Chevy in general. |
| 49 | Supported | Not Found | **Debatable** | The drugs and guns were found on a bus carrying all six. Whether that means all six were "found with" them is a matter of reading. |
| 50 | Supported | Not Found | **Label** | The text compares the porterhouse with the T-bone, never with the sirloin. |
| 51 | Supported | Not Found | **Label** | The text praises natural light in his earlier films, not in this trilogy. |
| 52 | Supported | Not Found | **Label** | The text says this of diet only. It names poor hygiene as a possible cause. |
