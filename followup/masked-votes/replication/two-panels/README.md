# When two reviewers agree, what would a second pair say?

Musa Emin Ozdem · ScienceToStartup · 1 January 2027

A lab wants to send disputed answers to specialists. What will it miss if it accepts every agreement?

In the [MultiPref training file](https://huggingface.co/datasets/allenai/multipref/tree/12910233a0238a997ebe425656e9dfed7b0ff031), two general reviewers and two subject-routed reviewers assessed the same pair of answers. We counted agreement only when both people in a group preferred the same answer. A tie never qualifies. This is a comparison between groups of people on existing records.

| Overall preference | Answer pairs | General reviewers agreed | Routed pair agreed with them | Routed pair preferred the other answer | Routed pair split or included a tie |
| --- | ---: | ---: | ---: | ---: | ---: |
| Mathematics and statistics | 536 | 221 | 107 | 10 | 104 |
| Natural sciences | 766 | 340 | 175 | 23 | 142 |

The final three columns partition the general agreements. Across both areas, **33 of 561** general agreements met a strict opposite preference from both subject-routed reviewers. The four ratings for each comparison carry four distinct anonymized reviewer IDs. People can recur across comparisons.

## Does preference mean truthfulness?

MultiPref also asked which answer was more truthful. We checked that question on the *same 33 comparisons*. On 26, neither group reached a strict truthfulness preference. On six, just one group did. On one, both groups agreed on the same answer. On none did the groups strictly oppose each other on truthfulness.

That observation has a limit. Each group often used ties on truthfulness. Across all 536 mathematics comparisons the general reviewers agreed strictly just 84 times on that question. Across all 766 natural sciences comparisons the count was 53. A lack of strict opposition cannot establish that an answer was correct.

## Two sensitivity checks

One prompt may supply more than one comparison. Taking the lexically smallest comparison ID per prompt within each subject leaves 278 mathematics prompts and 384 natural sciences prompts. Of the general agreements, 7 of 113 and 10 of 182, respectively, met a strict opposite preference. This is one deterministic choice, not a random sample.

Start instead with strict agreement among the subject-routed reviewers. The opposite counts stay at 10 and 23, but the denominators change to 216 and 377. Neither screen was deployed. The groups did not perform a timed escalation in this analysis.

[Miranda and colleagues](https://arxiv.org/abs/2410.19133) describe the study. The [data card](https://huggingface.co/datasets/allenai/multipref/blob/12910233a0238a997ebe425656e9dfed7b0ff031/README.md) describes different educational requirements, a qualification test, model-assisted subject routing and sample checks. Routed reviewers are not a gold standard. These observations say nothing directly about the Ramsey reports.

## Check the counts

The [table](sci.csv) includes both screening directions and separate rows restricted to four distinct IDs. Recorded seconds sum the four annotation durations per comparison only when every duration is a positive integer below 24 hours. Do not add overlapping rows or interpret the sums as time saved. The source card identifies ODC-By. We publish aggregates and code only.

Run Python 3.11 from this folder. The original file is about 65 MB. Keep it local.

~~~sh
curl -fLsS https://huggingface.co/datasets/allenai/multipref/resolve/12910233a0238a997ebe425656e9dfed7b0ff031/MultiPref-Train.jsonl -o /tmp/multipref-replay.jsonl
python3.11 -IBO panels.py /tmp/multipref-replay.jsonl | diff -u sci.csv -
python3.11 -IBO joint.py /tmp/multipref-replay.jsonl | diff -u joint.txt -
python3.11 -IBO test_archive.py
~~~

The first calculation counts both dimensions separately. The second identifies the strict overall conflicts and compares the truthfulness votes within those rows. Both verify the source digest. The offline test checks the published margins and small synthetic cases.

This is an exploratory analysis of existing ratings. GPT-6.2 Sol identified the archive. OpenAI Codex prepared the calculations and text. No new volunteers took part in this comparison.
