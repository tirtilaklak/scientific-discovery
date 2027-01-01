"""Compute aggregate grading sensitivity. Only source reconstruction needs PyArrow."""

import argparse
import csv
import io
import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from source import MODELS, TOPICS, check, paired, read

ROOT = Path(__file__).resolve().parent


def sign(k):
    return int(k > 0) - int(k < 0)


def rate(a, b):
    return round(float(Fraction(a, b) * 100), 5) if b else None


def health_data(cache):
    aliases, eligible, prompts, ids, completions, rubrics = [set() for _ in range(6)]
    text = defaultdict(list)
    by_completion = {}
    panels = Counter()
    for line in read("medical", cache).splitlines():
        row = json.loads(line)
        reviewers = row["anonymized_physician_ids"]
        grades = row["binary_labels"]
        n = len(grades)
        check(n == len(reviewers) == len(set(reviewers)) and 2 <= n <= 5, "Invalid physician panel")
        check(all(type(v) is bool for v in grades), "Nonbinary physician grade")
        uid = row["prompt_id"], row["completion_id"], row["rubric"]
        check(uid not in ids, "Duplicate criterion record")
        ids.add(uid)
        prior = by_completion.setdefault(row["completion_id"], row["prompt_id"])
        check(prior == row["prompt_id"], "Completion ID is reused across different prompts")
        messages = tuple((m["role"], m["content"]) for m in row["prompt"])
        text[messages, row["completion"], row["rubric"]].append(n)
        rubrics.add((row["category"], row["rubric"]))
        aliases.update(reviewers)
        if n >= 3:
            eligible.update(reviewers)
            prompts.add(row["prompt_id"])
            completions.add(row["completion_id"])
        panels[n, sum(grades)] += 1
    check(
        all(len(ns) == 1 or max(ns) == 2 for ns in text.values()),
        "Repeated item enters the holdout set",
    )
    return dict(
        items=len(ids),
        distinct_texts=len(text),
        expert_aliases=len(aliases),
        eligible_aliases=len(eligible),
        eligible_prompt_ids=len(prompts),
        eligible_completion_ids=len(completions),
        category_criteria=len(rubrics),
        panels=[[n, k, count] for (n, k), count in sorted(panels.items())],
    )


def health_summary(d):
    result = {k: v for k, v in d.items() if k != "panels"}
    sizes = Counter()
    for n, k, count in d["panels"]:
        check(0 <= k <= n and count > 0, "Bad grade totals")
        sizes[n] += count
    check(sum(sizes.values()) == d["items"], "Incorrect item count")
    result.update(
        physician_votes=sum(n * c for n, c in sizes.items()),
        eligible_items=sum(c for n, c in sizes.items() if n >= 3),
        panel_sizes=dict(sizes),
    )
    for mode in ("equal_item", "exactly_three", "pooled_triples"):
        agree = [Fraction(), Fraction()]
        dissent = [Fraction(), Fraction()]
        total = 0
        for n, k, count in d["panels"]:
            if n < 3 or (mode == "exactly_three" and n != 3):
                continue
            den = n * (n - 1) * (n - 2)
            w = Fraction(count, den if mode != "pooled_triples" else 1)
            total += w * den
            for side, v in enumerate((n - k, k)):
                match = w * v * (v - 1)
                agree[side] += match * (n - 2)
                dissent[side] += match * (n - v)
        result[mode] = dict(
            total_weight=int(total),
            first_two_agree_pct=rate(sum(agree), total),
            dissent_given_agree_pct=rate(sum(dissent), sum(agree)),
            dissent_given_met_pct=rate(dissent[1], agree[1]),
            dissent_given_not_met_pct=rate(dissent[0], agree[0]),
            agreement_weights=list(map(str, agree)),
            dissent_weights=list(map(str, dissent)),
        )
    return result


def changed(margins):
    """For observed comparisons only. A replacement acts on one question."""
    m = sum(x for x, y in margins)
    h = sum(y for x, y in margins)
    lo = sum(min(x, y) for x, y in margins)
    hi = sum(max(x, y) for x, y in margins)
    delta = abs(m)
    erase = reverse = None
    if m:
        for i, cost in enumerate(sorted(((x - y) * sign(m) for x, y in margins), reverse=True), 1):
            if cost <= 0:
                break
            delta -= cost
            if delta <= 0 and erase is None:
                erase = i
            if delta < 0:
                reverse = i
                break
    return dict(
        machine=m, human=h, mixed_low=lo, mixed_high=hi, min_erase=erase, min_reverse=reverse
    )


