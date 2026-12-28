# Reading the figures without the graphics

[Which Model Leads When the Grades Change?](https://doi.org/10.5281/zenodo.25724697) • Musa Emin Ozdem • Report 2.1

Each CSV gives the values plotted in the paper. A positive difference favors the model on the right. Figures 1–4 compare GPT-5.5 with GPT-5.4, in that order of subtraction. A checkpoint is one experimental record. Each model contributes twenty answers per checkpoint at each effort. Holding agreements fixed, a review can either choose one grader per record or resolve each dispute separately. The listed possibilities are exact for those rules, with no probabilities attached.

## Figure 1. The reversal and a possible tie

The high-effort tie is hypothetical. It requires a pass on the unresolved case0088 and five other specific grades. Neither recorded grading procedure produced it.

[Pass counts and attainable differences](figure1.csv). The left panel shows the original manual grades and later model grades for each system. At low effort the count for GPT-5.4 stays at seven while GPT-5.5 falls from eleven to four. At high effort the manual grades give GPT-5.5 a four-pass lead and the judge gives it two. Each model has 100 answers per effort setting.

In the right panel a line spans all possible integer differences under separate decisions. Dots show the differences attainable with one grader per checkpoint. At high effort the line includes zero and the dots are at two and four. At low effort both rules permit every integer from −3 through 4. The last two CSV columns list the complete sets as comma-separated integers within quoted fields.

## Figure 2. What cancels inside a checkpoint

[Four changes per panel](figure2.csv). Each change gives the effect on the margin of switching one response from the judge to the manual grade. At low effort, checkpoint 02 has four changes of +1. Taking them together leaves either zero or four. At high effort, checkpoint 01 has two changes of +1 and two of −1. Both sheets give a margin of −5 there. Resolving disputes separately gives every integer from −7 through −3. The two support columns refer to the whole panel and repeat for each contributing case.

## Figure 3. Where each margin comes from

[Manual and judge differences by checkpoint](figure3.csv). The paired bars show how much each checkpoint contributes. At low effort the second checkpoint gives GPT-5.5 four more passes under manual scoring and a tie under the judge. That choice determines whether GPT-5.5 can lead under checkpoint grading. At high effort only checkpoint 03 has different margins, five and three. The four disagreements in checkpoint 01 leave no visible difference in the bars.

## Figure 4. When a reviewer can stop

[Each possible count of further passes and failures](figure4.csv). After two existing failures, one flagged, five disputes remain at low effort. A pass raises the minimum by one. A failure lowers the maximum by one. Four passes secure a GPT-5.5 lead. Three failures secure GPT-5.4. Three passes and two failures give a tie. An abstention leaves the case open.

The plot groups 243 ways of marking the five cases pass, fail or open into 21 count pairs. The final column counts assignments rather than grading sequences. Eleven assignments guarantee a GPT-5.5 lead, 51 a GPT-5.4 lead and ten a tie. The other 171 leave the order unresolved.

## Figure 5. Removing one checkpoint

[All 120 cells](figure5.csv). Rows compare all pairs of the original three models at each effort. The two panels correspond to checkpoint and response grading. Each column omits the same record for both models. With eighty answers per side, one pass is 1.25 percentage points. A positive minimum preserves the indicated lead, zero permits a tie and a negative minimum permits a loss. Requiring a strict lead in the full archive and after every single omission preserves eight of twelve leads under grouping and seven under individual review.

## Reproduction and credit

Run [the generator](https://github.com/tirtilaklak/scientific-discovery/blob/report-v2.1/paper/generate.py) after the checks in [the build instructions](https://github.com/tirtilaklak/scientific-discovery/blob/report-v2.1/paper/BUILD.md). Figure data derive from the paired grades of Takuya Isogawa, Ryotaro Okabe, Nutdech Phadetsuwannukun, Mingda Li and Paola Cappellaro at [source revision 6457379](https://github.com/takuyaisogawa/nv-autonomous-experiments/tree/6457379759c93a11527b83b5a5ef9f0ad97775e9). Musa Emin Ozdem’s secondary analysis joins and recodes those grades, calculates margins and groups the results for display. Text and data are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
