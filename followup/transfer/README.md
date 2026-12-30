# Which 100 summaries should an editor check?

An editor has three expert ratings available for each summary but can afford to consult them for only 100 summaries. One tempting rule is to start with disagreements that bear on the most unsettled comparisons. In this replay the simpler choice, picking disagreements at random, recovered more of the expert panel’s rankings.

This is a transfer test of the [Ramsey grading analysis](../README.md). The editor’s budget is hypothetical. The ratings are real. [Fabbri and colleagues](https://aclanthology.org/2021.tacl-1.24/) released five crowd and three expert ratings per summary in [SummEval](https://github.com/Yale-LILY/SummEval/tree/81b59ad53d63cb6009764240853c91235a44e238#human-annotations). Sixteen systems summarized the same 100 news articles. We used their factual consistency scores for all 1,600 summaries.

## What happened at 100 checks?

We first counted only a 5 out of 5 as a pass. A query reveals the majority vote of the three experts on one summary. A correct lead means the same system leads under the complete expert majority. An incorrect lead includes a strict call when the experts tie. Each row averages over the same 120 system pairs, ten pairs of crowd rating positions and 50 shuffled orders.

| First choice for expert review | Correct leads | Incorrect leads | Still open |
| --- | ---: | ---: | ---: |
| Disagreement affecting the most open comparisons | 4.876 | 2.096 | 113.028 |
| Random disagreement | 7.382 | 2.060 | 110.558 |
| Random summary | 1.832 | 0.374 | 117.794 |

The priority rule lost on correct leads to random disagreements for **all ten crowd pairs** after averaging over the orders. It also produced more incorrect calls than either alternative. A system can be involved in many uncertain rankings while being far from settling any of them. The rule counts overlapping intervals without measuring how easily they can separate.

The ordering of the two disagreement rules changes at the more lenient threshold. Counting both 4 and 5 as passes gave priority 3.870 correct leads against 3.856 for random disagreements. Priority produced 2.236 incorrect calls against 4.070. Random sampling across all summaries made 0.468 correct calls and 0.822 incorrect ones. Priority therefore missed the [decision criterion](plan.md) under both thresholds. These differences describe one fixed archive.

## Why checking disagreements is insufficient

Two crowd ratings set the initial interval. Two passes count as one pass. Two failures contribute zero. A split adds either zero or one. A strict lead requires the first system’s minimum to exceed the second’s maximum. A tie requires two identical point intervals. Everything else remains open.

At the strict threshold the expert majority disagreed with **9,071 of 12,758** paired crowd agreements. Each summary contributes to ten pairs, so these are repeated comparisons. Even replacing every split with the expert vote left **41 incorrect leads out of 120 comparisons** on average. Of these, 10.6 involved expert ties. The remaining 30.4 pointed the other way. For comparison, full review yielded 109 strict leads and 11 ties.

A post hoc check shows where the assumption breaks down. At 5, the experts passed 8,810 of 9,915 paired failures (88.9%) and failed 261 of 2,843 paired passes (9.2%). The experts also passed 88.9% of all 1,600 summaries. Two crowd failures gave an editor little reason to expect the experts to fail the same summary.

For each crowd pair we compared the 16 systems’ expert totals with their starting intervals. At 5, the expert total was above the upper endpoint in **158 of 160** comparisons and inside twice. At 4 or 5, it was above 133 times, inside 17 and below ten. These intervals depend on all agreements holding. They are not confidence intervals.

For this archive, check how often two first readers agree with the expert standard before relying on the bounds. Report the decisions left open and the cost of a wrong call alongside the number settled. These findings do not estimate the error rate of physicists or establish any time saving. The expert panel supplies a reference decision, not a guarantee of factual accuracy.

## Reproduce the comparison

Run from the repository root with Python 3.9 or later. The first command summarizes the released counts and checks their arithmetic. The second tests decision logic using invented labels and verifies the recorded totals. The third uses curl to retrieve the original 5.8 MB annotation file, checks its SHA-256 and reproduces every result row. The fourth checks the post hoc agreement and interval counts from the same source. Neither download writes summaries to disk.

~~~sh
python3 -IBO followup/transfer/replay.py
python3 -IBO followup/transfer/test_replay.py
python3 -IBO followup/transfer/replay.py --online
python3 -IBO followup/transfer/agreements.py
~~~

The [aggregate table](summeval.csv) includes budgets of 26, 100 and 400, the starting state, review of every split, and full review. Outcome columns are sums over the indicated repetitions. Divide each by that number before averaging across crowd pairs. The two tie breakdowns are subsets of their respective totals. Positions describe rating order within a record. They do not identify people.

Each shuffled order begins with records sorted lexicographically by system and article ID. Python’s seeded shuffle uses integers 0 through 49. Priority chooses the earliest split whose system overlaps the largest number of other intervals, then updates after each query. If no split remains it draws from the remaining summaries in shuffled order. The random disagreement policy uses the same order without prioritization. An expert judgment replaces both bounds on a queried summary. Only past answers enter later choices. At 400 both split-first rules have exhausted all splits and checked the same additional agreements.

The [local plan](plan.md) was written before downloading the ratings on 30 December 2026. Its SHA-256 was recorded locally as `202c91af07ae155eb087a17f1ee3d1f8407eaf1cb0ba1d6fd43e277de9995692`. This records the plan used here, without independent proof of timing. No source summaries or individual ratings are redistributed. OpenAI Codex prepared the replay for Musa Emin Ozdem. The original Ramsey grades and the private reader packets are unchanged.
