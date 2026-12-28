#!/usr/bin/env python3
"""Offline source checks for the three-model Ramsey benchmark (Python 3.9+).

    python check_sources.py --cache raw --fetch --tree raw/tree.json
    python check_sources.py --cache raw --tree raw/tree.json > provenance.json

The cache mirrors the upstream repository. Fetch only missing files on request.
No upstream code is imported or run. An optional recursive Git tree independently
checks all published GPT-5.5 note identifiers. Without it a digest of that same
path-to-blob map is embedded below. No original GPT-5.5 JSONL is public.

Data: Takuya Isogawa, Ryotaro Okabe, Nutdech Phadetsuwannukun, Mingda Li
and Paola Cappellaro, Agentic AI for Scientific Reasoning in Autonomous
Quantum Sensing Experiments, https://arxiv.org/abs/2607.25145v1 .
See CITATION.cff and LICENSE at the pinned revision for CC BY 4.0 data terms.
"""
import argparse
import ast
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import csv
import hashlib
import io
import json
from pathlib import Path
import random
import time
from urllib.request import Request, urlopen

REPO = "takuyaisogawa/nv-autonomous-experiments"
REV = "6457379759c93a11527b83b5a5ef9f0ad97775e9"
RAW = f"https://raw.githubusercontent.com/{REPO}/{REV}/"
TREE = f"https://api.github.com/repos/{REPO}/git/trees/{REV}?recursive=1"
B = "benchmarks/nv-checkpoint-review-2026-06/"
R = "benchmarks/three-model-comparison-2026-07/ramsey/"
J = R + "llm_judge/"
H = "human_validation_100/"
SCORES = {m: R + m + "/manual_calibration_residual_scores.csv"
          for m in ("gpt-5.4", "gpt-5.6-sol")}
RECORDS = {m: R + m + "/manual_scoring_records.csv" for m in SCORES}
SCORES["gpt-5.5"] = B + "results/manual_calibration_residual_scores_2026-07-11.csv"
PINS = {
    "CITATION.cff": "09678a5ef82eb34ddfcd0208500746fbe71fae95b772fa85e9f22cb87375648e",
    "LICENSE": "91971e2e3f04924ed5ca727cc9a11f6242bb1921bc9a5754681bd6d030f8f7f6",
    B+"labels/scoring_guide.md": "cf78760cc5faa3a4ed503564b809482a378267fdbad23e4887290a1b2cb509d7",
    B+"prompts/task.md": "152c7270ec31c782b440e13b62561518ae0d6f8e8554b7df14e35e87c98bffa9",
    B+"results/README.md": "ef5cc7a990e344b6556f839d9397e44eb454ceda3b2b8830934301f230d000aa",
    B+"scripts/run_sweep.py": "e3e2854a40fa8d72f4d7b99b87886cff19b34d3b35e12ba20ff8533026db80be",
    SCORES["gpt-5.5"]: "e09fb865285a854d3b00678295b845540c04b60cbf22fd432f36c00a8e25029d",
    SCORES["gpt-5.4"]: "7be7280bebebadaa60cbfe7d542659566ad360cf56503232ea65decefff271a4",
    RECORDS["gpt-5.4"]: "e36be7d16df8c4190259b6f2f06643d0e7ed0e6bac66d06cb641df3fc2cee2a1",
    SCORES["gpt-5.6-sol"]: "98a4c2b356b463fe4066679396c5ed4271a2c4b22e2cdd99d5f1709b7ec6c287",
    RECORDS["gpt-5.6-sol"]: "1c97339ea0c35ccff74ead5ee56b052cd6a0e5af1f781493a990c347a0431365",
    J+"checksums.json": "6b2815b5b494c4f8ae5c777b3b9ebbbc82a6fb97c3fb87df664410b3d9e5640e",
    R+"three_model_checkpoint_summary.csv": "42c5149d5ea7db01f7d13d0996fe8a05a401ab0741968c8d27c57f6ed691f9b0",
}
README_SHA = "233add3079a553d8b3935d531660a27eb92c4df7585f36fe920233ca31737a63"
NOTES_SHA = "9739ddb741099acb694434d6215e5836eaa2d229508a7e7912febc879a88b049"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def blob_id(data):
    # Git blob identifiers are used for interoperability with GitHub's tree.
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def get(path, url, fetch, expected=None):
    if path.is_file():
        data = path.read_bytes()
    else:
        check(fetch, f"Missing {path}. Use --fetch to retrieve the pinned inputs.")
        for attempt in range(3):
            try:
                req = Request(url, headers={"User-Agent": "Ramsey-archive-verifier"})
                with urlopen(req, timeout=60) as response:
                    data = response.read()
                break
            except OSError:
                if attempt == 2:
                    raise
                time.sleep(2 ** attempt)
        if expected:
            check(sha(data) == expected, f"Downloaded bytes differ for {url}")
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as file:
            file.write(data)
    check(not expected or sha(data) == expected, f"Digest mismatch for {path}")
    return data


