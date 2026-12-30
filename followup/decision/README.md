# Which checkpoint should the lab settle first?

**Musa Emin Ozdem · Scientific Discovery**

A lab choosing the top model at each effort setting can stop now. GPT-5.6 Sol leads at all four settings under every choice of one grader per checkpoint. A lab publishing the full order at each setting should start with **checkpoint 02**. Checkpoint 01 has more disputed replies, but settling it first can never finish the ranking in one step.

This calculation uses the [1,200 paired grades](../../data/cases.csv) from [Isogawa and colleagues](../../sources.json). The lab must have a rule for choosing between the published manual sheet and the model judge on each experimental record. Apply that choice to all 240 replies to the record. Set the criteria before examining which model benefits. A query reveals the lab’s choice. It tells us nothing about how long a physicist needs to make it.

## When to stop

Only GPT-5.5 versus GPT-5.4 at low effort can change order among the [twelve same-effort comparisons](../margins.csv). The manual sheet credits four extra GPT-5.5 replies at checkpoint 02, two at 01 and one at 03. GPT-5.4 always has seven passes. GPT-5.5 starts with four under the judge.

1. If the lab uses the manual grades at 02, GPT-5.5 has at least eight passes and leads.
2. If it uses the judge at 02, check 01. The judge there leaves GPT-5.5 with at most five passes. GPT-5.4 leads.
3. If the lab uses manual grades at 01 after the judge at 02, check 03. Manual grades give a tie at seven. The judge leaves GPT-5.4 ahead by one.

The [original report](https://doi.org/10.5281/zenodo.25724697) identified the reversal. Here we compare orders and allow the next question to depend on earlier answers. We count ties separately. The final row adds an exploratory comparison of every pair of model and effort combinations, regardless of cost.

| Decision | Pairs whose order can change | Best average queries | Most disputes first | Fewest queries sufficient in the worst case |
| --- | ---: | ---: | ---: | ---: |
| Name four leaders | 0 that affect first place | 0 | 0 | 0 |
| Rank models within each effort | 1 of 12 | 1.75 | 2.25 | 3 |
| Rank all 12 configurations together | 5 of 66 | 2.75 | 2.75 | 3 |

Each of the [32 possible assignments](scores.csv) counts once. The averages describe this grid. We have no observed frequencies for the lab’s choices. At each step the search tries every unused checkpoint and adds the costs of both branches. It stops once all remaining assignments give the same answer. The best of 120 fixed orders, with early stopping, matches the adaptive minimum for each decision. [All plans](plans.csv) include chronological order.

The [route table](routes.csv) uses M for manual and J for judge in checkpoint order. The digits in each route show which records to ask about. The last column lists every smallest set that would have sufficed **in hindsight**. A dash means none are needed. At MJJJJ, asking about 02 and 03 would suffice for the same-effort ranking, but the proposed order takes three steps.

Keep this rule separate from a [physicist grading individual replies](../README.md). Individual decisions can also produce a high-effort tie. Neither policy rules out shared errors or predicts results on new experiments.

## Reproduce offline

From the repository root with Python 3.11, run `python3 -B followup/decision/check.py`. The check rescores the ledger and tests the stopping rule against every assignment. It also checks the high-effort counterexample. Run `python3 -B followup/decision/reviews.py` to replace the three derived CSVs.

OpenAI Codex prepared the analysis, code and draft. No independent human review is claimed. The [original grades](../../NOTICE.md) retain their attribution and license.
