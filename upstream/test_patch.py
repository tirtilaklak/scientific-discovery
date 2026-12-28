#!/usr/bin/env python3
"""Test the one-line diff in a disposable copy of the pinned llm_judge directory."""
import argparse
import hashlib
import json
from pathlib import Path
from shutil import copytree
from subprocess import run
import sys
from tempfile import TemporaryDirectory

J = Path("benchmarks/three-model-comparison-2026-07/ramsey/llm_judge")
PATCH = Path(__file__).resolve().with_name("ramsey-readme-checksum.diff")
MANIFEST = "6b2815b5b494c4f8ae5c777b3b9ebbbc82a6fb97c3fb87df664410b3d9e5640e"
README = "233add3079a553d8b3935d531660a27eb92c4df7585f36fe920233ca31737a63"
DIFF = "0112cd820e6ec3362f5b5989d775ee151b7645f61807d5d61023b69e0453b36e"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def check(condition, detail):
    if not condition:
        raise ValueError(detail)


def main(src):
    check(sha(PATCH) == DIFF, "Diff changed. Preserve the original mixed line endings.")
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        target = root / J
        copytree(src / J, target)
        path = target / "checksums.json"
        check(sha(path) == MANIFEST, "Wrong baseline")
        before = json.loads(path.read_bytes())
        current = {k: sha(target / k) for k in before}
        check(len(before) == 35 and [k for k in before if current[k] != before[k]] == ["README.md"]
              and current["README.md"] == README, "Unexpected baseline file differences")
        command = [sys.executable, "-I", "scripts/reproduce.py"]
        failed = run(command, cwd=target, capture_output=True, text=True)
        expected = "AssertionError: Changed frozen file: README.md"
        check(failed.returncode and failed.stderr.strip().endswith(expected), failed.stderr)
        run(["git", "init", "-q"], check=True, cwd=root)
        run(["git", "add", "-f", str(J)], check=True, cwd=root)
        run(["git", "apply", "--check", str(PATCH)], check=True, cwd=root)
        run(["git", "apply", str(PATCH)], check=True, cwd=root)
        run(["git", "diff", "--check"], check=True, cwd=root)
        files = run(["git", "diff", "--name-only"], check=True, cwd=root, capture_output=True, text=True)
        check(files.stdout.strip() == (J/"checksums.json").as_posix(), "Unexpected diff path")
        after = json.loads(path.read_bytes())
        check(current == after, "Manifest mismatch after patch")
        check((src/J/"checksums.json").read_bytes().replace(before["README.md"].encode(), README.encode())
              == path.read_bytes(), "Diff changed more than the README hash")
        passed = run(command, cwd=target, check=True, capture_output=True, text=True)
        result = json.loads(passed.stdout)
        check(result["responses"] == 1200 and result["judge_PASS"] == 269 and
              result["human_agreement"]["agreement_count"] == 96 and
              result["previous_score_agreement"] == 1147, "Changed reported results")
        run(["git", "apply", "--reverse", "--check", str(PATCH)], cwd=root, check=True)
        # A real data change must still break the verifier. Temporary copy only.
        with (target/"judgments.jsonl").open("ab") as out:
            out.write(b"\n")
        rejected = run(command, cwd=target, capture_output=True, text=True)
        changed = "AssertionError: Changed frozen file: judgments.jsonl"
        check(rejected.returncode and rejected.stderr.strip().endswith(changed), rejected.stderr)
        print(json.dumps({"python": sys.version.split()[0], "before": expected, "matches_before": 34,
                          "matches_after": 35, "other_hashes_unchanged": 34,
                          "after": result, "data_change_rejected": changed}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Pinned checkout or repository mirror")
    main(parser.parse_args().root)
