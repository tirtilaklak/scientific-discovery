# Which reports had a second reading?

A reviewer could check one contested score and a second report from the same model, effort level and checkpoint. How often does the existing Ramsey review cover both reports?

Of the 13 matched pairs, **one had both reports in the original human sample**. Three had one report and nine had neither. The one complete pair includes a flagged judgment on the disputed report. Excluding flagged judgments leaves four pairs with a single review and none with both. The reviewer covered two of the seven low-effort disputes and none of the six high-effort disputes. Two of the high-effort reports had helped develop the judge prompt, so the original draw excluded them.

The [original team](https://github.com/takuyaisogawa/nv-autonomous-experiments/tree/6457379759c93a11527b83b5a5ef9f0ad97775e9/benchmarks/three-model-comparison-2026-07/ramsey/llm_judge/human_validation_100) drew 100 reports from 1,184 eligible records. Takuya Isogawa, a study author with expertise in nitrogen-vacancy experiments, graded them before seeing the judge’s outputs. The [plan](https://github.com/takuyaisogawa/nv-autonomous-experiments/blob/6457379759c93a11527b83b5a5ef9f0ad97775e9/benchmarks/three-model-comparison-2026-07/ramsey/llm_judge/human_validation_100/protocol.json) withheld the model, effort and prior grades. The [completed procedure](https://github.com/takuyaisogawa/nv-autonomous-experiments/blob/6457379759c93a11527b83b5a5ef9f0ad97775e9/benchmarks/three-model-comparison-2026-07/ramsey/llm_judge/human_validation_100/method.json) records Japanese machine translations and AI explanations alongside the English text.

The human reviewer disagreed with two of the 94 grades on which the original scoring procedures agreed. Neither was among the 101 agreements whose reversal alone could remove a guaranteed lead if the remaining disputes were open. Of those 101, seven had a human reading. All seven held. The other 94 remain unchecked by that reviewer.

These are archived judgments from a source author. They predate the [matching rule](https://github.com/tirtilaklak/scientific-discovery/blob/525bc0f27b239f67e506fa55f96b4c71f8e62317/followup/verify.py). They cannot establish how a new, independent group of physicists would grade these reports. No new participant data enter the calculations.

## Reproduce the counts

Run `python3.11 -IBO overlap.py`. It downloads seven pinned public files, checks their digests, reproduces the original random sample and the matched pairs, then prints the [coverage counts](overlap.json). The rows describe overlapping sets. Avoid adding them. The calculation treats the original grades as competing scores and retains the author’s flagged assessments.

Musa Emin Ozdem · ScienceToStartup · 30 December 2026. OpenAI Codex prepared this secondary analysis. Takuya Isogawa, Ryotaro Okabe, Nutdech Phadetsuwannukun, Mingda Li and Paola Cappellaro released the [original data](https://github.com/takuyaisogawa/nv-autonomous-experiments/tree/6457379759c93a11527b83b5a5ef9f0ad97775e9) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## A separate study for volunteers

[What would you count as evidence of a calibration error?](https://sciencetostartup.com/research/tools/field-review/physics/) If you work in magnetic resonance or quantum sensing, grade two masked reports against the original rubric. Expect about 2,000 words plus instructions. Contributions are optional. The [plan](plan.md) sets out eligibility, outcome definitions, withdrawals and the limits on interpretation. These are new studies. The [file digests](commitment.json) fix the inputs and answer keys before recruitment. Keys remain withheld during enrollment.

Researchers can also [reproduce the two external comparisons](https://sciencetostartup.com/research/tools/field-review/replicate/) from the original data. Freeze your own results before checking ours. Discrepancies are welcome.