def holdout(cells):
    # Each eligible question/pair gets unit weight across all its ordered pairs of voters.
    den = tie = opp = Fraction()
    counts = Counter()
    for m, votes in cells:
        n = len(votes)
        if n < 2:
            continue
        counts["multiple_readers"] += 1
        if m == 0:
            continue
        counts["multiple_and_machine_decisive"] += 1
        counts["at_least_one_match"] += int(m in votes)
        counts["any_opposite_after_match"] += int(m in votes and -m in votes)
        w = Fraction(votes.count(m), n * (n - 1))
        den += w * (n - 1)
        tie += w * votes.count(0)
        opp += w * votes.count(-m)
    return dict(
        counts,
        weight=str(den),
        tie_weight=str(tie),
        opposite_weight=str(opp),
        tie_pct=rate(tie, den),
        opposite_pct=rate(opp, den),
        different_pct=rate(tie + opp, den),
    )


def reader_stats(vote_groups):
    groups = [votes for votes in vote_groups if len(votes) >= 2]
    values = Counter()
    for votes in groups:
        agree = sum(k * (k - 1) for k in Counter(votes).values())
        n = len(votes)
        values[Fraction(agree, n * (n - 1))] += 1
    return {
        "multiple": len(groups),
        "unanimous": values[1],
        "agreement_pct": rate(sum(v * c for v, c in values.items()), len(groups)),
        "agreement_distribution": {str(v): c for v, c in sorted(values.items())},
    }


def comparison_data(cache):
    machine, panel, _, stem, stats = paired(cache)
    judges = {j for votes in panel.values() for j in votes}
    data = {}
    for turn in (1, 2):
        for scope, universe in [
            ("all", set(range(81, 161))),
            ("stem", stem),
            ("physics", {141, 142}),
        ]:
            target = {key: v for key, v in panel.items() if key[0] in universe and key[1] == turn}
            if not target:
                continue
            cell = [(machine[key], list(v.values())) for key, v in target.items()]
            rec = dict(
                questions=len(universe),
                matched_cells=len(cell),
                votes=sum(len(v) for _, v in cell),
                exact_vote_matches=sum(v.count(m) for m, v in cell),
                aliases=len({j for v in target.values() for j in v}),
                majority_matches=sum(m == sign(sum(v)) for m, v in cell),
                human_ties=sum(sum(v) == 0 for _, v in cell),
                outright_conflicts=sum(sign(sum(v)) * m < 0 for m, v in cell),
                holdout=holdout(cell),
                readers=reader_stats([v for _, v in cell]),
            )
            if scope == "stem" and turn == 1:
                rec["readers_by_prompt"] = {
                    TOPICS[q - 141]: reader_stats(
                        [list(v.values()) for key, v in target.items() if key[0] == q]
                    )
                    for q in sorted(stem)
                }
            if scope == "all":
                pairs = []
                for a, b in combinations(MODELS, 2):
                    sub = {key: v for key, v in target.items() if key[2:] == (a, b)}
                    histogram = Counter(
                        (machine[key], sign(sum(v.values()))) for key, v in sub.items()
                    )
                    baseline = sign(sum(y * c for (x, y), c in histogram.items()))
                    loo = Counter()
                    for judge in judges:
                        kept = [
                            (machine[k], sign(sum(v.values()) - v.get(judge, 0)))
                            for k, v in sub.items()
                            if not (len(v) == 1 and judge in v)
                        ]
                        x, y = (sum(t[i] for t in kept) for i in range(2))
                        loo["different_human_sign"] += sign(y) != baseline
                        loo["opposite_leads"] += x * y < 0
                    pairs.append(
                        dict(
                            a=a,
                            b=b,
                            hist=[[x, y, c] for (x, y), c in sorted(histogram.items())],
                            loo=dict(loo),
                        )
                    )
                rec["pairs"] = pairs
            data[f"{scope}_turn_{turn}"] = rec
    return dict(source=stats, groups=data)


def draw_counts(margins):
    """All size-k subsets by signed final margin. Group identical changes."""
    from math import comb

    baseline = sum(x for x, y in margins)
    check(baseline != 0, "A starting lead is required")
    frequencies = Counter((y - x) * sign(baseline) for x, y in margins)
    states = {(0, abs(baseline)): 1}
    for change, n in sorted(frequencies.items()):
        extended = Counter()
        for i in range(n + 1):
            multiplicity = comb(n, i)
            for (k, margin), count in states.items():
                extended[k + i, margin + i * change] += multiplicity * count
        states = extended
    budgets = [Counter() for _ in range(len(margins) + 1)]
    for (k, value), count in states.items():
        budgets[k][sign(value)] += count
    for k, b in enumerate(budgets):
        check(sum(b.values()) == comb(len(margins), k), "Incomplete draw expansion")
    return budgets


