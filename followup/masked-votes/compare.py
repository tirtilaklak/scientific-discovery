"""Verify aggregates offline or reconstruct them from a private two-order run."""

import argparse
import csv
import io
import json
import sys
from collections import Counter
from fractions import Fraction
from math import comb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import disjoint
from analyze import rate, sign
from source import TOPICS, check

from stem import judge_report, paired_scores, read_votes, validate_packets

ROOT = Path(__file__).resolve().parent
MODELS = ("Sol", "Terra")
RULES = ("first_orders_differ", "sol_changes", "terra_changes", "any_difference")


def overlap(rows):
    c = Counter()
    for s1, s2, t1, t2, votes in rows:
        ref = sign(sum(votes))
        sol = s1 == s2 == ref
        terra = t1 == t2 == ref
        same = s1 == s2 == t1 == t2
        c.update(
            dict(
                pairs=1,
                both=sol and terra,
                only_sol=sol and not terra,
                only_terra=terra and not sol,
                neither=not sol and not terra,
                first_agree=s1 == t1,
                second_agree=s2 == t2,
                four_agree=same,
                four_agree_ref_ties=same and ref == 0 and s1 != 0,
                four_agree_model_ties=same and ref != 0 and s1 == 0,
                four_agree_opposite=same and s1 * ref < 0,
                ref_ties=ref == 0,
                sol_inconsistency_as_tie=(s1 if s1 == s2 else 0) == ref,
                terra_inconsistency_as_tie=(t1 if t1 == t2 else 0) == ref,
            )
        )
    return dict(c)


def random_draw(n, differences, budget, caught):
    ways = comb(n, budget)
    matched = sum(
        comb(differences, k) * comb(n - differences, budget - k) for k in range(caught, budget + 1)
    )
    return dict(
        random_expected_caught=round(float(Fraction(differences * budget, n)), 5),
        random_at_least_pct=rate(matched, ways),
    )


def omit_topics(sol, terra):
    results = []
    for i, name in enumerate(TOPICS):
        kept = [(s[1], s[2], t[1], t[2], s[4]) for s, t in zip(sol, terra) if s[0] != 141 + i]
        results.extend(r for r in policies(name, kept) if r["rule"] == "any_difference")
    return results


def policies(scope, rows):
    out = []
    for i, model in enumerate(MODELS):
        for rule in RULES:
            flags = before = after = af_tie = af_flip = 0
            for s1, s2, t1, t2, votes in rows:
                ref = sign(sum(votes))
                initial = (s1, t1)[i]
                flag = {
                    "first_orders_differ": s1 != t1,
                    "sol_changes": s1 != s2,
                    "terra_changes": t1 != t2,
                    "any_difference": len({s1, s2, t1, t2}) > 1,
                }[rule]
                flags += flag
                before += initial != ref
                if not flag and initial != ref:
                    after += 1
                    af_tie += ref == 0
                    af_flip += ref * initial < 0
            out.append(
                dict(
                    scope=scope,
                    start=model,
                    rule=rule,
                    pairs=len(rows),
                    review=flags,
                    initial_differences=before,
                    caught=before - after,
                    remaining=after,
                    remaining_reference_ties=af_tie,
                    remaining_opposite=af_flip,
                    remaining_model_ties=after - af_tie - af_flip,
                    **random_draw(len(rows), before, flags, before - after),
                )
            )
    return out


def aggregate(sol, terra):
    result = {}
    for model, records in zip(MODELS, [sol, terra]):
        report = judge_report(records)
        topics = report.pop("by_prompt")
        report["topics"] = {TOPICS[i]: topics[str(141 + i)] for i in range(10)}
        result[model] = report
    joint = {}
    checks = []
    check(len(sol) == len(terra) == 105, "Expected two complete panels")
    for scope in ("STEM", "Physics"):
        rows = []
        for (q, x, y, m, votes), (q2, u, w, m2, votes2) in zip(sol, terra):
            check((q, m, votes) == (q2, m2, votes2), "Unmatched assignment")
            if scope == "STEM" or q in (141, 142):
                rows.append((x, y, u, w, votes))

        def keep(which, rows=rows):
            return [r for r in rows if which(r[-1])]

        groups = {
            "all": rows,
            "single": keep(lambda v: len(v) == 1),
            "unanimous_multiple": keep(lambda v: len(v) > 1 and len(set(v)) == 1),
            "divided_multiple": keep(lambda v: len(set(v)) > 1),
            "strict_human": keep(lambda v: sum(v) != 0),
            "tied_human": keep(lambda v: sum(v) == 0),
        }
        joint[scope] = {name: overlap(group) for name, group in groups.items()}
        checks.extend(policies(scope, rows))
    result["joint"] = joint
    result["omitted_topic"] = omit_topics(sol, terra)
    initial = next(
        r
        for r in checks
        if r["scope"] == "STEM" and r["start"] == "Sol" and r["rule"] == "first_orders_differ"
    )
    extended = next(
        r
        for r in checks
        if r["scope"] == "STEM" and r["start"] == "Sol" and r["rule"] == "any_difference"
    )
    extra = dict(
        pool=initial["pairs"] - initial["review"],
        differences=initial["remaining"],
        budget=extended["review"] - initial["review"],
        caught=initial["remaining"] - extended["remaining"],
    )
    result["extra_checks"] = {**extra, **random_draw(*extra.values())}
    return result, checks