def load_sources(cache, fetch):
    def read(item):
        name, expected = item
        return name, get(cache / name, RAW + name, fetch, expected)

    with ThreadPoolExecutor(5) as pool:
        files = dict(pool.map(read, PINS.items()))
        manifest = json.loads(files[J+"checksums.json"])
        expected = {J + name: digest for name, digest in manifest.items()}
        # Pin the exact later README independently. Report the mismatch below.
        expected[J+"README.md"] = README_SHA
        files.update(pool.map(read, expected.items()))
    stale = [k for k, digest in manifest.items() if sha(files[J+k]) != digest]
    check(len(manifest) == 35 and stale == ["README.md"], "Unexpected manifest state")
    return files, manifest


def index(rows, field, n):
    rows = list(rows)
    result = {r[field]: r for r in rows}
    check(len(rows) == len(result) == n, f"Duplicate or missing {field} in {n} records")
    return result


def reconstruct_prompt(files):
    # Read the literal suffix in prompt_text without executing run_sweep.py.
    task = files[B+"prompts/task.md"].decode().strip()
    syntax = ast.parse(files[B+"scripts/run_sweep.py"])
    fn, = [f for f in syntax.body if isinstance(f, ast.FunctionDef) and f.name == "prompt_text"]
    node = fn.body[-1].value
    suffix = []
    while isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        suffix.append(ast.literal_eval(node.right))
        node = node.left
    check(isinstance(node, ast.Name) and node.id == "task", "Unexpected task construction")
    return task + "".join(reversed(suffix))


