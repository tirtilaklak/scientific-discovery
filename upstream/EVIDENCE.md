# Ramsey benchmark reproduction stops on a stale README checksum

At [the pinned revision](https://github.com/takuyaisogawa/nv-autonomous-experiments/tree/6457379759c93a11527b83b5a5ef9f0ad97775e9/benchmarks/three-model-comparison-2026-07/ramsey/llm_judge), running `python scripts/reproduce.py` stops at line 30 with `AssertionError: Changed frozen file: README.md`. The [manifest](https://github.com/takuyaisogawa/nv-autonomous-experiments/blob/6457379759c93a11527b83b5a5ef9f0ad97775e9/benchmarks/three-model-comparison-2026-07/ramsey/llm_judge/checksums.json#L33) matches 34 of its 35 files.

The listed digest matches the [October 22 README](https://github.com/takuyaisogawa/nv-autonomous-experiments/blob/fa35eff4522aa20e51d75264cfdd69d62f6d2cb2/benchmarks/three-model-comparison-2026-07/ramsey/llm_judge/README.md). The [October 29 documentation edit](https://github.com/takuyaisogawa/nv-autonomous-experiments/commit/95c8bfa3bb52e1a0cf3c63ca311d5670fcb56d55) clarified the role of the original three models. The edited README has the same bytes as the pinned revision. The manifest still has the earlier digest.

| README version | SHA-256 |
| --- | --- |
| October 22 | `b08274480ec5c34f84a1684cdbd3a9b7c8c362a0630db1c9732415bea9c32ba0` |
| October 29 and pinned revision | `233add3079a553d8b3935d531660a27eb92c4df7585f36fe920233ca31737a63` |

## Test results

[The one-line diff](ramsey-readme-checksum.diff) replaces only the README digest. It preserves the original line endings and the other 34 entries, including all data, prompts and scripts. With the change applied, all 35 digests match. The unmodified reproduction script confirms 269 passes in 1,200 responses, agreement with the earlier labels on 1,147 responses, and agreement with one author on 96 of 100 sampled responses. The published warning about capitalization in one quotation remains. In a temporary copy, adding one newline to `judgments.jsonl` still causes the script to fail on that file.

Run the following from the patch directory with a mirror of the pinned repository. The test requires Git and Python 3.10 or later. It verifies the original hashes before running the upstream reproduction script in a temporary copy. It checks the diff in both directions and leaves the source mirror unchanged.

```sh
python3 test_patch.py /path/to/repository
```

Results are available for [Python 3.11.15](test_result.json) and [Python 3.13.18](test_result_313.json). [The integrity record](integrity.json) lists all digests. These tests check the frozen records and counts. They cannot establish whether a particular response deserved a pass.

## Public repository status

On 2026-12-28 UTC, [repository metadata](https://api.github.com/repos/takuyaisogawa/nv-autonomous-experiments) reported `pull_request_creation_policy` as `all`, enabled issues and permitted forks. The [community profile](https://api.github.com/repos/takuyaisogawa/nv-autonomous-experiments/community/profile) lists no contribution guide. The [issue history](https://api.github.com/repos/takuyaisogawa/nv-autonomous-experiments/issues?state=all&per_page=100) and [pull request history](https://api.github.com/repos/takuyaisogawa/nv-autonomous-experiments/pulls?state=all&per_page=100) returned only [the owner's July pull request](https://github.com/takuyaisogawa/nv-autonomous-experiments/pull/1), which predates this manifest. The [snapshot](public_metadata.json) records what was visible at review time. That snapshot predates [pull request 2](https://github.com/takuyaisogawa/nv-autonomous-experiments/pull/2), which proposed the checksum change. Submission does not imply acceptance by the maintainers. The [standalone comparison evaluator](../EVALUATOR.md) is an independent contribution in this repository.
