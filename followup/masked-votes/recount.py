"""Alternative check. Use the exact question and two answers, without opening any key."""

import argparse
import csv
import io
import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import permutations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from source import check, read

ROOT = Path(__file__).resolve().parent
TOPICS = (
    "Superposition",
    "Satellite motion",
    "Photosynthesis",
    "Molecular biology",
    "Chemical reaction",
    "Heat transfer",
    "Bridge design",
    "Solar water heating",
    "Machine learning",
    "Settlement and agriculture",
)


def unique_dict(fields):
    check(len(dict(fields)) == len(fields), "Duplicate field")
    return dict(fields)


def load(file):
    return json.loads(file.read_bytes(), object_pairs_hook=unique_dict)


def signature(question, a, b):
    check(a != b, "Ambiguous answer pair")
    return (question, *sorted([a, b]))


def archive(cache):
    import pyarrow.parquet as pq

    humans = defaultdict(dict)
    automated = {}
    topics = {}
    source = map(json.loads, read("topics", cache).splitlines())
    names = {
        q["turns"][0]: TOPICS[q["question_id"] - 141] for q in source if q["category"] == "stem"
    }
    for label in ["machine", "human"]:
        table = pq.read_table(io.BytesIO(read(label, cache)), use_threads=False)
        for item in table.to_pylist():
            a, b = item["conversation_a"], item["conversation_b"]
            question = a[0]["content"]
            if item["turn"] != 1 or question not in names:
                continue
            if label == "human" and not item["judge"].startswith("expert_"):
                continue
            check(b[0]["content"] == question, "Prompt mismatch")
            key = signature(question, a[1]["content"], b[1]["content"])
            topics[key] = names[question]
            chosen = {
                "model_a": a[1]["content"],
                "model_b": b[1]["content"],
                "tie": None,
                "tie (inconsistent)": None,
            }[item["winner"]]
            if label == "machine":
                check(key not in automated, "Ambiguous transcript")
                automated[key] = chosen
            else:
                check(item["judge"] not in humans[key], "Repeated reviewer")
                humans[key][item["judge"]] = chosen
    check(
        len(humans) == 105 and len(automated) == 150 and set(humans) <= set(automated),
        "Missing or extra data",
    )
    return humans, automated, topics


def inputs(orders, physics, votes):
    cases = defaultdict(dict)
    roster = {
        f"{group}/{name}.json" for group in ("one", "two") for name in ("physics", *range(143, 151))
    }
    for judge in ("sol", "terra"):
        home = votes / judge
        files = {
            f.relative_to(home).as_posix()
            for f in home.rglob("*")
            if f.is_file() and f.suffix.lower() == ".json"
        }
        check(files == roster, "Unexpected response files")
    for group in ["one", "two"]:
        for name in ["physics", *map(str, range(143, 151))]:
            file = (
                physics / (group + ".json")
                if name == "physics"
                else orders / group / (name + ".json")
            )
            pack = load(file)
            by_judge = {
                judge: load(votes / judge / group / (name + ".json")) for judge in ("sol", "terra")
            }
            check(
                all(
                    set(records) == {x["id"] for x in pack["items"]}
                    for records in by_judge.values()
                ),
                "Wrong choice set",
            )
            for item in pack["items"]:
                a, b = item["A"], item["B"]
                k = signature(item.get("question", pack.get("question")), a, b)
                check(group not in cases[k], "Repeated comparison")
                cases[k][group] = a
                for judge, records in by_judge.items():
                    cases[k][judge, group] = {"A": a, "B": b, "tie": None}[records[item["id"]]]
    check(
        all(len(r) == 6 and r["one"] != r["two"] for r in cases.values()), "Orders did not reverse"
    )
    return cases


def pct(values):
    return round(float(sum(values) * 100 / len(values)), 5) if values else None


def summarize(cases, judge):
    vals = []
    reader = []
    first = []
    second = []
    for h, m, ref, q, u, v, w, z in cases:
        a, b = (u, v) if judge == "Sol" else (w, z)
        vals.append(
            dict(
                votes=len(h),
                multiple_readers=len(h) >= 2,
                reference_ties=ref is None,
                split_zero=ref is None and len(set(h)) > 1,
                GPT4_matches=m == ref,
                first_matches=a == ref,
                second_matches=b == ref,
                both_match=a == ref and b == ref,
                stable_miss=a == b and a != ref,
                both_miss=ref not in (a, b),
                order_change=a != b,
                order_stable=a == b,
                strict_switch_same_position=a != b and None not in (a, b),
                tie_change=(a, b).count(None) == 1,
                first_tie=a is None,
                second_tie=b is None,
                both_tie=(a, b) == (None, None),
            )
        )
        if len(h) > 1:
            pairs = list(permutations(h, 2))
            reader.append(Fraction(sum(x == y for x, y in pairs), len(pairs)))
        first.append(Fraction(h.count(a), len(h)))
        second.append(Fraction(h.count(b), len(h)))
    return dict(
        {k: sum(r[k] for r in vals) for k in vals[0]},
        comparisons=len(vals),
        both_match_pct=pct([r["both_match"] for r in vals]),
        first_vs_reader_pct=pct(first),
        second_vs_reader_pct=pct(second),
        reader_pair_agreement_pct=pct(reader),
    )


