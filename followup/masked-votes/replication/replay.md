# Replay the calculation

Run these commands in this folder with Python 3.11. All scripts use the standard library. No script calls a model API. The offline checks cover the released counts and both split assignments. A source replay also verifies which records belong in the tables.

~~~sh
python3.11 -IBO test_replication.py
python3.11 -IBO score.py
python3.11 -IBO repair.py
python3.11 -IBO certificate.py
~~~

## Verify against the public archive

Stay in this folder. The commands create temporary storage outside the repository. The first two commands download the two [pinned preference files](https://huggingface.co/datasets/nvidia/HelpSteer3/tree/f6d145777bcbde96137596340fab89793acd1031/preference), about 112 MB in total. Both files contain more than the examples used here. Each script verifies the relevant compressed files by SHA-256 before processing them. Keep the downloads local.

~~~sh
work=$(mktemp -d)
train="$work/train.jsonl.gz"
valid="$work/validation.jsonl.gz"
python3.11 -IBO pack.py "$train" --fetch
python3.11 -IBO overlap.py "$train" "$valid" --fetch
python3.11 -IBO lookup.py "$train" "$valid"
python3.11 -IBO full_split.py "$train" "$valid"
python3.11 -IBO score.py --sources "$train" "$valid"
python3.11 -IBO vote_quality.py "$train"
python3.11 -IBO arithmetic.py "$train"
python3.11 -IBO repair.py --sources "$train" "$valid" --assignments "$work/splits.csv"
~~~

The final CSV contains only original split names, one-based line numbers and two possible assignments for the 4,918 STEM rows. Non-STEM rows are outside the analysis. The command refuses to overwrite the assignment file. Keep rows with the same decoded conversation together, preserving message order and all context fields. JSON object key order is immaterial. We apply no case folding, trimming or paraphrase matching. See [the comparison](split.md) before using a new split.

## How we selected the examples

We examined the validation file first. Too few prompts passed the screen there, so we used the training file for the automated comparison. The [selection script](pack.py) starts with 38,459 training rows. Of 4,673 STEM rows, 2,267 have a single turn and three retained scores. A topic filter kept 576. Length limits left 277, and exclusion terms reduced that to 106. Retaining the first eligible occurrence of each exact question left 70 candidates.

From those candidates we selected 29 mathematics and 11 physical science questions by inspecting the text. The code fixes that judgment call as a list of source lines. The question must be understandable without a missing figure or earlier conversation. We excluded unrelated requests and avoided tasks involving private details, safety-sensitive instructions or specialist advice. This convenience sample does not represent all STEM tasks. Any overlap with other training collections or the models' own prior exposure remains unknown.

[The comparison plan](plan.md) was saved before the new decisions. [The hash list](freeze.json) fixes 16 inputs. The screen and the hypotheses were informed by the earlier MT-Bench work. The file comparison followed a separate [analysis plan](overlap-plan.md). Its scope expanded after we saw repeated rows. The mathematical checks, repeated-annotation check and overlap exclusions came after the primary comparison.

## What was recorded

The two automated judges were gpt-6.2-sol and gpt-6.1-terra. We used separate OpenAI Responses sessions with standard service and medium reasoning effort. No tools were enabled. Each session included five comparisons. Initial answer position and item order were set by a fixed hash sequence. The second presentation reversed every answer pair, changed the item codes and reshuffled the five questions. Other context effects may change a choice, so a change cannot be attributed to answer position alone.

We recorded 16 completed responses per judge, with no retries or excluded responses, between 20:16 and 20:19 UTC on 1 January 2027. The Platform logs showed 54,525 input tokens per judge, 1,538 output tokens for Sol and 3,071 for Terra. These are author-side records. Hashes help detect changes to local files. They cannot independently verify the API sessions, the timing of plan creation or any unobserved previous exposure.

- [references.json](references.json) lists the training line, counts favoring answer one, ties and counts favoring answer two. The final two columns give the sign of the published score and a flag for matching the validation question and both ordered answers.
- [decisions.json](decisions.json) lists four transformed signs per question in ascending source-line order. Minus one means source answer one, zero means tie, and plus one means source answer two. Columns give Sol in the two orders, then Terra in the two orders. Raw answer digests are included. Model transcripts and source comments are omitted.
- [contexts.json](contexts.json) counts groups of equal conversations. Each entry gives the sorted scores in training, the sorted scores in validation and how many distinct contexts have that combination. No text is needed for the offline optimization.
- [votes.json](votes.json) counts distinct annotation objects by comparing all fields after sorting JSON keys. Explanations are compared as exact decoded strings. Equality or inequality of annotations cannot establish rater identity.

## Run a separate comparison

To regenerate the masked questions, add the following step to the public replay. It writes only the 16 selected inputs into a new directory.

~~~sh
python3.11 -IBO pack.py "$train" --packets "$work/packets"
~~~

Use the [same procedure](plan.md) and record your own settings and failures. Keep source labels, mapping code and other decisions out of the judge sessions. Save one unmodified text response per input and model in a separate directory. For example, the two files for `arc-1-a.txt` should be `arc-1-a-sol.txt` and `arc-1-a-terra.txt`. Include no other files there.

~~~sh
python3.11 -IBO decode.py "$work/answers" > "$work/new.json"
python3.11 -IBO score.py --new "$work/new.json"
~~~

The decoder rejects extra files, repeated keys and unknown labels. The original research archive retains raw API outputs privately. With those files, adding `--original` to the decoder verifies the exact response digests and the transformed table. A new run can produce different answers. Report the difference.

## Credit and reuse

Zhilin Wang and colleagues at NVIDIA and collaborating institutions released [HelpSteer3-Preference](https://arxiv.org/abs/2505.11475). The [dataset card](https://huggingface.co/datasets/nvidia/HelpSteer3/blob/f6d145777bcbde96137596340fab89793acd1031/README.md) identifies the source as [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We selected records, removed original scores and comments from packets, varied presentation order and added instructions. We recoded the published labels and calculated overlap and reassignment counts. No endorsement by the source authors is implied.

Musa Emin Ozdem, ScienceToStartup. Original software follows the [repository MIT license](../../../LICENSE). Documentation and derived tables follow [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). OpenAI Codex assisted with the analysis, code and writing. The additional Sol and Terra judgments are automated. [Source terms](../../../NOTICE.md) remain distinct from the software license.
