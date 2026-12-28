#!/usr/bin/env python3
"""Independent Ramsey result check with integer generating functions (Python 3.9+).

python verify.py                  # frozen ledger, results and review selection
python verify.py --cache raw      # also rebuild each ledger field from nine source files

Read only. No network access. Uses neither the calculation script nor its helpers.
"""
import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parent
# Independent ledger reconstruction from the pinned legacy and human comparison
# tables, source metadata and input manifest. Pin the receipt as well as the CSV
# so replacing both locally cannot silently change the case population.
LEDGER = "6b04f1105c63bde818952f6a5d753ed3d9f1a7b97e3447df35ccbacc1c47aa61"
SOURCES = "f9d8c2e2ec0e8d60fed45bea367f5ad72c6c9c8717cb032386e4e7688d3a622c"
SEED = 120996292817712362389371840761236270678
A, B, C = "gpt-5.4", "gpt-5.5", "gpt-5.6-sol"
EFFORT = ("low", "medium", "high", "xhigh")
CP = ("cp01", "cp02", "cp03", "cp04", "cp05")
OMIT = tuple("omit_" + c for c in CP)
SCENARIOS = ("all", "review", "exclude_dev") + OMIT
CASE = "case_id model effort checkpoint replicate manual judge review development input_sha256".split()
CONTRAST = ("scenario effort left right n_left n_right manual_left manual_right manual_pp "
            "judge_left judge_right judge_pp left_min left_max right_min right_max "
            "min_pp max_pp strict_lead").split()


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def table(path, fields):
    with path.open(encoding="utf-8", newline="") as f:
        rows = csv.reader(f, strict=True)
        require(next(rows) == fields, f"{path.name} columns")
        out = []
        for i, row in enumerate(rows, start=2):
            require(len(row) == len(fields), f"{path.name} line {i}")
            out.append(dict(zip(fields, row)))
        return out


def unique_json(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "Repeated JSON key")
    require(not any(isinstance(v, bool) for v in result.values()), "Unexpected boolean")
    return result


def read_archive(cache, spec, ledger, sample):
    files = {}
    for name, digest in spec["sha256"].items():
        data = (cache / spec["path"] / name).read_bytes()
        require(sha256(data).hexdigest() == digest, "Source changed: " + name)
        files[name] = data

    def ordered(name):
        rows = (map(json.loads, files[name].splitlines()) if name.endswith("jsonl")
                else json.loads(files[name]))
        rows = sorted(rows, key=lambda r: r["case_id"])
        require(len(rows) == len(ledger), "Source row count: " + name)
        return rows

    prefix = "human_validation_100/"
    protocol = json.loads(files[prefix+"protocol.json"])
    selection = json.loads(files[prefix+"selection.json"])
    reviews = json.loads(files[prefix+"human_original.json"])["records"]
    require(protocol["seed"] == selection["seed"] == SEED and
            protocol["human_sample_n"] == len(reviews) == 100 and
            protocol["eligible_population"] == selection["eligible_count"] == 1184, "Review plan")
    require(sorted(selection["excluded_pilot_ids"]) ==
            [r["case_id"] for r in ledger if r["development"] == "1"], "Development exclusions")
    labels = {"PASS": "1", "FAIL": "0"}
    reviewer = {}
    for i, cid in enumerate(sample, 1):
        rid = f"H{i:03}"
        require(selection["cases"][i-1] == {"review_id": rid, "source_case_id": cid}, rid)
        reviewer[cid] = labels[reviews[rid]["verdict"]]
    require(len(selection["cases"]) == len(sample), "Selection size")

    for row, meta, manual, judge, text, hashes in zip(
            ledger, ordered("case_mapping.jsonl"), ordered("legacy_comparison/previous_scores.jsonl"),
            ordered("judgments.jsonl"), ordered("inputs.jsonl"), ordered("input_manifest.json")):
        cid = row["case_id"]
        require({r["case_id"] for r in (meta, manual, judge, text, hashes)} == {cid}, cid)
        item = text["input"]
        payload = (json.dumps(item, indent=2, ensure_ascii=False) + "\n").encode()
        require(sha256(payload).hexdigest() == hashes["input_sha256"], f"Payload {cid}")
        for field in ("final_response", "project_note"):
            require(sha256(item[field].encode()).hexdigest() == hashes[field+"_sha256"], cid)
        expected = [cid, meta["model"], meta["reasoning_effort"], meta["checkpoint_id"],
                    str(meta["replicate"]), labels[manual["verdict"]], labels[judge["verdict"]],
                    reviewer.get(cid, ""), str(int(meta["prompt_development_case"])), hashes["input_sha256"]]
        require(list(row.values()) == expected, f"Upstream case mismatch {cid}")


