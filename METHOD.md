# A write, a return and a duration-independent hold

## Claim and physical premises

Use [cell.json](cell.json) and the [45 nm HP comparison law](ORIGIN.md).
Time, voltage, shunt, charge and current use ps, V, fF, fC and mA.
Choose the following once per solution, independently.

* One common supply V in [0.970,1.030] and temperature in [0,85] °C.
* Separate shunts C_X,C_Y in [22,25]. Each device finger has its own
  additive physical gate shift in [−0.025,0.025]. The shift affects bias.
  Gate charge and leakage still load the driving node.
* X starts in [V−0.005,V], Y in [0,0.005]. Data at the physical drains
  of the two n access groups are already at 0 and V. Drive W linearly
  from 0 to V over [0,24], hold to w ≥ 24, fall linearly over [w,w+24],
  and keep W zero. The equal slews make w the 50% to 50% width as well.
  Unless the immediate data reuse extension below is invoked, leave the
  data driven. The other bit follows by permuting both entire sides,
  including parameters, initial conditions and both data sources.
* There are two dynamic voltages. Each inverter has six n and two p
  fingers. Both access groups use four n fingers at r = 2. In the ratio
  experiment multiply the charge and current of **each** access finger
  by r/2. Then the access group has weight 2r relative to two p fingers.
  For integer effective counts the ordinary equal-finger cell with
  independent shifts is also enclosed by the same per-finger maxima.
  Fractional weights define a circuit law, not a geometry extraction.

At each dynamic node sum the shunt charge and every incident device
charge. Assume continuous node voltages and absolutely continuous total
charges, with each increment equal to integrated conductive inflow on
every subinterval. Ideal sources absorb the other currents. No supply
motion, extra disturbances or unmodeled current injection. All assertions
are conditional on continuing solutions. For an infinite assertion take
an arbitrary finite observation horizon and a solution through it. No
existence, uniqueness, launch circuit or physical lifetime claim is made.

At exact biases use D, G+shift, S for n with grounded body, and their
differences from V for p with body V. Reverse both charges and currents
on return from p. Positive device current enters the device. Keep physical
junction labels at channel exchange and take the convex hull of limiting
conduction tuples at branch ties. Use continuous terminal charges.
For example, if i and q refer to a normalized terminal into an
n or p device, its contribution to the signed device charge and
signed inflow is as follows, before multiplicity or centering.

| Face | n charge | p charge | n inflow | p inflow |
|---|---:|---:|---:|---:|
| x | q | −q | −i | i |
| y | −q | q | i | −i |
| −x | −q | q | i | −i |
| −y | q | −q | −i | i |

At X count the X inverter drains, the Y inverter gates and the X
access sources. At Y exchange X and Y. In particular, an access
source remains the physical source pin when the channel reverses.
The falling W changes source charge. Every step uses the full word
interval for charge and inflow and carries total charge across its
ends. This includes the displacement due to the word transition.
Adding a second current proportional to the word slope would count
that effect twice. The same reasoning applies to changing data.

Details,
model differences and numerical trust are in [ORIGIN](ORIGIN.md).

## Four coordinated comparisons

Use x = X and y = V−Y. Reflect the complete balance for Y, discarding
only the constant shunt offset. Each equation is Q = Cx + D with
conductive inflow I. D includes the two inverter drains, both gates on
the opposite side and the access source, all with multiplicity and sign.
Keep the four signed faces x,y,−x,−y. The following construction applies
to each face with orientation s in {1,−1}.

For the strict timing proof subtract a constant from every normalized
terminal charge **before** stamping. For the shift δ in device coordinates
(physical shift for n, its negative for p), subtract c δ where c is
−0.180, 0.550, −0.200 fF for D,G,S respectively. This preserves charge
increments exactly. Split δ at −25,−15,−5,5,15,25 mV for G and
−25,−8,8,25 mV otherwise. On each closed part bound the device charge
and the opposing linear term with their respective signs, then maximize.
Different fingers can choose different parts. The same shift persists
for a finger even when different steps use different worst cases. This
centering reduces the apparent charge change due to fixed mismatch.

With D now including any such subtraction, use

    u = s x
    q = 34 s (Cx + D + a) / (C + b).

For X use (a,b) = (3 fC,12 fF). For y use (9.6,15) in the strict proof
and (5.5,9) otherwise. The delayed and failure proofs use no shift
subtraction. These are coordinates, with no added physical capacitance.
At a proposed voltage bound substitute the adverse device total and
shunt voltage at that endpoint. The resulting linear fraction takes
extrema at the load endpoints. The same load appears in its numerator
and denominator. For a rate use the signed inflow alone in the numerator.

