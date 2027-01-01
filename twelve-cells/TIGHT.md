# A narrower second pass

**No unresolved or late cases.** J, K and L again fail at every width
at their respective settings. The other **nine of nine** have a checked
ratio at most 1.35. Maximum elapsed time was 19.020 s rounded up, with
fresh device checking included. The [additional aim](REFINEMENT.md) was
set **after** seeing the [first run](RESULTS.md) and before running this
mode. Same cells, physical model and conditional interpretation. This is
a further experiment on the same set.

| Proof | Miss L ps | Sufficient U ps | Hold X< / Y> mV | Regions | Elapsed s |
|---|---:|---:|---:|---:|---:|
| [J](tight/J.json) | all | none | — | — | 0.006091 |
| [K](tight/K.json) | all | none | — | — | 0.008440 |
| [L](tight/L.json) | all | none | — | — | 0.011223 |
| [A](tight/A.json) | 46.187 | 62.352 | 60 / 706 | 7 | 19.019665 |
| [B](tight/B.json) | 49.125 | 66.318 | 49 / 703 | 4 | 10.272403 |
| [C](tight/C.json) | 44.875 | 60.581 | 48 / 705 | 3 | 6.460701 |
| [D](tight/D.json) | 53.437 | 72.139 | 59 / 727 | 5 | 14.501438 |
| [E](tight/E.json) | 51.687 | 69.777 | 43 / 704 | 3 | 7.951261 |
| [F](tight/F.json) | 40.937 | 55.264 | 65 / 700 | 5 | 15.415239 |
| [G](tight/G.json) | 73.375 | 99.056 | 54 / 708 | 5 | 18.000904 |
| [H](tight/H.json) | 49.062 | 66.233 | 56 / 702 | 5 | 15.651965 |
| [I](tight/I.json) | 35.062 | 47.333 | 69 / 706 | 6 | 18.703579 |

This mode independently rediscovers the same failing settings and
lower bounds, including the three one-step obstructions. It sets a
common target time for each cell by rounding 1.35 L down to whole fs.
Thus the concentration of ratios near 1.35 reflects the search rule.
Every successful leaf proves the target including all larger real
widths and free data reuse. The largest exact ratio is 99056/73375
on G. No optimization of the remaining gap is implied. Compared with
the first run, these nine schedules save 11.4–15.7% of the guaranteed
width. On A, 62.352 ps is 3.352 ps longer than the hand-guided result.

[Tight](plan.py) subdivides supply and temperature, centers the
device charge across shift bands and shortens time steps in difficult
regions. All leaves go to the original checker. It used 43 success
regions and 1,086,031 terminal queries in the [second batch](tight/batch.jsonl).
Summed solve time was 126.002909 s. The high-water RSS was 119,652,352
bytes. The first run used 16 regions. Choose the first mode for
lower checking cost and this one for shorter schedules.

Reproduce after [building](REPRODUCE.md).

```sh
python3 -B write.py cells/A.json "$BUILD/tighter.json" --tight
python3 -B check.py cells/A.json "$BUILD/tighter.json"
python3 -B batch.py "$BUILD/tighter-batch" --tight
python3 -B archive.py build tight "$BUILD/tighter-bounds"
python3 -B challenge.py tight
```

The only changes to the first batch program were the optional mode,
an input check to avoid a degenerate split for extremely narrow boxes,
and import cleanup. No scored case needed that split correction.

[Fresh interval replay](tight-rechecked.log) reproduced all twelve
claims. The [separate numerical calculation](tight-challenge.log) again
found no discrepancy in 189 runs, including repeated miss settings.
Use `python3 -B archive.py --tight` for the arithmetic-only replay with
[trusted terminal answers](tight-bounds).
