# Which Model Leads When the Grades Change?

**Ranking Stability in the Ramsey Checkpoint Benchmark** · Musa Emin Ozdem, ScienceToStartup · Technical report 2.0 · 28 December 2026

[Paper](https://doi.org/10.5281/zenodo.25707672) · [Project](https://sciencetostartup.com/research/scientific-discovery/) · [Current maintenance files on main](https://github.com/tirtilaklak/scientific-discovery/tree/main)

## Reproduce the numbers

Use the current maintenance checkout, or generate the maintenance bundle with the following command from its root. It requires a new destination directory. The original 18-file Zenodo source ZIP for report 2.0 predates these additions and stays unchanged.

~~~sh
python3 -O paper/package.py ../ramsey-maintenance
~~~

For a stand-alone replay extract maintenance-source.zip. Read ERRATA.md in that package or the [errata on main](https://github.com/tirtilaklak/scientific-discovery/blob/main/README.md#errata-for-report-20) alongside the original report. Run these commands in the directory containing audit.py with Python 3.9 or newer. The core calculations use the standard library offline. The two file comparisons use the system cmp utility.

~~~sh
python3 -O audit.py
python3 -O verify.py
python3 -O tests/enumerate_completions.py . > replay-local.json
cmp replay-local.json tests/enum.json
python3 -O paper/verify_bounds.py data/cases.csv > bounds-local.json
cmp bounds-local.json paper/bounds.json
python3 -O paper/generate.py
python3 -O tests/test_states.py
python3 -O tests/test_evaluator.py
~~~

The 96 original contrasts span eight scenarios. The enumeration sums 112,438 completions across those contrasts. The script also verifies the complete set of comparison identities. The counts reuse the same responses. In bounds.json, each of the twelve comparisons is identified by effort, A and B. Margins favor B when positive. The nine adjacent effort settings use model, lower_effort and higher_effort. In each object the two lists of attainable margins preserve discrete gaps. The five omission pairs give the minimum pass difference under the checkpoint and response policies, respectively.

The generator recomputes bounds, review sensitivity, all five [figure datasets](figures/README.md), the numerical tables and the plotted values. Use its --write option only in a new scratch copy. It refreshes generated data in place, preserving the edited prose, captions and vector graphics. Table 1 transcribes the measurement descriptions in the source paper. The review flag table is keyed by case_id, with no row for an unsampled case. The added review scenarios reproduce the errata table, with a further calculation fixing only the two reviewer dissents on agreed grades. The state test enumerates 3,159 partial reviews. The [standalone evaluator](../EVALUATOR.md) has its own small exhaustive examples.

## Build the report

From this directory run the following command. Tectonic may fetch TeX packages on first use.

~~~sh
tectonic paper.tex
~~~

The source uses version.tex and abstract.txt. Bibliography and vector figures are embedded. Compare extracted text and rendered pages across builds. PDF timestamps and font metadata may change the file digest.

## Check the source archive

The compact source package provides inputs for these offline commands, the metadata, evaluator, source checker, private packet generator and review protocol. It omits the full repository manifest, upstream patch test, broader mutation and source tests, workflow infrastructure and compiled PDF. Download the PDF separately or rebuild it. No source-team answer files or private packet keys are bundled.

For a new retrieval use the [full repository instructions](https://github.com/tirtilaklak/scientific-discovery/blob/main/README.md) and an empty cache. In particular, reconstructing flags requires selection.json and human_original.json from the same pinned source revision. An existing cache only checks the bytes already there. The evidence cannot verify every historical request to a model.

## Versions and credit

The [first analysis](https://github.com/tirtilaklak/scientific-discovery/tree/v1.0.0), [report 1.1](https://doi.org/10.5281/zenodo.25706643) and [report 2.0](https://doi.org/10.5281/zenodo.25707672) retain their identifiers. The review of 1.1 preceded the additional analyses in report 2.0 and the maintenance diagnostics. Page 11 of the original report describes the AI contributions to that report. OpenAI Codex prepared the errata and additional checks.

Takuya Isogawa, Ryotaro Okabe, Nutdech Phadetsuwannukun, Mingda Li and Paola Cappellaro supplied the [original records](https://github.com/takuyaisogawa/nv-autonomous-experiments/tree/6457379759c93a11527b83b5a5ef9f0ad97775e9). The ledger selects three paired models, joins published scores and recodes verdicts. Credit their [paper](https://arxiv.org/abs/2607.25145v1) separately. The paper, documentation and derived data use CC BY 4.0. Software uses the MIT License. See LICENSE at the archive root.
