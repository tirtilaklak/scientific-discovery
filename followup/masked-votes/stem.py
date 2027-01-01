"""Generate anonymous STEM comparisons and validate recorded two-order grades."""

import argparse
import json
import secrets
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze import rate, sign
from packet import INSTRUCTIONS, digest, unique, write_json
from source import check, paired

ORDERS = ("one", "two")
CREDIT = "MT-Bench, Zheng et al. via LMSYS https://huggingface.co/datasets/lmsys/mt_bench_human_judgments under CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ . Selected and reordered first turns, with original identifiers and grades removed."
SHARED = INSTRUCTIONS.replace(
    "Each item contains a user question and two candidate answers in random order.",
    "All items answer the same user question below. Each item gives two candidate answers in random order.",
)


def load(path):
    return json.loads(path.read_bytes(), object_pairs_hook=unique)


def selected(panel, stem):
    return {row for row in panel if row[0] in stem and row[1] == 1}


def pair(rec, j, text):
    row = tuple(rec["row"])
    a, b = row[2:]
    if bool(j) == rec["a_first"]:
        a, b = b, a
    return dict(id=rec["ids"][j], A=text[row][a][1][1], B=text[row][b][1][1])


def build(folder, cache, physics):
    _, p, text, stem, _ = paired(cache)
    expected = selected(p, stem)
    entries = load(physics / "withhold.json")["rows"] if physics else []
    reused = {tuple(rec["row"]) for rec in entries}
    check(not reused or reused == {r for r in expected if r[0] in (141, 142)}, "Bad prior packet")
    for row in sorted(expected - reused):
        entries.append(
            dict(
                row=row,
                a_first=bool(secrets.randbits(1)),
                ids=[secrets.token_hex(8) for _ in ORDERS],
            )
        )
    folder.mkdir(mode=0o700, parents=True)
    hashes = {}
    for j, name in enumerate(ORDERS):
        (folder / name).mkdir(mode=0o700)
        for q in sorted(stem):
            group = [r for r in entries if r["row"][0] == q]
            k = tuple(group[0]["row"])
            items = [pair(r, j, text) for r in group]
            secrets.SystemRandom().shuffle(items)
            contents = dict(
                instructions=SHARED, question=text[k][k[2]][0][1], items=items, credit=CREDIT
            )
            filename = f"{name}/{q}.json"
            hashes[filename] = write_json(folder / filename, contents)
            check(len((folder / filename).read_text()) < 70000, "Oversize packet")
    write_json(folder / "withhold.json", dict(rows=entries, packets=hashes))
    (folder / "SHA256SUMS").write_text("".join(f"{v}  {k}\n" for k, v in sorted(hashes.items())))
    print("Created", len(entries), "matched judgments per order")


def validate_packets(folder, cache):
    machine, panel, text, stem, _ = paired(cache)
    rows = load(folder / "withhold.json")
    expected = selected(panel, stem)
    check(
        len(expected) == len(rows["rows"]) == 105
        and {tuple(r["row"]) for r in rows["rows"]} == expected,
        "Unexpected items",
    )
    check(len({code for r in rows["rows"] for code in r["ids"]}) == 210, "Duplicate item ID")
    check(all(type(r["a_first"]) is bool for r in rows["rows"]), "Invalid order")
    for j, name in enumerate(ORDERS):
        for q in sorted(stem):
            filename = f"{name}/{q}.json"
            raw = (folder / filename).read_bytes()
            check(digest(raw) == rows["packets"][filename], "Packet hash changed")
            packet = load(folder / filename)
            check(
                packet["instructions"] == SHARED and packet["credit"] == CREDIT,
                "Changed instructions or credit",
            )
            items = {item["id"]: item for item in packet["items"]}
            group = [r for r in rows["rows"] if r["row"][0] == q]
            check(len(items) == len(group) == len(packet["items"]), "Wrong item count")
            for rec in group:
                row = tuple(rec["row"])
                check(packet["question"] == text[row][row[2]][0][1], "Prompt mismatch")
                check(items[rec["ids"][j]] == pair(rec, j, text), "Wrong answer or position")
    return machine, panel, rows, text


