# What would a reviewer miss by checking only disagreements?

A lab with a small review budget might ask people to check only the answer pairs on which two automated judges disagree. The risk is that both judges prefer the same answer and a human reader would choose differently. We tested that rule on 105 pairs of answers to ten [MT-Bench STEM questions](https://huggingface.co/datasets/lmsys/mt_bench_human_judgments/tree/f7d2896d2cc5d80f8b55c2bbc722613555233c25).

We asked GPT-6.2 Sol and GPT-6.1 Terra to choose the better answer, then reversed the answers in separate sessions. **On 94 pairs, both judges chose the same answer in both orders.** The archived human votes favored that answer on 68 pairs, favored the other on 14 and tied on 12. A reviewer who checked only the 11 remaining pairs would never see any of those 26 differences.

Neither automated judge chose a tie, although the instructions allowed one. A difference from a human preference does not establish an error. If a lab wants to know how often people would choose differently, it needs to sample agreements too.

**[Check this conclusion on 40 other questions](replication/)**. Each has three retained scores. The [split audit](replication/split.md) also measures how many validation records occur in training.

## What changed when the answers traded places?

The [original test plan](judge-plan.md) counted a match only when a judge agreed with the human result in **both** orders. On each pair, whichever answer received more votes for a win was the human choice. A tie vote added nothing to either side. Equal win counts yielded a tie. Eight of the 14 human ties included votes for opposite answers.

| Judge | First order matched | Reversed order matched | Both matched | Same choice in both orders | Changed choice |
|---|---:|---:|---:|---:|---:|
| Sol | 74 | 73 | 71 | 98 | 7 |
| Terra | 73 | 73 | 71 | 101 | 4 |

Each judge matched the human result on **71 of 105 pairs in both orders**. They matched on the same 68 pairs. Sol alone matched on three, Terra alone on another three. On 31 pairs neither passed this two-order test.

Sol disagreed with the human result in both orders on 29 pairs. In 27 of those, it chose the same answer twice. Terra disagreed in both orders on 30, always choosing the same answer twice. Every change of choice meant a judge selected the same screen position twice. The order of the pairs also changed between sessions, so this test cannot isolate the effect of answer position.

The archived GPT-4 result matched the human result on 75 pairs. The [source study](https://arxiv.org/pdf/2306.05685v4#page=27) counted inconsistent calls as ties. Applying that convention to our runs gives Sol 73 matches and Terra 71. On the 91 pairs where humans chose a winner, each new judge matched in both orders on 71. The models, prompts and conditions differed from the original study.

## What eleven checks would buy

After seeing the separate scores, we [compared ways to select pairs for review](sensitivity.md). Suppose the reviewer could reproduce the archived human result on every selected pair. Start with the first presentation of one judge. Each time it differs from the human result, reviewing that pair would remove one difference. This is a calculation with existing votes. No new human review took place.

| Starting judgment | Differences before review | Differences found by checking all 11 flagged pairs | Expected with 11 random checks | Random draws finding as many or more |
|---|---:|---:|---:|---:|
| Sol | 31 | 5 | 3.25 | 18.84% |
| Terra | 32 | 6 | 3.35 | 7.23% |

The first presentation alone revealed six disagreements between judges. Checking all six would leave 28 differences on the other 99 pairs, whichever judge the lab started with. Reversing the answers flagged five more pairs. Checking those five would find two of the 28. A uniform draw of five from the same 99 would find 1.41 on average, with a 43.76% chance of finding at least two.

**The apparent advantage depends on the questions.** Omitting satellite motion leaves seven flagged pairs. From Terra’s first judgments, those seven checks find two differences against 1.96 expected at random. Omitting machine learning leaves nine flagged pairs. From Sol’s first judgments they find three against 2.81. For each judge, this was the smallest advantage over random selection across the ten omissions.

We added the exact probabilities and omissions after examining the paired results. For each comparison, draw the same number of distinct pairs uniformly without replacement. For *D* differences in *N* pairs and *k* checks, the expected count is *kD/N*. The fraction of draws that catch exactly *j* differences is C(*D*, *j*) × C(*N* − *D*, *k* − *j*) / C(*N*, *k*). The probabilities describe these fixed records. They cannot predict the result on new prompts. The check counts also omit the cost of running two models twice.

## How much support did each human choice have?

The study collected 165 non-author votes from 50 reviewer aliases on these 105 pairs. More than half the pairs had one vote. Where several readers agreed, both judges usually matched them.

| Archived votes | Pairs | Sol matched twice | Terra matched twice | Both judges chose the same answer twice | Those shared choices matched humans |
|---|---:|---:|---:|---:|---:|
| One voter | 58 | 39 | 38 | 53 | 37 |
| Multiple, unanimous | 27 | 24 | 24 | 25 | 23 |
| Multiple, divided | 20 | 8 | 9 | 16 | 8 |
| All pairs | 105 | 71 | 71 | 94 | 68 |

Of the 14 pairs where the archived votes favored the opposite answer, **11 had one voter**. On two more pairs, one reader chose the other answer and the second called a tie. Only one pair had two readers who both preferred the other answer. Among the 25 shared choices with unanimous votes from multiple readers, one went against the readers’ winner and one favored an answer the readers tied.

Across the 47 pairs with at least two voters, two different voters on a uniformly selected pair agreed 60.99% of the time. On these same 47 pairs, the average fraction of individual voters matching Sol was 72.34% in the first order and 70.74% in the second. For Terra it was 70.74% and 72.34%. We first averaged votes within each pair, then averaged across pairs. A model can match the more popular choice while readers disagree among themselves.

## What if each answer appears only once?

The 105 comparisons reuse 60 distinct answers. Across the 94 pairs on which both judges chose the same answer twice, seven of the ten questions had at least one opposite human winner. Including ties brings that count to nine questions.

We added a check after seeing these results. For each question, group its six answers into three pairs, using each answer once. Each selection across the ten questions then has 30 pairs. Assume a reviewer checks any pair where the four automated choices differ. The table shows what remains unseen across **every possible selection**.

| Pairs available for selection | Ways to choose 30 pairs | Missed opposite winners | Missed human ties | All missed differences |
|---|---:|---:|---:|---:|
| All 105 pairs with votes | 4,390,400 | 0 to 8 | 0 to 8 | 1 to 13 |
| Only the 94 pairs with four matching choices | 110,592 | 2 to 8 | 1 to 8 | 4 to 13 |

The first row allows choices that a reviewer would flag. Some selections leave no opposite winner unseen, though all leave at least one difference. The second row limits the selection to pairs the reviewer would leave unchecked. Every selection includes at least two opposite winners based on **one human vote each**. These results depend on which pairs have votes. Using each answer once still leaves shared questions and reviewers.

For each question we counted every way to form three pairs without reusing an answer. We multiplied the ten counts to get the number of selections. For each column we added the smallest counts across questions and then the largest. Different selections can set the limits in different columns, so adding the separate lower or upper bounds can give a wrong total. The [aggregate counts](disjoint.json) let readers [check the ranges offline](automated.md#check-the-completed-run).

## What the physics questions show

| Question | Pairs | Human votes | GPT-4 archive matched | Sol matched twice | Terra matched twice |
|---|---:|---:|---:|---:|---:|
| Superposition | 9 | 13 | 6 | 5 | 5 |
| Satellite motion | 12 | 21 | 8 | 8 | 6 |
| Both questions | 21 | 34 | 14 | 13 | 11 |

On 16 pairs both judges made the same choice in both orders. Eleven matched the human result. On one the human vote went the other way and on four the votes tied. Nine of the 21 pairs had multiple voters. The average chance of agreement between two of them was 50%.

These 21 comparisons reuse answers to just two questions. The original paper describes the voters as mostly graduate students. We cannot establish their individual physics qualifications. This comparison included no [Ramsey reports](../field/README.md).

## How much does each question matter?

| Topic | Pairs | Sol matched twice | Terra matched twice |
|---|---:|---:|---:|
| Superposition | 9 | 5 | 5 |
| Satellite motion | 12 | 8 | 6 |
| Photosynthesis | 10 | 6 | 6 |
| Molecular biology | 7 | 5 | 6 |
| Chemical reaction | 10 | 7 | 7 |
| Heat transfer | 12 | 8 | 7 |
| Bridge design | 12 | 10 | 10 |
| Solar water heating | 10 | 6 | 6 |
| Machine learning | 12 | 10 | 12 |
| Settlement and agriculture | 11 | 6 | 6 |

Giving each pair the same weight yields 67.62% for each judge. Giving each question the same weight yields 67.15% for Sol and 67.75% for Terra. Omitting one question at a time puts Sol between 65.59% and 69.15% and Terra between 63.44% and 69.89%. The [aggregate record](judges.json) includes each question’s votes, ties, changes of choice and agreement with individual readers.

## How we ran and checked the test

Musa Emin Ozdem · ScienceToStartup · 1 January 2027. OpenAI Codex prepared the analysis, code and text.

We used all first-turn STEM comparisons with a non-author vote and an exact match between the two stored transcripts in the human and GPT-4 files. The [source interface](https://arxiv.org/pdf/2306.05685v4#page=23) withheld assistant names. For our automated runs, each judge saw the question, two answers and the same comparison instructions. We withheld model names, previous votes and the mapping between presentations. Randomizing the first answer position independently for each pair and reversing it in the other session preserved the wording. A judge could still recognize an answer from its style or prior exposure.

Each judge received nine sessions per order. The two physics questions shared one session. Each of the other eight questions had its own session. Both judges used Standard service with medium reasoning effort and no tools. All **36 sessions** returned complete responses on the first attempt. That gives 420 decisions on 105 pairs. No session was dropped or retried. Shared model ancestry, repeated questions and reused answers limit what the numbers can tell us beyond this set.

One calculation used the withheld mapping. A [second calculation](recount.py) ignored the mapping, joined the question and both answer texts directly to the archive, and counted the votes again. It checked the draw probabilities by following the possible outcomes of sequential draws. The two calculations agreed. For the later check on answer reuse, one calculation tested groups of three pairs. The other matched one answer at a time until all six had a partner. The released aggregates let readers test the arithmetic. They do not independently verify what each model received or returned.

[Aggregate judgments](judges.json) · [Review comparisons](review.csv) · [Run a new test](automated.md) · [Check the aggregate results](compare.py) · [Original data and license](https://huggingface.co/datasets/lmsys/mt_bench_human_judgments)

Zheng and colleagues released the MT-Bench data under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We selected first turns, reordered answers and aggregated votes. No session transcripts, individual votes or assignment keys are included here.