def files(result, checks):
    csvfile = io.StringIO(newline="")
    writer = csv.DictWriter(csvfile, fieldnames=list(checks[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(checks)
    return {
        "judges.json": (
            json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
        ).encode(),
        "review.csv": csvfile.getvalue().encode(),
    }


def check_group(group):
    n = group["comparisons"]
    check(type(n) is int and n > 0, "Invalid group size")
    for field, value in group.items():
        if field == "votes":
            check(type(value) is int and value >= n, "Invalid panel size")
        elif field == "reader_pair_agreement_pct" and group["multiple_readers"] == 0:
            check(value is None, "No reader pairs")
        elif field.endswith("_pct"):
            rates = value if field == "omit_one_range_pct" else [value]
            check(
                all(type(x) in (int, float) and 0 <= x <= 100 for x in rates), "Invalid percentage"
            )
        else:
            check(type(value) is int and 0 <= value <= n, "Invalid count " + field)
    check(group["order_stable"] + group["order_change"] == n, "Stability")
    check(group["reference_ties"] >= group["split_zero"], "Split vote count")
    check(
        group["first_tie"] + group["second_tie"] == group["tie_change"] + 2 * group["both_tie"],
        "Ties",
    )


def verify(result, pol):
    data = json.loads((ROOT / "summary.json").read_bytes())
    for scope, key, subset in [
        ("STEM", "all", "stem_turn_1"),
        ("Physics", "physics", "physics_turn_1"),
    ]:
        joint = result["joint"][scope]
        row = joint["all"]
        n = data[subset]["matched_cells"]
        check(row["pairs"] == n and row["ref_ties"] == data[subset]["human_ties"], "Wrong set")
        for group in joint.values():
            check(
                sum(group[x] for x in ("both", "only_sol", "only_terra", "neither"))
                == group["pairs"],
                "Paired votes",
            )
        for fields in (
            ["single", "unanimous_multiple", "divided_multiple"],
            ["tied_human", "strict_human"],
        ):
            for col, value in row.items():
                check(sum(joint[field][col] for field in fields) == value, "Group count " + col)
        check(
            row["four_agree"]
            == row["both"]
            + row["four_agree_ref_ties"]
            + row["four_agree_opposite"]
            + row["four_agree_model_ties"],
            "Common decisions",
        )
        for model in MODELS:
            m = result[model]
            totals = m[key]
            topics = [m["topics"][k] for k in (TOPICS if key == "all" else TOPICS[:2])]
            for group in [totals, *topics, m[key + "_single"], m[key + "_multiple"]]:
                check_group(group)
                check(
                    group["comparisons"]
                    == group["both_match"] + group["stable_miss"] + group["order_change"],
                    "Partition",
                )
                check(
                    group["order_change"]
                    == group["strict_switch_same_position"] + group["tie_change"],
                    "Switches",
                )
                check(
                    group["both_match_pct"] == rate(group["both_match"], group["comparisons"]),
                    "Match rate",
                )
                check(
                    group["both_miss"]
                    == group["comparisons"]
                    - group["first_matches"]
                    - group["second_matches"]
                    + group["both_match"],
                    "Both miss",
                )
            for pct in ("first_vs_reader_pct", "second_vs_reader_pct"):
                for partition in (topics, [m[key + "_single"], m[key + "_multiple"]]):
                    weighted = sum(g[pct] * g["comparisons"] for g in partition) / n
                    # The published subgroup percentages are rounded to five decimal places.
                    check(abs(weighted - totals[pct]) <= 0.0000101, "Reader rate mismatch")
            for col, val in totals.items():
                if isinstance(val, int):
                    check(sum(g[col] for g in topics) == val, "Topic count " + col)
                    check(
                        m[key + "_single"][col] + m[key + "_multiple"][col] == val,
                        "Panel count " + col,
                    )
            check(
                totals["both_match"] == row["both"] + row["only_" + model.lower()],
                "Overlapping matches",
            )
            check(
                totals["reader_pair_agreement_pct"] == data[subset]["readers"]["agreement_pct"],
                "Reader agreement",
            )
            check(totals["GPT4_matches"] == data[subset]["majority_matches"], "Archived matches")
            avg = (
                100 * sum(Fraction(t["both_match"], t["comparisons"]) for t in topics) / len(topics)
            )
            check(round(float(avg), 5) == totals["prompt_average_both_match_pct"], "Macro average")
            omitted = [
                rate(totals["both_match"] - t["both_match"], n - t["comparisons"]) for t in topics
            ]
            check([min(omitted), max(omitted)] == totals["omit_one_range_pct"], "Omission")
            flags = {
                "first_orders_differ": n - row["first_agree"],
                "sol_changes": result["Sol"][key]["order_change"],
                "terra_changes": result["Terra"][key]["order_change"],
                "any_difference": n - row["four_agree"],
            }
            for rule in RULES:
                matching = [
                    r for r in pol if (r["scope"], r["start"], r["rule"]) == (scope, model, rule)
                ]
                check(len(matching) == 1, "Policy coverage")
                item = matching[0]
                before = n - totals["first_matches"]
                count = flags[rule]
                check(int(item["review"]) == count and int(item["pairs"]) == n, "Review size")
                check(
                    int(item["initial_differences"])
                    == before
                    == int(item["caught"]) + int(item["remaining"]),
                    "Review balance",
                )
                check(
                    float(item["random_expected_caught"]) == round(before * count / n, 5),
                    "Random comparison",
                )
                check(
                    int(item["remaining"])
                    == int(item["remaining_reference_ties"])
                    + int(item["remaining_opposite"])
                    + int(item["remaining_model_ties"]),
                    "Remaining",
                )
                if rule == "any_difference":
                    check(
                        int(item["remaining"]) == row["four_agree"] - row["both"],
                        "Unflagged mismatches",
                    )
                    for field, summary in [
                        ("reference_ties", "ref_ties"),
                        ("opposite", "opposite"),
                        ("model_ties", "model_ties"),
                    ]:
                        check(
                            int(item["remaining_" + field]) == row["four_agree_" + summary],
                            "Unflagged outcome",
                        )
    check(len(pol) == 16 and len(result["omitted_topic"]) == 20, "Policy rows")
    check(
        {(r["scope"], r["start"], r["rule"]) for r in result["omitted_topic"]}
        == {(topic, model, "any_difference") for topic in TOPICS for model in MODELS},
        "Missing or duplicate omission",
    )
    for item in [*pol, *result["omitted_topic"]]:
        values = [int(item[k]) for k in ("pairs", "initial_differences", "review", "caught")]
        n, before, selected, caught = values
        check(
            0 <= before <= n
            and 0 <= selected <= n
            and max(0, before + selected - n) <= caught <= min(selected, before),
            "Impossible review count",
        )
        remaining = [
            int(item["remaining_" + k]) for k in ("reference_ties", "opposite", "model_ties")
        ]
        check(
            min(remaining) >= 0 and sum(remaining) == int(item["remaining"]) == before - caught,
            "Review partition",
        )
        for field, value in random_draw(*values).items():
            check(value == float(item[field]), "Random draw")
    for item in result["omitted_topic"]:
        model = result[item["start"]]
        omitted = model["topics"][item["scope"]]
        check(
            item["pairs"] == model["all"]["comparisons"] - omitted["comparisons"],
            "Wrong omitted denominator",
        )
        check(
            item["initial_differences"]
            == item["pairs"] - model["all"]["first_matches"] + omitted["first_matches"],
            "Omitted topic differences",
        )
    extra = result["extra_checks"]
    for model in MODELS:
        pair = {r["rule"]: r for r in pol if r["scope"] == "STEM" and r["start"] == model}
        first = pair["first_orders_differ"]
        full = pair["any_difference"]
        expected = [
            int(first["pairs"]) - int(first["review"]),
            int(first["remaining"]),
            int(full["review"]) - int(first["review"]),
            int(first["remaining"]) - int(full["remaining"]),
        ]
        check(
            [extra[k] for k in ["pool", "differences", "budget", "caught"]] == expected,
            "Additional checks",
        )
        for k, v in random_draw(*expected).items():
            check(extra[k] == v, "Incremental draw")


def main():
    arg = argparse.ArgumentParser()
    arg.add_argument("--orders", type=Path)
    arg.add_argument("--votes", type=Path)
    arg.add_argument("--cache", type=Path)
    arg.add_argument("--write", action="store_true")
    args = arg.parse_args()
    if args.orders and args.votes:
        machine, panel, rows, text = validate_packets(args.orders, args.cache)
        grades = [read_votes(args.votes / m.lower(), rows)[0] for m in MODELS]
        sol, terra = (paired_scores(machine, panel, rows, g) for g in grades)
        result, pol = aggregate(sol, terra)
        verify(result, pol)
        counts = disjoint.profiles(rows["rows"], sol, terra, text)
        counts["summary"] = disjoint.summary(counts, result)
        outputs = files(result, pol)
        outputs["disjoint.json"] = (json.dumps(counts, sort_keys=True, indent=2) + "\n").encode()
        for name, raw in outputs.items():
            if args.write:
                (ROOT / name).write_bytes(raw)
            check((ROOT / name).read_bytes() == raw, "Changed " + name)
    else:
        check(
            not (args.orders or args.votes or args.cache or args.write),
            "Reconstruction requires --orders and --votes",
        )
        result = json.loads((ROOT / "judges.json").read_bytes())
        pol = list(csv.DictReader((ROOT / "review.csv").read_text().splitlines()))
        verify(result, pol)
    counts = json.loads((ROOT / "disjoint.json").read_bytes())
    check(disjoint.summary(counts, result) == counts["summary"], "Disjoint results changed")
    print("Checked both judges, ten topics, two physics prompts, 16 review scenarios.")
    print("Pairing each answer once:", counts["summary"])


if __name__ == "__main__":
    main()
