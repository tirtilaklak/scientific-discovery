"""Read the private JSON array after withdrawals on stdin. Emit aggregates only."""
from datetime import datetime, timezone
from fractions import Fraction
import hashlib
import json
import re
import sys

from reference import ANSWERS, load_cases, score
from stimuli import generate

PROTOCOL = "Review-1.0"
CLOSE = "2027-02-01T00:00:00.000Z"
RELEASE = datetime(2027, 2, 8, tzinfo=timezone.utc)
CAP = 20
ARMS = ("unaided", "guided")
METRICS = ("penalized_cost", "supported_fraction", "reveals")
FIELDS = {"protocol", "study", "session", "consent", "arm", "form", "responses", "received"}


def require(valid, message):
    if not valid:
        raise ValueError(message)


def validate(row, cases):
    require(type(row) is dict and set(row) == FIELDS, "Invalid row fields")
    require(row["protocol"] == PROTOCOL and row["consent"] is True, "Invalid protocol or consent")
    study, token, received = row["study"], row["session"], row["received"]
    require(type(study) is str and study in ANSWERS, "Unknown study")
    require(type(token) is str and re.fullmatch(r"[0-9a-f]{32}", token), "Invalid session")
    raw = bytes.fromhex(token)
    require(row["arm"] == ARMS[raw[0] % 2] and row["form"] == "AB"[raw[1] % 2],
            "Assignment mismatch")
    require(type(received) is str and re.fullmatch(
        r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}\.[0-9]{3}Z", received),
        "Invalid receipt format")
    try:
        datetime.fromisoformat(received.replace("Z", "+00:00"))
    except ValueError:
        raise ValueError("Invalid receipt date") from None
    require(received < CLOSE, "Submission at or after close")
    responses = row["responses"]
    require(type(responses) is list and len(responses) == 3, "Incomplete submission")
    for pair, response in enumerate(responses, 1):
        require(type(response) is dict and set(response) == {"case", "opened", "answer"},
                "Invalid response fields")
        name = f"{study}-{row['form']}{pair}"
        require(response["case"] == name and response["answer"] in ANSWERS[study],
                "Unexpected task order or answer")
        opened = response["opened"]
        require(type(opened) is list and all(type(i) is int and 0 <= i < len(cases[name]["rows"])
                                               for i in opened)
                and len(set(opened)) == len(opened), "Invalid reveal list")


def person(row, cases):
    costs, supported, reveals = 0, 0, 0
    for item in row["responses"]:
        case = cases[item["case"]]
        opened = item["opened"]
        cost = score(case, sum(1 << i for i in opened), item["answer"])
        costs += cost
        supported += (cost == len(opened))
        reveals += len(opened)
    return [Fraction(total, 3) for total in (costs, supported, reveals)]


def summary(rows, now):
    """Resolve receipt ties by storage digest. Suppress small groups."""
    require(type(rows) is list, "Expected an array")
    bank = load_cases()
    require(bank == generate(), "Case key mismatch")
    cases = {case["id"]: case for case in bank}
    seen = set()
    for row in rows:
        validate(row, cases)
        key = (row["study"], row["session"])
        require(key not in seen, "Duplicate session within a study")
        seen.add(key)
    report = {}
    for study in ANSWERS:
        eligible = sorted((r for r in rows if r["study"] == study),
                          key=lambda r: (r["received"], hashlib.sha256(r["session"].encode()).digest()))
        included = eligible[:CAP]
        result = report[study] = dict(eligible=len(eligible), included=len(included))
        if now < RELEASE or not included:
            result["status"] = "withheld" if now < RELEASE else "no data"
            continue
        if any(sum(row["arm"] == arm for row in included) < 5 for arm in ARMS):
            result["status"] = "group results withheld"
            continue
        means = {}
        result["arms"] = {}
        for arm in ARMS:
            participants = [person(r, cases) for r in included if r["arm"] == arm]
            out = result["arms"][arm] = {"n": len(participants)}
            if participants:
                means[arm] = [sum(values) / len(participants) for values in zip(*participants)]
                out.update(zip(METRICS, map(float, means[arm])))
        if len(means) == 2:
            result["status"] = "descriptive"
            result["guided_minus_unaided"] = dict(zip(METRICS, (
                float(g - u) for g, u in zip(means["guided"], means["unaided"]))))
        else:
            result["status"] = "one arm only"
    return report


def unique_keys(items):
    result = dict(items)
    require(len(result) == len(items), "Duplicate field")
    return result


if __name__ == "__main__":
    try:
        data = json.load(sys.stdin, object_pairs_hook=unique_keys)
        print(json.dumps(summary(data, datetime.now(timezone.utc)), indent=2))
    except (ValueError, RecursionError):
        sys.exit("Invalid input or case key. No results reported.")
