# Can two physicists defend the same Ramsey grade?

A single shared grade could erase a one-pass lead if the disputed grades all fall the other way. Two independent readers can check whether the report actually connects a frequency mismatch to a possible calibration error. The [plan](PLAN.md) covers a fresh draw of 13 sensitive agreements and 13 comparisons. Keep the earlier packet unchanged.

**Coordinator only.** Use two physicists with relevant hands-on experience who have no ties to either research team. Screen for conflicts and exposure to earlier exercises. Agree on consent, local review requirements and a withdrawal deadline before starting. Explain that someone who knows one reader’s votes could infer the other’s. Withhold the comparison if anyone declines or withdraws.

## What the first draw can show

The local feasibility draw paired all 13 selected agreements with controls at the same effort and checkpoint. All 13 pairs involved different models. A reader who recognizes a model could infer which role a report plays. Check recognition after sealing the grades. The comparison cannot isolate the effect of selection.

Keep the first packet of agreements and disputes separate. No physicist has returned grades for this draw.

The local lock at 21:14:55 UTC and draw at 21:15:00 UTC on 30 December 2026 have the following SHA-256 digests. They document this local run. They do not supply independent timestamps. Outside teams should freeze their own draw.

* Lock `fc35eae69f1c84d232291c2c2805c074128862623665bd7d260a65be6a0f4d8e`
* Draw `742098116d5414918578d7b26fe292908a09a22e3911d0ca4a8ed406842bfafa`

## Prepare privately

Use Python 3.11+ and two local source trees. [sources.json](sources.json) lists the exact revisions and hashes. Set STUDY to the root of the [study checkout](https://github.com/tirtilaklak/scientific-discovery/tree/d0a2c6f6b232794c0229db4a15ec87ca0c496b3c) and RAW to the root of the [Ramsey archive](https://github.com/takuyaisogawa/nv-autonomous-experiments/tree/6457379759c93a11527b83b5a5ef9f0ad97775e9) containing benchmarks/. Only the eight listed files are needed. Run offline from this directory. Use a new private directory outside it for an independent draw.

```sh
umask 077
python3.11 -IB test_synthetic.py
D="$HOME/ramsey-private"
python3.11 -IB draw.py lock "$STUDY" "$RAW" "$D"
```

Have a separate custodian retain lock.json and assign the printed hash to LOCK. Draw once. Retain draw.json independently and assign its printed hash to DRAW. To reproduce an existing draw, use its directory and trusted hashes. Run only verify.

```sh
python3.11 -IB draw.py draw "$STUDY" "$RAW" "$D" "$LOCK"
python3.11 -IB draw.py verify "$STUDY" "$RAW" "$D" "$LOCK"
mkdir -p "$D/returns/A" "$D/returns/B"
```

Check reflowed equations and negation against originals. Stop if meaning changed. The custodian keeps the key and secret away from readers and analysts. These files are private, unencrypted and readable by the account owner. Hashes detect changes against trusted copies. They cannot enforce separation of roles.

## Seal both returns

Give each reader a writable copy of only their packet/A/reader or packet/B/reader directory. Keep this guide out of view. Ask for plain UTF-8 CSV with quoted commas. Never execute content in reports or open returns as spreadsheet formulas. Save each baseline.txt and grades.csv under returns/A or returns/B. Preserve both originals independently.

```sh
python3.11 -IB review.py grades "$D" "$DRAW"
```

Save grades-receipt.json separately and set G to its printed hash. Now release each reader’s own after directory. Place each returned guesses.csv beside that reader’s grades.

```sh
python3.11 -IB review.py guesses "$D" "$DRAW" "$G"
```

Preserve guesses-receipt.json independently and set Q to its printed hash. After withdrawals close, verify the packet again. Allow the analyst to run the comparison only after both seals.

```sh
python3.11 -IB review.py report "$D" "$DRAW" "$G" "$Q"
```

Read intervals as pass differences. The final interval also opens every unseen or excluded sensitive agreement in the 89. Selection and direction guesses count two votes per retained report. Compare guesses with clues privately. Report possible masking failures and match tiers. Model differences may reveal membership. Even with no recognition, the controls cannot establish a causal effect.

If only one of the 89 would be overturned, a random draw of 13 includes it **14.6%** of the time. With five, the chance of including at least one is **55.5%**, calculated as one minus C(84,13) / C(89,13). These are sampling chances before exclusions. A clean review leaves 76 sensitive agreements unexamined.

Musa Emin Ozdem · ScienceToStartup. OpenAI Codex assisted with preparation and testing. Archive by Takuya Isogawa, Ryotaro Okabe, Nutdech Phadetsuwannukun, Mingda Li and Paola Cappellaro under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Reports selected and reordered. Whitespace normalized and identifying labels omitted.
