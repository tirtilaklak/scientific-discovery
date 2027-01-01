# When three votes favor the other answer

Musa Emin Ozdem · ScienceToStartup · 1 January 2027

**[When two reviewers agree, what would a second pair say?](two-panels/)** Two other people chose the opposite answer on 10 of 221 mathematics comparisons. The question they were asked mattered.

A lab has time to review four of 40 answer pairs. If it sends only the cases where its automated judges disagree, what goes unchecked?

GPT-6.2 Sol and GPT-6.1 Terra each compared the answers twice, once in each order. On **36 of 40 pairs** they picked the same answer all four times. On six of those 36, **all three published human scores favored the other answer**. Checking the four flagged pairs would miss all six.

There is a reason to look closely before changing any grade. In a linear algebra example, the answer that the models picked satisfies all three equations. The answer favored by all three recorded scores fails two. A preference can point a reviewer to a useful case. The calculation still needs to be checked.

This is an exploratory comparison with [NVIDIA’s HelpSteer3-Preference archive](https://huggingface.co/datasets/nvidia/HelpSteer3/tree/f6d145777bcbde96137596340fab89793acd1031/preference). No new human ratings were collected. The Ramsey reports remain a separate question for outside physicists.

**[A second finding concerns how the files were split.](split.md)** Of 245 STEM validation rows, 144 also appear verbatim in training. We show what a lookup can recover and how to separate the records for future training.

## Why require more than one vote?

In the earlier [MT-Bench comparison](../results.md), 11 of 14 opposite human preferences rested on a single vote. We wanted to know whether the same concern would arise on other questions with more recorded judgments. We selected 40 distinct questions with three published scores each, without consulting the scores. No answer text repeats within the 80 answers.

| Selected questions | Pairs | Four matching choices | Same as human preference | Opposite | Flagged |
| --- | ---: | ---: | ---: | ---: | ---: |
| Mathematics | 29 | 27 | 23 | 4 | 2 |
| Physical science | 11 | 9 | 7 | 2 | 2 |
| Total | 40 | 36 | 30 | 6 | 4 |

The three scores for each pair favored the same side. They agreed on strength for 19 pairs. One pair contained two identical annotation records, so there were 119 distinct records for 120 scores. The six opposite cases had 18 distinct annotation records. The archive omits reviewer identities. We cannot count distinct people from these numbers.

[Wang and colleagues](https://arxiv.org/html/2505.11475v1#S2) describe a relevant degree requirement for STEM annotators. They retained the three closest ratings from up to five and excluded cases with large disagreements. That favors consensus. The recorded preference may differ from the choice of the full panel. The model judges also worked without web search, which the source allowed its annotators to use.

## What four checks could find

The screen flags any change across the four automated calls. Suppose the reviewer uses the first presentation of one model as the starting choice. Count every strict preference opposite the published majority. A randomly chosen set of four would contain 0.8 of Sol’s eight opposite choices on average. The screen selected two. For Terra, it selected three against a random expectation of 0.9.

| Judge | First order matched | Reversed order matched | Both matched | Same choice in both orders | Opposites flagged in first order |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sol | 32 | 32 | 31 | 37 | 2 of 8 |
| Terra | 31 | 32 | 31 | 39 | 3 of 9 |

Sol chose one tie across both presentations. Terra chose none. These counts describe where a reviewer could look. They cannot tell us how many grades would change. If the goal is to estimate how often people favor another answer, sample some agreements. If the goal is to catch mathematical errors, first check whatever can be calculated directly.

## What the four math disagreements contain

After comparing the votes, we checked the final quantities in all four math cases. The numbers refer to lines in the decompressed training file. [The script](arithmetic.py) extracts each final value and checks it using exact arithmetic.

| Line | Check | What we found |
| ---: | --- | --- |
| 26690 | Substitute both solutions into the three equations. | The models’ choice leaves zero residuals. The other answer leaves 0, −7 and −6. |
| 27859 | Integrate the constant density over an interval of length three. | Both give 1/3, so each integrates to one. |
| 28064 | Apply the ratio of six used by both answers. | Both give seven. Multiplying by six gives 42. |
| 30253 | Transform the proposed answer back and compare the numerator. | The models’ choice ends at 26/3 for the sine coefficient. The other answer gives nine. Multiplying the coefficient by three must give 26. Nine yields 27. |

There is an inconsistent intermediate factor in the models’ preferred answer on line 30253. The final coefficient passes the check. This distinction matters if the student needs a derivation. The two physical science preferences received no independent correctness judgment here.

## What survives the exclusions?

The six opposites remain whether we use a two-vote majority, count more strict wins, or use the sign of the published aggregate. Dropping any one five-question group leaves four to six opposite choices. Removing the pair with a repeated annotation leaves six opposites among 35 shared choices.

Four selected training records also appear in the validation file. Dropping those records leaves **three opposites among 32 shared choices across 36 questions**. All three concern math. Both physical science opposites fall away. Excluding the repeated annotation as well leaves three opposites among 31 shared choices across 35 questions. These are checks on a selected sample from a public training file. We cannot rule out prior exposure by either judge.

[Plan](plan.md) · [Counts](summary.json) · [Vote quality](votes.json) · [Split analysis](split.md) · [Run the checks](replay.md)

For a separate replication, choose a new set of questions before looking at any ratings. Keep a case with a checkable answer even when the automated judges agree. Record whether each reviewer favors one answer and whether each answer passes the check as two separate judgments. Report the cases where those decisions diverge.

## What did a second presentation add?

A lab could save a second round by checking only first-pass disagreements. In this sample the two judges initially split on three pairs. Reversing the answers flagged one more, [line 29459 in the recorded order](references.json). Both first choices opposed the three retained scores. Sol then chose a tie. Terra kept its choice.

| Screen | Pairs | Sol first choice opposite | Terra first choice opposite | Both opposite |
| --- | ---: | ---: | ---: | ---: |
| Split on first presentation | 3 | 1 | 2 | 0 |
| Flagged only after reversal | 1 | 1 | 1 | 1 |
| Same strict choice all four times | 36 | 6 | 6 | 6 |

The second presentation added 80 pair-level judgments. No same-order repeats were collected, so the design cannot separate order effects from ordinary run variation. In this set it sent one more pair for review. **Six of seven shared first choices opposed to the retained preference still went unflagged.** A reviewer estimating the conflict rate needs to sample agreements too. A conflict is a difference in preference. Checking correctness requires a separate test.

The calculation joins [the four decisions per pair](decisions.json) and [the recorded preference directions](references.json) by the fixed source lines used in [decoding](decode.py). Both orders use the original answer signs. The check verifies the three initial splits, the extra flag and each of the six stable conflicts by line. No names, explanations or new judgments are needed.

Run `python3.11 -IBO decision_check.py` in this folder for the [offline calculation](decision_check.py). This exploratory check uses existing records. OpenAI Codex prepared it for Musa Emin Ozdem with input from GPT-6.2 Sol and GPT-6.1 Terra.

### Calculator correction

A negative sign could disappear when the old calculator read the last integer on line 28064. The revised parser preserves the sign and rejects the tested fractional and arithmetic endings. It is specific to these two answers. A replay against the pinned source still gives seven for both answers. The comparison of preferences does not use that parser.
