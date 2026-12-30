"""Check all ranking calls by enumerating the attainable margin signs with bitsets."""
from collections import Counter, defaultdict
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as stream:
        yield from csv.DictReader(stream)


def token(bits, zero, truth):
    if bits == 1 << zero:
        return "tie" if truth == 0 else "false_tie"
    if bits.bit_length() <= zero:
        leader = -1
    elif (bits >> (zero + 1)) << (zero + 1) == bits:
        leader = 1
    else:
        return "open"
    if truth == 0:
        return "human_tie"
    return "correct" if leader * truth > 0 else "reverse"


def audit():
    # Recover the 400-question sensitivity by adjusting for challenged agreements.
    extra = {}
    for row in read("complete.csv"):
        human = sum(int(row[k]) for k in ("n001", "n011", "n101", "n111"))
        extra[row["model"]] = (human + int(row["n110"]) - int(row["n001"]), human)
    if len(extra) != 8 or sum((a-c)*(b-d) > 0 for a, b in extra.values()
                              for c, d in extra.values()) != 54 or (
            extra["llama2-70b-chat"], extra["llama2-13b-base"]) != ((301, 289), (297, 290)):
        raise ValueError("Sensitivity totals differ")
    votes = {}
    expected = defaultdict(Counter)
    for r in read("votes.csv"):
        if r["sample"] != "TriviaQA":
            continue
        ballots = [tuple(map(int, k[1:])) for k, v in r.items()
                   if k.startswith("n") for _ in range(int(v))]
        # On a split the majority of three is the human vote.
        votes[r["first"], r["second"], r["model"]] = (
            sum(t[2] for t in ballots),
            sum(sum(t) >= 2 for t in ballots),
            sum(t[0] == t[1] == 1 for t in ballots),
            sum(t[0] != t[1] for t in ballots))
    for r in read("margins.csv"):
        pair = r["first"], r["second"]
        hl, sl, pl, dl = votes[*pair, r["left"]]
        hr, sr, pr, dr = votes[*pair, r["right"]]
        truth = hl - hr
        zero = 0
        bits = 1
        for k, v in r.items():
            if not k.startswith("d"):
                continue
            x, y = map(int, k[1:].split("_"))
            for _ in range(int(v)):
                bits = (bits << (1+x)) | (bits << (1+y))
                zero += 1
        expected[pair]["question_" + token(bits, zero, truth)] += 1
        bits = 1 << (zero + pl - pr)
        for _ in range(dl):
            bits |= bits << 1
        for _ in range(dr):
            bits |= bits >> 1
        expected[pair]["reply_" + token(bits, zero, truth)] += 1
        expected[pair]["split_" + token(1 << (zero + sl - sr), zero, truth)] += 1
    for r in read("results.csv"):
        counts = expected.pop((r["first"], r["second"]))
        if sum(counts.values()) != 108 or any(
            int(v) != counts[k] for k, v in r.items() if k.startswith(("question_", "reply_", "split_"))
        ):
            raise ValueError("Enumeration disagrees with results")
    if expected:
        raise ValueError("Missing result rows")


if __name__ == "__main__":
    audit()
    print("Attainable margin signs verified for all 1,980 comparisons under three policies.")
