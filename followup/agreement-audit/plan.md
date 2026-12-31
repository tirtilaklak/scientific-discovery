# Audit plan · 30 December 2026

A lab wants to publish one strict lead. If the two graders can make the same mistake, which agreements should a third reader check? This local plan precedes downloading the XSum annotations. Earlier Ramsey and SummEval results were known. The plan has no external timestamp.

Use the [XSum faithfulness annotations](https://github.com/google-research-datasets/xsum_hallucination_annotations/tree/4abdbb2c807cb93c1df1188a1992d20a55cdcc34). For each summary, a pass means a reader marked no unsupported span. Keep articles with all machine systems and three complete votes per system. Exclude the human reference. Use each of the three reader positions in turn as the held-out reference. Report every system pair for every rotation, including ties. Positions do not identify individuals. The third vote is a comparison standard, without any claim of greater authority.

Reveal the held-out grade for every split in each pair. Count these checks separately. If one system leads by m passes after those checks, m shared grades would have to change against the leader to erase its lead, even if none changed in its favor. Sample the leader's shared passes and the other system's shared failures uniformly without replacement. Compare with a uniform draw from all agreements for the same two systems. Both tests count adverse changes alone.

For a single fixed draw, accept a lead only if the exact probability of seeing that few or fewer adverse changes under m such changes is at most 5%. Compare the expected numbers of correct and incorrect strict calls at 100 extra checks per pair. Also report 26 and 400, capping each budget at the pool size. Keep a tie after split review open. Compute probabilities over all draws analytically. Compare with taking the order after split review at face value. Prefer targeting at 100 only if it gives more correct calls and no more incorrect calls. Do not combine budgets into a stopping rule.

For Ramsey, leave each dispute open and use the smallest lead under all resolutions. For each strict lead give the fewest random agreement checks that could pass the test with zero adverse changes. Contrast targeted and uniform sampling. Show what seven checks could do for the one-pass margin. Keep this calculation separate from the historical sample and from any new reader study.

Musa Emin Ozdem · Scientific Discovery. OpenAI Codex prepared the plan.
