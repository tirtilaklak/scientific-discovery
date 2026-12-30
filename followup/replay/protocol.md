# Can you reproduce a review decision?

Musa Emin Ozdem · ScienceToStartup · Ozdem-Replay-1.0 · 30 December 2026

A curator wants two successful browser runs. A lab wants to rank several models without checking every grade. Choose one question below. Rebuild the counts from the source authors’ files in your own code. A disagreement is as useful as a match.

## Before looking up the published numbers

1. Choose a question. Record whether you have already seen the result, who did the work, any relationship to the analysis or source teams and what help you used, including AI. An independent human researcher must take responsibility for the result. Do not send personal records or participant data.
2. Use the pinned inputs below. Keep a record of the file hashes, exclusions, commands and software versions. Leave the analysis repositories and their derived tables unopened until you freeze your counts.
3. Fill in the matching JSON template. Run `python3.11 -B check.py browser.json` or `python3.11 -B check.py science.json`. The checker validates the format and arithmetic only. Save the result as `ozdem-replay-v1.json` at the root of your own public repository and freeze the commit before comparison. A versioned public research deposit also works.
4. Only then open the original analysis. In a separate version, link the frozen result and describe any differences, including an inability to reproduce. Include the phrase **Ozdem-Replay-1.0**, the study DOI and a link to your code in your public report so other researchers can find it. No email or account here is required. Public indexing can take time.

## Computer Use · Which tasks pass the filter?

Use the [AgentRewardBench release](https://huggingface.co/datasets/McGill-NLP/agent-reward-bench/tree/b6d17e646009d6cb63d5dd7be78807b680693f61) from Lù and colleagues. Read its [terms](https://huggingface.co/datasets/McGill-NLP/agent-reward-bench/blob/b6d17e646009d6cb63d5dd7be78807b680693f61/README.md#terms-of-use) first. Use the files only where permitted. Include those terms with derivatives. Share original code and aggregate counts only.

* Join `data/annotations.csv` to `data/splits.csv` on task ID after removing `.resized` and `.improved`. Keep the test split. Use the split benchmark and normalized task ID to group runs. Within each group, check that each model has a single run. Count the first annotation in CSV order per original task ID and model. Only `Successful` passes. Flag any primary unsure grade before proceeding.
* Read `judgments/{benchmark}/{model_name}/functional/{task_id}.json` using the annotation benchmark and original ID. Treat `trajectory_info.summary_info.cum_reward` strictly above 0.5 as a pass. Check run directory names for duplicates. Keep only groups whose `goal` strings agree exactly across runs. Matching text alone cannot establish matching starting conditions.
* Return the number of retained task IDs, the number with at least two expert passes and how many of those have fewer than two automatic passes. Count tasks once, even if several pairs qualify.

## Scientific Discovery · What does checking disagreements settle?

Use Thakur and colleagues’ [TriviaQA V1 judgment file](https://github.com/UMass-Meta-LLM-Eval/llm_eval/blob/7c0bf28e75703cd41c6088bebb64eefcdf348bd4/results/TriviaQA_Judges_w_HumanJudgement_V1.csv). The pinned repository gives no explicit reuse license. Check your permission to use it, obtain the file from its authors and leave the source rows out of your report. This question tests the grading rule on a separate benchmark. It cannot reproduce the physical experiment.

* Group by exact question text. Keep a question only when every distinct model in the file appears exactly once with binary values for `GPT-4`, `Llama3-70B` and `HumanJudgement`. Discard the whole question if a cell is missing or repeated.
* Use the shared grade when both automatic grades agree. On a split use the recorded human grade. Sum the resulting passes by model. Also total passes using the human column throughout.
* For each unordered model pair, compare the signs of the two score differences. A tie is a separate outcome. Return retained questions, distinct models, split records, pairs with the same sign, opposite strict leads, and changes involving one tie.

## Compare after freezing

[Computer Use analysis](https://github.com/tirtilaklak/computer-use/tree/61d34f7e730ffd5f69984049e85c42ebb3e59357/followup/external) · [Study DOI](https://doi.org/10.5281/zenodo.25735850)

[Scientific Discovery analysis](https://github.com/tirtilaklak/scientific-discovery/tree/525bc0f27b239f67e506fa55f96b4c71f8e62317/followup/external) · [Study DOI](https://doi.org/10.5281/zenodo.25724697)

The challenge concerns these follow-up calculations. Reusing the published scripts is a useful rerun. Report it separately from an independent implementation. Neither exercise measures a new human reviewer’s performance.

OpenAI Codex helped prepare this challenge for Musa Emin Ozdem.
