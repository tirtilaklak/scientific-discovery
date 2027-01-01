"""Checksummed public grades. Never save answer text or reviewer identifiers in the repository."""

import json
import re
import subprocess
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

HF = "https://huggingface.co/datasets/lmsys/mt_bench_human_judgments/resolve/f7d2896d2cc5d80f8b55c2bbc722613555233c25/data/"
FAST = "https://raw.githubusercontent.com/lm-sys/FastChat/587d5cfa1609a43d192cedb8441cac3c17db105d/fastchat/llm_judge/data/mt_bench/"
HB = "https://openaipublic.blob.core.windows.net/simple-evals/healthbench/"
FILES = {
    "human": (
        HF + "human-00000-of-00001-25f4910818759289.parquet",
        "4877bc46a40929f4082c3c79593700fb897b1d6c7f4c473032694a01322f5769",
    ),
    "machine": (
        HF + "gpt4_pair-00000-of-00001-c0b431264a82ddc0.parquet",
        "57068327ffb5f8fddb15fedbbfe40b26fe862da2326331e5cf64a42320a00e71",
    ),
    "topics": (
        FAST + "question.jsonl",
        "119565adbab82227089cefdb44c8d7e2cf04dc0a0ec233634c82e7d4e2a944f7",
    ),
    "medical": (
        HB + "2025-05-07-06-14-12_oss_meta_eval.jsonl",
        "6a343ed3fcb6f28353c2c6c157ae30ddf2db874c947b27ba474ad54da9c5dbac",
    ),
}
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
MODELS = sorted(
    ("llama-13b", "alpaca-13b", "vicuna-13b-v1.2", "gpt-3.5-turbo", "gpt-4", "claude-v1")
)


def check(ok, message):
    if not ok:
        raise ValueError(message)


def read(label, cache=None):
    url, digest = FILES[label]
    if cache:
        raw = (Path(cache) / url.split("/")[-1]).read_bytes()
    else:
        raw = subprocess.check_output(
            [
                "curl",
                "--proto",
                "=https",
                "--proto-redir",
                "=https",
                "-fsSL",
                "--max-time",
                "240",
                "--retry",
                "2",
                url,
            ]
        )
    check(sha256(raw).hexdigest() == digest, "Unexpected public data for " + label)
    return raw


def normalize(row, machine):
    a, b = row["model_a"], row["model_b"]
    check(a in MODELS and b in MODELS and a != b, "Bad models")
    n, t = row["question_id"], row["turn"]
    check(n in range(81, 161) and t in (1, 2), "Bad question or turn")
    key = (n, t, min(a, b), max(a, b))
    transcript = {}
    for side, model in [("a", a), ("b", b)]:
        turns = row["conversation_" + side]
        check([x["role"] for x in turns] == ["user", "assistant"] * 2, "Bad transcript")
        check(all(isinstance(x["content"], str) for x in turns), "Invalid message")
        transcript[model] = tuple((x["role"], x["content"]) for x in turns)
    check(transcript[a][::2] == transcript[b][::2], "Mismatched prompts")
    winners = {"tie": 0, "model_a": 1, "model_b": -1}
    if machine:
        winners["tie (inconsistent)"] = 0
    check(row["winner"] in winners, "Invalid outcome")
    score = winners[row["winner"]] * (1 if a < b else -1)
    return key, transcript, score


def paired(cache=None):
    import io

    import pyarrow.parquet as pq

    def rows(label):
        return pq.read_table(io.BytesIO(read(label, cache)), use_threads=False).to_pylist()

    topics = {r["question_id"]: r for r in map(json.loads, read("topics", cache).splitlines())}
    check(set(topics) == set(range(81, 161)), "Bad question list")
    stem = {q for q, row in topics.items() if row["category"] == "stem"}
    check(stem == set(range(141, 151)), "STEM definition changed")
    machine, text = {}, {}
    stats = Counter()
    votes = defaultdict(lambda: defaultdict(set))
    for row in rows("machine"):
        key, transcript, score = normalize(row, True)
        check(row["judge"] == "gpt4_pair" and key not in machine, "Unexpected machine record")
        check(transcript[key[2]][0][1] == topics[key[0]]["turns"][0], "Question mismatch")
        machine[key] = score
        text[key] = transcript
        stats["inconsistent"] += row["winner"] == "tie (inconsistent)"
    check(len(machine) == 2400, "Machine coverage")
    experts, authors = set(), set()
    for row in rows("human"):
        judge = row["judge"]
        if re.fullmatch(r"author_[0-9]+", judge):
            authors.add(judge)
            stats["author_votes_excluded"] += 1
            continue
        check(re.fullmatch(r"expert_[0-9]+", judge), "Unexpected voter type")
        experts.add(judge)
        key, transcript, score = normalize(row, False)
        stats["expert_votes"] += 1
        if transcript != text.get(key):
            stats["transcript_mismatches"] += 1
            continue
        votes[key][judge].add(score)
    panel = {}
    for key, slots in votes.items():
        panel[key] = {j: next(iter(s)) for j, s in slots.items() if len(s) == 1}
    stats.update(
        expert_aliases=len(experts),
        author_aliases_excluded=len(authors),
        machine_rows=len(machine),
        transcript_mismatches=0,
        matched_distinct_votes=sum(map(len, panel.values())),
    )
    check(stats["matched_distinct_votes"] == stats["expert_votes"] == 2668, "Expert vote totals")
    return machine, panel, text, stem, dict(stats)