def polynomial(group, review):
    """Coefficient of x^p y^e counts assignments with p passes and e shared errors.

    Keep degrees zero and one in y. A disputed label contributes (1+x).
    A fixed consensus contributes x^v + y*x^(1-v). Author overrides are fixed.
    """
    poly = {(0, 0): 1}
    for r in group:
        if review and r["review"] != "":
            terms = [(int(r["review"]), 0)]
        elif r["manual"] != r["judge"]:
            terms = [(0, 0), (1, 0)]
        else:
            v = int(r["judge"])
            terms = [(v, 0), (1-v, 1)]
        updated = defaultdict(int)
        for (passed, err), count in poly.items():
            for value, cost in terms:
                if err + cost <= 1:
                    updated[passed+value, err+cost] += count
        poly = updated
    return poly


def margin_distribution(left, right, nl, nr):
    # Denominator nl*nr. Only one shared error is allowed across the two sides.
    dist = [Counter(), Counter()]
    for ((a, ea), ca), ((b, eb), cb) in product(left.items(), right.items()):
        if ea + eb <= 1:
            dist[ea+eb][nl*b - nr*a] += ca * cb
    return dist


def draw_tails(n, marked, draws):
    """Sequential sampling without replacement. Count ordered draws by number of hits."""
    paths = Counter({0: 1})
    for t in range(draws):
        new = Counter()
        for k, ways in paths.items():
            new[k] += ways * (n - marked - (t - k))
            if k < marked:
                new[k+1] += ways * (marked-k)
        paths = new
    return [round(Decimal(sum(v for k, v in paths.items() if k >= cut)) / sum(paths.values()), 12)
            for cut in (4, 7)]


