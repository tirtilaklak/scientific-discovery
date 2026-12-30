"""Exhaustive checks of the fictional tasks and synthetic analysis fixtures."""
from copy import deepcopy
from datetime import timedelta
from fractions import Fraction
from functools import cache
from itertools import permutations, product
import unittest

import analyze
import reference as ref
import stimuli

BANK = ref.load_cases()
CASES = {c["id"]: c for c in BANK}


def direct(case, values):
    if case["study"] == "browser":
        return "pair" if sum(values) >= 2 else "none"
    left, right = case["base"]
    pairs = [r["j" if b else "m"] for r, b in zip(case["rows"], values)]
    gap = left - right + sum(a - b for a, b in pairs)
    return "left" if gap > 0 else "right" if gap < 0 else "tie"


def compatible(case, visible):
    return {direct(case, values) for values in product(
        *((True, False) if x is None else (x,) for x in visible))}


@cache
def evaluate(name, visible):
    """Independent science solver using score bounds and conditional means."""
    case = CASES[name]
    a, b = case["base"]
    low = high = a - b
    for x, row in zip(visible, case["rows"]):
        values = [row[k][0] - row[k][1] for k in ("j", "m")
                  if x is None or x == (k == "j")]
        low += min(values)
        high += max(values)
    if low > 0 or high < 0 or low == high:
        return Fraction(0), 0, None
    return min(trial(name, visible, i) for i, x in enumerate(visible) if x is None)


def trial(name, visible, i):
    a, b = [evaluate(name, visible[:i] + (x,) + visible[i + 1:]) for x in (False, True)]
    return 1 + (a[0] + b[0]) / 2, 1 + max(a[1], b[1]), i


class Tasks(unittest.TestCase):
    def test_generation_and_pairing(self):
        self.assertEqual(BANK, stimuli.generate())
        self.assertEqual(len(CASES), 12)
        for study, specs in (("browser", stimuli.BROWSER), ("science", stimuli.SCIENCE)):
            for pair, spec in enumerate(specs, 1):
                a, b = [CASES[f"{study}-{f}{pair}"] for f in "AB"]
                order = spec[-1]
                self.assertNotEqual(a["title"], b["title"])
                self.assertNotEqual(order, tuple(range(len(order))))
                self.assertEqual(sorted(order), list(range(len(a["rows"]))))
                self.assertEqual(a.get("base"), b.get("base"))
                self.assertEqual(b["truth"], [a["truth"][i] for i in order])
                for k, i in enumerate(order):
                    self.assertEqual(dict(a["rows"][i], name=b["rows"][k]["name"]), b["rows"][k])
                for bits in product((False, True), repeat=len(order)):
                    self.assertEqual(direct(a, bits), direct(b, [bits[i] for i in order]))

    def test_every_reveal_order_and_stopping_point(self):
        for c in BANK:
            n = len(c["rows"])
            self.assertEqual(len(c["states"]), 2 ** n)
            for path in permutations(range(n)):
                for count in range(n + 1):
                    opened = path[:count]
                    mask = sum(1 << i for i in opened)
                    visible = tuple(c["truth"][i] if i in opened else None for i in range(n))
                    possible = compatible(c, visible)
                    expected = next(iter(possible)) if len(possible) == 1 else None
                    hint = None
                    if not expected and c["study"] == "science":
                        hint = evaluate(c["id"], visible)[2]
                    if not expected and c["study"] == "browser":
                        auto = [row["auto"] for row in c["rows"]]
                        preferred = sum(auto) >= 2
                        hint = next(i for label in (preferred, not preferred)
                                    for i, x in enumerate(auto) if i not in opened and x == label)
                    self.assertEqual(ref.oracle(c, mask), (expected, hint))
                    for answer in ref.ANSWERS[c["study"]]:
                        self.assertEqual(ref.score(c, mask, answer),
                                         count if expected == answer else n + 1)

    def test_route_and_traps(self):
        for c in BANK:
            m = 0
            while ref.oracle(c, m)[0] is None:
                m |= 1 << ref.oracle(c, m)[1]
            expected = {"browser": [(2, "pair"), (4, "none"), (4, "pair")],
                        "science": [(1, "left"), (3, "tie"), (2, "right")]}
            self.assertEqual((m.bit_count(), ref.oracle(c, m)[0]), expected[c["study"]][c["pair"]-1])
            if c["study"] == "science" and c["pair"] in (1, 3):
                moves = [sum(abs(a-b) for a, b in zip(r["j"], r["m"])) for r in c["rows"]]
                biggest = moves.index(max(moves))
                hidden = (None,) * len(moves)
                self.assertGreater(trial(c["id"], hidden, biggest)[0], evaluate(c["id"], hidden)[0])
            if c["study"] == "browser":
                labels = [row["auto"] for row in c["rows"]]
                self.assertEqual(set(labels), {False, True})
                if c["pair"] > 1:
                    self.assertNotEqual(labels, c["truth"])

    def test_invalid_inputs(self):
        for mask in (True, -1, None, 0.0, 100):
            self.assertRaises(ValueError, ref.oracle, BANK[0], mask)
        self.assertRaises(ValueError, ref.score, BANK[0], 0, None)


