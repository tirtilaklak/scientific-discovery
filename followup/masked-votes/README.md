# When both graders give the same lead

On 66 questions, GPT-4 and human reviewers each gave GPT-3.5 Turbo 16 more wins than Vicuna. A lab might assume that reviewing a few answers cannot change who leads. In this case, switching to the human judgments on **13 particular questions can tie the comparison. Fourteen can reverse it.**

That result describes a choice made with both score sheets in hand. Only 12 of the 77,413,632,286,320 possible groups of 14 questions reverse the lead. A lab that selects questions uniformly at random would almost certainly miss those groups.

The answers come from [Zheng and colleagues’ MT-Bench](https://arxiv.org/pdf/2306.05685v4#page=23). Reviewers compared two assistants without seeing model names. The study describes them as mostly graduate students. Their preferences say which answer they favored. They cannot establish whether a physics answer was right. The [Ramsey study](../field/README.md) still needs two outside physicists to read its 26 reports independently.

**[What would a reviewer miss by checking only disagreements?](results.md)** We tested two more judges on 105 STEM answer pairs. Both made the same choice in both orders on 94 pairs. Human votes favored the other answer on 14 of those pairs and tied on 12.

## How the lead changes

Count one point for a GPT-3.5 win, minus one for a Vicuna win and zero for a tie. On each question, the human result favors whichever assistant received more votes for a win. A tie vote gives neither side a point. Equal win counts give a tie, even if people disagreed.

| Change from the automated result to the human result | Questions | Effect on the lead |
|---|---:|---:|
| Falls by two | 3 | −6 |
| Falls by one | 12 | −12 |
| Unchanged | 35 | 0 |
| Rises by one | 14 | +14 |
| Rises by two | 2 | +4 |
| All questions | 66 | 0 |

To reverse the lead with 14 changes, take all three questions that hurt GPT-3.5 most and 11 of the 12 that cost it one point. There are 12 ways to leave one of those questions out. Reviewing every question returns the original lead. A review chosen to target likely disagreements has a different chance of changing the result than a random draw.

## What the other comparisons show

The archive contains six assistants, giving 15 pairs. Each pair has between 48 and 66 first-turn questions with both judgments. Counting only those questions, the machine and human results favored the same assistant for 14 pairs. Switching any subset of questions preserves 12 leads. Among the ten pairs without GPT-4 as a contestant, seven survive every switch.

| First-turn comparison | Questions | GPT-4 margin | Human margin | Possible mixed margin |
|---|---:|---:|---:|---:|
| Claude v1 over GPT-3.5 Turbo | 54 | +6 | 0 | −12 to +18 |
| Claude v1 over Vicuna | 48 | +18 | +11 | 0 to +29 |
| GPT-3.5 Turbo over Vicuna | 66 | +16 | +16 | −2 to +34 |

These are the only three comparisons that can lose their lead. For Claude and GPT-3.5, the human tie itself depends on who votes. Removing one reviewer at a time broke the tie in 26 of 58 checks. Each check drops any question left without a human vote from both totals. The other 14 human leads persisted throughout.

Several questions lack a human judgment for a given pair. Across all 80 questions, eight human leads would hold even if every missing judgment went against them. The bounds allow each missing judgment to favor either assistant or neither. The 15 pairs cover different sets of questions, which limits what one can infer about the overall ordering.

## When a reviewer agrees with the machine

Of 821 matched first-turn comparisons, 370 had at least two human voters. GPT-4 chose a winner on 278 of those. On 248, at least one voter agreed with GPT-4. **In 47 of the 248, another voter preferred the opposite answer.** That count gives a question with many votes more opportunities to show a split.

To compare panels of different sizes, choose one of the 278 comparisons uniformly. Then choose two different human votes on it in random order. Given that the first agrees with GPT-4, the second prefers the other answer **8.42%** of the time and calls a tie **9.26%** of the time. We counted every possible ordered pair. These percentages describe the archive. They do not estimate a grading error rate.

| First-turn sample | Questions | Human votes | Comparisons | GPT-4 matched the human result | Opposite winners |
|---|---:|---:|---:|---:|---:|
| All categories | 80 | 1,343 | 821 | 538 | 69 |
| STEM | 10 | 165 | 105 | 75 | 9 |
| Two physics questions | 2 | 34 | 21 | 14 | 3 |

The last two rows are subsets. The two physics prompts concern quantum superposition and orbital motion. The remaining differences involve a tie on one side. The 21 comparisons reuse the same questions and answers. The archive does not establish that those reviewers were physicists.

## A second check using physicians’ grades

[HealthBench](https://cdn.openai.com/pdf/bd7a39d5-9e9f-47b3-903c-8b847ca650c7/healthbench_paper.pdf#page=16) records whether an answer met a particular criterion. Of 29,511 items with 60,896 physician votes, 1,738 items had at least three distinct reviewer codes. Those items cover just 172 prompts and 687 completions. An answer can appear under several criteria.

Choose an eligible item uniformly, then three different votes on that item without replacement. When the first two agreed, the third disagreed **15.34%** of the time. The rate was 12.01% when both said the criterion was met and 26.45% when both said it was unmet. This ordering is for calculation only. We do not know the sequence in which people voted or whether they saw one another’s judgments.

Restricting the calculation to exactly three voters gave 15.47%. Giving each ordered triple equal weight instead gave 14.72%, since larger panels contribute more triples. Three pairs of identical prompt, completion and criterion texts occurred under different IDs. Each had only two voters per record and none entered the calculation. The archive establishes disagreement among physicians on these items. It does not establish which judgment was right or how a physicist would grade the Ramsey reports.

## Sources and checks

[The LMSYS data](https://huggingface.co/datasets/lmsys/mt_bench_human_judgments/tree/f7d2896d2cc5d80f8b55c2bbc722613555233c25) include 3,355 human votes and 2,400 GPT-4 judgments. We removed 687 votes labeled as authors’ votes. The remaining 2,668 votes came from 58 expert aliases. Every vote matched the machine record on question, turn, assistant pair and exact role and text in both stored conversations, allowing the two answers to change places. The stored transcripts do not verify exactly what appeared on screen. We kept all ties and treated 380 inconsistent machine judgments as ties, following [Table 13](https://arxiv.org/pdf/2306.05685v4#page=27).

The original interface could show GPT-4’s judgment after disagreement. We report the 1,325 second-turn human votes separately because feedback may have affected later choices. All 15 second-turn leads pointed the same way under both grading methods. Thirteen survived every switch. Reviewers, answers and prompts recur across comparisons. The results describe this finite collection.

The [local plan](plan.md) records the main comparisons. We added the exact random-draw probabilities, the [official STEM subset](https://github.com/lm-sys/FastChat/blob/587d5cfa1609a43d192cedb8441cac3c17db105d/fastchat/llm_judge/data/mt_bench/question.jsonl), the two physics questions and a [separate automated test plan](judge-plan.md) as exploratory extensions. No new human opinions enter these results.

Run the first two commands from this directory with Python 3.11 to reproduce the switch bounds, all draw counts and physician calculations from the saved aggregate counts. The tests independently enumerate small cases, ordered reader pairs and physician triples. The last three commands use an isolated environment with PyArrow to rebuild all aggregates from the original files, including the transcript matches and reviewer omissions. They need network access and curl.

~~~sh
python3.11 -IBO analyze.py
python3.11 -IBO test_votes.py
python3.11 -m venv /tmp/masked-votes-env
/tmp/masked-votes-env/bin/python -m pip install pyarrow==20.0.0
/tmp/masked-votes-env/bin/python -IBO analyze.py --online
~~~

[Source hashes](source.py) · [Counts](counts.json) · [Margins](leads.csv) · [Draw counts](draws.json) · [All results](summary.json) · [Implementation](analyze.py) · [Automated test instructions](automated.md)

Each margin in the CSV is left minus right. Empty replacement counts mean no subset can achieve that outcome. The minimum and maximum sum each question’s lower and higher contribution. To count random draws, group the questions by the margin change they cause. Taking *i* of *n* questions in a group contributes exactly C(*n*, *i*) choices. Multiply across groups and sum the counts by total questions and resulting lead. The code checks each total against C(*N*, *k*) for every review size *k*.

Musa Emin Ozdem · ScienceToStartup · 1 January 2027. OpenAI Codex prepared the analysis, code and text. Zheng and colleagues released the [MT-Bench data](https://huggingface.co/datasets/lmsys/mt_bench_human_judgments) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We matched and recoded the judgments and aggregated their votes. OpenAI released the [HealthBench meta-evaluation](https://github.com/openai/simple-evals/blob/652c89d0ca9df547706735883097e9537d40dc47/healthbench_meta_eval.py) under the [MIT license](https://github.com/openai/simple-evals/blob/652c89d0ca9df547706735883097e9537d40dc47/README.md). We publish aggregate counts without answers, individual labels or reviewer codes.