Each time step proposes a **joint** rectangle for voltages g and charge
ceilings p. Incoming voltages fit g, and each incoming q has ceiling k.
For a cut m between the signed voltage limits l,h, obtain z bounding q
above on l ≤ u ≤ m. For u < m the shunt contribution is strictly smaller
than the one used at m. Hence q ≥ z implies u ≥ m. Bound q' above by R
there. If a projected upper bound c on the opposite coordinate is used,
exclude the region from c to its upper face with a strict lower charge
bound exceeding its p, conditional on u ≥ m. This gives a narrower input
to the current calculation. It would be circular to use such a projection
with a first contact in voltage alone.

For time d set B to R d rounded upward. The exit ceiling is

    n = max(k + B, z + max(0,B)).

If q remains above z, integrate over the whole step. Otherwise, if q
finishes above z, integrate from its last crossing of z. The suffix
budget is at most max(0,B). An unconditional rate (m = l) needs only
k+B. For an arbitrary duration require R ≤ 0 and set B = 0. Every prefix
has ceiling max(k,n). Use p one micro-fC larger than that ceiling.

Suppose a voltage or charge face is reached. Truncate at the first joint
contact. All eight closed bounds then hold on that same prefix. The rate
argument excludes a charge contact. On a voltage face the lower q must
strictly exceed p, also impossible. Reapply the exit calculation over the
full step. Any tighter exit voltage e uses the lower q on the entire
excluded layer [e,h], which must strictly exceed n. Retain the same
physical solution at every join.

The schedule contains the rise, enough flat high time for the candidate
width, an arbitrary **additional** high interval, the entire fall, any
required regeneration steps and a final arbitrary interval. The two
unbounded steps use the nonpositive rate rule, even with zero duration.
Thus each positive result covers a continuous suffix of pulse widths
and every time after the stated deadline. No monotonicity in width or
state is assumed. The strict proof also permits both physical data drains
to range independently in [0,V] in the final interval. Their continuous
traces can begin changing immediately at w+24. Source charge and current
are enclosed over this entire range, including exchange. The delayed
proof instead checks V−y−x throughout regeneration and both levels after
it. Data remain fixed there.

## Ratio comparison using a moving pair

First confine x and y throughout to (−250,v+250) mV with v the lower
supply endpoint in mV. Test each wall by signed shunt gain against the
opposing device charge at the inner and outer levels. The inner levels
are −5 and the upper supply endpoint plus 5 mV. Split the other variable
into strips, requiring nonpositive adverse inflow throughout the return
layer for every W. A first contact from launch, followed back to the
last inner crossing, contradicts integrated charge balance.

With W = V consider the actual charge map Q(x,y) including all fixed
parameters, without centering or normalization. The [derivative
check](jac.cpp) covers both exchange halves on the entire guard, all
shifts and temperatures. For an inverter finger it gives, in fF,

    0 ≤ ∂qD/∂D ≤ 9/8,     0 ≤ ∂qG/∂G ≤ 1,
    0 ≤ −∂qD/∂G ≤ 5/8,    0 ≤ −∂qG/∂D ≤ 3/4.

For an access finger it gives 0 ≤ ∂qS/∂S ≤ 9/8 with the driven drain and
word fixed. Reflection makes the cross derivatives of both node charges
nonnegative. Thus the diagonal lies in [22,42+2.25r] and the cross term
in [0,11]. These bounds also apply to finite increments along coordinate
segments by integration, splitting at exchange. In particular no inverse
differentiability assumption on the solution is required.

Move an upper reference (a,b) continuously down a polyline from
(v+250,v+250). At the start the two actual charges are strictly less
than Q(a,b). At a first X charge contact with the y charge still at or
below its reference, necessarily x ≥ a and y ≤ b. Indeed compare the
deviations a−x and y−b. If the larger is positive, a positive a−x that
dominates makes Qx strictly smaller, or a positive y−b that dominates
makes Qy strictly larger, by 22 > 11. Both contradict contact. The
argument exchanges for y, and reverses for a lower pair.

