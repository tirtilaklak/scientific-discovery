# Which Model Leads When the Grades Change?

**Musa Emin Ozdem · ScienceToStartup · Scientific Discovery · 28 December 2026**

**AI-assisted technical report 1.1 · Unrefereed** · [DOI 10.5281/zenodo.25706643](https://doi.org/10.5281/zenodo.25706643) · [PDF](paper/paper.pdf) · [BibTeX](paper/citation.bib)

[Research page](https://sciencetostartup.com/research/scientific-discovery/) · [Try the decision](https://sciencetostartup.com/research/scientific-discovery/demo/) · [Paired grades](data/cases.csv) · [Hugging Face](https://huggingface.co/datasets/muse26/ramsey-checkpoint-grades) · [Results](results/contrasts.csv) · [Cite](CITATION.cff)

A model earns eleven passes. Its competitor earns seven. A later judge reads the same reports and puts the first model behind, four to seven. What would a physicist need to read to check the order?

Isogawa and colleagues released the manual and model grades for 1,200 responses to one scientific problem. Their [original paper](https://arxiv.org/abs/2607.25145v1) describes the experiment. Their [later archive](https://github.com/takuyaisogawa/nv-autonomous-experiments/tree/6457379759c93a11527b83b5a5ef9f0ad97775e9/benchmarks/three-model-comparison-2026-07/ramsey/llm_judge) reports the agreement counts, regraded cells and a separate 100-response review by one author. This secondary analysis identifies which comparisons those disagreements can change.

## Which leads survive review?

Hold each agreement fixed and let a disputed response earn either grade. For each model the lowest possible count is the number of shared passes. The highest is that number plus every disputed verdict. Subtract the competitor's maximum from the model's minimum to check a strict lead. One hundred responses per side makes a pass worth one percentage point here.

| Effort | GPT-5.5 minus GPT-5.4, manual | Later judge | Possible difference in passes |
| --- | ---: | ---: | ---: |
| Low | +4 | −3 | −3 to +4 |
| Medium | +4 | +7 | +3 to +8 |
| High | +4 | +2 | 0 to +6 |
| Extra high | +14 | +5 | +4 to +15 |

**With agreed grades held fixed, GPT-5.6 Sol remains ahead of both models at all four settings.** Ten of twelve comparisons guarantee a strict lead. Seven do so even after removing any one checkpoint.

Agreement can hide a shared mistake. In the original team's separate review of 100 responses, the reviewer disagreed with both earlier grades twice. If one agreed grade can also change against the leader, nine of the twelve comparisons still guarantee a strict lead in the full archive.

These data describe repeated attempts from one project. They cannot rank model quality in general, tell us which grade is correct, or establish whether a suggested next measurement was sound.

## Reproduce the study

Python 3.9 or later suffices for the analysis. Run these commands from the repository root. The first three are offline and use only the Python standard library.

```sh
python3 audit.py
python3 verify.py
python3 tests/enumerate_completions.py . > completions-local.json
```

To reconstruct the ledger from the source archive, install curl and use a new empty cache. Downloads use the pinned revision and expected digests. Previous downloads are never silently replaced.

```sh
python3 audit.py --cache raw --fetch
python3 verify.py --cache raw
python3 tests/mutate.py . raw > mutation-local.json
python3 check_sources.py --cache raw --tree raw/tree.json --fetch > checks-local.json
```

The first command matches the two grades, sample mapping and input hashes to every released row. The second uses a separate implementation and integer generating functions to check all 96 comparisons and the summary. The third corrupts temporary copies. The fourth fetches the broader source set, including original score CSVs. It checks the manual labels, rationales, available response histories, human sample and upstream digests. GitHub applies rate limits to tree requests. Omit `--tree raw/tree.json` to use the fixed note-map digest offline after downloading the files.

The [saved results](tests/) include 181 rejected mutations and 112,438 possible assignments enumerated across the comparisons. These are test cases. They are neither additional model runs nor a probability distribution. Use `python3 audit.py --cache raw --build` only in a scratch copy to overwrite its derived tables. Build the paper with `cd paper && tectonic paper.tex`. The [LaTeX source](paper/paper.tex) includes [abstract.txt](paper/abstract.txt).

## How to read the files

| File | Grain and interpretation |
| --- | --- |
| [cases.csv](data/cases.csv) | One archived response. Unique case ID and unique model, effort, checkpoint and replicate tuple. Binary grades use 1 for pass. A blank review means unsampled. Development marks records used for the judge prompt. The input hash covers the archived text payload. |
| [contrasts.csv](results/contrasts.csv) | Three model pairs × four efforts × eight scenarios. Right minus left, in percentage points. Manual and judge columns retain the grading procedures. The review scenario fixes author-reviewed rows first, even where the two previous labels agree. The development exclusion compares unequal cell sizes using rates. |
| [queue.csv](results/queue.csv) | The 13 distinct disputes involved in the two unresolved full-archive comparisons. This file reveals grades. Keep it away from a new reviewer. |
| [summary.json](results/summary.json) | Aggregate counts, exact margin tests, checkpoint sensitivity and sampling calculations. Keys 01 and 10 refer to manual then judge, in that order. |
| [sources.json](sources.json) | Required paths in the pinned upstream repository and byte-level SHA-256 values. |

## Review a result without revealing earlier grades

After fetching the inputs run `python3 packet.py raw masked` with a fresh output directory. Give a domain reviewer only `masked/reader/`. Keep the key separate. The generator shuffles the 13 disputes with 13 agreements matched by model, effort and checkpoint. Original text can contain clues. Masking metadata cannot guarantee perfect blinding. No text should be executed. [Protocol and stopping rule](review/README.md).

## Limits and provenance

The two published totals were known before this analysis. The low-effort contrast was discovered during inspection. This is a retrospective census. The original GPT-5.5 execution JSONL files were unavailable. The source check covers 399 released note files and the later inputs. It cannot independently reconstruct every original handoff. No new hardware runs, model calls or expert grading were undertaken.

The [upstream reproduction note](upstream/EVIDENCE.md) documents a stale README digest and the one-line [proposed correction](https://github.com/takuyaisogawa/nv-autonomous-experiments/pull/2). It leaves all score files untouched. The optional patch test runs the checked upstream reproduction program in a temporary copy and requires Git and Python 3.10 or newer.

**Credit.** Takuya Isogawa, Ryotaro Okabe, Nutdech Phadetsuwannukun, Mingda Li and Paola Cappellaro created the [experiment and source archive](https://github.com/takuyaisogawa/nv-autonomous-experiments/tree/6457379759c93a11527b83b5a5ef9f0ad97775e9). Their [data license](https://github.com/takuyaisogawa/nv-autonomous-experiments/blob/6457379759c93a11527b83b5a5ef9f0ad97775e9/LICENSE) is CC BY 4.0. This project joined and recoded the labels and produced new sensitivity tables. [Software and data licenses](LICENSE).

**Author review.** Musa Emin Ozdem directed the project, reviewed the report and takes responsibility for its conditional findings. He accepts holding agreed grades fixed for the main comparison, with the caveat that both graders can make the same mistake. The one-grade sensitivity check shows how that assumption affects the result.

OpenAI Codex selected the comparison, performed the analysis and checks, and drafted the report. All human grades come from the original team. No external peer review or independent human code review is claimed.

**What changed in report 1.1.** The report adds the DOI and records the author's review and responsibility for the interpretation. The analysis code, data and results are unchanged from [v1.0.0](https://github.com/tirtilaklak/scientific-discovery/tree/v1.0.0).

**Replication invitation.** If your lab has a second checkpoint experiment with paired grades, [open a replication issue](https://github.com/tirtilaklak/scientific-discovery/issues/new) with the sample structure, scoring rules, counts of stable comparisons and disputed cases, and the result of checking a separate sample of agreements. Please omit private data and unpublished responses.
