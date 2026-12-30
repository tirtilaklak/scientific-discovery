# Do agreement and targeted review preserve human rankings?

This local plan concerns two existing datasets. It was written after inspecting study descriptions and file schemas and before computing these comparisons. The sources already discuss grader errors and ranking changes. This is a retrospective transfer test with no public preregistration.

## Matched rankings

Use Thakur and colleagues’ TriviaQA V1 file. Compare GPT-4 with Llama3-70B, the two primary judges in Pall’s A26 analysis. Require exactly one answer from every model on each question, with a human label and both binary grades. Report all exclusions. Keep all solver pairs, even ties.

- Count the two judges’ separate pass totals. Count a shared pass once, a shared failure as zero and a split as either zero or one. Call a lead only if the minimum exceeds the other maximum. Two equal point intervals settle a tie. Report all other cases as open.
- As a second rule, choose one of the judges per question across all nine answers. Sum the smaller and larger pairwise differences per question for the two bounds. Count strict leads, ties and open comparisons separately.
- Replace every split with the human label, then compare with using human labels throughout. The primary criterion is exact agreement with every human pairwise ordering after split review, including ties. Count reversals and changes involving a tie separately. For each model report how often the human label challenges a pair of passes or failures and whether its total falls outside the initial interval.
- Repeat for all pairs among the eleven automated columns used by Pall, including lexical baselines. Use complete questions for each pair without treating a missing label as failure. Report the denominator for every pair and do not select the best pair.

## Check against a second source of human labels

Use Yan and colleagues’ VerifyBench and VerifyBench-Hard separately. Match Pall’s grade archive by question and completion ID and verify the human labels against the original files. Use Math-Verify and xVerify as the primary rule-based and learned checks. Repeat with each paired with the boxed-answer check. Keep missing or unparsed grades separate. Report human challenges to both directions of agreement, overall and for the numeric and expression subset (answer groups A and B). Retain each split separately because Hard selects difficult cases. Skip model rankings on this archive because models need not answer the same questions.

Report negative findings and any deviations. Human judgments supply the comparison standard. A difference alone cannot establish which answer is correct. Neither archive measures scientific discovery or replicates the Ramsey experiment. Counts across grader pairs reuse answers. Do not treat them as independent trials.
