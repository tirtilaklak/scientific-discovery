# Which record would you open next?

Musa Emin Ozdem · ScienceToStartup · Review-1.0

[Choose one study](https://sciencetostartup.com/research/tools/review-study/) · [Read the plan](protocol.md) · [Withdraw a contribution](https://sciencetostartup.com/research/tools/review-study/withdraw/)

If you might volunteer, try the exercise before opening any source files. The answer keys are visible. The two repositories carry the same materials for the paired pilots. None of these files contains a volunteer response.

Each volunteer makes three decisions with or without guidance. The browser cases ask for two successful runs. The science cases ask for a strict lead or a tie. The software records the order of checks and the decision only if the volunteer agrees to share them. The [protocol](protocol.md) explains the cost of an unsupported answer, consent and the limits on interpretation.

## Check the cases

From this directory, use Python 3.11 and its standard library.

~~~sh
python3.11 -B test_reference.py
python3.11 -B stimuli.py
python3.11 -B test_reference.py
~~~

The generator writes twelve fictional cases to [cases.json](cases.json). Each entry in the state table gives the forced answer and suggested row, either of which can be null. The index is a bit mask. Opening the first displayed row sets the low bit. The tests check every possible order and stopping point, including one case where the guide takes four checks even though two could suffice.

The hosted pages use [study.js](study.js) with the study name and its six cases, [share.js](share.js) for optional contribution and [withdraw.js](withdraw.js) on a separate page. [validate.js](validate.js) checks assignment, answer sets and row indices against case IDs and sizes. Website credentials and storage are excluded.

## Analyze after withdrawals

[analyze.py](analyze.py) expects a private JSON array on standard input after exclusions, with receipt ties resolved internally by code digest. Tests give synthetic examples. Keep individual data and small groups private. The command withholds outcomes until 8 February 2027 UTC. It suppresses group outcomes when either group has fewer than five participants. Do not infer a benefit from automated tests.

OpenAI Codex helped design, implement and test the materials. These pilots are distinct from the original reports and earlier exercises.
