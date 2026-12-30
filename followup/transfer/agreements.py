"""Post hoc check of the crowd-agreement assumption, on the same pinned archive."""
from itertools import combinations
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from replay import URL, counts, panel, check


def agreement_check(models, rows, threshold):
    expert = [int(sum(v >= threshold for v in e) >= 2) for _, e in rows]
    truth = counts(models, expert)
    failed = passed = failed_challenges = passed_challenges = 0
    above = below = inside = 0
    for a, b in combinations(range(5), 2):
        lo = [int(min(r[a], r[b]) >= threshold) for r, _ in rows]
        hi = [int(max(r[a], r[b]) >= threshold) for r, _ in rows]
        failed += len(hi) - sum(hi)
        passed += sum(lo)
        failed_challenges += sum(t and not h for t, h in zip(expert, hi))
        passed_challenges += sum(l and not t for t, l in zip(expert, lo))
        for l, t, h in zip(counts(models, lo), truth, counts(models, hi)):
            above += t > h
            below += t < l
            inside += l <= t <= h
    return (sum(expert), failed_challenges, failed, passed_challenges, passed,
            above, inside, below)


if __name__ == '__main__':
    data = subprocess.check_output(['curl', '-fsSL', '--max-time', '90', URL])
    models, rows = panel(data)
    print('threshold expert_pass challenged_fail shared_fail challenged_pass shared_pass above inside below')
    for threshold, expected in [(5, (1422, 8810, 9915, 261, 2843, 158, 2, 0)),
                                (4, (1444, 3714, 4046, 812, 8422, 133, 17, 10))]:
        result = agreement_check(models, rows, threshold)
        check(result == expected, 'Unexpected totals')
        print(threshold, *result)
