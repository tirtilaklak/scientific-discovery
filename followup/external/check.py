"""Replay published grades. Python 3.11, standard library only."""
import argparse
import csv
import gzip
import hashlib
import io
import json
import urllib.request
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TRIVIA = "https://raw.githubusercontent.com/UMass-Meta-LLM-Eval/llm_eval/7c0bf28e75703cd41c6088bebb64eefcdf348bd4/results/"
VERIFY = "https://huggingface.co/datasets/ZJU-REAL/VerifyBench/resolve/05017ea8e105ec161dd562108d1f24e000050bac/"
PALL = "https://raw.githubusercontent.com/Rajveer-code/leaderboard-orderings/6419a97b7b59ebcc2f752b6c57fb05274ce00b68/results/rebuild/"
SOURCES = {
    "trivia": (TRIVIA + "TriviaQA_Judges_w_HumanJudgement_V1.csv", "0b1dce9f0202eb2101e3645817732db2f5d640fe7c7e3920ca07fa2af269e703"),
    "verify_bench": (VERIFY + "verify_bench.jsonl", "61362f3b58f3a9e6d5c314dfa97db479d3332f88c0212d5dd2868c75a95771b9"),
    "verify_bench_hard": (VERIFY + "verify_bench_hard.jsonl", "1b405149e8e7307dc04e2b35dc1fcceec371ab8e7c68af9f74e5918503c0298d"),
    "pall": (PALL + "t4_verifybench_verdicts.json.gz", "77d809d718479818600a7c70428ff49915ce6b9676327955569071cb08b2f88b"),
}
JUDGES = ("GPT-4", "Llama3-70B", "Llama-70B", "Llama-13B", "Llama-7B", "Llama3-8B",
          "Mistral-7B", "Gemma-2B", "JudgeLM", "EM", "Contains")
PAIRS = list(combinations(JUDGES, 2))
MATH = list(combinations(("mathverify", "xverify", "boxed"), 2))
BITS = list(product(range(2), repeat=3))
DIFFS = list(product(range(-1, 2), repeat=2))
HEAD = {
    "votes": ["first", "second", "sample", "model", "missing"] +
             ["n%d%d%d" % key for key in BITS],
    "margins": ["first", "second", "left", "right"] +
               ["d%d_%d" % key for key in DIFFS],
}
HEAD["complete"] = HEAD["votes"]
PLAN = "1672485803821e2a2b7a56b76ac3e3b03d5537bee6b170c1fb28faa6f292320a"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def fetch(source):
    url, digest = SOURCES[source]
    with urllib.request.urlopen(url, timeout=60) as reply:
        blob = reply.read(16_000_001)
    require(hashlib.sha256(blob).hexdigest() == digest, f"Unexpected source bytes for {source}")
    return blob


def count_row(prefix, triples, missing):
    counts = Counter(triples)
    require(set(counts) <= set(BITS), "Invalid grade")
    return [*prefix, missing, *(counts[key] for key in BITS)]


