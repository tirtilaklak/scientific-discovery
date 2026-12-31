# How the audit works

A correction can reduce a lead only on a shared pass for the leader or a shared failure for the other system. Targeting samples these grades uniformly without replacement. The alternative samples every agreement in the pair with equal probability. Both count only changes against the leader.

To erase a lead of *m* requires at least *m* adverse changes. For a draw of *n* from *N* grades, calculate the chance of finding at most the observed number of adverse changes if exactly *m* exist. The [calculation](audit.py) sums the hypergeometric probabilities. More adverse changes only lower that chance. Confirm the lead if the probability is at most 5%. Otherwise leave it open. This controls the chance of confirming a false lead under fixed reference grades. It gives no joint guarantee across comparisons or repeated looks.

For zero changes, this chance is the number of ways to place *m* changes outside the sample divided by the number of ways to place them anywhere in the pool. Within the targeted pool, every design that samples the same number of distinct records misses that same fraction on average across placements. At least one placement must be at least that hard to detect. Uniform sampling achieves the average for every placement. This explains the minimum sample sizes for a rule that accepts every clean sample.

The test ignores favorable changes even when the budget covers all agreements. This keeps the test identical at each budget. A full recount can recover a lead that fails this conservative test. The [results](results.csv) include budgets of 26 and 400. The cost columns sum split and extra checks separately across replays.

## Reading the tables

[Votes](votes.csv) count binary triples in first, second and reference order, with 1 for a pass. The omitted position supplies the reference except in the linked comparison, where the FRANK majority replaces it. [Pair margins](pairs.csv) and [Ramsey bounds](ramsey.csv) use left minus right. The plan and extension were saved locally before downloading their respective source files. Their digests in [plans.sha256](plans.sha256) provide no independent evidence of timing.

## Source records

- [Joshua Maynez, Shashi Narayan, Bernd Bohnet and Ryan McDonald](https://aclanthology.org/2020.acl-main.173/) released the [XSum annotations](https://github.com/google-research-datasets/xsum_hallucination_annotations/tree/4abdbb2c807cb93c1df1188a1992d20a55cdcc34) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). A pass means no unsupported span. One missing and ten contradictory reader labels excluded eleven articles. We kept four systems on 489 articles.
- [Artidoro Pagnoni, Vidhisha Balachandran and Yulia Tsvetkov](https://aclanthology.org/2021.naacl-main.383/) released [FRANK](https://github.com/artidoro/frank/tree/80a88fb12cc0bfc17ff6ee2c5ebb0c4f4dd8a5f4) with an [MIT license](https://github.com/artidoro/frank/blob/80a88fb12cc0bfc17ff6ee2c5ebb0c4f4dd8a5f4/LICENSE). A position passes a summary if every sentence has only the no-error label. We used 175 test articles per panel.
- [Takuya Isogawa and colleagues](https://github.com/takuyaisogawa/nv-autonomous-experiments/tree/6457379759c93a11527b83b5a5ef9f0ad97775e9) released the [Ramsey grades](../../NOTICE.md) under CC BY 4.0. We use the [existing ledger](../../data/cases.csv) unchanged.

[Back to the comparison](README.md)
