# Which Ramsey replies need a physicist’s time?

A physicist can judge each reply on its own merits. If the 1,147 agreed grades stand, **10 of 12 leads survive** every way of settling the 53 disputes individually. Seven disputed replies affect the low-effort comparison between GPT-5.5 and GPT-5.4. Six affect the high-effort comparison. The other 40 cannot change which model leads on any of these twelve comparisons under that assumption.

A lab that wants the same grader to assess both models at each checkpoint faces a different choice. Under that rule, 11 leads survive. At the first high-effort checkpoint the four disputed changes cancel when the same grader scores both models. This was the primary rule in [report 2.1](../paper/paper.pdf), chosen after the scores were known.

[Isogawa and colleagues](https://github.com/takuyaisogawa/nv-autonomous-experiments/blob/6457379759c93a11527b83b5a5ef9f0ad97775e9/benchmarks/three-model-comparison-2026-07/ramsey/llm_judge/legacy_comparison/comparison.json) already reported the low-effort reversal. The manual scores gave GPT-5.5 an 11–7 lead. The model judge put it behind 4–7. The table shows what can happen if the lab changes how it settles disputes. Each model made 100 attempts per effort level.

| GPT-5.5 minus GPT-5.4 | Decide each dispute | Choose one grader per checkpoint |
| --- | ---: | ---: |
| Low | −3 to +4 | −3 to +4 |
| Medium | +3 to +8 | +4 to +7 |
| High | 0 to +6 | +2 or +4 |
| Extra high | +4 to +15 | +5, +9, +10 or +14 |

The [coordinator table](coordinator.csv) shows each of the 13 selected disputes alongside both rules. Read one row at a time. A hypothetical pass or fail fixes just that reply under individual review. Under the checkpoint rule it selects the corresponding grader for that entire checkpoint. All other eligible decisions remain open.

**[Case 0088](../review/case0088.md) remains unresolved.** The reader must decide whether the proposed calibration refresh links the frequency gap to a possible error in the earlier calibration. A failure would leave a high-effort lead of 1 to 6 passes under individual review. A pass would allow 0 to 5. A tie still needs five other specific decisions. Neither original grade has changed.

## How much could another set of attempts vary?

[All twelve margins](margins.csv) use B minus A in percentage points. The grading ranges hold replies fixed. The resampling columns instead hold one published scoring procedure fixed and vary the replies. At low effort the manual margin of +4 has a central 95% bootstrap interval of −3 to +11. The judge’s −3 has an interval of −8 to +2.

For each sheet, draw 20 times with replacement within each model, effort and checkpoint cell. Treat draws as independent within and across cells. The calculation treats matching replicate numbers as unrelated. Keep the five checkpoints equally weighted. If a cell has *k* passes, the simulated count has a binomial distribution with 20 trials and probability *k*/20. The script convolves these distributions using integer weights. It adds B passes to A failures and subtracts 100. The first margins reaching 2.5% and 97.5% cumulative probability give the endpoints.

These are pointwise sensitivity intervals under the empirical model. They assume exchangeable attempts within each cell. Shared run effects could make them too narrow. A cell with no observed passes can never produce one in this calculation. The intervals have no guaranteed coverage for future attempts and say nothing about new experiments. They do not account for grading errors or simultaneous comparisons.

## Which agreements could cost a lead?

We flipped each of the 1,147 shared grades separately and let all 53 disputes vary. **101 single changes would remove a guaranteed lead.** All affect GPT-5.6 Sol against GPT-5.5 at low effort. Each would lower the minimum margin from one pass to zero. A tie would then be possible. None of these changes is an observed error.

Seven of the 13 matched agreements belong to those 101. A uniform sample of 13 agreements across the archive would include 1.14 on average. Drawing the same number per selected cell as our packet would include 6.56 on average. The choice of cells explains most of the difference. Each expectation adds the fraction of vulnerable agreements in the eligible pool for each draw. This comparison measures which grades the packet covers. It says nothing about how often a physicist would change them or how long review takes.

Run `python3 -BO followup/control_risk.py` to check every flip and list the seven cases. Keep that output with the coordinator.

[Which 100 summaries should an editor check?](transfer/README.md) tests the review rule on a separate archive of 1,600 news summaries. At the strict threshold, random disagreements recovered more expert rankings than prioritizing the system with the most open comparisons.

## Prepare a masked reading

Run from the repository root with Python 3.9 or later. The first command checks the two CSVs offline. Use `--write` to regenerate them. The remaining commands use the pinned upstream files. Skip the fetch if you already have the verified cache.

```sh
python3 -B followup/verify.py
python3 -B audit.py --cache raw --fetch
python3 -B followup/prepare.py raw --test
python3 -BO followup/test_reviews.py raw
for d in ../A ../B; do
    python3 -B followup/prepare.py raw "$d"
    python3 -B followup/prepare.py raw "$d" --verify
done
```

The draw pairs each of the 13 selected disputes with a distinct agreement in the same model, effort and checkpoint cell. The script takes disputes in case order and chooses the first unused agreement in SHA-256 order of `ramsey-matched-20261230-v1/` followed by the case ID. This reproducible sample covers only the affected cells. For each reader, use a fresh destination to shuffle the 26 reports privately. Only the coordinator should see the case list and key.

1. Check the reflowed equations and file paths against the pinned inputs. Withhold any compromised item. Give readers only `reader/` and ask them to avoid external lookups. The reports are public and wording may identify a source.
2. Have physicists score separately. Record valid alternatives and time even when a grade is uncertain. Freeze each score sheet with its timestamp and digest before releasing `after-grading/`. Freeze source guesses before opening the key. Preserve disagreements and leave uncertain grades open.
3. Report challenges to shared grades separately. Two graders could both miss a sound explanation in a project note. If correcting shared grades changes a lead, expand to a random sample across all cells and withdraw any claim that reviewing disputes suffices. Thirteen matched agreements cannot establish an overall error rate.

## Audit two returns privately

Use the coded packets above. Keep each blank packet intact. Save each reader’s `baseline.txt` and `scores.csv` in a new `returned/` folder beside that reader’s key. Check that each baseline addresses all three prompts. Run the first command before releasing either follow-up form. Add each completed `guesses.csv` to the corresponding `returned/` folder before running the next two commands.

```sh
python3 -B followup/reviews.py scores ../A ../B
python3 -B followup/reviews.py guesses ../A ../B
python3 -B followup/reviews.py audit ../A ../B --cache raw
```

Keep the timestamped hash receipts separately. They detect changes against the saved copies. They cannot establish who graded a report or whether readers worked independently. Inspect reasons and alternative explanations alongside the quoted text. Examine recognition guesses separately.

The audit uses **individual decisions**. Only matching PASS or FAIL decisions fix a dispute in this sensitivity analysis. The first set of margins keeps shared grades fixed. The second allows either grade on each agreement that either reader contested or marked UNSURE. Check `decisions_at_risk` before relying on a lead. A fixed zero is a tie. An interval containing zero and another value stays open. The audit never changes the published ledger or primary checkpoint analysis.

No new expert decisions or timing data are available. To test whether targeting saves time, use a different experiment. Compare targeted and random review at equal time budgets against a separate full expert review. Report unresolved comparisons and disagreements among experts alongside the number of correct decisions.

OpenAI Codex prepared this follow-up. The [original data](../sources.json) are by Takuya Isogawa, Ryotaro Okabe, Nutdech Phadetsuwannukun, Mingda Li and Paola Cappellaro under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The tables derive new comparisons and matches. Local packets omit labels and normalize whitespace.
