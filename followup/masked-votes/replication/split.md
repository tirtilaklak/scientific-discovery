# How much of a validation score can a lookup recover?

A lab deciding whether to use a validation file needs to know which examples its training data already contain. We found **144 of 245 STEM validation rows** in the [HelpSteer3 preference training file](https://huggingface.co/datasets/nvidia/HelpSteer3/tree/f6d145777bcbde96137596340fab89793acd1031/preference), including the ratings. We compared the complete bytes of each decompressed line by SHA-256. An independent SQL join on the question and both answers reproduced the single-turn count.

| STEM context | Validation rows | Also in training | Distinct validation records | Distinct records also in training |
| --- | ---: | ---: | ---: | ---: |
| Single turn | 138 | 80 | 135 | 79 |
| Longer | 107 | 64 | 104 | 62 |
| Total | 245 | 144 | 239 | 141 |

This is a property of two specific files at [revision f6d14577](https://huggingface.co/datasets/nvidia/HelpSteer3/blob/f6d145777bcbde96137596340fab89793acd1031/README.md). It does not establish what any model learned, which files a research team used for evaluation or how the overlap arose. We found the repeated questions while checking a separate [comparison of preferences](README.md). We wrote the [lookup plan](overlap-plan.md) after seeing overlap counts and before calculating its score. The wider file comparison and allocation exercise below came later.

## A lookup with no model

Use every single-turn STEM record. Store the first training score for each exact question and ordered pair of answers. On a match, copy that score. Otherwise use the most frequent training score. Compare with using the most frequent training score every time.

| Target | Validation rows | Lookup with fallback | Training mode alone | Lookup and mode on unmatched rows |
| --- | ---: | ---: | ---: | ---: |
| Seven-point rating | 138 | 88 | 25 | 8 of 58 each |
| Preferred side or tie | 138 | 114 | 75 | 34 of 58 each |

The lookup recovered all 80 matched ratings. Without the fallback it would abstain on 58. On the seven-point scale the most frequent training score was −2. When scoring only direction, the most common choice became the second answer. Counting each distinct triple once gives 87 of 135 exact ratings and 113 of 135 directions with the fallback. The corresponding mode counts are 25 and 75. The benefit vanishes on unmatched records.

The training file itself has 2,342 single-turn STEM rows and only 1,535 distinct triples. Of the 40 questions selected for the panel, 11 appear more than once. Their 52 training rows carry one ordered score pattern per question. Each contributes once to the comparison.

## If the model has already trained

Compare the entire conversation before the candidate answers, including message roles, with the conversations in training. This stricter screen removes 146 validation rows, two more than the byte comparison. **99 rows on 96 distinct contexts remain.** Of these, 56 rows cover 54 single-turn contexts and 43 rows cover 42 longer contexts.

That subset may differ in difficulty or subject. Report what you removed, how often prompts repeat and the score on what remains. Changing the split cannot remove earlier exposure. A new set of questions would give a stronger test.

## If training has yet to start

We kept every STEM row and grouped exact conversation matches, even if their answers differed. We preserved validation size separately for each of the seven published scores within single-turn and longer conversations. This fixes 14 counts and preserves the corresponding training counts. Textually different prompts can still ask the same question.

| Rule | Rows changing files | Moved each way | Original validation rows retained | Distinct validation contexts |
| --- | ---: | ---: | ---: | ---: |
| Keep each context on one side with the fewest changes | 156 | 78 | 167 | 169 |
| Also require a different context on every validation row | 304 | 152 | 93 | 245 |

At the minimum of 156 moves, the best possible allocation has 169 validation contexts. Keeping exact copies together can concentrate duplicates in validation. If a reviewer wants 245 different contexts, use the second rule. To compare releases directly, preserve both the earlier assignment and the revised one. The [replay instructions](replay.md) produce a new assignment file locally and leave both source files intact.

### How we checked the minimum

Every retained validation row saves two moves because the original split sizes are fixed. For each type of conversation we first enumerated all placements of groups that contained a validation record and more than one published score. Three such groups occur in the single-turn data and one in longer conversations.

For the remaining groups, the seven scores can be handled separately. A table tracks how many original validation rows can stay at each occupied size. When two choices retain the same number, prefer the one with more distinct contexts. For each score there are enough training-only singletons to fill its entire validation quota. Replacing a training-only group of size two or more with singletons preserves the score counts and cannot reduce either objective. The second rule allows only singletons in validation.

[An independent bound](certificate.py) lets groups made entirely of training rows with several scores break apart. For each score it represents all attainable combinations of retained rows and context counts as bits, then considers the possible placements of mixed-score groups with validation rows. Allowing more placements gives an upper bound on retention. Both actual allocations reach it. The tests also compare small examples with every possible assignment.

[Exact-line counts](full_split.json) · [SQL and lookup](lookup.json) · [Context counts](contexts.json) · [Assignments by group](repair.json) · [Source and credit](replay.md)
