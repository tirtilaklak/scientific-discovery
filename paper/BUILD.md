# Which Model Leads When the Grades Change?

**Ranking Stability in the Ramsey Checkpoint Benchmark** · Musa Emin Ozdem, ScienceToStartup · Technical report 2.0 · 28 December 2026

[Paper](https://doi.org/10.5281/zenodo.25707672) · [Project](https://sciencetostartup.com/research/scientific-discovery/) · [Reproduction repository](https://github.com/tirtilaklak/scientific-discovery)

## Build the paper

From this directory run `tectonic paper.tex`. The build uses version.tex and abstract.txt. The bibliography, tables and vector figures are part of the LaTeX source. Tectonic may need to fetch TeX packages on first use. PDF byte digests can differ across builds because of timestamps and font metadata. Compare extracted text and rendered pages.

## Reproduce the numerical results

The release archive places this file in paper/ beside the TeX source. From the parent directory run the following commands with Python 3.9 or later. They require no network, external calls or model weights.

```sh
python3 audit.py
python3 verify.py
python3 tests/enumerate_completions.py . > replay.json
python3 paper/verify_bounds.py data/cases.csv > checks.json
```

Use `cmp checks.json paper/bounds.json` to compare the second computation to the saved record. The `comparisons` objects are in the order of Table 2. Their `by_checkpoint` and `by_response` arrays list every possible margin, measured in passes. For each checkpoint omitted in Figure 5, `omit_min_checkpoint_response` contains the minimum margin under the checkpoint and individual policies in that order. The nine `adjacent_effort` entries follow Table 6. The ordered binary triples in `validation` correspond to manual, model judge and later review verdicts.

The original [analysis v1.0.0](https://github.com/tirtilaklak/scientific-discovery/releases/tag/v1.0.0) supplies the 1,200 cases and first three programs. The [previous report](https://doi.org/10.5281/zenodo.25706643) records the original interpretation. This edition adds checkpoint grouping and adjacent effort comparisons, implements a separate exact check, and retains the primary grades and results. Instructions for optional upstream source verification are in the repository README.

The experimental team of Takuya Isogawa, Ryotaro Okabe, Nutdech Phadetsuwannukun, Mingda Li and Paola Cappellaro supplied the [original records](https://github.com/takuyaisogawa/nv-autonomous-experiments/tree/6457379759c93a11527b83b5a5ef9f0ad97775e9). The paired ledger selects three models, joins published scores and recodes grades. Credit their [paper](https://arxiv.org/abs/2607.25145v1) separately. Data, paper and tables use CC BY 4.0. The software uses the MIT License. See LICENSE in the archive root. No endorsement by the original team is implied.
