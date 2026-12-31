# How many agreed grades should a lab check?

At low effort, GPT-5.6 Sol leads GPT-5.5 by at least one pass on the [Ramsey reports](../README.md) if every shared grade holds. One shared mistake could erase that lead. There are 101 places to look. The graders either passed a Sol reply or failed a GPT-5.5 reply.

If exactly one of those grades would change, a fresh random sample of seven would miss it with probability **94/101**. To bring the chance of missing it down to 5% or less, check at least **96 of the 101**. A random draw from all 186 agreements between the same two systems would require 177 checks. Both figures assume the reader changes no grade against the leader in the sample. They apply to one comparison and one fixed draw.

| Ramsey comparison | Smallest lead | Check grades that could reduce it | Sample all agreements |
| --- | ---: | ---: | ---: |
| Low, Sol over GPT-5.5 | 1 | 96 of 101 | 177 of 186 |
| Low, Sol over GPT-5.4 | 5 | 47 of 105 | 87 of 193 |
| High, Sol over GPT-5.4 | 34 | 10 of 134 | 15 of 193 |

[All twelve comparisons](ramsey.csv) leave each disputed reply free to pass or fail. Two comparisons have no guaranteed lead even before the audit. [Takuya Isogawa](../field/README.md), an author of the original study, checked seven of the 101 and agreed on all seven. One of the 101 was ineligible for his draw. The proposed draw makes all 101 eligible. No new physicist graded these reports.

## Two groups rated the same summaries

We matched all 700 XSum test summaries in [FRANK](https://aclanthology.org/2021.naacl-main.383/) to the [earlier archive](https://aclanthology.org/2020.acl-main.173/) by article ID, system and exact text. After excluding incomplete articles, 684 summaries of 171 articles remained. In this exploratory comparison, two earlier votes set the initial grades. On every split we substituted the majority of three FRANK votes.

Across six system pairs and three choices of the first two votes, **eight leads agreed with the full FRANK order and eight went the other way**. Two comparisons ended in ties after split review. For example, with the first two positions, PtGen led TConvS2S by six passes after six split checks. The new panel challenged 22 shared grades against PtGen and 12 in its favor. That put TConvS2S ahead by four. The studies used different instructions. A changed grade can reflect the rubric.

## What 100 extra checks bought

We also held out one vote at a time within each archive. A lead counts as correct if the same system leads on the held-out votes. After resolving all splits, we tested each lead by sampling the agreements that could hurt it or sampling from all agreements. Both rules [limit the chance of confirming a false lead](method.md) to 5% for a single comparison. The table gives expected counts over all possible draws. Each pair gets up to 100 additional checks. A tie after split review stays open. Comparisons reuse summaries, so they are dependent.

| Panel | Comparisons | Correct / wrong after splits | Correct / wrong with targeted checks | Correct / wrong sampling all agreements |
| --- | ---: | ---: | ---: | ---: |
| Maynez XSum | 18 | 17 / 1 | 4.547 / 0 | 0 / 0 |
| FRANK XSum | 18 | 14 / 4 | 1.404 / 0.000209 | 0.728 / 0 |
| FRANK CNN/Daily Mail | 30 | 27 / 0 | 19.213 / 0 | 18.348 / 0 |

Targeting met the [criterion](plan.md) on two panels. It confirmed more correct leads without increasing incorrect calls. On FRANK XSum it introduced a small chance of confirming the wrong order for PtGen and TConvS2S. On the linked comparison above, neither rule confirmed even 0.003 correct leads in expectation. When changes in both directions nearly cancel, checking only how many hurt the leader can leave a sound lead unconfirmed.

We checked the three vote positions for all 1,956 usable Maynez summaries. Whenever readers differed, passes came first. The middle position therefore always matched the majority. We kept the original analysis and [added FRANK](extension.md) after spotting this pattern. The same ordering held on 625 of 700 FRANK XSum summaries and 632 of 875 CNN/Daily Mail summaries. Positions identify slots in a record. These crowd judgments cannot establish how physicists would grade the Ramsey reports or how long review would take.

## Reproduce

Run from the repository root with Python 3.11. The first two commands need no network. The last downloads both annotation files into memory, verifies their digests and recomputes every table. Add `--write` to regenerate the tables.

~~~sh
python3.11 -IBO followup/agreement-audit/audit.py
python3.11 -IBO followup/agreement-audit/test_audit.py
python3.11 -IBO followup/agreement-audit/audit.py --online
~~~

[Method and sources](method.md) · [Ramsey](ramsey.csv) · [Votes](votes.csv) · [Pair margins](pairs.csv) · [Results by budget](results.csv)

Musa Emin Ozdem · Scientific Discovery · 30 December 2026. OpenAI Codex prepared the analysis, code and draft. Only derived counts and comparisons are included.