def read_votes(path, rows):
    out = {}
    hashes = {}
    expected_files = set()
    for j, name in enumerate(ORDERS):
        physics = ["physics"] if (path / name / "physics.json").exists() else [141, 142]
        for q in [*physics, *range(143, 151)]:
            prompts = (141, 142) if q == "physics" else (q,)
            expected = {r["ids"][j] for r in rows["rows"] if r["row"][0] in prompts}
            filename = f"{name}/{q}.json"
            expected_files.add(filename)
            file = path / filename
            check(file.is_file(), "Missing vote file " + filename)
            raw = file.read_bytes()
            grades = json.loads(raw, object_pairs_hook=unique)
            check(isinstance(grades, dict), "Expected a vote mapping")
            check(all(v in ("A", "B", "tie") for v in grades.values()), "Invalid choice")
            check(
                set(grades) == expected and not set(out) & set(grades), "Wrong IDs in " + filename
            )
            hashes[filename] = digest(raw)
            out.update(grades)
    found = {
        f.relative_to(path).as_posix()
        for f in path.rglob("*")
        if f.is_file() and f.suffix.lower() == ".json"
    }
    check(found == expected_files, "Extra vote file or mixed physics formats")
    return out, hashes


def paired_scores(machine, panel, rows, votes):
    records = []
    for r in rows["rows"]:
        row = tuple(r["row"])
        x, y = [
            {"A": 1, "B": -1, "tie": 0}[votes[r["ids"][j]]] * (-1 if bool(j) == r["a_first"] else 1)
            for j in range(2)
        ]
        records.append((row[0], x, y, machine[row], list(panel[row].values())))
    return records


def describe(records):
    from fractions import Fraction

    stats = Counter()
    readers = first = second = Fraction()
    for q, x, y, m, votes in records:
        ref = sign(sum(votes))
        n = len(votes)
        stats.update(
            dict(
                comparisons=1,
                votes=n,
                multiple_readers=n > 1,
                reference_ties=ref == 0,
                split_zero=ref == 0 and any(votes),
                GPT4_matches=m == ref,
                first_matches=x == ref,
                second_matches=y == ref,
                both_match=x == y == ref,
                both_miss=x != ref and y != ref,
                stable_miss=x == y != ref,
                order_stable=x == y,
                order_change=x != y,
                strict_switch_same_position=x * y == -1,
                tie_change=(x == 0) != (y == 0),
                both_tie=x == y == 0,
                first_tie=x == 0,
                second_tie=y == 0,
            )
        )
        first += Fraction(votes.count(x), n)
        second += Fraction(votes.count(y), n)
        if n > 1:
            readers += Fraction(sum(k * (k - 1) for k in Counter(votes).values()), n * (n - 1))
    size = len(records)
    check(
        size == stats["both_match"] + stats["stable_miss"] + stats["order_change"],
        "Score partition",
    )
    check(
        stats["order_change"] == stats["strict_switch_same_position"] + stats["tie_change"],
        "Order partition",
    )
    return dict(
        stats,
        both_match_pct=rate(stats["both_match"], size),
        first_vs_reader_pct=rate(first, size),
        second_vs_reader_pct=rate(second, size),
        reader_pair_agreement_pct=rate(readers, stats["multiple_readers"]),
    )


def judge_report(records):
    result = {}
    for name, cases in [("all", records), ("physics", [r for r in records if r[0] in (141, 142)])]:
        count = describe(cases)
        questions = sorted({r[0] for r in cases})
        by_q = {str(q): describe([r for r in cases if r[0] == q]) for q in questions}
        omit = [describe([r for r in cases if r[0] != q])["both_match_pct"] for q in questions]
        macro = round(
            100 * sum(c["both_match"] / c["comparisons"] for c in by_q.values()) / len(by_q), 5
        )
        result[name] = dict(
            count, prompt_average_both_match_pct=macro, omit_one_range_pct=[min(omit), max(omit)]
        )
        if name == "all":
            result["by_prompt"] = by_q
        result[name + "_single"] = describe([r for r in cases if len(r[-1]) == 1])
        result[name + "_multiple"] = describe([r for r in cases if len(r[-1]) >= 2])
    return result


def score(folder, cache, path):
    machine, panel, rows, _ = validate_packets(folder, cache)
    votes, hashes = read_votes(path, rows)
    data = judge_report(paired_scores(machine, panel, rows, votes))
    data.update(
        vote_hashes=hashes,
        packet_hashes=rows["packets"],
        key_hash=digest((folder / "withhold.json").read_bytes()),
    )
    print(json.dumps(data, indent=2, sort_keys=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--physics", type=Path)
    parser.add_argument("--score", type=Path)
    args = parser.parse_args()
    if args.score:
        score(args.folder, args.cache, args.score)
    else:
        build(args.folder, args.cache, args.physics)