def regenerate():
    votes, margins = [], []
    questions = defaultdict(lambda: defaultdict(list))
    humans = "HumanJudgement"
    for row in csv.DictReader(io.StringIO(fetch("trivia").decode(), newline="")):
        cell = questions[row["question"]]
        model = row["model"]
        require(row[humans] in ("True", "False"), "Duplicate or missing label")
        require(all(row[k] in ("True", "False", "") for k in JUDGES), "Unexpected grade")
        cell[model].append(row)
    models = sorted({m for cell in questions.values() for m in cell})
    require(len(questions) == 400 and len(models) == 9 and
            Counter(len(c[m]) for c in questions.values() for m in models) == {0: 5, 1: 3590, 2: 5},
            "Unexpected TriviaQA panel")
    regular = [{m: c[m][0] for m in models} for c in questions.values()
               if all(len(c[m]) == 1 for m in models)]
    require(len(regular) == 390, "Unexpected complete panel")
    for a, b in PAIRS:
        panel = [c for c in regular if all(r[a] and r[b] for r in c.values())]
        by_model = {}
        for model in models:
            triples = [tuple(int(c[model][k] == "True") for k in (a, b, humans)) for c in panel]
            by_model[model] = triples
            votes.append(count_row((a, b, "TriviaQA", model), triples, 400 - len(panel)))
        for left, right in combinations(models, 2):
            hist = Counter((x-u, y-v) for (x, y, _), (u, v, _) in
                           zip(by_model[left], by_model[right], strict=True))
            margins.append([a, b, left, right, *(hist[k] for k in DIFFS)])
    # Post hoc: keep all questions for every fully observed model.
    extra = []
    a, b = PAIRS[0]
    for m in models:
        if all(len(c[m]) == 1 and c[m][0][a] and c[m][0][b] for c in questions.values()):
            triples = [tuple(int(c[m][0][k] == "True") for k in (a, b, humans)) for c in questions.values()]
            extra.append(count_row((a, b, "TriviaQA400", m), triples, 0))
    archive = json.loads(gzip.decompress(fetch("pall")))
    for split in ("verify_bench", "verify_bench_hard"):
        d = archive[split]
        raw = [json.loads(line) for line in fetch(split).split(b"\n") if line.strip()]
        keys = [r["question_id"] + "/" + r["completion_id"] for r in raw]
        require(keys == d["item_id"], "VerifyBench key mismatch")
        freq = Counter(keys)
        require(Counter(freq.values()) == ({1: 1912, 2: 44} if split == "verify_bench" else {1: 1000}),
                "Unexpected ID multiplicities")
        same = {}
        for i, key in enumerate(keys):
            fields = tuple(d[g][i] for g in ("human", "boxed", "xverify", "mathverify"))
            require(same.setdefault(key, fields) == fields, "Repeated key has conflicting grades")
        require([r["gold_correct"] for r in raw] == d["human"], "Reference mismatch")
        for a, b in MATH:
            for scope in ("ABCD", "AB", "ABCD_single", "AB_single"):
                types = scope.split("_")[0]
                selected = [(x, y, int(r["gold_correct"])) for x, y, r in
                            zip(d[a], d[b], raw, strict=True) if r["answer_type"][0] in types
                            and (types == scope or freq[r["question_id"] + "/" + r["completion_id"]] == 1)]
                require(all(x in (-1, 0, 1) and y in (-1, 0, 1) for x, y, _ in selected), "Bad grade")
                complete = [t for t in selected if -1 not in t]
                votes.append(count_row((a, b, split + "_" + scope, "all"), complete,
                                       len(selected) - len(complete)))
    return {"votes": votes, "margins": margins, "complete": extra}


def sign(x):
    return (x > 0) - (x < 0)


def decision(lo, hi, truth):
    require(lo <= hi, "Inverted bounds")
    if lo <= 0 <= hi and lo != hi:
        return "open"
    if lo == hi == 0:
        return "tie" if not truth else "false_tie"
    if not truth:
        return "human_tie"
    return "correct" if sign(truth) == sign(lo) else "reverse"


def score(tables):
    counts = defaultdict(dict)
    verify = {}
    for a, b, sample, model, missing, *nums in tables["votes"]:
        n = sum(nums)
        ff, ffp, fa, fb, pa, pb, ppf, pp = nums
        if sample != "TriviaQA":
            key = (a, b, sample)
            require(key not in verify and model == "all", "Duplicate scope")
            verify[key] = (n, missing, ppf, ppf + pp, ffp, ff + ffp)
            continue
        group = counts[a, b]
        require(n + missing == 400 and model not in group, "Invalid panel")
        group[model] = dict(n=n, a=pa+pb+ppf+pp, b=fa+fb+ppf+pp, lo=ppf+pp, hi=n-ff-ffp,
                            human=ffp+fb+pb+pp, split=fb+pb+ppf+pp, ppf=ppf, ffp=ffp)
    require(list(counts) == PAIRS, "Unexpected judge pairs")
    require(list(verify) == [(a, b, s + "_" + t) for s in ("verify_bench", "verify_bench_hard")
                             for a, b in MATH for t in ("ABCD", "AB", "ABCD_single", "AB_single")], "Unexpected VerifyBench groups")
    models = sorted(counts[PAIRS[0]])
    require(len(models) == 9 and all(sorted(g) == models for g in counts.values()), "Missing model")
    totals = defaultdict(Counter)
    seen = set()
    for a, b, left, right, *nums in tables["margins"]:
        k = a, b, left, right
        require(left < right and k not in seen, "Duplicate comparison")
        seen.add(k)
        x, y = [counts[a, b][model] for model in (left, right)]
        require(sum(nums) == x["n"] == y["n"], "Count mismatch")
        hist = dict(zip(DIFFS, nums, strict=True))
        d1, d2, truth, split = [x[f]-y[f] for f in ("a", "b", "human", "split")]
        require((d1, d2) == tuple(sum(p[i]*n for p, n in hist.items()) for i in (0, 1)), "Margin mismatch")
        lo, hi = [sum(f(p)*n for p, n in hist.items()) for f in (min, max)]
        low, high = x["lo"]-y["hi"], x["hi"]-y["lo"]
        require(low <= lo <= min(d1, d2) <= max(d1, d2) <= hi <= high and
                low <= split <= high, "Invalid interval")
        c = totals[a, b]
        c["judge_reversals"] += d1*d2 < 0
        c["judge_tie_changes"] += (d1 == 0) != (d2 == 0)
        for policy, l, h in (("reply", low, high), ("question", lo, hi), ("split", split, split)):
            c[policy + "_" + decision(l, h, truth)] += 1
    require(len(seen) == 55*36, "Missing comparison")
    labels = ["questions", "splits", "shared_passes", "human_fails", "shared_failures",
              "human_passes", "below", "above", "judge_reversals", "judge_tie_changes"]
    labels += [p + "_" + d for p in ("reply", "question", "split")
               for d in ("correct", "reverse", "human_tie", "tie", "false_tie", "open")]
    rows = []
    for pair, group in counts.items():
        c = totals[pair]
        for r in group.values():
            c.update(questions=r["n"] if not c["questions"] else 0, splits=r["hi"]-r["lo"],
                     shared_passes=r["lo"], human_fails=r["ppf"], shared_failures=r["n"]-r["hi"],
                     human_passes=r["ffp"], below=r["human"] < r["lo"], above=r["human"] > r["hi"])
        rows.append([*pair, *(c[h] for h in labels)])
    return [["first", "second", *labels], *rows], counts[PAIRS[0]], verify