def judge_totals(cases, judge):
    out = {}
    for name, topics in [("all", TOPICS), ("physics", TOPICS[:2])]:
        sub = [r for r in cases if r[3] in topics]
        result = summarize(sub, judge)
        by_topic = {topic: summarize([r for r in sub if r[3] == topic], judge) for topic in topics}
        exclude = [
            summarize([r for r in sub if r[3] != topic], judge)["both_match_pct"]
            for topic in topics
        ]
        avg = pct([Fraction(x["both_match"], x["comparisons"]) for x in by_topic.values()])
        result.update(
            omit_one_range_pct=[min(exclude), max(exclude)], prompt_average_both_match_pct=avg
        )
        out[name] = result
        out[name + "_single"] = summarize([r for r in sub if len(r[0]) == 1], judge)
        out[name + "_multiple"] = summarize([r for r in sub if len(r[0]) > 1], judge)
        if name == "all":
            out["topics"] = by_topic
    return out


def overlap(rows):
    hits = []
    for h, m, ref, q, u, v, w, z in rows:
        one = (u, v) == (ref, ref)
        two = (w, z) == (ref, ref)
        same = len({u, v, w, z}) == 1
        hits.append(
            dict(
                pairs=1,
                both=one and two,
                only_sol=one and not two,
                only_terra=two and not one,
                neither=not one and not two,
                first_agree=u == w,
                second_agree=v == z,
                four_agree=same,
                four_agree_ref_ties=same and ref is None and u is not None,
                four_agree_model_ties=same and ref is not None and u is None,
                four_agree_opposite=same and u != ref and None not in (u, ref),
                ref_ties=ref is None,
                sol_inconsistency_as_tie=ref == (u if u == v else None),
                terra_inconsistency_as_tie=ref == (w if w == z else None),
            )
        )
    return {k: sum(r[k] for r in hits) for k in hits[0]}


def tail(n, k, budget, count):
    # Sequential draws with rational probabilities, without replacement.
    probabilities = {0: Fraction(1)}
    for draw in range(budget):
        new = defaultdict(Fraction)
        for seen, v in probabilities.items():
            p = Fraction(k - seen, n - draw)
            if v * p:
                new[seen + 1] += v * p
            if v * (1 - p):
                new[seen] += v * (1 - p)
        probabilities = new
    check(sum(probabilities.values()) == 1, "Random draw weights")
    return round(float(100 * sum(v for k, v in probabilities.items() if k >= count)), 5)


def check_review(sub, start, rule, expected):
    origin = 4 if start == "Sol" else 6
    positions = {
        "first_orders_differ": (4, 6),
        "sol_changes": (4, 5),
        "terra_changes": (6, 7),
        "any_difference": (4, 5, 6, 7),
    }[rule]
    flagged = {i for i, r in enumerate(sub) if len({r[k] for k in positions}) > 1}
    base = {i for i, r in enumerate(sub) if r[2] != r[origin]}
    tied = {i for i, r in enumerate(sub) if r[2] is None}
    missed = base - flagged
    judge_tied = {i for i, r in enumerate(sub) if r[origin] is None}
    answers = dict(
        pairs=len(sub),
        review=len(flagged),
        initial_differences=len(base),
        caught=len(flagged & base),
        remaining=len(missed),
        random_at_least_pct=tail(len(sub), len(base), len(flagged), len(flagged & base)),
        remaining_reference_ties=len(missed & tied),
        remaining_opposite=len(missed - tied - judge_tied),
        remaining_model_ties=len(missed & judge_tied),
        random_expected_caught=round(float(Fraction(len(flagged) * len(base), len(sub))), 5),
    )
    check(all(float(expected[k]) == v for k, v in answers.items()), "Incorrect policy summary")


