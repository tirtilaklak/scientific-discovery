# Which replies could change a ranking?

Use [evaluator.py](evaluator.py) with Python 3.9 or later and a CSV of paired binary grades. It runs offline and reads no model answers. This contribution is separate from [the proposed upstream checksum correction](https://github.com/takuyaisogawa/nv-autonomous-experiments/pull/2).

Choose two distinct models, an effort setting and a fixed set of responses before evaluating a ranking claim. A positive difference favors the model on the right. Include the complete set, even when both graders agree. Check the intended sample design yourself. The script allows unequal group sizes and cannot detect records that never reached the input.

| Required column | Meaning |
| --- | --- |
| case_id | A distinct identifier for every response in the file |
| model | Model identifier, matched exactly |
| effort | Condition to compare within. Use one common value for an unstratified experiment. |
| checkpoint | Shared block label. Both models use the same label for responses to the same experimental state. |
| manual, judge | The two grades for that response. Each must be 0 or 1. |

Other fields are ignored. The review column never overrides either grade. To study a separate adjudication policy, set both entries to each accepted verdict in a new copy of the input. For abstentions, retain both original grades. Document that choice before sharing a result.

~~~sh
python3 evaluator.py data/cases.csv --left gpt-5.4 --right gpt-5.5 --effort high
python3 -O tests/test_evaluator.py
~~~

**Reading the output.** Multiply each integer by the reported rational unit in percentage points. In this example the unit is 1, since there are 100 replies on each side. The two score sheets yield margins of 2 and 4, as does selecting one sheet per checkpoint. Individual adjudication permits every integer from 0 through 6. The six pivotal IDs are the only disputes that can affect the sign for this pair. A tie counts as its own outcome.

**Assumptions.** All matching grades stay fixed. Every permitted grading decision is free to vary independently of decisions on other blocks. Attainable values carry no confidence level or likelihood. A dispute is pivotal when two assignments differing only there give different signs. The evaluator checks whether the other decisions can place the margin within one such change of zero, including either endpoint. It combines distinct integer sums and handles unequal denominators exactly. Large coprime denominators can produce many attainable sums. The program is intended for small finite evaluations.

**Method and credit.** The endpoint calculation applies [Kuboyama, section 3](https://arxiv.org/pdf/2609.18622v1#page=3). The example uses [Isogawa and colleagues’ Ramsey grades](https://github.com/takuyaisogawa/nv-autonomous-experiments/tree/6457379759c93a11527b83b5a5ef9f0ad97775e9). See [the replication invitation](https://github.com/tirtilaklak/scientific-discovery/blob/report-v2.1/README.md#replication-invitation) for what to report.