def encode(rows):
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows(rows)
    return buf.getvalue().encode()


def complete_check(rows):
    full = {}
    for a, b, kind, model, missing, *nums in rows:
        require((a, b) == PAIRS[0] and kind == "TriviaQA400" and missing == 0 and
                sum(nums) == 400 and model not in full, "Invalid complete sample")
        split = sum(n for n, t in zip(nums, BITS, strict=True) if sum(t) >= 2)
        human = sum(nums[1::2])
        full[model] = split, human
    require(len(full) == 8, "Incomplete sensitivity sample")
    print("400-question sensitivity (split review, human)", full)
    outcomes = Counter()
    for m, n in combinations(full, 2):
        diff = full[m][0] - full[n][0]
        verdict = decision(diff, diff, full[m][1] - full[n][1])
        outcomes[verdict] += 1
        if verdict not in ("correct", "tie"):
            print(m, n, verdict)
    print(outcomes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--online", action="store_true", help="rebuild the aggregates in memory")
    args = parser.parse_args()
    require(hashlib.sha256((ROOT/"protocol.md").read_bytes()).hexdigest() == PLAN, "Changed plan")
    hashes = {"complete": "ca2b8bb52d89609e0caf8b67f7864d784cbb4fa033814aa187bfb303e8cf209a",
              "votes": "32bff47a2d03454245d0699c6467a931af018669dd952871d460b732ba388731",
              "margins": "d1e70bada6f4d5020881e68f1603d88e5d5cb6f89c37455784c1c3da81514e98"}
    tables = {}
    for name, head in HEAD.items():
        blob = (ROOT/(name + ".csv")).read_bytes()
        require(hashlib.sha256(blob).hexdigest() == hashes[name], "Changed aggregate " + name)
        raw = csv.reader(io.StringIO(blob.decode()))
        require(next(raw) == head, "Invalid header")
        rows = []
        for row in raw:
            require(len(row) == len(head) and all(x.isdecimal() for x in row[4:]), "Invalid count")
            rows.append(row[:4] + list(map(int, row[4:])))
        tables[name] = rows
    complete_check(tables["complete"])
    summary, primary, verify = score(tables)
    require(encode(summary) == (ROOT/"results.csv").read_bytes(), "Different results")
    import runpy
    runpy.run_path(str(ROOT / "independent.py"), run_name="__main__")
    if args.online:
        require(regenerate() == tables, "Source aggregates differ")
        print("Four downloads verified. All vote counts and margin histograms match.")
    print(encode(summary[:2]).decode().strip())
    for m, r in primary.items():
        print(m, r)
    print("Exact rankings after split review by retained questions",
          Counter((r[2], r[-6]+r[-3] == 36) for r in summary[1:]))
    print("VerifyBench: valid, missing, challenged passes, passes, challenged failures, failures")
    for k, v in verify.items():
        print(*k, *v)


if __name__ == "__main__":
    main()
