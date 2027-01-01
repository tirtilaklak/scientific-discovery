"""Separate the marginal effect of reversing order from first-pass disagreement."""
import json
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from pack import ROWS
from decode import strict

choices = json.loads((here / "decisions.json").read_text(), object_pairs_hook=strict)
refs = json.loads((here / "references.json").read_text())
if choices["columns"] != ["sol_a", "sol_b", "terra_a", "terra_b"]:
    raise ValueError("Changed column order")
if [r[0] for r in refs] != list(ROWS) or len(refs) != 40 or len({x[0] for x in refs}) != 40:
    raise ValueError("Expected 40 distinct pairs")
buckets = {k: [] for k in ("first split", "reversal only", "stable")}
by_line = dict(zip(ROWS, choices["decisions"], strict=True))
for line, left, ties, right, sign, _ in refs:
    a, b, c, d = by_line[line]
    if any(type(x) is not int or x not in (-1, 0, 1) for x in (a, b, c, d)):
        raise ValueError("Invalid sign")
    if (left, ties, right, sign) not in ((3, 0, 0, -1), (0, 0, 3, 1)):
        raise ValueError("Expected three retained scores in one direction")
    group = "first split" if a != c else "reversal only" if a != b or c != d else "stable"
    if group == "stable" and a == 0:
        raise ValueError("An all-tie row cannot count as a strict choice")
    buckets[group].append((line, a == -sign, c == -sign))
splits, extra, stable = buckets.values()
if ([r[0] for r in splits] != [26457, 27781, 30264] or [r[0] for r in extra] != [29459]
        or by_line[29459] != [1, 0, 1, 1]
        or [n for n, x, y in stable if x and y] != [26690, 27193, 27859, 28064, 30253, 30477]):
    raise ValueError("Unexpected identities for flagged or opposite cases")
checks = {}
for key, values in buckets.items():
    counts = (len(values), sum(x for _, x, _ in values), sum(y for _, _, y in values),
              sum(x and y for _, x, y in values))
    checks[key] = counts
    print(key, "pairs, Sol opposite, Terra opposite, both opposite:", counts)
    if key != "stable":
        print("Source lines:", [x[0] for x in values])
if list(checks.values()) != [(3, 1, 2, 0), (1, 1, 1, 1), (36, 6, 6, 6)]:
    raise ValueError("Unexpected incremental screen counts")