def fixture(study="browser", guided=True, form="A", i=0):
    token = f"{int(guided):02x}{int(form == 'B'):02x}{i:028x}"
    items = []
    for pair in (1, 2, 3):
        name = f"{study}-{form}{pair}"
        c = CASES[name]
        items.append(dict(case=name, opened=list(range(len(c["rows"]))),
                          answer=direct(c, c["truth"])))
    return dict(protocol="Review-1.0", study=study, session=token, consent=True,
                arm="guided" if guided else "unaided", form=form, responses=items,
                received="2027-01-31T23:59:59.999Z")


class Analysis(unittest.TestCase):
    def test_release(self):
        early = analyze.RELEASE - timedelta(microseconds=1)
        self.assertNotIn("arms", analyze.summary([fixture()], early)["browser"])
        self.assertNotIn("arms", analyze.summary([], analyze.RELEASE)["science"])
        after = analyze.summary([fixture()], analyze.RELEASE)["browser"]
        self.assertNotIn("guided_minus_unaided", after)
        self.assertNotIn("arms", after)
        self.assertEqual(after["status"], "group results withheld")

    def test_means_and_penalties(self):
        guided = fixture("science")
        for response in guided["responses"]:
            response["opened"] = []
        batch = []
        for i in range(5):
            bad = fixture("science", i=i)
            bad["responses"] = guided["responses"]
            batch.extend([bad, fixture("science", False, "B", i), fixture("science", i=5+i)])
        out = analyze.summary(batch, analyze.RELEASE)["science"]
        diff = out["guided_minus_unaided"]
        self.assertEqual(diff["penalized_cost"], 0.5)
        self.assertEqual(diff["supported_fraction"], -0.5)
        self.assertEqual(diff["reveals"], -5 / 3)
        self.assertNotIn(guided["session"], str(out))

    def test_order_and_cap(self):
        import hashlib
        rows = [fixture(guided=i % 2 == 0, i=i) for i in range(21)]
        last = max(rows, key=lambda r: hashlib.sha256(r["session"].encode()).digest())
        last["responses"][0]["answer"] = "none"
        result = analyze.summary(rows, analyze.RELEASE)
        self.assertEqual(result, analyze.summary(rows[::-1], analyze.RELEASE))
        out = result["browser"]
        self.assertEqual(out["included"], 20)
        self.assertEqual(out["arms"][last["arm"]]["supported_fraction"], 1)
        last["received"] = "2027-01-15T12:01:01.000Z"
        out = analyze.summary(rows, analyze.RELEASE)["browser"]
        self.assertLess(out["arms"][last["arm"]]["supported_fraction"], 1)

    def test_small_cells(self):
        for arm in (True, False):
            rows = [fixture(guided=arm, i=i) for i in range(5)]
            rows += [fixture(guided=not arm, i=i) for i in range(4)]
            out = analyze.summary(rows, analyze.RELEASE)["browser"]
            self.assertNotIn("arms", out)
            self.assertNotIn("guided_minus_unaided", out)
            rows.append(fixture(guided=not arm, i=4))
            self.assertIn("arms", analyze.summary(rows, analyze.RELEASE)["browser"])

    def test_malformed(self):
        row = fixture()
        for change in (dict(study="unknown"), dict(arm="unaided"), dict(form="B"),
                       dict(consent=1), dict(protocol="Review-1.1"), dict(extra=True),
                       dict(session="A" * 32), dict(responses=row["responses"][::-1]),
                       dict(received=analyze.CLOSE), dict(received="2027-01-32T01:02:03.000Z"),
                       dict(received="2027-01-31T01:02:03Z"), dict(responses=[])):
            self.assertRaises(ValueError, analyze.validate, dict(row, **change), CASES)
        for change in (dict(opened=[0, 0]), dict(opened=[False]), dict(opened=[4]),
                       dict(opened=[-1]), dict(opened=[1.0]), dict(answer="tie")):
            broken = deepcopy(row)
            broken["responses"][0].update(change)
            self.assertRaises(ValueError, analyze.validate, broken, CASES)
        self.assertRaises(ValueError, analyze.summary, [row, row], analyze.RELEASE)
        self.assertRaises(ValueError, analyze.unique_keys, [("x", 0), ("x", 1)])


if __name__ == "__main__":
    unittest.main()
