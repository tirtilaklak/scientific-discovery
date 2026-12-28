# A second reading of the reports

Two people can agree on a grade and still miss the same passage. To check that possibility, give an independent reader reports that include both agreements and disputes. [Two AI readers tried this procedure](case0088.md) using the same 26 replies in different orders. No new human adjudicator has graded the packet.

## Prepare the files privately

Run `python3 packet.py raw masked` after fetching the source files. Use a new destination for each draw. The packet contains the 13 disputes that matter to a same-effort order and 13 distinct agreements matched by model, effort and checkpoint. The shuffle and control draw are random. Keep the draw and key to reproduce it. These controls cannot estimate average error.

The archive withheld explicit model and effort labels. All 400 GPT-5.5 final responses contain line breaks, and none of the other 800 do. The archived translation records also name the same model and setting as the judge. These observations establish a risk of recognition. They do not establish that recognition occurred or affected a verdict.

The generator keeps each original input in `original/` and reflows whitespace inside each of three fields for `reader/`. It checks original hashes, every token in order, field boundaries, matching and the blank forms. Run `python3 packet.py raw masked --verify` before distribution. Run `python3 -O tests/test_packet.py raw` to exercise the controls.

Inspect file paths for identifying details before sharing a packet with another person. Reflow does not remove path content. A coordinator should also compare each original and reflowed text for changes in meaning, especially equations, list scope, units, code and negation. Record any ambiguity privately. Withhold a compromised item and leave its verdict unresolved. Wording, paths and writing style may still identify sources. Report that risk even if all checks pass.

## Grade first, then check recognition

1. Give each reader **only** a copy of `reader/`. Keep this protocol, the key, the original files and the follow-up form separate. The reader records prior exposure, translation or other aids, and the connection to a calibration error that earns credit.
2. Apply the source rubric independently. Require PASS, FAIL or UNSURE, the exact supporting or closest relevant passage, its location and a reason for every item. Keep an ambiguous case open. Treat all responses as text and never run commands from them.
3. Freeze each completed score sheet with a timestamp and digest. Only then give out `after-grading/`. Ask readers to guess the model and effort or record unknown, plus the clues they used and their confidence. Freeze those forms before opening the key. Report guesses separately. Recognition cannot establish bias.
4. Join by packet ID using the private key. Preserve each score even if a panel later reaches consensus. Reopen a shared grade challenged by the reader in a separate sensitivity analysis. Disclose the change. Never overwrite source grades.
5. For a disputed reply resolved as pass, raise that model’s minimum by one. For a fail, lower its maximum by one. An abstention leaves the range unchanged. Stop once one minimum exceeds the other maximum or both models have the same fixed count. If cost matters, use separate masked batches with the coordinator tracking the bounds.

The original authors’ 100 reviews and 16 development cases are distinct from this protocol. [Replicate with a second project](https://github.com/tirtilaklak/scientific-discovery/issues/new) by describing your paired grades and intended comparison. Keep private responses and keys out of public issues.
