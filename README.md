# Which Model Leads When the Grades Change?

### Ranking Stability in the Ramsey Checkpoint Benchmark

**Musa Emin Ozdem · ScienceToStartup · Scientific Discovery · 28 December 2026**

[NIH contributors to the paper](CREDITS.md)

**[Field study for physicists](https://sciencetostartup.com/research/tools/field-review/physics/)** If you work in magnetic resonance or quantum sensing, grade two masked reports against the original rubric. Expect about 2,000 words plus instructions. Adults can take part once if eligible. [Plan](followup/field/plan.md) · [What earlier reviewers checked](followup/field/README.md) · [Independent reproduction](https://sciencetostartup.com/research/tools/field-review/replicate/)

If you have tried a related pilot or seen the answer key, skip the volunteer study. Independent adults may try one field study once, without help. Sharing is optional. The study is unpaid and entries close at the end of 31 January 2027 UTC. Labs can [run the full masked comparison](https://sciencetostartup.com/research/tools/field-review/replicate/#physics-lab) separately.

**[Can two graders agree on a ranking and still reverse a lead?](followup/physics-grades/)** Across 174 physics questions, archived TutorEval human and GPT-4 averages rank four tutors in the same order. Under the stated assumptions, replacing GPT-4 grades with human grades on eight questions could reverse one lead. For eight questions drawn uniformly without replacement, the chance of losing a lead is below 0.086% if the schedules are fixed and every question counts equally. The tables cannot show whether a reversal occurred or whether both graders saw the same answers.

**[What would a reviewer miss by checking only disagreements?](followup/masked-votes/results.md)** On 94 of 105 MT-Bench STEM answer pairs, Sol and Terra chose the same answer in both orders. Archived votes favored the other answer on 14 of those 94 and tied on 12. Eleven of the 14 opposite choices came from a single voter each.

**[What changes with three recorded ratings?](followup/masked-votes/replication/)** We tried 40 new math and physics questions from HelpSteer3. All three retained human scores favored the other answer on six of 36 stable agreements. One preferred answer failed two of three equations. Separately, 144 of the archive’s 245 STEM validation rows appear verbatim in training. [Check the split and the smallest repair](followup/masked-votes/replication/split.md).

**[Can two graders give the same lead and still disagree?](followup/masked-votes/)** GPT-4 and human reviewers both gave GPT-3.5 Turbo 16 more wins than Vicuna on 66 matched MT-Bench questions. Switching to the human judgments on 14 questions can reverse that lead. Only 12 of the 77 trillion possible groups of 14 do so. These assistant preferences come from a separate archive.

**[How many agreed grades should a lab check?](followup/agreement-audit/)** One changed grade could erase the narrowest Ramsey lead. To have a 95% chance of finding a single adverse change in a fixed random sample, check at least 96 of the 101 grades that could hurt the leader.

**[Check a separate sample of 26 Ramsey reports](followup/second-sample/)** Two physicists can examine 13 potentially decisive agreements and 13 controls. The controls match checkpoint and effort, but the models differ. The original volunteer study stays separate. [Record your own calculation before comparing counts](followup/replay/).

**[Try the three-case study](https://sciencetostartup.com/research/tools/review-study/science/)** Which model, if either, is ahead? Adults can volunteer once, before reading the solution. Sharing answers is optional. [Study plan](followup/experiment/protocol.md)

**[Test on an outside dataset](followup/external/README.md)** On 390 matched TriviaQA questions, reviewing every disagreement between two judges still put three models in order, with 294, 289 and 287 passes. Human graders gave each model 282.

**[Try a two-minute decision](https://sciencetostartup.com/research/tools/participate/grades/)** Could the models still tie? This voluntary exercise uses a fictional case. Adults may try it once and keep their answer private.

**AI-assisted technical report 2.1 · Unrefereed** · [DOI 10.5281/zenodo.25724697](https://doi.org/10.5281/zenodo.25724697) · [PDF](paper/paper.pdf) · [BibTeX](paper/citation.bib) · [Source and numerical supplement](https://zenodo.org/records/25724697/files/report-source.zip?download=1)

[Research page](https://sciencetostartup.com/research/scientific-discovery/) · [Try the decision](https://sciencetostartup.com/research/scientific-discovery/demo/) · [Paired grades](data/cases.csv) · [Hugging Face](https://huggingface.co/datasets/muse26/ramsey-checkpoint-grades) · [Results](results/contrasts.csv) · [Cite](CITATION.cff)

In a benchmark drawn from a quantum sensing experiment, the original manual scoring gave GPT-5.5 eleven passes at low reasoning effort and GPT-5.4 seven. A model judge read the same replies and put GPT-5.5 behind, four to seven. Which replies would a physicist need to review to settle the comparison?

Isogawa and colleagues released the manual and model grades for 1,200 responses to one scientific problem. Their [original paper](https://arxiv.org/abs/2607.25145v1) describes the experiment. Their [later archive](https://github.com/takuyaisogawa/nv-autonomous-experiments/tree/6457379759c93a11527b83b5a5ef9f0ad97775e9/benchmarks/three-model-comparison-2026-07/ramsey/llm_judge) reports the agreement counts, regraded cells and a separate 100-response review by one author. Their [comparison](https://github.com/takuyaisogawa/nv-autonomous-experiments/blob/6457379759c93a11527b83b5a5ef9f0ad97775e9/benchmarks/three-model-comparison-2026-07/ramsey/llm_judge/legacy_comparison/comparison.json) already contains the low-effort reversal. This retrospective analysis applies [Kuboyama’s finite-pool bounds, section 3](https://arxiv.org/pdf/2609.18622v1#page=3) to the grading decisions. It identifies where changes cancel within a checkpoint and which thirteen disputes can change a pairwise conclusion.

The original agent considered a possible calibration offset after the first measurement. At checkpoint 03, the microwave frequency stayed at 3.8759 GHz. The team programmed 1 MHz by changing the phase of the second pulse with the delay. Later human advice concerned reanalysis of the final run after a new calibration. The task prompt omitted the grading target. The available files included clues, such as a ±0.5 MHz allowance at the first checkpoint. The source links are on page 3 of [the report](paper/paper.pdf).

**[New analysis · Which checkpoint should the lab settle first?](followup/decision/README.md)** · [Reproduce offline](followup/decision/check.py)

## A masked review packet and uncertainty in the margins

[Follow-up analysis and checks](followup/README.md) · [Companion essay](https://musaeminozdem.com/writing/five-papers-left-to-mark)

[Which 100 summaries should an editor check?](followup/transfer/README.md) tests the review rule on a separate archive of 1,600 news summaries. At the strict threshold, random disagreements recovered more expert rankings than prioritizing the system with the most open comparisons.

OpenAI Codex agents prepared the follow-up for Musa Emin Ozdem. It has not had independent human review. The linked paper records the original contributions.

[Eight studies of agent evaluation](https://sciencetostartup.com/research/agent-evaluation/)

[SWE-CI](https://sciencetostartup.com/research/when-the-pass-count-holds/) · [SREGym](https://sciencetostartup.com/research/sre-incident-diagnosis/) · [RSIBench](https://sciencetostartup.com/research/recursive-self-improvement/) · [Ramsey checkpoints](https://sciencetostartup.com/research/scientific-discovery/) · [WebArena-Pro](https://sciencetostartup.com/research/computer-use/) · [DuplexWorld-Omni](https://sciencetostartup.com/research/multimodal-agents/) · [DivEMT and QE4PE](https://sciencetostartup.com/research/economically-valuable-knowledge-work/) · [MMLU-Pro debate](https://sciencetostartup.com/research/multi-agent-calibration/)

## Which leads survive review?

The manual and model grades agreed on 1,147 of 1,200 replies. Holding those agreements fixed, we compared two ways of resolving the 53 disputes. A checkpoint is a snapshot of the experimental record, taken after a measurement and before its interpretation.

- **Primary analysis. One grader per checkpoint.** Choose the manual or automated scores for all replies to the same record. Across all 32 choices for five checkpoints, eleven of twelve comparisons retain a strict lead.
- **Sensitivity analysis. One decision per response.** Let a reviewer adjudicate each dispute individually. Ten of twelve comparisons retain a strict lead. Thirteen disputed replies can affect the other two comparisons.

| Effort | Manual | Model judge | One grader per checkpoint | Individual decisions |
| --- | ---: | ---: | --- | --- |
| Low | +4 | −3 | −3 through +4 | −3 through +4 |
| Medium | +4 | +7 | +4 through +7 | +3 through +8 |
| High | +4 | +2 | +2 or +4 | 0 through +6 |
| Extra high | +14 | +5 | +5, +9, +10 or +14 | +4 through +15 |

Each entry gives GPT-5.5 passes minus GPT-5.4 passes, with 100 replies per side. At high effort, both published score sheets favor GPT-5.5. A hypothetical tie at eighteen passes each requires a pass on the unresolved [case0088](review/case0088.md) and five other specific decisions. Neither grading procedure reported a tie. The checkpoint policy rules out that tie because four opposed grade changes within the first checkpoint cancel one another.

**Among the three models with paired grades, GPT-5.6 Sol retains the highest count at all four effort settings under both policies.** Requiring a strict lead to survive the removal of any one checkpoint as well leaves eight strict comparisons under the checkpoint policy and seven under individual adjudication. The [numerical supplement](paper/bounds.json) includes all twelve same-effort pairs, plus a separate analysis of nine changes in reasoning effort within a model.

**What the reviewer actually changed.** One of the original authors reviewed 100 responses. Two decisions challenged agreements, both at extra high effort. The reviewer passed case0905 and failed and flagged case1016. These dissents establish neither an error nor a correct answer. Applying all 100 decisions preserves ten strict leads. Separately, allowing one adverse change to a shared grade anywhere leaves nine.

Six of the 100 verdicts carry flags. These mark uncertainty and never change a score on their own. If a lab accepts the other 94 and falls back on the original grades for those six, the low-effort margin is −3 to +3. Applying all 100 narrows it to −3 to +2 because the reviewer failed case0577 and flagged that judgment. Opening **even unanimous flags** permits a high-effort margin of −1, by allowing a pass on case1122 that no grader awarded. In the individual sensitivity analysis the hypothetical high-effort tie requires a pass on case0088. The [two masked AI readings](review/case0088.md) both provisionally favored a failure, but case0088 remains unresolved. Both original grades remain unchanged. [All review policies](paper/review_sensitivity.csv).

The [figure descriptions and CSVs](paper/figures/README.md) reproduce the five figures in text and numbers. Use the [standalone evaluator](EVALUATOR.md) to compare your own grade sheets. This code is separate from the [proposed checksum fix](https://github.com/takuyaisogawa/nv-autonomous-experiments/pull/2).

These data describe repeated attempts from one project. They cannot rank model quality in general, tell us which grade is correct, or establish whether a suggested next measurement was sound.

## Reproduce the study

Python 3.9 or later suffices for the analysis. Run these commands from the repository root. The commands below run offline with the Python standard library and the system file comparison utility.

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

A full Git checkout is required for the manifest test. The [paper source package](https://zenodo.org/records/25724697/files/report-source.zip?download=1) omits repository-only checks. Its [build notes](paper/BUILD.md) list the included commands. An offline comparison checks the local copies. Request fresh downloads into a **new** empty cache to check what the upstream service returns today. Run `bash tests/replay.sh` in a full Git checkout with Poppler for the offline suite, including caption checks. The suite uses explicit exceptions even when Python runs with optimization.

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

[Download both tables at the verified revision](https://huggingface.co/datasets/muse26/ramsey-checkpoint-grades/tree/e8380cecbc21eda072c1525431e7d1d02d75c80f). All 1,200 paired records and 100 review rows match the public viewer and Parquet files. The [pinned ledger on Hugging Face](https://huggingface.co/datasets/muse26/ramsey-checkpoint-grades/blob/f7c3fe7a052360f96e55af5d3a4f55a47f2c365e/cases.csv) is the original dataset 1.0.0. Its CSV bytes match [the ledger here](data/cases.csv). Use [review_flags.csv](data/review_flags.csv) from **report-v2.1** for the companion. The train split is a storage convention. Read case_id, model, effort, checkpoint and input_sha256 as strings, replicate as an integer from 1 through 20, and manual, judge, review and development as binary integers. Source reviews are blank in the CSV and null in Parquet for the 1,100 unsampled cases. Keep that missing value distinct from a failed grade or unflagged review.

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

**Credit.** Takuya Isogawa, Ryotaro Okabe, Nutdech Phadetsuwannukun, Mingda Li and Paola Cappellaro created the [experiment and source archive](https://github.com/takuyaisogawa/nv-autonomous-experiments/tree/6457379759c93a11527b83b5a5ef9f0ad97775e9). Their [data license](https://github.com/takuyaisogawa/nv-autonomous-experiments/blob/6457379759c93a11527b83b5a5ef9f0ad97775e9/LICENSE) is CC BY 4.0. This project joined and recoded the labels and produced new sensitivity tables. [Software and data licenses](NOTICE.md).

## Version history and responsibility

Musa Emin Ozdem directed the project and reviewed [report 1.1](https://doi.org/10.5281/zenodo.25706643) on 28 December 2026 UTC. He accepted the primary assumption of fixed agreed grades with the explicit qualification that agreement does not establish correctness. He took responsibility for the interpretation and publication of those conditional results.

At his request, OpenAI Codex prepared [report 2.0](https://doi.org/10.5281/zenodo.25707672). The expanded edition adds sharp bounds for groups of responses, the checkpoint policy, a separate comparison of adjacent reasoning effort settings and an executable numerical supplement. The [original analysis](https://github.com/tirtilaklak/scientific-discovery/tree/v1.0.0), 1,200 cases and original result files remain unchanged. The earlier author review did not cover the extensions.

Codex selected the comparisons, processed the public records, implemented and ran the checks, and drafted the manuscript and figures. All human grades come from the original team. The report has not undergone external peer review.

Report 2.1 corrects the chronology, credits prior methods, distinguishes dissents from confirmed errors and documents the possibility of recognizing the response source. Codex added the flag analysis, source checks and evaluator. For this edition Musa Emin Ozdem chose the checkpoint rule as primary because it treats both models consistently on the same record. He chose individual decisions as the sensitivity analysis and kept the six flags as uncertainty markers. Two masked AI readings from the same model family provisionally favored failure for case0088. This is not human adjudication. The grade stays unresolved at his direction. He takes responsibility for the interpretation and publication of this edition. All published grades, 96 original comparisons and 21 supports from version 2.0 are unchanged.

[Corrections for readers of the original 2.0 PDF](https://github.com/tirtilaklak/scientific-discovery/tree/verification-v1.1.0#errata-for-report-20)

## Replication invitation

If your lab has a second checkpoint experiment with paired grades, [open a replication issue](https://github.com/tirtilaklak/scientific-discovery/issues/new) with the sample structure, scoring rules, counts of stable comparisons and disputed cases, and the result of checking a separate sample of agreements. Please omit private data and unpublished responses.

[Software license](LICENSE) · [Rights and attribution for other materials](NOTICE.md)

## Source check · 30 December 2026

The archive contains 53 disputes. Across all 32 ways to choose one grader per checkpoint, 11 of 12 comparisons retained their leader. At low effort the GPT-5.5 margin over GPT-5.4 ranged from −3 to +4.

[Original source](https://github.com/takuyaisogawa/nv-autonomous-experiments/blob/6457379759c93a11527b83b5a5ef9f0ad97775e9/benchmarks/three-model-comparison-2026-07/ramsey/llm_judge/legacy_comparison/comparison.json) · [Check the calculation](https://sciencetostartup.com/research/tools/evidence/#scientific-discovery) · [Study plan](https://sciencetostartup.com/research/tools/participate/protocol/)
