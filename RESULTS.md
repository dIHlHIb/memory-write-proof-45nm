# Evidence, failed tests and interpretation

**The full-level result applies at the end of a 24 ps falling edge.**
A state with the new polarity at that instant may still return to the
old bit. A state below the required high level may settle correctly.
These are different failures. The primary threshold, grid and timing
goal were recorded [before measurement](BEFORE.md) with [file hashes](FROZEN.sha256)
and a local [UTC record](FROZEN.utc). No external timestamp. The
immediate reuse extension and explicit failing-side proofs came later.

## What can be scheduled

For the given [cell](cell.json), 59 ps between starts of the two ramps
gives 35 ps at the high rail, 83 ps total including both ramps. From
shutdown onward X < 60 mV and Y > 700 mV for the stated orientation.
The stored upper guard on V−Y is exactly 270 mV in the limiting
[75–85 °C, 970–980 mV case](evidence/write/75-85-970-980.json.gz).
First contact is excluded strictly. There is no extra claimed Y noise
margin. Data need not continue to favor the new state.

With fixed driven data, 44 ps suffices for Y−X > 165 mV starting at
shutdown. Within 45 ps more, X < 63 mV and Y > 761 mV permanently.
This provides a second use case when resolving time is available.
The two full-level guard values apply together in each certified
case. The worst values over all cases can come from different cases.

The width search uses the same rise and flat-step prescription in the
limiting case for each shorter candidate. A missed test only limits
the proposal. At 58 ps the
[grid calculation](grid.log) proposes only 693 mV for the high side.
This is an unsuccessful proposal from scalar hints. The log gives
width in fs, then proposed low ceiling, high floor and signed
separation in mV. It contains no interval certificate for 58 ps.
A 46 ps **proved** miss rules out an all-longer-width
guarantee starting anywhere at or below 46 ps, conditional on a continuing
trace there. This reasoning does not suppose the physical pass set is
monotone. No proof of optimality over other subdivisions or charge
coordinates is implied.

## Failure inputs

The inputs in [adversary.json](adversary.json) list V, °C, two initial
distances from the old rails, two shunts and 24 physical shifts in DGS
group order. The hard timing point has 970 mV, 85 °C and 25 fF per side.
The sizing point instead uses 1030 mV and 0 °C. Both start at the old
rails. Set the eight gates on the X inverter to −25 mV, the eight on
the Y inverter to +25 mV and all eight access gates to −25 mV, relative
to their drivers.

| Checked by interval comparison | Conclusion for every continuing solution there |
|---|---|
| [46 ps](evidence/loss/late.json.gz), r = 2 | Y ≤ 698 mV at shutdown |
| [27 ps](evidence/loss/back.json.gz), r = 2 | Y ≤ 320 mV at shutdown. After 70 ps, X > 775 mV and Y < 32 mV forever |
| [Every w ≥ 24 ps](evidence/loss/weak.json.gz), 0.50 ≤ r ≤ 0.59 | X ≥ 857 mV and Y ≤ 26 mV at shutdown. After 60 ps, X > 1022 mV and Y < 6 mV forever |

In particular the low-ratio failure covers an arbitrarily extended
write. The access strength changes both current and device charge.
A smaller mismatch or a different launch could change the conclusion
about failure. The success side uses the entire uncertainty set.

## Numerical adversary

[search.py](search.py) varied all 30 independent input scalars. For each
of three objectives it first bisected a candidate threshold at 16 directed
endpoints, then tried 300 random mutations, mixed corners or interiors,
three passes of randomized coordinate search, and 60 extra settings
past the candidate boundary. Each bisection is heuristic. Additional
probes check for failures farther out. The [search log](search.log)
records 2,778 trajectory calls, including repeats, at up to 1.5 ps steps.
Search did not find a worse input than the stated directed corners.
The return search used the sign 140 ps after shutdown and was refined
at 320 ps. Numerical tests keep the data driven. They do not search
over arbitrary data traces after reuse.

[sim.cpp](sim.cpp) implements two calculations. One integrates voltages
using classical RK4 and the upstream scalar automatic derivatives,
including capacitive feedthrough. The other advances total charge by
implicit trapezoids, solving the two endpoint balances by iteration
with the separate direct terminal equations. Both stop steps at ramp
boundaries. They share selected model inputs. Neither assumes a
constant effective node capacitance. The old-state simulations serve
as diagnostics on the model. Neither numerical algorithm proves
existence or gives a rigorous error bound.

