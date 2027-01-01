"""Count reviews without reusing answer texts. Publish only aggregate counts."""

from collections import Counter
from itertools import combinations
from math import prod

from source import TOPICS, check


def pairing_counts(edges):
    """For six answers try each three-edge subset. No answer may appear twice."""
    counts = Counter()
    for trio in combinations(edges, 3):
        if len(set().union(*trio)) == 6:
            counts[tuple(map(sum, zip(*(edges[e] for e in trio))))] += 1
    check(0 < sum(counts.values()) <= 15, "No complete pairing or too many pairings")
    return counts


def profiles(records, sol, terra, text):
    tables = {topic: {} for topic in TOPICS}
    panels = Counter()
    for rec, s, t in zip(records, sol, terra, strict=True):
        key = tuple(rec["row"])
        q, _, a, b = key
        edge = frozenset((text[key][a][1][1], text[key][b][1][1]))
        by_answer = tables[TOPICS[q - 141]]
        check(len(edge) == 2 and edge not in by_answer, "Ambiguous pair")
        choices = s[1], s[2], t[1], t[2]
        # These particular runs never chose a tie. A future run with model ties needs its own categories.
        check(0 not in choices, "This check describes the archived strict model choices only")
        votes = s[4]
        flagged = len(set(choices)) != 1
        opposite = not flagged and sum(votes) * s[1] < 0
        tied = not flagged and sum(votes) == 0
        if opposite:
            panels[votes.count(-s[1]), votes.count(s[1]), votes.count(0)] += 1
        by_answer[edge] = (flagged, opposite, tied, opposite and len(votes) == 1)

    data = {}
    all_text = set()
    for topic, edges in tables.items():
        answers = set().union(*edges)
        check(
            len(answers) == 6 and answers.isdisjoint(all_text),
            "Expected six distinct answers per question",
        )
        all_text.update(answers)
        hist = pairing_counts(edges)
        data[topic] = dict(
            pairs=len(edges),
            flags=sum(item[0] for item in edges.values()),
            opposite=sum(item[1] for item in edges.values()),
            ties=sum(item[2] for item in edges.values()),
            pairings=[[*line, n] for line, n in sorted(hist.items())],
        )
    return dict(
        questions=data,
        opposite_panels=[[*key, count] for key, count in sorted(panels.items())],
        pairing_columns=[
            "flagged",
            "missed_opposite",
            "missed_tie",
            "missed_opposite_one_voter",
            "ways",
        ],
        panel_columns=["for_human_winner", "for_model_winner", "tie", "pairs"],
    )


def summary(data, report):
    questions = data["questions"]
    check(set(questions) == set(TOPICS), "Question roster")
    full = report["joint"]["STEM"]
    totals = full["all"]
    check(sum(r["pairs"] for r in questions.values()) == totals["pairs"], "Pair coverage")
    check(
        sum(r["flags"] for r in questions.values()) == totals["pairs"] - totals["four_agree"],
        "Flag count",
    )
    for field, key in [("opposite", "four_agree_opposite"), ("ties", "four_agree_ref_ties")]:
        check(sum(r[field] for r in questions.values()) == totals[key], "Missed outcome")
    panels = data["opposite_panels"]
    classes = Counter()
    for a, b, t, n in panels:
        check(
            all(type(x) is int and x >= 0 for x in (a, b, t, n)) and a > b and n > 0,
            "Invalid winner profile",
        )
        classes[
            "single"
            if a + b + t == 1
            else "unanimous_multiple"
            if b + t == 0
            else "divided_multiple"
        ] += n
    for group in ("single", "unanimous_multiple", "divided_multiple"):
        check(classes[group] == full[group]["four_agree_opposite"], "Opposite panel count")

    results = dict(
        questions_with_missed_opposite=sum(r["opposite"] > 0 for r in questions.values()),
        questions_with_missed_difference=sum(
            r["opposite"] + r["ties"] > 0 for r in questions.values()
        ),
    )
    for label in ("all_pairs", "agreements_only"):
        per_question = []
        for topic, r in questions.items():
            check(r["pairs"] == report["Sol"]["topics"][topic]["comparisons"], "Question size")
            hist = Counter()
            for f, o, t, s, n in r["pairings"]:
                check(
                    all(type(x) is int and x >= 0 for x in (f, o, t, s, n)) and n > 0,
                    "Bad pairing values",
                )
                check(
                    f + o + t <= 3
                    and s <= o
                    and f <= r["flags"]
                    and o <= r["opposite"]
                    and t <= r["ties"],
                    "Impossible pairing",
                )
                if label == "all_pairs" or f == 0:
                    hist[o, t, s] += n
            check(1 <= sum(hist.values()) <= 15, "Invalid number of complete pairings")
            per_question.append(hist)

        def bounds(fn, per_question=per_question):
            by_prompt = [[fn(*outcome) for outcome in hist] for hist in per_question]
            return [sum(map(min, by_prompt)), sum(map(max, by_prompt))]

        results[label] = dict(
            selections=prod(sum(hist.values()) for hist in per_question),
            pairs=3 * len(per_question),
            missed_opposite=bounds(lambda o, t, s: o),
            missed_ties=bounds(lambda o, t, s: t),
            missed_differences=bounds(lambda o, t, s: o + t),
            missed_opposite_one_voter=bounds(lambda o, t, s: s),
        )
    return results