def disjoint_recount(human, topics, raw):
    """Pair the first remaining answer with each possible partner and recurse."""
    saved = load(ROOT / "disjoint.json")
    counts = Counter()
    tables = defaultdict(dict)
    for key, item in raw.items():
        votes = list(human[key].values())
        choices = [item[model, order] for model in ("sol", "terra") for order in ("one", "two")]
        check(None not in choices, "This comparison only covers the recorded strict choices")
        preferred = choices[0]
        other = key[1] if preferred == key[2] else key[2]
        agree = choices.count(preferred) == 4
        opposite = agree and votes.count(other) > votes.count(preferred)
        tied = agree and votes.count(other) == votes.count(preferred)
        if opposite:
            counts[votes.count(other), votes.count(preferred), votes.count(None)] += 1
        tables[topics[key]][key[1:]] = (not agree, opposite, tied, opposite and len(votes) == 1)
    check(
        saved["opposite_panels"] == [[*k, v] for k, v in sorted(counts.items())],
        "Vote panel mismatch",
    )

    def matchings(answers, table):
        if not answers:
            yield (0, 0, 0, 0)
            return
        for j in range(1, len(answers)):
            edge = answers[0], answers[j]
            if edge in table:
                for rest in matchings(answers[1:j] + answers[j + 1 :], table):
                    yield tuple(x + y for x, y in zip(table[edge], rest))

    check(set(saved["questions"]) == set(tables), "Pairing coverage")
    for topic, table in tables.items():
        answers = sorted({v for edge in table for v in edge})
        check(len(answers) == 6, "Expected six answer texts")
        ways = Counter(matchings(answers, table))
        observed = dict(
            pairs=len(table),
            flags=sum(x[0] for x in table.values()),
            opposite=sum(x[1] for x in table.values()),
            ties=sum(x[2] for x in table.values()),
            pairings=[[*k, v] for k, v in sorted(ways.items())],
        )
        check(saved["questions"][topic] == observed, "Disjoint pairing mismatch")


def run(args):
    human, auto, topics = archive(args.cache)
    raw = inputs(args.orders, args.physics, args.votes)
    check(human.keys() == raw.keys(), "Incomplete coverage")
    disjoint_recount(human, topics, raw)
    cases = []
    for k, r in raw.items():
        votes = list(human[k].values())
        a, b = k[1:]
        x, y = votes.count(a), votes.count(b)
        ref = a if x > y else b if y > x else None
        cases.append(
            (
                votes,
                auto[k],
                ref,
                topics[k],
                r["sol", "one"],
                r["sol", "two"],
                r["terra", "one"],
                r["terra", "two"],
            )
        )
    report = load(ROOT / "judges.json")
    policies = list(csv.DictReader((ROOT / "review.csv").read_text().splitlines()))
    extra = report["extra_checks"]
    pool = [r for r in cases if r[4] == r[6]]
    disagreements = [r for r in pool if r[4] != r[2]]
    checks = [r for r in pool if r[4] != r[5] or r[6] != r[7]]
    caught = [r for r in checks if r[4] != r[2]]
    check(
        [extra[k] for k in ["pool", "differences", "budget", "caught"]]
        == list(map(len, [pool, disagreements, checks, caught])),
        "Extra checks",
    )
    check(
        extra["random_at_least_pct"]
        == tail(len(pool), len(disagreements), len(checks), len(caught)),
        "Extra checks tail",
    )
    for r in report["omitted_topic"]:
        check_review([line for line in cases if line[3] != r["scope"]], r["start"], r["rule"], r)
    for judge in ("Sol", "Terra"):
        check(report[judge] == judge_totals(cases, judge), "Judge report mismatch")
    for scope, subset in [("STEM", cases), ("Physics", [r for r in cases if r[3] in TOPICS[:2]])]:
        groups = {
            "all": subset,
            "single": [r for r in subset if len(r[0]) == 1],
            "unanimous_multiple": [r for r in subset if len(r[0]) > 1 and len(set(r[0])) == 1],
            "divided_multiple": [r for r in subset if len(set(r[0])) > 1],
            "tied_human": [r for r in subset if r[2] is None],
            "strict_human": [r for r in subset if r[2] is not None],
        }
        check(
            report["joint"][scope] == {name: overlap(lines) for name, lines in groups.items()},
            "Overlapping results",
        )
        for policy in policies:
            if policy["scope"] == scope:
                check_review(subset, policy["start"], policy["rule"], policy)
    print(
        "Derived 420 decisions from 36 files without using a key. Both reports, 16 scenarios and disjoint pair counts matched."
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--orders", type=Path, required=True)
    p.add_argument("--physics", type=Path, required=True)
    p.add_argument("--votes", type=Path, required=True)
    p.add_argument("--cache", type=Path)
    run(p.parse_args())
