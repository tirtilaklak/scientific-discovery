"""Offline answer key. A mask records opened rows, first row in the low bit."""
import json
from functools import cache
from pathlib import Path

FILE = Path(__file__).with_name("cases.json")
ANSWERS = {"browser": ("pair", "none"), "science": ("left", "right", "tie")}


def load_cases():
    return json.loads(FILE.read_text(encoding="utf-8"))


def outcome(case, world):
    """One set bit means a pass, or the J increments for BOTH models."""
    if case["study"] == "browser":
        return "pair" if world.bit_count() >= 2 else "none"
    left, right = case["base"]
    for i, row in enumerate(case["rows"]):
        a, b = row["j" if world & (1 << i) else "m"]
        left += a
        right += b
    return "tie" if left == right else "left" if left > right else "right"


def build_table(case):
    """Solve all possible information states before projecting to this fictional key."""
    n = len(case["rows"])
    worlds = tuple(range(1 << n))
    labels = [outcome(case, w) for w in worlds]
    browser = case["study"] == "browser"
    if browser:
        passes_first = sum(row["auto"] for row in case["rows"]) >= 2

    @cache
    def solve(group):
        label = labels[group[0]]
        if all(labels[w] == label for w in group):
            return 0, 0, None, label
        options = []
        for i in range(n):
            yes = tuple(w for w in group if w & (1 << i))
            no = tuple(w for w in group if not w & (1 << i))
            if not yes or not no:
                continue
            if browser:
                options.append((int(case["rows"][i]["auto"] != passes_first), i))
            else:
                a, b = solve(yes), solve(no)
                # Total cost divided by the common group size gives mean cost.
                options.append((len(group) + a[0] + b[0], 1 + max(a[1], b[1]), i))
        if browser:
            return 0, 0, min(options)[1], None
        return (*min(options), None)

    truth = sum(1 << i for i, bit in enumerate(case["truth"]) if bit)
    states = []
    for mask in worlds:
        compatible = tuple(w for w in worlds if (truth ^ w) & mask == 0)
        _, _, suggestion, answer = solve(compatible)
        states.append([answer, suggestion])
    return states


def oracle(case, mask):
    if type(mask) is not int or not 0 <= mask < 1 << len(case["rows"]):
        raise ValueError("Invalid reveal mask")
    return tuple(case["states"][mask])


def score(case, mask, answer):
    if answer not in ANSWERS[case["study"]]:
        raise ValueError("Invalid answer")
    supported, _ = oracle(case, mask)
    return mask.bit_count() if answer == supported else len(case["rows"]) + 1
