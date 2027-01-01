# Do the same answers get the same verdict?

1 January 2027 UTC · Exploratory comparison

The Ramsey experiment needs two independent physicists. A separate question can be answered now. When two judges see the same answers, how often can a human vote change which assistant leads? When two readers agree, how often does another disagree?

I inspected the MT-Bench paper, fields, marginal counts and file hashes before writing this plan. I also inspected the HealthBench meta-evaluation fields and counts. This is a local plan with no public timestamp. No physics grades or enrollment records enter either calculation.

## MT-Bench

Use the first turn as primary. Keep the second turn separate because reviewers could see GPT-4 feedback after disagreement. Restrict to expert aliases and omit authors. Identify a comparison by question, turn and unordered model pair. Check both recorded transcripts by model, exactly, including role and message text. Exclude unmatched comparisons. Count duplicate votes by a single alias on one comparison once if identical and drop that alias on that comparison if they conflict.

For every pair of assistants, give each matched question equal weight. Count a vote for the first model as +1, a vote for the other as −1 and a tie or inconsistent machine call as zero. On each question take the sign of the human vote sum. Keep ties. Compare the automated and human leads. Calculate the smallest number of question replacements that can erase a strict machine lead, and whether replacing *any subset* can do it. Report the possible full human margins when each uncovered question could contribute −1, 0 or +1. Repeat excluding pairs containing GPT-4 and check by omitting one expert alias at a time.

For questions with at least two distinct expert aliases, examine every ordered pair of them. Given that the first agrees with a decisive machine verdict, count the second's ties and reversals separately. Average over ordered pairs within each question and model pair before conditioning. This calculation concerns the listed judgments and imposes no time order.

## HealthBench

Use the official public meta-evaluation rows. Count distinct reviewer aliases, exact answer and criterion duplicates, grade counts and panel sizes. On items with at least three distinct physicians, choose two votes without replacement and hold out a third. Give each eligible item equal weight before conditioning on agreement. Enumerate the exact probabilities of a dissent given two votes for “met”, two votes for “not met”, and either form of agreement. Repeat for three-reader items alone. Compare to pooling ordered triples instead of weighting each item equally. This exercise uses recorded judgments, with no claim of blinding, clinical correctness or transfer to physics. Do not publish answers or individual labels.