def describe_draws(margins, stats):
    if not stats["machine"]:
        # Without an initial leader there is no defined reversal or first loss.
        return dict(first_loss=None, first_reversal=None, most_likely_loss=None,
                    seven=None, twenty_six=None, starting_tie=True)
    draws = draw_counts(margins)

    def counts(k):
        b = draws[k]
        return dict(questions=k, ties=b[0], reversals=b[-1], combinations=sum(b.values()))

    erase = next((i for i, d in enumerate(draws) if d[0] or d[-1]), None)
    reverse = next((i for i, d in enumerate(draws) if d[-1]), None)
    check(
        (erase, reverse) == (stats["min_erase"], stats["min_reverse"]),
        "Inconsistent switching counts",
    )
    best = max(
        range(len(draws)),
        key=lambda i: Fraction(draws[i][-1] + draws[i][0], sum(draws[i].values())),
    )
    return dict(
        first_loss=counts(erase) if erase else None,
        first_reversal=counts(reverse) if reverse else None,
        most_likely_loss=counts(best),
        seven=counts(7) if len(margins) >= 7 else None,
        twenty_six=counts(26) if len(margins) >= 26 else None,
    )


def report(data):
    summary = dict(source=data["mt"]["source"], healthbench=health_summary(data["health"]))
    pair_rows = []
    draws = []
    for scope, rec in data["mt"]["groups"].items():
        summary[scope] = {k: v for k, v in rec.items() if k != "pairs"}
        if "pairs" not in rec:
            continue
        rows = []
        for p in rec["pairs"]:
            margins = [(x, y) for x, y, count in p["hist"] for _ in range(count)]
            scores = changed(margins)
            draws.append(
                dict(turn=scope[-1], left=p["a"], right=p["b"], **describe_draws(margins, scores))
            )
            n = len(margins)
            missing = rec["questions"] - n
            rows.append(
                dict(
                    turn=scope[-1],
                    left=p["a"],
                    right=p["b"],
                    matched=n,
                    **scores,
                    full_human_low=scores["human"] - missing,
                    full_human_high=scores["human"] + missing,
                    **p["loo"],
                )
            )
        check(sum(r["matched"] for r in rows) == rec["matched_cells"], "Missing pair totals")
        pair_rows.extend(rows)
        for key, subset in [
            ("all_pairs", rows),
            ("without_gpt4", [r for r in rows if "gpt-4" not in (r["left"], r["right"])]),
        ]:
            summary[scope][key] = dict(
                pairs=len(subset),
                same_strict=sum(r["machine"] * r["human"] > 0 for r in subset),
                opposite_strict=sum(r["machine"] * r["human"] < 0 for r in subset),
                human_ties=sum(r["human"] == 0 for r in subset),
                machine_ties=sum(r["machine"] == 0 for r in subset),
                stable_mixed=sum(r["mixed_low"] > 0 or r["mixed_high"] < 0 for r in subset),
                stable_missing=sum(
                    r["full_human_low"] > 0 or r["full_human_high"] < 0 for r in subset
                ),
                stable_loo=sum(r["different_human_sign"] == 0 for r in subset),
            )
    return summary, pair_rows, draws


def outputs(data):
    def encode(obj):
        return (json.dumps(obj, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode()

    summary, pairs, draws = report(data)
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=list(pairs[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(pairs)
    return {
        "draws.json": encode(draws),
        "counts.json": encode(data),
        "summary.json": encode(summary),
        "leads.csv": stream.getvalue().encode(),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    where = parser.add_mutually_exclusive_group()
    where.add_argument("--online", action="store_true")
    where.add_argument("--cache", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.online or args.cache:
        data = {"mt": comparison_data(args.cache), "health": health_data(args.cache)}
    else:
        check(not args.write, "Writing requires --cache or --online")
        data = json.loads((ROOT / "counts.json").read_text())
    for name, raw in outputs(data).items():
        if args.write:
            (ROOT / name).write_bytes(raw)
        check((ROOT / name).read_bytes() == raw, "Unexpected bytes for " + name)
    print(
        "Verified",
        len(data["mt"]["groups"]),
        "MT-Bench groups and",
        data["health"]["items"],
        "HealthBench items",
    )