def review_results(ledger, recorded):
    strict = {s: set() for s in SCENARIOS}
    forced, three = set(), set()
    queue = set()
    low_hist = {}
    line = 0
    for scenario in SCENARIOS:
        groups = defaultdict(list)
        for row in ledger:
            if (scenario == "exclude_dev" and row["development"] == "1") or scenario == "omit_"+row["checkpoint"]:
                continue
            groups[row["effort"], row["model"]].append(row)
        polys = {k: polynomial(v, scenario == "review") for k, v in groups.items()}
        for effort, (left, right) in product(EFFORT, ((A, B), (A, C), (B, C))):
            tag = effort, left, right
            x, y = groups[effort, left], groups[effort, right]
            nl, nr = len(x), len(y)
            px, py = polys[effort, left], polys[effort, right]
            support, one = margin_distribution(px, py, nl, nr)
            lx = [v for v, errors in px if not errors]
            ly = [v for v, errors in py if not errors]

            def pp(numerator):
                return round(Decimal(100*numerator) / (nl*nr), 6)

            target = [scenario, effort, left, right, nl, nr]
            for field in ("manual", "judge"):
                a = sum(r[field] == "1" for r in x)
                b = sum(r[field] == "1" for r in y)
                target.extend((a, b, pp(b*nl-a*nr)))
            target.extend((min(lx), max(lx), min(ly), max(ly), pp(min(support)), pp(max(support)),
                           int(all(m > 0 for m in support))))
            for field, value in zip(CONTRAST, target):
                raw = recorded[line][field]
                actual = Decimal(raw) if isinstance(value, Decimal) else raw
                expected = value if isinstance(value, Decimal) else str(value)
                require(actual == expected, f"Contrast {line+1} {field}: expected {value}, got {raw}")
            line += 1
            if min(support) > 0:
                strict[scenario].add(tag)
            if tag == ("low", A, B) and scenario in ("all", "review"):
                require(nl == nr == 100, "Low comparison denominators")
                low_hist[scenario] = {m//100: count for m, count in support.items()}
            if scenario == "all":
                if min(support) <= 0:
                    queue.update(r["case_id"] for r in x+y if r["manual"] != r["judge"])
                if min(support.keys() | one.keys()) > 0:
                    forced.add(tag)
                if min(support) * 100 >= 3 * nl * nr:
                    three.add(tag)
    return strict, len(forced), len(three), queue, low_hist


def verify(root=ROOT, cache=None):
    root = Path(root)
    spec = json.loads((root/"sources.json").read_bytes(), object_pairs_hook=unique_json)
    require(sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest() == SOURCES, "Source pins changed")
    path = root/"data/cases.csv"
    require(sha256(path.read_bytes()).hexdigest() == LEDGER,
            "Ledger differs from the source reconstruction")
    require((root/"data/cases.sha256").read_bytes() == f"{LEDGER}  data/cases.csv\n".encode(), "Receipt")
    rows = table(path, CASE)
    require([r["case_id"] for r in rows] == [f"case{i:04}" for i in range(1, 1201)], "Case IDs")
    design = {(r["model"], r["effort"], r["checkpoint"], int(r["replicate"])) for r in rows}
    require(design == set(product((A, B, C), EFFORT, CP, range(1, 21))), "Design")
    eligible = [r["case_id"] for r in rows if r["development"] == "0"]
    reviewed = [r for r in rows if r["review"] != ""]
    draw = random.Random(SEED).sample(eligible, 100)
    require(len(eligible) == 1184 and sorted(draw) == [r["case_id"] for r in reviewed], "Review selection")
    if cache is not None:
        read_archive(Path(cache), spec, rows, draw)

    contrasts = table(root/"results/contrasts.csv", CONTRAST)
    require(len(contrasts) == 96, "Expected 96 contrasts")
    strict, forced, three, ids, hist = review_results(rows, contrasts)
    queue = [r for r in rows if r["case_id"] in ids]
    require(queue == table(root/"results/queue.csv", CASE), "Queue entries, order or membership")
    low = [r for r in queue if r["effort"] == "low"]
    require(len(low) == 7 and all(r["case_id"] in eligible for r in low), "Fixed seven")
    tails = draw_tails(len(eligible), len(low), len(draw))
    matrix = Counter(r["manual"]+r["judge"] for r in rows)
    expected = {
        "unit": "one archived response, one laboratory project",
        "counts_manual_judge": dict(matrix),
        "manual": matrix["11"] + matrix["10"], "judge": matrix["11"] + matrix["01"],
        "development_changes": sum(r["manual"] != r["judge"] and r["development"] == "1" for r in rows),
        "author_review": {
            "n": len(reviewed),
            "matches_judge": sum(r["review"] == r["judge"] for r in reviewed),
            "covers_disputes": sum(r["manual"] != r["judge"] for r in reviewed),
            "contradicts_both": sum(r["review"] not in {r["manual"], r["judge"]} for r in reviewed),
        },
        "strict_by_scenario": {s: len(v) for s, v in strict.items()},
        "strict_full_and_every_omission": len(strict["all"].intersection(*(strict[s] for s in OMIT))),
        "strict_despite_one_shared_error_total": forced,
        "strict_at_three_point_minimum": three,
        "disputes_in_unresolved": len(queue),
        "low": {
            "reviewed": sum(r["case_id"] in draw for r in low),
            "before": [min(hist["all"]), max(hist["all"])],
            "after": [min(hist["review"]), max(hist["review"])],
            "completion_counts_by_margin": {str(k): v for k, v in hist["review"].items()},
            "random_draw_at_least_4_of_7": tails[0], "random_draw_all_7": tails[1],
        },
    }
    summary = json.loads((root/"results/summary.json").read_bytes(), object_pairs_hook=unique_json,
                         parse_float=Decimal)
    for key, value in expected.items():
        require(summary.get(key) == value, f"Summary {key}: expected {value}")
    require(summary.keys() == expected.keys(), "Unexpected summary fields")
    return {"verified": True, "cases": len(rows), "contrasts": len(contrasts), "queue": len(queue),
            "sample": len(draw), "summary": True, "low_after_completions": sum(hist["review"].values()),
            "archive_files_checked": len(spec["sha256"]) if cache is not None else 0}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="Directory with data, results and sources.json")
    parser.add_argument("--cache", type=Path, help="Optional local mirror of the pinned upstream repository")
    print(json.dumps(verify(**vars(parser.parse_args())), indent=2))