For a segment from (a,b) to (u,v') bound X inflow on x ≥ u, y ≤ b
inside the global box, and reflected Y inflow on y ≥ v', x ≤ a.
Require both upper bounds negative. For X require the magnitude times
duration to strictly exceed

    M (a−u) + 11 (b−v'),

in consistent units, with M = 44 for r ≤ 0.80 and 47 at r = 2.
Exchange the two drops for y. This bounds how quickly the reference
charge can fall. At contact the actual minus reference charge must have
strictly decreased on a nonempty interval just before contact. To see
this, the strict margin persists locally by continuity of voltages and
upper semicontinuity of admissible inflow. The device pieces have
continuous limiting values on each closed branch and include ties by
the convex hull convention. Integrate the resulting strict inequality.
This contradicts approach from below, including at a segment endpoint.
Use the preceding segment there. Repeat at each segment. A stationary
pair uses the same strict rates at the last point for any extra time.

Evaluate each segment and all wall tests at both ends of a ratio interval
with the same boxes. Use the larger of the two sufficient durations on
each segment. With this common time the current and charge inequalities
are affine in r, using linear interpolation of the two diagonal bounds.
This proves every intervening ratio without assuming ordered write times.
The whole descent fits in 476 ps. The final point is (75,85) mV.
At r = 0.80, the diagonal estimate is 43.8 fF, and at r = 2 it is
46.5 fF. The common duration bound uses 44 and 47 fF, respectively.
The linear interpolation stays above the diagonal estimate. On
[0.64,0.80] both ends use 44 fF. The longest schedule takes
465.366 ps. The last moving segment already supplies strict rates
at its endpoint.

At descent completion exclude x ≥ 200 or y ≥ 260 mV using the small
reference charges and the lower charge on the corresponding face. While
W is high, monotonicity reduces any further excursion to the tested face
with the other coordinate at its global minimum. The endpoint comparison
includes that value. From then on take a first contact with either of
these two faces, still using the broad lower guards. If the tested
coordinate has stayed above 70 mV use the initial reference charge.
Otherwise use the last crossing of 70 mV. Both starting charges are
strictly below the required contact charge and both layers have
nonpositive adverse inflow including the fall and W = 0. This closes
the hold proof. The ratio result keeps the data driven.

## Proved failures

Use the fixed point of the parameter box in [loss.py](loss.py). Start
exactly at the old rails with 25 fF shunts. Physical shifts are −25 mV
for both inverter groups driving X, +25 mV for both driving Y and −25 mV
for both access groups. At 970 mV and 85 °C use the ordinary signed
steps for a single width, omitting the arbitrary high interval. At 46 ps
the upper bound on Y at shutoff is below 700 mV. At 27 ps additionally
prove both old levels after 70 ps and an unbounded hold.

For the entire r interval [0.50,0.59] at 1030 mV and 0 °C bound each
access stamp at its adverse weight endpoint. After the rise enclose
both charges between their values at (610,935) and (1010,1020) mV.
The stored rise exit bounds give 896 ≤ x ≤ 948 and 972 ≤ y ≤ 1006
in mV. Thus both coordinates are strictly between the pairs.
Because diagonal slopes are positive and cross slopes nonnegative,
the two charge inequalities on each side start strict as well.
Use the two
stationary reference pairs, now including the lower comparison, together
with simultaneous voltage guards x in [490,1150], y in [795,1150].
Their signed faces need strictly more charge than their matching
reference. The four strict rates exclude contact with either pair,
so the dwell can last arbitrarily long. Pass the four reference charge
bounds and voltage guards to the fall. Check the missed level, then the
old state from 60 ps later onward. All failure assertions hold for every
continuing solution at those inputs. As with success, existence is external.

## What is checked

[Comparison.lean](Comparison.lean), [Write.lean](Write.lean) and
[Vertex.lean](Vertex.lean) use an ordered line interpreted as the reals,
including scalar first and last crossing premises on compact intervals.
They check the conditional joins, projection, simultaneous contacts,
arbitrary tails and moving comparison argument. The real circuit,
derivative dominance estimates, local strict-slope implication,
integration and numerical instantiation are external. The zero-delay
case uses `writeNow`, with an explicit arbitrary high dwell.
Each unbounded conclusion uses arbitrary finite endpoints.
The `quadrant` lemma takes the two sign implications as hypotheses.
The path lemmas take the impossibility of a first approach via
`Segment.inward` and use supplied bridges to and from voltage bounds.
The Lean files contain no instantiated pulse times or device tables.

[proof.py](proof.py), [ratio.py](ratio.py) and [loss.py](loss.py) check
all stages with integers. [audit.py](audit.py) separately stamps physical
pins and recomputes the inequalities with rational arithmetic. Units
are mV, fs, micro-fC and micro-mA. A product of fF and mV costs 1000
micro-fC. Multiply a rate by fs and divide by 1000. The common integer
weight denominator is 200. All search and bisection logic is untrusted.
Saved replay trusts the terminal and gradient enclosures. A new interval
calculation still trusts the floating-point implementation and device
equations. Neither simulator supplies a proof premise.
