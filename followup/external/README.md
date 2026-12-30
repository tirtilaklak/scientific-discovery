# Can two graders miss a three-way tie?

Human readers gave three models **282 passes each** on the same 390 TriviaQA questions. Two automated judges split on 310 of the 3,510 model–question records. Substituting the human grade on every split still put those three models in a strict order. The difference came entirely from grades the judges agreed on.

| Model | After checking splits | Shared passes humans failed | Shared failures humans passed | All human grades |
| --- | ---: | ---: | ---: | ---: |
| Llama 2 70B Chat | 294 | 13 | 1 | 282 |
| Llama 2 13B Base | 289 | 11 | 4 | 282 |
| Mistral 7B | 287 | 7 | 2 | 282 |

## Which comparisons held?

[Thakur and colleagues](https://arxiv.org/abs/2406.12624v6) released grades for nine models. We used their [V1 file](https://github.com/UMass-Meta-LLM-Eval/llm_eval/blob/7c0bf28e75703cd41c6088bebb64eefcdf348bd4/results/TriviaQA_Judges_w_HumanJudgement_V1.csv) and the two judge columns GPT-4 and Llama3-70B. Five questions had two Llama 2 7B Chat records each and five lacked that model. We dropped all ten questions before comparing any model. The two automatic judges ranked three of the 36 pairs in opposite orders.

The V1 column named `response` ends at the blank answer prompt in all 3,600 rows. We can compare recorded grades, but we cannot read the model answers or independently grade them from this file.

The [Ramsey rules](../../README.md) ask whether a lead survives every permitted choice of grades. Choosing separately for each answer settled 25 comparisons. All matched the human order. Choosing one judge per question across all nine answers settled 26. The extra call put Llama 2 13B Base ahead of Mistral 7B by at least one pass. Human readers tied them.

Human labels challenged 111 of 2,409 shared passes and 22 of 791 shared failures. Checking every split recovered all 33 strict human leads and missed all three ties. Even failing every split would leave both Llama models in the table at 287 or more. To recover their human scores, a reviewer must revisit shared passes.

**The tie depends on which questions count.** In a post hoc check, we kept [all 400 questions for the eight models with complete records](complete.csv). Split review matched 27 of 28 human comparisons. It put Llama 2 70B Chat ahead of Llama 2 13B Base by 301 to 297. Human grades put Base ahead by 290 to 289. The other eight comparisons still require the 390-question panel.

Across [all 55 pairs](results.csv) of automated columns, including lexical checks, split review recovered the complete human ordering for one of 45 pairs on 390 questions. Ten pairs involving Llama-70B had only 265 complete questions. Three recovered that panel’s full ordering. The panels differ and reuse answers.

## A separate check on math grades

We matched [Yan and colleagues’ VerifyBench](https://huggingface.co/datasets/ZJU-REAL/VerifyBench/tree/05017ea8e105ec161dd562108d1f24e000050bac) to [Rajveer Singh Pall’s archived grades](https://github.com/Rajveer-code/leaderboard-orderings/blob/6419a97b7b59ebcc2f752b6c57fb05274ce00b68/results/rebuild/t4_verifybench_verdicts.json.gz). Here human challenges were concentrated among shared failures. Counts below compare Math-Verify with xVerify.

| Sample | Unparsed | Human failures among shared passes | Human passes among shared failures |
| --- | ---: | ---: | ---: |
| VerifyBench, all 2,000 rows | 5 | 6 / 362 | 130 / 951 |
| Numeric answers and expressions, 1,000 rows | 5 | 3 / 294 | 54 / 415 |
| Hard, all 1,000 rows | 0 | 4 / 106 | 56 / 614 |
| Hard, numeric answers and expressions, 340 rows | 0 | 4 / 45 | 15 / 154 |

The ordinary split contains 44 question and completion ID pairs that appear twice. Grades agree within each repeated pair. A follow-up excluding both occurrences leaves 53 human challenges in 654 numeric or expression agreements, compared with 57 in 709 before exclusion. [Hard](https://arxiv.org/abs/2505.15801v4) deliberately selects contentious cases. These are separate counts. The models answered different questions, so we did not rank them.

These archives test how well the rules recover published human judgments. They cannot establish scientific correctness or replicate the physics experiment.

## Reproduce

Run from the repository root with Python 3.11. The first command checks the saved aggregates and the 400-question sensitivity. A [second calculation](independent.py) enumerates attainable margins for all 1,980 planned comparisons. The second downloads four files into memory, verifies SHA-256 digests and rebuilds every aggregate.

~~~sh
python3.11 -B followup/external/check.py
python3.11 -B followup/external/check.py --online
~~~

The [local plan](protocol.md) preceded computation. [Pall’s study](https://github.com/Rajveer-code/leaderboard-orderings/tree/6419a97b7b59ebcc2f752b6c57fb05274ce00b68) informed the judge selection and supplies VerifyBench machine verdicts. This replay uses those verdicts without rerunning the graders. The repeated-ID exclusion was added after inspection.

[Votes](votes.csv) count binary triples in first judge, second judge, human order. A 1 means pass. Missing counts excluded questions for TriviaQA and unparsed rows for VerifyBench. AB covers numeric answers and expressions, ABCD all types. The single suffix excludes repeated IDs. [Margins](margins.csv) count questions by the two judges’ left-minus-right pass differences. In [results](results.csv), correct and reverse count strict leads. Human tie counts a strict call against a tie. Tie and false tie refer to a predicted tie. Open means more than one ordering remains possible.

OpenAI Codex prepared the analysis and code for Musa Emin Ozdem. No independent human review is claimed. Only new aggregates are included. VerifyBench lists MIT, Pall’s [release](https://github.com/Rajveer-code/leaderboard-orderings/blob/6419a97b7b59ebcc2f752b6c57fb05274ce00b68/README.md#data-sources-and-licences) lists Apache 2.0 and the TriviaQA judgment repository states no license.