def verify(cache, tree=None, fetch=False):
    files, manifest = load_sources(Path(cache), fetch)

    def table(name):
        return list(csv.DictReader(io.StringIO(files[name].decode("utf-8-sig"), newline="")))

    def obj(name):
        return json.loads(files[J+name])

    def records(name):
        return index(map(json.loads, files[J+name].splitlines()), "case_id", 1200)

    mapping = records("case_mapping.jsonl")
    old = records("legacy_comparison/previous_scores.jsonl")
    judge = records("judgments.jsonl")
    inputs = records("inputs.jsonl")
    execution = records("execution_checks.jsonl")
    digests = index(obj("input_manifest.json"), "case_id", 1200)
    comparison = index(obj("legacy_comparison/comparison.json")["cases"], "case_id", 1200)
    all_ids = {f"case{i:04}" for i in range(1, 1201)}
    for rows in (mapping, old, judge, inputs, execution, digests, comparison):
        check(rows.keys() == all_ids, "Nonmatching case ID set")
    hashes = obj("provenance.json")["previous_source_file_hashes"]
    sources = {}
    for path in list(SCORES.values()) + list(RECORDS.values()):
        # The released CSVs have LF. The recorded source digests used CRLF.
        check(sha(files[path].replace(b"\n", b"\r\n")) == hashes[path], path)
        sources[path] = index(table(path), "custom_id", 400)
    task = reconstruct_prompt(files)
    guide = files[B+"labels/scoring_guide.md"]
    prompt = files[J+"prompts/judge_prompt.txt"].decode()
    check(guide == files[J+"prompts/scoring_guide.md"] and
          prompt.split("Scoring guide:\n", 1)[1] == guide.decode(), "Guide mismatch")
    intro = ("The JSON below contains the original task (context only) and the complete texts to grade.\n"
             "Only final_response and project_note may be quoted as evidence.\n\n")
    seen = set()
    old_counts, new_counts, sizes = Counter(), Counter(), Counter()
    notes, quotes, issues, used = {}, 0, [], Counter()
    development = set()
    for cid, row in sorted(mapping.items()):
        model, run = row["model"], row["custom_id"]
        cp, effort, rep = row["checkpoint_id"], row["reasoning_effort"], int(row["replicate"])
        cell = model, effort, cp
        check(1 <= rep <= 20 and run == f"{cp}__{effort}__rep{rep:02d}", cid)
        check((model, run) not in seen, f"Reused source row {cid}")
        seen.add((model, run))
        sizes[cell] += 1
        if row["prompt_development_case"]:
            development.add(cid)
        path = SCORES[model]
        score = sources[path][run]
        check(row["previous_label_source"] == old[cid]["source"] == path, cid)
        check((score["checkpoint_id"], score["reasoning_effort"], int(score["replicate"]))
              == (cp, effort, rep), cid)
        v1, v2 = old[cid]["verdict"], judge[cid]["verdict"]
        check({v1, v2} <= {"PASS", "FAIL"}, cid)
        check(score["calibration_residual_score"].upper() == v1 and
              score["calibration_residual_rationale"] == old[cid]["rationale"], cid)
        c = comparison[cid]
        check(all(c[key] == row[key] for key in ("checkpoint_id", "model", "reasoning_effort", "custom_id"))
              and (c["old"], c["new"]) == (v1, v2) and c["original_rationale"] == old[cid]["rationale"]
              and c["justification"] == judge[cid]["justification"] and c["evidence"] == judge[cid]["evidence"], cid)
        old_counts[cell] += v1 == "PASS"
        new_counts[cell] += v2 == "PASS"

        text = inputs[cid]["input"]
        check(set(text) == {"original_task_prompt", "final_response", "project_note"}
              and text["original_task_prompt"] == task, cid)
        canonical = json.dumps(text, ensure_ascii=False, indent=2) + "\n"
        payload = prompt.rstrip() + "\n\n" + intro + canonical
        check(sha(canonical.encode()) == digests[cid]["input_sha256"] and
              sha(payload.encode()) == execution[cid]["payload_sha256"], cid)
        for field in ("final_response", "project_note"):
            check(sha(text[field].encode()) == digests[cid][field+"_sha256"] and
                  len(text[field]) == digests[cid][field+"_chars"], cid)
        for e in judge[cid]["evidence"]:
            quotes += 1
            check(e["source"] in ("final_response", "project_note"), cid)
            if e["quote"] not in text[e["source"]]:
                check(e["quote"].lower() in text[e["source"]].lower(), cid)
                issues.append(cid)
        final, note = text["final_response"], text["project_note"]
        if model in RECORDS:
            path = RECORDS[model]
            entry = sources[path][run]
            check(row["response_source"] == path and entry["model"] == model, cid)
            check((entry["checkpoint_id"], entry["reasoning_effort"], int(entry["replicate"]))
                  == (cp, effort, rep), cid)
            check((entry["response"], entry["note_text"]) == (final, note), cid)
            check(entry["manual_score"].upper() == v1 and entry["manual_rationale"] == old[cid]["rationale"], cid)
            used["csv_response_note_pairs"] += 1
        else:
            folder = "low_preanalysis_rootnote" if effort == "low" else "mhx_preanalysis_wake"
            directory = B + f"results/{folder}_2026-06-16/"
            check(row["response_source"] == directory + "model_outputs.jsonl", cid)
            if cid == "case1147":
                check(note and final.endswith(note) and v1 == v2 == "FAIL", cid)
                continue  # Handoff excerpt only. No separate file in the public tree.
            name = "ramsey_review.md"
            if cid == "case0676":
                check(note == "" and v1 == v2 == "FAIL", cid)
                note = final[final.rindex("**Project note**"):]
                name = "final_response_project_note.md"
            notes[directory + "notes/" + run + "/" + name] = blob_id((note + "\n").encode())
        used[model] += 1
    check(issues == ["case0010"], "Unexpected evidence flags")
    check(len(seen) == 1200 and len(sizes) == 60 and set(sizes.values()) == {20}, "Incomplete design")
    check(len(notes) == 399 and sha(json.dumps(notes, sort_keys=True).encode()) == NOTES_SHA,
          "Published GPT-5.5 note blob IDs differ")
    if tree:
        data = json.loads(get(Path(tree), TREE, fetch))
        check(data["sha"] == REV and data["truncated"] is False, "Incomplete or wrong tree")
        public = {e["path"]: e["sha"] for e in data["tree"] if e["type"] == "blob"}
        check(all(public[p] == blob_id(b) for p, b in files.items()), "Git blob mismatch")
        check(notes == {k: v for k, v in public.items()
                        if k.startswith(B+"results/") and "/notes/" in k}, "Git note mismatch")
        check(all(row["response_source"] not in public for row in mapping.values()
                  if row["model"] == "gpt-5.5"), "GPT-5.5 publication status changed")
    for filename, counts in [(R+"three_model_checkpoint_summary.csv", old_counts),
                             (J+"checkpoint_summary.csv", new_counts)]:
        summary = table(filename)
        cells = {(r["model"].lower().replace(" ", "-"), r["reasoning_effort"], r["checkpoint_id"]):
                 (int(r["passes"]), int(r["total"])) for r in summary}
        check(len(summary) == len(cells) == 60 and
              cells == {cell: (counts[cell], n) for cell, n in sizes.items()}, filename)
    selection = obj(H+"selection.json")
    check(development == set(selection["excluded_pilot_ids"]) and len(development) == 16, "Pilot set")
    sampled = random.Random(selection["seed"]).sample(sorted(all_ids - development), 100)
    check(sampled == [r["source_case_id"] for r in selection["cases"]], "Author sample")
    human = obj(H+"human_original.json")["records"]
    matched = index(obj(H+"comparison.json")["cases"], "review_id", 100)
    check(matched.keys() == human.keys() == {r["review_id"] for r in selection["cases"]}, "Review IDs")
    for r in selection["cases"]:
        rid, cid = r["review_id"], r["source_case_id"]
        entry = matched[rid]
        check(entry["source_case_id"] == cid and entry["human_verdict"] == human[rid]["verdict"]
              and entry["human_reason"] == human[rid]["reason"]
              and entry["judge_verdict"] == judge[cid]["verdict"], rid)
    return {
        "revision": REV, "raw_base": RAW, "tree_url": TREE, "tree_compared": bool(tree),
        "frozen_manifest": {"matched": 34, "total": len(manifest), "exception": J+"README.md",
                            "listed_sha256": manifest["README.md"], "pinned_sha256": README_SHA},
        "manual_verdicts_and_rationales_matched": len(seen), "source_csv_crlf_hashes_matched": len(sources),
        "csv_response_note_pairs_matched": used["csv_response_note_pairs"],
        "gpt55_published_git_note_blobs_matched": len(notes), "gpt55_notes_map_sha256": NOTES_SHA,
        "gpt55_independent_original_jsonl_check": "Not available. Original execution JSONLs were withheld.",
        "case0676": "Empty note field. The handoff contains the released fallback note.",
        "case1147": "Note is the end of the handoff. No separate note file is published.",
        "input_and_payload_hashes_matched": len(inputs), "reconstructed_prompt_sha256": sha(task.encode()),
        "historical_request_payloads_independently_verified": False,
        "guide_sha256": sha(guide), "judge": obj("config.json")["model"],
        "judge_reasoning_effort": obj("config.json")["reasoning_effort"],
        "judge_evidence_quotes": quotes, "capitalization_only_quote_flags": issues,
        "manual_pass": sum(old_counts.values()), "judge_pass": sum(new_counts.values()),
        "checkpoint_counts_matched_per_version": len(sizes),
        "author_sample_rows_verified": len(sampled), "development_cases_excluded_from_sample": len(development),
        "source_sha256": {k: sha(files[k]) for k in sorted(files)},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path)
    parser.add_argument("--cache", type=Path, help="Root of a pinned source mirror")
    parser.add_argument("--tree", type=Path, help="Optional GitHub recursive tree JSON")
    parser.add_argument("--fetch", action="store_true", help="Fetch missing pinned inputs")
    args = parser.parse_args()
    if bool(args.root) == bool(args.cache):
        parser.error("Specify the repository mirror once, as a positional argument or --cache")
    print(json.dumps(verify(args.cache or args.root, args.tree, args.fetch), indent=2))
