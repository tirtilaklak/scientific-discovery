"""Independent small-case enumeration and packet integrity checks."""

import json
import sys
import tempfile
import unittest
from collections import Counter
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, permutations, product
from math import comb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import disjoint
from analyze import changed, draw_counts, health_summary, holdout, sign
from compare import overlap, policies, random_draw, verify
from packet import unique
from source import normalize

from stem import describe, read_votes

ROOT = Path(__file__).resolve().parent


class Tests(unittest.TestCase):
    def test_small_panels(self):
        for n in range(1, 5):
            for m in combinations_with_replacement(product([-1, 0, 1], repeat=2), n):
                stats = changed(m)
                all_margins = [
                    (sum(flags), sum(row[flag] for row, flag in zip(m, flags)))
                    for flags in product([0, 1], repeat=n)
                ]
                self.assertEqual(
                    (stats["mixed_low"], stats["mixed_high"]),
                    (min(v for k, v in all_margins), max(v for k, v in all_margins)),
                )
                direction = sign(sum(a for a, b in m))
                if not direction:
                    continue
                counts = draw_counts(m)
                for k in range(n + 1):
                    self.assertEqual(
                        counts[k], Counter(sign(direction * v) for t, v in all_margins if t == k)
                    )
                self.assertEqual(
                    stats["min_erase"],
                    min((k for k, v in all_margins if direction * v <= 0), default=None),
                )
                self.assertEqual(
                    stats["min_reverse"],
                    min((k for k, v in all_margins if direction * v < 0), default=None),
                )

    def test_draw_report_without_a_lead_or_enough_rows(self):
        from analyze import describe_draws
        margins = [(1, 1), (-1, 1)]
        result = describe_draws(margins, changed(margins))
        self.assertTrue(result["starting_tie"])
        self.assertIsNone(result["first_loss"])
        m = [(1, -1)]
        result = describe_draws(m, changed(m))
        self.assertIsNone(result["seven"])
        self.assertIsNone(result["twenty_six"])
        self.assertEqual(result["first_reversal"]["questions"], 1)

    def test_completion_identity(self):
        import analyze
        from unittest.mock import patch
        rows = [dict(prompt_id=i, completion_id=1, rubric="r", category="example",
                     prompt=[], completion=str(i), anonymized_physician_ids=["x","y","z"],
                     binary_labels=[True,False,True]) for i in (1,2)]
        with patch.object(analyze,"read",return_value="\n".join(map(json.dumps,rows))):
            with self.assertRaisesRegex(ValueError, "Completion ID is reused"):
                analyze.health_data(None)

    def test_uniform_draws(self):
        # Count target cases directly by the differing grades among the 66 paired questions.
        draws = json.loads((ROOT / "draws.json").read_bytes())
        target = next(
            r
            for r in draws
            if r["turn"] == "1" and r["left"] == "gpt-3.5-turbo" and r["right"] == "vicuna-13b-v1.2"
        )
        self.assertEqual(
            target["first_loss"],
            dict(questions=13, combinations=comb(66, 13), ties=comb(12, 10), reversals=0),
        )
        ways = comb(3, 2) + comb(12, 10) * 35
        self.assertEqual(
            target["first_reversal"],
            dict(questions=14, combinations=comb(66, 14), ties=ways, reversals=comb(12, 11)),
        )

    def test_uniform_review(self):
        for n in range(1, 9):
            for k in range(n + 1):
                for reviewed in range(n + 1):
                    counts = [
                        sum(x < k for x in sample) for sample in combinations(range(n), reviewed)
                    ]
                    for found in set(counts):
                        expected = round(100 * sum(i >= found for i in counts) / len(counts), 5)
                        self.assertEqual(
                            expected, random_draw(n, k, reviewed, found)["random_at_least_pct"]
                        )

    def test_all_judge_tie_patterns(self):
        for s1, s2, t1, t2, vote in product([-1, 0, 1], repeat=5):
            rows = [(s1, s2, t1, t2, [vote])]
            x = overlap(rows)
            self.assertEqual(x["four_agree"], int(len(set((s1, s2, t1, t2))) == 1))
            self.assertEqual(
                x["four_agree"],
                sum(
                    x[k]
                    for k in [
                        "both",
                        "four_agree_ref_ties",
                        "four_agree_opposite",
                        "four_agree_model_ties",
                    ]
                ),
            )
            for rule in policies("STEM", rows):
                self.assertEqual(
                    rule["remaining"],
                    sum(
                        rule[k]
                        for k in [
                            "remaining_reference_ties",
                            "remaining_model_ties",
                            "remaining_opposite",
                        ]
                    ),
                )
                if rule["rule"] == "any_difference":
                    self.assertEqual(rule["remaining"], int(s1 == s2 == t1 == t2 and s1 != vote))

    def test_report_rejects_changes(self):
        import csv

        scores = json.loads((ROOT / "judges.json").read_bytes())
        rows = list(csv.DictReader((ROOT / "review.csv").read_text().splitlines()))
        verify(scores, rows)
        for path in (
            ("joint", "STEM", "single", "both"),
            ("Sol", "physics", "stable_miss"),
            ("Terra", "all", "order_change"),
        ):
            group = scores
            for key in path[:-1]:
                group = group[key]
            group[path[-1]] += 1
            with self.assertRaises(ValueError):
                verify(scores, rows)
            group[path[-1]] -= 1
        with self.assertRaises(ValueError):
            verify(scores, rows[1:])
        from copy import deepcopy

        bad = deepcopy(scores)
        bad["omitted_topic"][0] = bad["omitted_topic"][1]
        with self.assertRaises(ValueError):
            verify(bad, rows)
        for field, val in (
            ("first_vs_reader_pct", 2000.0),
            ("second_vs_reader_pct", 1.0),
            ("first_tie", 0.0),
        ):
            bad = deepcopy(scores)
            bad["Sol"]["all"][field] = val
            with self.assertRaises(ValueError):
                verify(bad, rows)
        altered = deepcopy(rows)
        full = next(r for r in altered if r["scope"] == "STEM" and r["rule"] == "any_difference")
        full["remaining_reference_ties"], full["remaining_opposite"] = (
            full["remaining_opposite"],
            full["remaining_reference_ties"],
        )
        with self.assertRaises(ValueError):
            verify(scores, altered)
        rows[0]["remaining"] = "0"
        with self.assertRaises(ValueError):
            verify(scores, rows)

    def test_reader_pairs(self):
        for n in range(2, 7):
            for votes in combinations_with_replacement([-1, 0, 1], n):
                for initial in (-1, 1):
                    result = holdout([(initial, list(votes))])
                    actual = Counter(b for a, b in permutations(votes, 2) if a == initial)
                    den = n * (n - 1)
                    self.assertEqual(
                        Fraction(result["weight"]), Fraction(sum(actual.values()), den)
                    )
                    self.assertEqual(
                        Fraction(result["opposite_weight"]), Fraction(actual[-initial], den)
                    )
                    self.assertEqual(Fraction(result["tie_weight"]), Fraction(actual[0], den))

    def test_physician_triples(self):
        d = json.loads((ROOT / "counts.json").read_bytes())["health"]
        result = health_summary(d)
        for name in ["exactly_three", "equal_item", "pooled_triples"]:
            agreements = Counter()
            disagreements = Counter()
            for n, k, count in d["panels"]:
                if n < 3 or (name == "exactly_three" and n != 3):
                    continue
                triples = list(permutations([0] * (n - k) + [1] * k, 3))
                weight = Fraction(count, len(triples) if name != "pooled_triples" else 1)
                for a, b, c in triples:
                    if a == b:
                        agreements[a] += weight
                        if a != c:
                            disagreements[a] += weight
            for side in (0, 1):
                self.assertEqual(
                    Fraction(result[name]["agreement_weights"][side]), agreements[side]
                )
                self.assertEqual(
                    Fraction(result[name]["dissent_weights"][side]), disagreements[side]
                )

    def test_normalization(self):
        def convo(answer):
            return [dict(role="user", content="prompt"), dict(role="assistant", content=answer)] * 2

        row = dict(
            model_a="gpt-4",
            model_b="claude-v1",
            winner="model_a",
            turn=1,
            question_id=141,
            conversation_a=convo("First"),
            conversation_b=convo("Second"),
        )
        mirror = dict(
            row,
            model_a=row["model_b"],
            model_b=row["model_a"],
            winner="model_b",
            conversation_a=row["conversation_b"],
            conversation_b=row["conversation_a"],
        )
        self.assertEqual(normalize(row, True), normalize(mirror, False))
        self.assertNotEqual(
            normalize(row, True), normalize(dict(mirror, conversation_a=convo("Second ")), False)
        )
        with self.assertRaises(ValueError):
            normalize(dict(row, winner="tie (inconsistent)"), False)
        self.assertEqual(normalize(dict(row, winner="tie (inconsistent)"), True)[2], 0)

    def test_judge(self):
        cases = [
            (141, 1, -1, 1, [1, 1]),
            (142, 0, 0, 1, [1, -1]),
            (143, 0, -1, 0, [0]),
            (144, -1, -1, 1, [1]),
        ]
        result = describe(cases)
        self.assertEqual(result["both_match"], 1)
        self.assertEqual(result["strict_switch_same_position"], 1)
        self.assertEqual(result["tie_change"], 1)
        self.assertEqual(result["reader_pair_agreement_pct"], 50)
        self.assertEqual(result["stable_miss"], 1)
        self.assertEqual(result["split_zero"], 1)
        self.assertEqual(result["both_miss"], 1)

    def test_disjoint_count(self):
        # A fixed edge appears in 3 of the 15 ways to pair six distinct answers.
        table = {frozenset(edge): (0, 0, 0, 0) for edge in combinations(range(6), 2)}
        table[frozenset((0, 1))] = (0, 1, 0, 1)
        self.assertEqual(
            disjoint.pairing_counts(table), Counter({(0, 1, 0, 1): 3, (0, 0, 0, 0): 12})
        )
        # The three edges sharing one endpoint cannot form a complete pairing.
        with self.assertRaises(ValueError):
            disjoint.pairing_counts({edge: value for edge, value in table.items() if 0 in edge})

    def test_disjoint_summaries(self):
        data = json.loads((ROOT / "disjoint.json").read_bytes())
        saved = json.loads((ROOT / "judges.json").read_bytes())
        self.assertEqual(disjoint.summary(data, saved), data["summary"])
        subset = data["summary"]["agreements_only"]
        self.assertEqual(subset["selections"], 2 * 2 * 4 * 1 * 4 * 6 * 8 * 3 * 3 * 4)
        self.assertEqual(subset["missed_opposite"], [2, 8])
        self.assertEqual(subset["missed_differences"], [4, 13])
        self.assertEqual(
            data["summary"]["all_pairs"]["selections"], 2 * 7 * 4 * 2 * 4 * 7 * 8 * 5 * 7 * 5
        )
        data["opposite_panels"][0][-1] += 1
        with self.assertRaises(ValueError):
            disjoint.summary(data, saved)
        data["opposite_panels"][0][-1] -= 1
        data["questions"]["Superposition"]["pairings"][0][0] = 4
        with self.assertRaises(ValueError):
            disjoint.summary(data, saved)

    def test_vote_file_roster(self):
        rows = {"rows": [dict(row=[q], ids=[f"{q}a", f"{q}b"]) for q in range(141, 151)]}
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            for order, side in (("one", "a"), ("two", "b")):
                (folder / order).mkdir()
                for q in range(141, 151):
                    (folder / order / f"{q}.json").write_text(json.dumps({str(q) + side: "A"}))
            self.assertEqual(len(read_votes(folder, rows)[0]), 20)
            one = folder / "one"
            a, b = one / "141.json", one / "142.json"
            both = one / "physics.json"
            both.write_text(json.dumps({"141a": "A", "142a": "A"}))
            with self.assertRaises(ValueError):
                read_votes(folder, rows)
            both.unlink()
            swapped = a.read_text(), b.read_text()
            a.write_text(swapped[1])
            b.write_text(swapped[0])
            with self.assertRaises(ValueError):
                read_votes(folder, rows)
            a.unlink()
            b.unlink()
            both.write_text(json.dumps({"141a": "A", "142a": "A"}))
            self.assertEqual(len(read_votes(folder, rows)[0]), 20)
            (one / "other.json").write_text("{}")
            with self.assertRaises(ValueError):
                read_votes(folder, rows)

    def test_missing_invalid_or_duplicate(self):
        with self.assertRaises(ValueError):
            json.loads('{"a":"A","a":"B"}', object_pairs_hook=unique)
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            (folder / "one").mkdir()
            item = folder / "one" / "physics.json"
            rows = {"rows": [dict(row=[141], ids=["first", "second"])]}
            for invalid in [{}, {"x": "B"}, {"first": "bad"}, {"first": "tie", "second": "A"}]:
                item.write_text(json.dumps(invalid))
                with self.assertRaises(ValueError):
                    read_votes(folder, rows)


if __name__ == "__main__":
    unittest.main()
