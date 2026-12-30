# Freeze a replay before comparing results

A lab that finds a discrepancy needs to show what it counted before seeing the published numbers. This offline tool records the exact files behind your first result. It works with either question in [Ozdem-Replay-1.0](protocol.md). The original templates and checker are included. Use Python 3.11 and its standard library.

## Before you compare

1. Read the [protocol](protocol.md) through your chosen question. Leave the comparison links closed. Record prior exposure to the result and any ties to the research teams. Name the researcher responsible for your work and describe any help, including AI.
2. Obtain the pinned files from their authors if permitted. Keep them outside your repository. For Computer Use, keep the original directory structure under `data/` and `judgments/`. You need both CSVs and the functional JSON files for all test runs, including those you later exclude. Read the [terms](TERMS.md) and include them with derivatives. For Scientific Discovery, use the original TriviaQA V1 CSV. Check permission first.
3. Write your own implementation. Put the commands, software versions, exclusions and disclosures in `methods.md`. Save your implementation as one file. For multiple files, preserve a source archive and its unpacking instructions. Keep source data and secrets out of it.
4. Copy the matching blank JSON template to `ozdem-replay-v1.json` at your repository root. Fill in your aggregate counts. Run the matching command there, assuming this kit is in `kit/` and your code is in `analysis.py`.

**Computer Use**

```sh
python3.11 -B kit/freeze.py ../agent-reward-bench analysis.py methods.md
```

**Scientific Discovery**

```sh
python3.11 -B kit/freeze.py ../TriviaQA_Judges_w_HumanJudgement_V1.csv analysis.py methods.md
```

The tool runs the packet checker and verifies source fingerprints. It writes a new, read-only `receipt.json` with a local UTC timestamp and SHA-256 hashes. It refuses to overwrite a receipt. It never runs your code or contacts a server. Add `--verify` to the same command to check the files again. Use `python3.11 -B kit/test_freeze.py` for synthetic tests.

## Preserve the first result

Review your files before you commit. Publish the receipt alongside your code, methods and count file in a dated commit or versioned research deposit. Keep its permanent link. Include the tool version you used. The receipt contains no file paths or counts. Your count file **does** disclose your results.

Anyone who controls the machine can change the clock or replace a file. The public version gives readers a record to check. A matching receipt cannot establish who wrote the code, whether it produced the counts or when anyone first saw the published result.

Only now open the [comparison links](protocol.md#compare-after-freezing). In a separate version, link to the frozen work and explain any differences. If you cannot finish, report where you stopped. Include `Ozdem-Replay-1.0` and the study DOI so others can find your account. Keep disagreements visible.

Musa Emin Ozdem · ScienceToStartup. OpenAI Codex helped prepare this tool.
