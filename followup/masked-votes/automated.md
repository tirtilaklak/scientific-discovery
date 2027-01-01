# Comparing an automated judge with the archived votes

The ten MT-Bench STEM questions have 105 first-turn answer pairs with at least one non-author vote. The two physics questions account for 21 of those pairs. These instructions support a separate [automated comparison](judge-plan.md). They never access the Ramsey volunteer study.

[Results from the completed comparison](results.md) · [Aggregate judgments](judges.json) · [Review scenarios](review.csv)

## How much do the human voters agree?

Of 105 STEM pairs, 58 have just one non-author vote. For the 47 with at least two, 27 received unanimous judgments. Select a pair uniformly from the 47, then select two distinct readers on it. The readers made the same choice 60.99% of the time, counting ties as a choice. The figure describes recorded votes. It does not set an upper limit on agreement with the combined result.

| Question | Pairs with at least two voters | Unanimous | Two voters agree |
|---|---:|---:|---:|
| Quantum superposition | 3 | 2 | 77.78% |
| Orbital motion | 6 | 2 | 36.11% |
| Both physics questions | 9 | 4 | 50.00% |
| All ten STEM questions | 47 | 27 | 60.99% |

The [summary](summary.json) shows the distribution over individual pairs for each question. For example, if two readers choose one answer and one chooses the other, two of six ordered reader pairs agree. That contributes one third to the average. A comparison with one vote contributes nothing to this calculation and stays in the overall human reference.

## How to run the comparison

Use Python 3.11 with PyArrow 20.0.0 and curl. From this folder, the following command creates an entirely new assignment in a fresh directory outside the repository. It downloads only the public MT-Bench files. No model runs automatically.

~~~sh
python3.11 -IBO stem.py /tmp/mt-stem-orders
~~~

The folders `one` and `two` contain ten JSON files each. Use an isolated session for each file. Give each judge the instructions, question and two answers per item exactly as supplied, with the embedded credit. Keep `withhold.json` and all other sessions out of view. Each judge returns a JSON object keyed by the opaque item names with values `A`, `B` or `tie`. Preserve the originals. Put the first judge’s parsed responses in `/tmp/judge-one/one/141.json` through `150.json` and the corresponding files in `/tmp/judge-one/two/`. Give the next judge a separate response directory.

To use one combined physics file per order, run the following commands instead, with fresh directories. The second command reuses the physics item codes and answer order. Use only the two combined physics files and the eight remaining prompts per order. Save the combined results in `physics.json` in place of `141.json` and `142.json`. Include the credit below with each combined physics file.

~~~sh
python3.11 -IBO packet.py /tmp/mt-physics
python3.11 -IBO stem.py /tmp/mt-stem-orders --physics /tmp/mt-physics
~~~

After both orders have complete results, run the scorer separately for each judge.

~~~sh
python3.11 -IBO stem.py /tmp/mt-stem-orders --score /tmp/judge-one
~~~

The scorer checks both orders against the pinned source text and the withheld mapping. It rejects missing or extra JSON files in either response folder. Use one combined physics file or two separate files for that order. Each file must contain exactly the expected item codes. Repeated or invalid votes stop scoring. The first statistic to read is `all.both_match`. A comparison counts only when both presentations agree with the combined human result, including ties. `order_change` includes switches between winners and moves into or out of ties. A strict switch means the judge selected the same displayed position after the answers traded places. Other session differences can also change a judgment.

Report the counts for all prompts and for the two physics prompts, the per-prompt values and how the result changes after removing each prompt. Keep the archived GPT-4 statistic separate. It combines inconsistent calls as ties under the original scoring rule. Record the model versions, dates, retries, protocol deviations and file hashes beside the results. A fresh randomized run will produce different item codes. A local digest checks file consistency and cannot independently authenticate a session.

## Check the completed run

Run the first command offline with Python 3.11 to check the released totals and the exact random-draw comparisons. It also recomputes the ranges for [pairing each answer once](results.md#what-if-each-answer-appears-only-once) from the [aggregate counts](disjoint.json). The next two require PyArrow, both sets of saved judgments and the packets from the original run, which are excluded from the public files. The two response folders under the votes directory must be named `sol` and `terra`. The first reconstruction uses the assignment key. The second uses the actual combined physics packets, matches answer text and never opens the key. A new run with different answers should not be expected to reproduce these counts.

~~~sh
python3.11 -IBO compare.py
python3.11 -IBO compare.py --orders /tmp/mt-stem-orders --votes /tmp/mt-votes
python3.11 -IBO recount.py --orders /tmp/mt-stem-orders --physics /tmp/mt-physics --votes /tmp/mt-votes
~~~

In `disjoint.json`, each row of `pairings` describes ways to pair all six answers to one question. The first entry counts pairs flagged for review. The second counts opposite human winners among the unflagged pairs. The third counts unflagged human ties. The fourth counts opposite winners with only one human voter, a subset of the second entry. The last entry gives the number of ways that outcome occurs. Keep rows with zero flags to repeat the analysis using only agreements. The `opposite_panels` rows count the human votes for each side and for ties across the 14 unflagged opposite winners. These summaries omit the answers and which models produced them. Checking which exact pairings were possible requires the original packets and responses.

Credit to Zheng and colleagues for [MT-Bench](https://arxiv.org/abs/2306.05685v4) and [LMSYS for the data](https://huggingface.co/datasets/lmsys/mt_bench_human_judgments/tree/f7d2896d2cc5d80f8b55c2bbc722613555233c25), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We selected first turns, omitted identifiers and original votes, randomized the answer order and supplied new judging instructions.
