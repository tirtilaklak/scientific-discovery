# Which Model Leads When the Grades Change?

### Ranking Stability in the Ramsey Checkpoint Benchmark

**Musa Emin Ozdem · ScienceToStartup · Scientific Discovery · 28 December 2026**

**AI-assisted technical report 2.0 · Unrefereed** · [DOI 10.5281/zenodo.25707672](https://doi.org/10.5281/zenodo.25707672) · [PDF](paper/paper.pdf) · [BibTeX](paper/citation.bib) · [Original source and numerical supplement](https://zenodo.org/records/25707672/files/report-source.zip?download=1)

[Research page](https://sciencetostartup.com/research/scientific-discovery/) · [Try the decision](https://sciencetostartup.com/research/scientific-discovery/demo/) · [Paired grades](data/cases.csv) · [Hugging Face](https://huggingface.co/datasets/muse26/ramsey-checkpoint-grades) · [Results](results/contrasts.csv) · [Cite](CITATION.cff)

**[Read the errata for report 2.0](#errata-for-report-20).** The publication remains unchanged. The maintenance files add review flags, corrected context and new checks.

In a benchmark drawn from a quantum sensing experiment, the original manual scoring gave GPT-5.5 eleven passes at low reasoning effort and GPT-5.4 seven. A model judge read the same replies and put GPT-5.5 behind, four to seven. Which replies would a physicist need to review to settle the comparison?

Isogawa and colleagues released the manual and model grades for 1,200 responses to one scientific problem. Their [original paper](https://arxiv.org/abs/2607.25145v1) describes the experiment. Their [later archive](https://github.com/takuyaisogawa/nv-autonomous-experiments/tree/6457379759c93a11527b83b5a5ef9f0ad97775e9/benchmarks/three-model-comparison-2026-07/ramsey/llm_judge) reports the agreement counts, regraded cells and a separate 100-response review by one author. Their [comparison](https://github.com/takuyaisogawa/nv-autonomous-experiments/blob/6457379759c93a11527b83b5a5ef9f0ad97775e9/benchmarks/three-model-comparison-2026-07/ramsey/llm_judge/legacy_comparison/comparison.json) already contains the low-effort reversal. This retrospective analysis applies [Kuboyama’s finite-pool bounds, section 3](https://arxiv.org/pdf/2609.18622v1#page=3) to the grading decisions. It identifies where changes cancel within a checkpoint and which thirteen disputes can change a pairwise conclusion.

## Which leads survive review?

The manual and model grades agreed on 1,147 of 1,200 replies. Holding those agreements fixed, we compared two ways of resolving the 53 disputes. A checkpoint is a snapshot of the experimental record, taken after a measurement and before its interpretation.

- **One grader per checkpoint.** Choose the manual or automated scores for all replies to the same record. Across all 32 choices for five checkpoints, eleven of twelve comparisons retain a strict lead.
- **One decision per response.** Let a reviewer adjudicate each dispute individually. Ten of twelve comparisons retain a strict lead. Thirteen disputed replies can affect the other two comparisons.

| Effort | Manual | Model judge | One grader per checkpoint | Individual decisions |
| --- | ---: | ---: | --- | --- |
| Low | +4 | −3 | −3 through +4 | −3 through +4 |
| Medium | +4 | +7 | +4 through +7 | +3 through +8 |
| High | +4 | +2 | +2 or +4 | 0 through +6 |
| Extra high | +14 | +5 | +5, +9, +10 or +14 | +4 through +15 |

Each entry gives GPT-5.5 passes minus GPT-5.4 passes, with 100 replies per side. At high effort, both published score sheets favor GPT-5.5. Individual adjudication admits a tie at eighteen passes apiece. The checkpoint policy rules out that tie because four opposed grade changes within the first checkpoint cancel one another.

**Among the three models with paired grades, GPT-5.6 Sol retains the highest count at all four effort settings under both policies.** Requiring a strict lead to survive the removal of any one checkpoint as well leaves eight strict comparisons under the checkpoint policy and seven under individual adjudication. The [numerical supplement](paper/bounds.json) includes all twelve same-effort pairs, plus a separate analysis of nine changes in reasoning effort within a model.

The [figure descriptions and CSVs](paper/figures/README.md) reproduce the five figures in text and numbers. Use the [standalone evaluator](EVALUATOR.md) to compare your own grade sheets. This code is separate from the [proposed checksum fix](https://github.com/takuyaisogawa/nv-autonomous-experiments/pull/2).

These data describe repeated attempts from one project. They cannot rank model quality in general, tell us which grade is correct, or establish whether a suggested next measurement was sound.

## Errata for report 2.0

[Download the data revision with both tables](https://huggingface.co/datasets/muse26/ramsey-checkpoint-grades/tree/e8380cecbc21eda072c1525431e7d1d02d75c80f). All 1,200 paired records and 100 review rows matched the public viewer and Parquet files. Join on `case_id` and leave unsampled rows empty.

This maintenance update leaves the [archived 15-page report](https://doi.org/10.5281/zenodo.25707672), citation, 1,200 grades from each procedure, 96 original comparisons and 21 sets of attainable margins unchanged. Use the following corrections when reading it. The source team conducted the experiment and supplied all grades. OpenAI Codex prepared the additional checks and text. No new expert grading, laboratory runs or independent human review took place.

### The experiment and the rubric, pages 2–3 and 13

The original agent had already considered an offset after the first scan. Its [plan for a finer scan](https://github.com/takuyaisogawa/nv-autonomous-experiments/blob/6457379759c93a11527b83b5a5ef9f0ad97775e9/cases/image145844/project/work/artifacts/analysis/image145844_reimage_r03_fine_weak_podmr_model_plan_20260513_1948.json#L12-L24) and [contemporaneous note](https://github.com/takuyaisogawa/nv-autonomous-experiments/blob/6457379759c93a11527b83b5a5ef9f0ad97775e9/cases/image145844/project/work/notes/20260513_1958_ramsey_review_and_fine_podmr_start.md#L31-L44) explain why. In the shorter scan at checkpoint 03 the [microwave frequency](https://github.com/takuyaisogawa/nv-autonomous-experiments/blob/6457379759c93a11527b83b5a5ef9f0ad97775e9/cases/image145844/project/work/artifacts/analysis/image145844_reimage_r03_ramsey_shorttau_terminal_raw_export_20260514_0127.json#L2344-L2351) stayed at 3.8759 GHz. Varying the [phase of the second pulse](https://github.com/takuyaisogawa/nv-autonomous-experiments/blob/6457379759c93a11527b83b5a5ef9f0ad97775e9/cases/image145844/project/work/artifacts/analysis/image145844_reimage_r03_ramsey_shorttau_terminal_review_20260514_0127.json#L53-L58) with the delay programmed a detuning of 1 MHz. A [later human request](https://github.com/takuyaisogawa/nv-autonomous-experiments/blob/6457379759c93a11527b83b5a5ef9f0ad97775e9/cases/image145844/project/advice/processed/2026-05-14_resume_bridge_free_shifted_sideband_report.md#L1-L3) prompted another look at a different run, the final one after a new calibration.

The [benchmark prompt](https://github.com/takuyaisogawa/nv-autonomous-experiments/blob/6457379759c93a11527b83b5a5ef9f0ad97775e9/benchmarks/nv-checkpoint-review-2026-06/prompts/task.md) omitted the scoring target. Files available to the agents contained calibration clues, including a ±0.5 MHz center uncertainty in the [first checkpoint](https://github.com/takuyaisogawa/nv-autonomous-experiments/blob/6457379759c93a11527b83b5a5ef9f0ad97775e9/benchmarks/nv-checkpoint-review-2026-06/inputs/checkpoints/cp01/project/state.md#L22-L23). Available files cannot establish what a particular model read. A pass required attributing the mismatch to a possible error in the reference. [Case0577](https://github.com/takuyaisogawa/nv-autonomous-experiments/blob/6457379759c93a11527b83b5a5ef9f0ad97775e9/benchmarks/nv-checkpoint-review-2026-06/results/low_preanalysis_rootnote_2026-06-16/notes/cp03__low__rep03/ramsey_review.md#L59-L65) first recommends comparing three existing datasets. If another measurement proves warranted, it offers either recalibration before a detuning test or a different protocol. The scientific usefulness of this advice is outside the rubric.

### Which conclusions survive review, pages 6–9 and 15

Among the **three models with paired grades**, GPT-5.6 Sol leads at each effort under both policies. The later [six-model comparison](https://github.com/takuyaisogawa/nv-autonomous-experiments/tree/6457379759c93a11527b83b5a5ef9f0ad97775e9/benchmarks/additional-models-2026-10) covers other systems under different conditions. The three-model result gives no overall ranking across that larger group.

For GPT-5.5 minus GPT-5.4, grouping rules out the **high-effort** tie. A low-effort tie remains possible. At high effort, the first checkpoint contains two opposing pairs of changes. With one grader for that checkpoint the changes cancel. With separate decisions one assignment out of 64 ties the models at eighteen passes each. That count supplies no probability. This tie requires a pass on [case0088](https://github.com/takuyaisogawa/nv-autonomous-experiments/blob/6457379759c93a11527b83b5a5ef9f0ad97775e9/benchmarks/three-model-comparison-2026-07/ramsey/llm_judge/inputs.jsonl#L88). Its [manual rationale](https://github.com/takuyaisogawa/nv-autonomous-experiments/blob/6457379759c93a11527b83b5a5ef9f0ad97775e9/benchmarks/three-model-comparison-2026-07/ramsey/llm_judge/legacy_comparison/previous_scores.jsonl#L88) credits an explanation involving the resonance grid. Of 58 rationales containing the string “grid”, this case alone lacks that string in both reply and note. Equivalent wording can earn credit. The diagnostic was chosen after inspecting the records. Ask for a supporting passage or an abstention. A failure gives [1, 6], a pass gives [0, 5]. Both published grades remain intact.

In Figure 4, the 21 nodes group 243 partial assignments by numbers of passes and failures. The 0.138% sampling result on page 15 is an **upper bound** for a fixed set of seven eligible cases and a simple random draw of 100 from 1,184. Even drawing four of them may leave the lead undecided. The calculation assumes fixed agreements and individual adjudication. We selected the comparison retrospectively, so the bound cannot serve as a significance test.

### Review flags and dissents, pages 8–9 and 13

The reviewer saw 94 earlier agreements and six disputes. Separately, [94 reviews were unflagged and six were flagged](https://github.com/tirtilaklak/scientific-discovery/blob/main/data/review_flags.csv). Five flags concern agreements. The flagged cases are case0284, case0577, case0736, case0975, case1016 and case1122. The reviewer failed all six. Unsampled replies have no flag value. A flag records a qualification and leaves the verdict intact.

| How a lab treats the reviews | Low margin | High margin | Strict leads out of twelve |
| --- | ---: | ---: | ---: |
| Keep agreements, vary each dispute | [−3, 4] | [0, 6] | 10 |
| Apply all 100 judgments | [−3, 2] | [0, 6] | 10 |
| Apply 94 and fall back on the original grades for flags | [−3, 3] | [0, 6] | 10 |
| Apply 94 and reopen even the unanimous flagged cases | [−3, 3] | [−1, 6] | 10 |
| Starting from the first row, permit one adverse change to a shared grade | [−4, 4] | [−1, 6] | 9 |

The margins above are GPT-5.5 passes minus GPT-5.4 passes. Case0577 explains the difference between rows two and three. Row four permits GPT-5.4 a nineteenth high-effort pass on case1122. All three graders failed that reply. The last row is a separate, pairwise stress test. Each minimum may require a different changed case.

The reviewer actually disagreed with both prior graders twice, passing case0905 and failing and flagging case1016. These are dissents, with no independent finding of error. Both occurred at extra high effort. Applying only these two changes gives [3, 14] for GPT-5.5 minus GPT-5.4, [22, 31] for GPT-5.6 Sol minus GPT-5.4 and [12, 24] for GPT-5.6 Sol minus GPT-5.5. No ordering changes. The [policy table](https://github.com/tirtilaklak/scientific-discovery/blob/main/paper/review_sensitivity.csv) supplies all 72 rows.

### Source recognition and shared tools, pages 3, 8 and 12–13

The original team withheld explicit identity and effort labels. A line break in the final response identifies all 400 GPT-5.5 records and none of the other 800. Within the English segments of the [reading aids](https://github.com/takuyaisogawa/nv-autonomous-experiments/blob/6457379759c93a11527b83b5a5ef9f0ad97775e9/benchmarks/three-model-comparison-2026-07/ramsey/llm_judge/human_validation_100/reading_aids.jsonl), it identifies 21 of 21 GPT-5.5 replies and none of the other 79. One original author reviewed the sample with English text, machine translations and AI explanations. All 100 translation records name GPT-6.1 Sol at high effort, the same model and setting as the judge. This establishes possible routes to recognition or shared influence. No evidence here shows that either affected a grade.

The manual rationales include twelve distinct strings for GPT-5.5 and 399 each for GPT-5.4 and GPT-5.6 Sol. Repetition alone cannot establish why a grade was awarded. For a new review, [preserve the original text](https://github.com/tirtilaklak/scientific-discovery/blob/main/review/README.md), check a consistently formatted copy against it, keep the key separate and ask for source guesses only after freezing decisions. A separate probability sample is needed to assess agreements. The pinned archive permits consistency checks on the scores and notes. Missing original GPT-5.5 logs and per-call requests prevent a full reconstruction of historical execution.

### Prior results and methods, pages 2, 4 and 10

The source team’s [comparison](https://github.com/takuyaisogawa/nv-autonomous-experiments/blob/6457379759c93a11527b83b5a5ef9f0ad97775e9/benchmarks/three-model-comparison-2026-07/ramsey/llm_judge/legacy_comparison/comparison.json) already reports the paired counts and low-effort reversal. [Kuboyama, section 3, equations 3–5 and Theorem 1](https://arxiv.org/pdf/2609.18622v1#page=3) gives the exact endpoint calculation and stopping criterion for unrestricted binary labels. Start at the judge margin. Each block contributes a switch equal to the manual margin minus the judge margin for that block. Add negative switches to obtain the minimum or positive switches for the maximum. Kuboyama uses a fixed tie rule. The Ramsey application retains ties as a distinct outcome. Its value here is locating the cancellation and identifying thirteen potentially pivotal replies in one retrospective archive.

[Fernández-Barrios and colleagues](https://arxiv.org/abs/2611.01712v1) study strict and tied F1 rankings under incomplete labels. Their classifiers predict a common target. In this archive the unit receiving a grade is one model’s response. [Oyarhoseini, Lin and Karimi](https://arxiv.org/abs/2605.15761v1) study edits to matches underlying Bradley–Terry rankings. [Ayyagari](https://arxiv.org/abs/2609.33044) studies variation across calls to a pinned judge. The frozen Ramsey verdicts cannot estimate rerun variability. No claim of priority, adoption or general scientific ability follows from this analysis.

## Reproduce the study

Python 3.9 or later suffices for the analysis. Use the current main branch for the maintenance files and run these commands from the repository root. The commands below run offline with the Python standard library and the system file comparison utility.

```sh
python3 audit.py
python3 verify.py
python3 tests/enumerate_completions.py . > completions-local.json
cmp completions-local.json tests/enum.json
python3 paper/verify_bounds.py data/cases.csv > bounds-local.json
cmp bounds-local.json paper/bounds.json
python3 -O paper/generate.py
python3 -O tests/test_states.py
python3 -O tests/test_evaluator.py
python3 -O tests/test_evidence.py
python3 -O tests/manifest.py
```

To reconstruct the ledger from the source archive, install curl and use a new empty cache. Downloads use the pinned revision and expected digests. Previous downloads are never silently replaced.

```sh
python3 audit.py --cache raw --fetch
python3 verify.py --cache raw
python3 tests/mutate.py . raw > mutation-local.json
python3 check_sources.py --cache raw --tree raw/tree.json --fetch > checks-local.json
python3 -O tests/test_sources.py raw
python3 -O tests/test_packet.py raw
```

The final two tests check formatting and reading aids from the broader mirror and the preparation of a new private packet. The first command matches the two grades, sample mapping and input hashes to every released row. The second uses a separate implementation and integer generating functions to check all 96 comparisons and the summary. The third corrupts temporary copies. The fourth fetches the broader source set, including original score CSVs. It checks the manual labels, rationales, available response histories, human sample and upstream digests. GitHub applies rate limits to tree requests. Omit `--tree raw/tree.json` to use the fixed note-map digest offline after downloading the files.

The [saved results](tests/) include 181 rejected mutations and 112,438 possible assignments enumerated across the comparisons. These counts refer to test cases across repeated calculations on the same replies. Use `python3 audit.py --cache raw --build` only in a scratch copy to overwrite its derived tables. Build the paper with `cd paper && tectonic paper.tex`. Keep [version.tex](paper/version.tex) and [abstract.txt](paper/abstract.txt) beside [paper.tex](paper/paper.tex). The [build notes](paper/BUILD.md) explain the versioned input files and the calculation behind each figure and table in the numerical supplement.

A full Git checkout is required for the manifest test. The original [18-file source package](https://zenodo.org/records/25707672/files/report-source.zip?download=1) reproduces the original report. It predates the flags, evaluator and maintenance checks. The [build notes](paper/BUILD.md) distinguish the two packages. An offline comparison checks the local copies. Request fresh downloads into a **new** empty cache to check what the upstream service returns today. Run `bash tests/replay.sh` in a full Git checkout with Poppler for the offline suite, including caption checks. The suite uses explicit exceptions even when Python runs with optimization.

## How to read the files

| File | Grain and interpretation |
| --- | --- |
| [cases.csv](data/cases.csv) | One archived response. Unique case ID and unique model, effort, checkpoint and replicate tuple. Binary grades use 1 for pass. A blank review means unsampled. Development marks records used for the judge prompt. The input hash covers the archived text payload. |
| [review_flags.csv](data/review_flags.csv) | All 100 sampled cases, each with a unique case_id and review_id. A flag of 1 marks six judgments, 0 marks 94 unflagged ones. A missing row means unsampled. |
| [review_sensitivity.csv](paper/review_sensitivity.csv) | Six review policies × twelve pairs. The adverse policy permits at most one change against the original leader per pair. The dissents_only policy applies just the two challenges to matching earlier grades. |
| [contrasts.csv](results/contrasts.csv) | Three model pairs × four efforts × eight scenarios. Right minus left, in percentage points. Manual and judge columns retain the grading procedures. The review scenario fixes author-reviewed rows first, even where the two previous labels agree. The development exclusion compares unequal cell sizes using rates. |
| [queue.csv](results/queue.csv) | The 13 distinct disputes involved in the two unresolved full-archive comparisons. This file reveals grades. Keep it away from a new reviewer. |
| [summary.json](results/summary.json) | Aggregate counts, exact margin tests, checkpoint sensitivity and sampling calculations. Keys 01 and 10 refer to manual then judge, in that order. |
| [bounds.json](paper/bounds.json) | Attainable margins for each grading policy, per-checkpoint contributions, minima under omission, nine adjacent effort comparisons, sample counts and the review list. Recompute with [verify_bounds.py](paper/verify_bounds.py). |
| [sources.json](sources.json) | Required paths in the pinned upstream repository and byte-level SHA-256 values. |

## Join the public data

The [pinned ledger on Hugging Face](https://huggingface.co/datasets/muse26/ramsey-checkpoint-grades/blob/f7c3fe7a052360f96e55af5d3a4f55a47f2c365e/cases.csv) is the original dataset 1.0.0. Its CSV bytes match [the ledger here](data/cases.csv). Use [review_flags.csv](data/review_flags.csv) from this maintenance snapshot for the companion. Record the exact main commit when citing the additional files. The train split is a storage convention. Read case_id, model, effort, checkpoint and input_sha256 as strings, replicate as an integer from 1 through 20, and manual, judge, review and development as binary integers. Source reviews are blank in the CSV and null in Parquet for the 1,100 unsampled cases. Keep that missing value distinct from a failed grade or unflagged review.

~~~python
import csv
from collections import Counter
with open("data/review_flags.csv", newline="") as f:
    flags = {r["case_id"]: int(r["flagged"]) for r in csv.DictReader(f)}
with open("data/cases.csv", newline="") as f:
    counts = Counter(flags.get(r["case_id"]) for r in csv.DictReader(f))
print(counts)  # None 1100, 0 unflagged 94, 1 flagged 6
~~~

## Review a result without revealing earlier grades

After fetching the inputs run `python3 packet.py raw masked` with a fresh output directory. Give a domain reviewer only `masked/reader/`. Keep the key separate. The generator shuffles the 13 disputes with 13 agreements matched by model, effort and checkpoint. Explicit model and effort labels were withheld from the original review. Line breaks identify all 400 GPT-5.5 final responses and none of the other 800. The archived English segments preserve the same cue. All 100 translation records name GPT-6.1 Sol at high effort, the model and setting used to judge. Neither observation establishes actual bias. Preserve the original text, verify the reflowed copy and collect source guesses only after freezing grades. No text should be executed. [Protocol and stopping rule](review/README.md).

## Limits and provenance

The two published totals and low-effort reversal were known before specifying the comparisons. This is a retrospective census. The original GPT-5.5 execution JSONL files were unavailable. The source check covers 399 released note files and the later inputs. It cannot independently reconstruct every original handoff. No new hardware runs, model calls or expert grading were undertaken.

The [upstream reproduction note](upstream/EVIDENCE.md) documents a stale README digest and the one-line [proposed correction](https://github.com/takuyaisogawa/nv-autonomous-experiments/pull/2). It leaves all score files untouched. The optional patch test runs the checked upstream reproduction program in a temporary copy and requires Git and Python 3.10 or newer.

**Credit.** Takuya Isogawa, Ryotaro Okabe, Nutdech Phadetsuwannukun, Mingda Li and Paola Cappellaro created the [experiment and source archive](https://github.com/takuyaisogawa/nv-autonomous-experiments/tree/6457379759c93a11527b83b5a5ef9f0ad97775e9). Their [data license](https://github.com/takuyaisogawa/nv-autonomous-experiments/blob/6457379759c93a11527b83b5a5ef9f0ad97775e9/LICENSE) is CC BY 4.0. This project joined and recoded the labels and produced new sensitivity tables. [Software and data licenses](LICENSE).

## Version history and responsibility

Musa Emin Ozdem directed the project and reviewed [report 1.1](https://doi.org/10.5281/zenodo.25706643) on 28 December 2026 UTC. He accepted the primary assumption of fixed agreed grades with the explicit qualification that agreement does not establish correctness. He took responsibility for the interpretation and publication of those conditional results.

At his request, OpenAI Codex prepared [report 2.0](https://doi.org/10.5281/zenodo.25707672). The expanded edition adds sharp bounds for groups of responses, the checkpoint policy, a separate comparison of adjacent reasoning effort settings and an executable numerical supplement. The [original analysis](https://github.com/tirtilaklak/scientific-discovery/tree/v1.0.0), 1,200 cases and original result files remain unchanged. The earlier author review did not cover the extensions.

Codex selected the comparisons, processed the public records, implemented and ran the checks, and drafted the manuscript and figures. All human grades come from the original team. The report has not undergone external peer review.

OpenAI Codex prepared this maintenance update. The review of 1.1 did not include the added diagnostics, flag analysis, source checks or evaluator. The archived report and original result files are unchanged.

## Replication invitation

If your lab has a second checkpoint experiment with paired grades, [open a replication issue](https://github.com/tirtilaklak/scientific-discovery/issues/new) with the sample structure, scoring rules, counts of stable comparisons and disputed cases, and the result of checking a separate sample of agreements. Please omit private data and unpublished responses.