| Setting | Quantity | RK4, mV | Trapezoid, mV |
|---|---|---:|---:|
| w = 48.318 ps | Y at shutdown | 699.992204 | 699.992319 |
| w = 48.319 ps | Y at shutdown | 700.001009 | 700.001124 |
| w = 30.191 ps | X, Y after another 320 ps | 964.006, 0.130 | 963.837, 0.134 |
| w = 30.192 ps | X, Y after another 320 ps | 0.125, 963.793 | 0.122, 963.942 |
| w = 500 ps, r = 0.60027 | Y at shutdown | 681.732 | 681.757 |
| w = 500 ps, r = 0.60028 | Y at shutdown | 703.757 | 703.780 |
| w = 500 ps, r = 0.60 | Y at shutdown | 30.948 | 30.952 |

These rows use the smallest steps, 0.03125 ps for width and 0.125 ps
for sizing. [All 40 comparisons](refined.log) include coarser steps.
At w = 30.191 ps the two nodes are about 310 and 371 mV at shutdown,
already in the **correct order**. That order is later reversed. At
48.318 ps the high-level failure is only about 8 microvolts. Numerical
agreement is evidence for a model-specific bracket at one input.
The latest sampled failure does not certify a maximum. The proved
failure results remain even if these numerical estimates are discarded.

## Strength sweep

At w = 500 ps the available flat top is 476 ps. The two groups of
[ratio](evidence/ratio) and [upper](evidence/upper) proofs share the
endpoint 0.80. Both 0.65 and 0.64 are covered. The interval from
0.64 to 2.00 passes. At 0.63 the [low-end proposal](ratio_grid.log)
uses 582.984 ps of high time in the 0–6 °C, 1024–1030 mV band.
Only 476 ps is available. This diagnostic uses the low ratio only.
At 0.64 the same band costs 448.116 ps in that diagnostic and
448.175 ps using the common segment times from both endpoints
in the [certificate](ratio.log). The outcome at 0.63 is unknown.
The largest certified high-time budget across the two groups is
465.366 ps. At 0.60027 the instantaneous test fails in both
solvers, while the point passes numerically at 0.60028. The tested
corner at 0.60 still returns to the old state after the pulse. A single
passing sample says nothing universal, and a failed proof proposal
without a counterexample is unknown. The ratio experiment is at a
different fixed width from the fast timing experiment.

## Verification costs

Serial Apple silicon runs in a shared environment. Numbers below are
observations, including determination of accepted device bounds for
each case. They exclude compilation, time waiting for an available core,
separate exploratory searches, challenge computations and Lean.
The [fixed-data run](baseline.log) across all eleven strict-width bands
took **135.963 s**. Only the timing log for that run is included.
The original run reused the prefix through the last fall step
and re-proposed the holding comparison with
both data pins free, using the prefix bounds and certifying all new
terminal boxes. The independent arithmetic reader repeats the checks
with those expanded data bounds. A [separate fresh pass](write.log)
on the released-data proof took **52.118 s** for all eleven bands,
including validation of the saved plan and recalculation of all
319,311 terminal bounds with 4,066,394 subdivision visits.
The counter advances before the exchange check. There are 253,022
empty orientation roots and 3,813,372 visits to nonempty boxes.
The two closed orientations overlap for 66,289 terminal requests.

The [delayed case](flip.log) took a sum of 37.765 s over eight cases.
The [0.64 to 0.80 interval](ratio.log) took 66.746 s across 23 cases.
The [upper ratio interval](upper.log) took 7.133 s over nine cases.
The [failing inputs](loss.log) took a sum of 13.657 s for three cases.
The common [derivative pass](jac.log) for the moving-pair proofs checked
92,812 leaves. The original estimate was about 4 s.
The [log](jac.log) records counts and limits. It contains no clock.
All per-case times were below ten minutes. No cross-machine timing guarantee.

[Terminal stress tests](sample.log) made 12,038,169 comparisons with
the separate scalar implementation. These included corners, interiors,
exchange and nearby points when applicable. Coincident points count.
The smallest observed slacks were positive across all five groups.
The tests do not verify the interval code exhaustively.

[Lean output](lean.log) lists the axioms of the joining arguments.
[Refusal tests](negative.log) include missing indefinite stages,
corrupted projections, substituted data constraints, an inactive
forged device bound in replacement evidence and altered ratios.
Standard Python can verify the saved arithmetic. It relies on the
manifest-bound device and derivative receipts.
[Reproduction](REPRODUCE.md)
includes instructions for fresh evaluations and numerical challenges.
