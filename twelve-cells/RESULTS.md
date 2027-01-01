# First scored batch

**No unresolved cells, no overtime and no excessive ratios.** Three
cells fail at every width at one legal setting each. Their rows come
first. Every result assumes continuing solutions of the [model](MODEL.md).

| Proof | Miss mV / °C | L ps | Miss X≥ / Y≤ | U ps | Hold X< / Y> | U/L ↑ | Regions | Elapsed s |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [J](proofs/J.json) | 1030 / 0 | all | 672 / 113 | none | — | — | — | 0.013841 |
| [K](proofs/K.json) | 1000 / 0 | all | 861 / 63 | none | — | — | — | 0.004092 |
| [L](proofs/L.json) | 1040 / 10 | all | 820 / 96 | none | — | — | — | 0.006521 |
| [A](proofs/A.json) | 970 / 85 | 46.187 | -4 / 699 | 73.033 | 73 / 701 | 1.5813 | 3 | 12.339907 |
| [B](proofs/B.json) | 950 / 70 | 49.125 | -2 / 699 | 77.678 | 49 / 700 | 1.5813 | 1 | 3.576006 |
| [C](proofs/C.json) | 1000 / 75 | 44.875 | -9 / 699 | 68.434 | 50 / 704 | 1.5250 | 1 | 3.205716 |
| [D](proofs/D.json) | 980 / 85 | 53.437 | 8 / 697 | 85.499 | 65 / 704 | 1.6000 | 1 | 7.739633 |
| [E](proofs/E.json) | 960 / 60 | 51.687 | -7 / 699 | 79.791 | 48 / 701 | 1.5438 | 1 | 2.773559 |
| [F](proofs/F.json) | 990 / 85 | 40.937 | 0 / 699 | 63.963 | 67 / 700 | 1.5625 | 2 | 5.993389 |
| [G](proofs/G.json) | 980 / 85 | 73.375 | 4 / 699 | 114.648 | 58 / 700 | 1.5625 | 2 | 8.054065 |
| [H](proofs/H.json) | 930 / 75 | 49.062 | -4 / 698 | 77.579 | 58 / 703 | 1.5813 | 2 | 7.438857 |
| [I](proofs/I.json) | 1010 / 70 | 35.062 | 4 / 700 | 54.784 | 81 / 706 | 1.5625 | 3 | 8.021635 |

Node bounds are mV. Miss columns give a single point at maximum shunts,
old rails, lowest gate shifts on both access groups and X's inverter,
highest shifts on Y's inverter. Each miss follows already from Y≤700
at shutdown. This is a missed deadline, not a lost write: in ngspice and
in a separate integration all nine cells complete the flip after
shutdown at these widths. I's upper bound of exactly 700 excludes the strict
requirement. X need not also miss. Negative X bounds allow undershoot.
For J, K and L, a single time-independent step proves the inequalities
at any observation time for any continuous W in [0,V] with fixed
complementary data. This covers every allowed pulse.

U is the largest of the region times. Hold columns summarize the
least favorable guards across the complete box. They apply from
shutdown for every real width ≥U, including immediate data reuse.
A strict guard of 700 gives no specified additional margin. U/L
is rounded up to four decimals. D is the closest to the limit,
with 5×85499 = 427495 and 8×53437 = 427496 in fs. Regions counts
the accepted leaves of the supply and temperature partition.

## What ran

[Inputs and rules](BEFORE.md) were [hashed](FROZEN.sha256) at a
[locally recorded time](FROZEN.utc) before new runs. A and J have
known predecessor outcomes. Between freezing and the scored batch the
search was tried on A, G, H and J. It proposed the same L and U for A,
G and H and the same obstruction for J as the tables above, before any
interval check. The scored batch reproduced these numbers. The other
eight cells were first run in the scored batch. This is a designed transfer test.
There is no external timestamp or population sampling claim.

In the first complete run [the log](proofs/batch.jsonl) records
59.167221 s summed across 12 solves on a shared Apple M4. The longest
was A at 12.339907 s. There were 197 proposal calls and 284,849
fresh device requests, with 3,344,258 subdivision visits including
empty orientations. Peak process RSS reported by the OS was 71,057,408
bytes. RSS is a measurement separate from compressed memory footprint.
The run was serial at low priority. Per-cell clocks start before
reading the input and stop after writing, rereading, independently
checking and renaming the proof. Solver and verifier caches are
cleared between cells. The interpreter and library code can stay
resident. Compilation, initial imports, waiting before each solve,
writing the aggregate log and additional tests are excluded.
These are measured times on one host.

## Failures in development and checks

The first development attempt on A failed an exit inequality during
the rise. The checker allowed wider enclosures after a subdivision
budget was spent. The hint for the access current was then too
optimistic. Both charge calculations rejected it. Before the scored
batch the interval search was deepened and the split priorities changed.
The scored proof uses only enclosing endpoints. No physical bounds,
success criteria or cells were altered. In the development pilot A
and J passed both the normalized and affine-load calculations. The
known 59 ps hand-guided upper bound on A remains tighter than the
first automatic result.

* [New interval evaluation](rechecked.log) reproduced all twelve
  claims. [Archived answers](bounds) allow a separate arithmetic replay.
* [All 20 false or malformed certificates](negative.log) were rejected.
  The tests included genuine step sequences at incompatible widths,
  a passing subbox presented as the entire domain, missing dwell and
  retention steps, and a weak-cell obstruction assigned to a writable cell.
* [Independent numerical challenge](challenge.log) used a separate
  transistor implementation with automatic derivatives. The nine
  finite misses and three widths on each weak cell were integrated at
  0.25 and 0.125 ps steps. For each U there were 17 tests including
  independently perturbed fingers, extra high times and reversed data
  after shutoff. None of the 189 runs contradicted the claims. The
  largest observed change on halving the step for a miss was below
  0.00035 mV. This comparison does not turn a simulation into a proof.

## A one-step obstruction

At 1030 mV and 0 °C on J, take the point above. Allow the word to
range over the *entire* supply interval in one indefinite step.
[The certificate](proofs/J.json) guards 671 < X < 1059 and
−56 < Y < 114 mV. It is enough to test the four rate bounds below
on the indicated parts of that box. Run `python3 -B barriers.py`
to reproduce the arithmetic from the trusted device answers.

| Physical strip | Signed face | Rate ceiling in micro-mA | Wall surplus in micro-fC |
|---|---|---:|---:|
| X ≥ 1032 | x | −5667 | 80610 |
| Y ≤ −1 | y | −10279 | 77415 |
| X ≤ 698 | −x | −2939 | 80679 |
| Y ≥ 62 | −y | −1314 | 72479 |

Each surplus is the lower charge on the wall less the larger of the
seed ceiling and the cut ceiling. All exceed the one nano-fC required
for strict separation. The same comparison on narrower exit layers
gives X≥672 and Y≤113 mV for any duration. Holding the word high longer
cannot help at this setting. K and L use the same rule.

## Extra command-line test

In a separate trial with −16 to +21 mV gate shifts, a 17 ps rise and a
19 ps fall, the generator and checker reported a miss at 42 ps and
success from 62.475 ps, with X<46 and Y>704 mV from shutdown onward.
That trial falls outside both batches. Its input, certificate and two
logs are omitted. For a reproducible command-line test using a frozen
cell, see [cell B](README.md#how-to-use-the-answer).
