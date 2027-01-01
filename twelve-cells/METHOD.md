# What the checker proves

## Trace

All voltages here are in V unless marked mV. Time is in ps. A trace
has a constant supply V, Celsius temperature, independent shunts C_X,
C_Y in fF and a physical gate shift per finger, all chosen in the
closed input intervals. X starts in [V−0.005,V], Y in [0,0.005].
In physical drain, gate, source order the six parallel groups are

| polarity | D | G | S | count |
|---|---|---|---|---|
| n | X | Y | 0 | pd |
| p | X | Y | V | pu |
| n | Y | X | 0 | pd |
| p | Y | X | V | pu |
| n | 0 | W | X | ax |
| n | V | W | Y | ax |

W rises linearly from 0 to V in rise ps, stays at V until w, falls
linearly to 0 in fall ps and remains zero. Require w ≥ rise. Hold the
ideal data drains through shutdown at w+fall. For a positive result
they can then follow independent continuous traces in [0,V]. The
opposite write follows by exchanging sides, drives and parameters.

Use [the comparison law](MODEL.md). Node voltages are continuous and
total node charges absolutely continuous, with increments equal to
integrals of conductive inflow over every subinterval. All statements
are conditional on such solutions through the observation horizon.
Take arbitrary finite horizons for indefinite conclusions. In particular
a failing point rules out a universal guarantee assuming a trace exists
there. Neither existence nor uniqueness is established.

Set x=X, y=V−Y. Reflect the Y balance, discarding a constant. Use
u=x,y,−x,−y in that order, with sign s relative to x or y. For each
device normalize D,G+shift,S relative to the body (ground for n,
subtract from V for p). For each incident pin sum device charge q and
negative current −i, both multiplied by multiplicity, by +1 for n or −1
for p and by +1,−1,−1,+1 respectively for the four faces. Gate leakage
and gate charge are included. Physical source and drain junctions stay
on their pins at channel exchange. Continuous changes of W and data
appear in the charge. No separate word current is added.

For centered runs subtract c times the normalized gate shift from each
pin charge before stamping. In D,G,S order c is −0.180, 0.550, −0.200 fF.
The shift of a p device is negated at normalization. This constant per
trace preserves increments. Split the shift interval into the stated
number of adjacent parts, bound charge and the subtraction on each and
use the largest signed sum. Using one part disables centering throughout.
Independent per-finger bounds multiplied by count enclose all choices.

## A checked step

For each signed voltage u, use the signed physical charge q=C u+D
and conductive inflow I. C is fixed but unknown in [a,b]. Carry two
upper bounds on q, one at each load endpoint. Interpret the line between
them as a bound **for every C**. These numbers are coefficients of an
inequality. We do not interpolate solutions. Initial ceilings and the
cut and face tests use an affine shunt term plus a load-independent
device bound. Adding a common rate cost preserves affinity. Whenever
two bounds must be combined by maximum, their pointwise maximum is
convex in C, hence lies below the line connecting its endpoint values.
Equivalently that line dominates each affine operand at both ends and
therefore everywhere. Test strict separation of two lines at both ends.
A singleton interval needs only its one value. Apply independently to
each node, even when the other load differs.

All shunt and time arithmetic after device enclosure is exact. For C
in fF and voltage in mV, C times voltage times 1000 gives micro-fC.
Add the device bound in micro-fC and multiply by 1000 for nano-fC.
One micro-mA times one fs gives one nano-fC. Use unbounded integers.
There is no division by a capacitance or rounding at every time step.

Each step proposes four closed voltage guards g, four exit bounds e,
four cuts m and four upper projections onto the other coordinate of
the same sign. Write [l,h] for a signed voltage interval in the guard.
The incoming charge has ceiling k. If m>l, compute z bounding q above
on [l,m] with shunt term evaluated at m. At u<m that term is strictly
smaller, hence q≥z implies u≥m. Obtain an upper rate R on [m,h].
If a projection c reduces the opposite face j, bound its charge below
on the entire excluded strip u≥m, u_j≥c and require that lower bound
strictly above the simultaneous peak P_j defined below.

For a finite step of duration d let b be the cost R d.
Use exit ceiling N=max(k+b,z+max(0,b)), dropping the z term for m=l.
If q ends above z, integrate from the last crossing of z, or from the
start if always above. This proves the bound. Every prefix has ceiling
max(k,N). For arbitrary duration, including zero, require R≤0 and take
b=0. Use P=max(k,N)+1 nano-fC per face. Apply each maximum at the
load endpoints before linear interpolation.

Stop at first contact with any voltage guard or charge peak. On that
closed prefix all projections used by the rate argument are valid by
their strict strip tests. Thus the rate argument excludes charge
contact. Each voltage face separately requires a lower charge strictly
above P, excluding voltage contact too. This includes contact at time
zero. On the full step carry N and any e<h with lower charge strictly
above N throughout [e,h]. The voltage and charge belong to the same
solution across steps. The seed bounds come from the launch rectangle.
No monotonicity of the trajectories or success in pulse width is needed.

## Claims and files

A certificate is a JSON array [deck, kind, loss, tree]. The checker
compares the entire deck. The loss is [mV, Celsius, L in fs or null,
plan], selecting old rails, maximum loads, the low shift on X's
inverter and both access groups and the high shift on Y's inverter.
For a pair this proves a miss at L at shutdown (X≥300 or Y≤700 mV).
A blocked proof inserts an arbitrary high segment immediately after
the rise. A trap uses a single arbitrary duration at any W in [0,V]
from launch. Either proves a miss for all allowed widths at the point
and has a null tree.

A pair's tree starts at the entire supply and temperature rectangle.
An internal node [V or T, integer cut, [left,right]] divides the
corresponding closed interval, retaining both copies of the boundary.
A leaf [write,U in fs,plan] covers the rise, high through U, **any**
extra high time, the whole fall, then an arbitrary low interval with
both data pins free. The last guard proves X<300 and Y>700 mV at
shutdown and forever. The largest leaf U works for all parameters.

A plan is [step fs, shift parts, charge tolerance, current tolerance,
steps]. The checker reconstructs all clocks and outward word ranges.
The tolerances only guide device subdivision. Each step stores
[g,e,m,projections] in integer mV. There are no trajectory samples,
accepted time values separate from the path, rates or trusted
terminal enclosures inside the certificate.

## How the search finds candidates

[plan.py](plan.py) knows only the cell numbers. For weak access it
first tries a single arbitrary-duration barrier with W anywhere between
the rails. It then tries a rise, indefinite high and fall. Time-varying
drains are unnecessary for a failure at shutdown. If these attempts
do not settle the case, try the low-supply, high-temperature miss
setting, doubling extra high time and then bisecting a proposed
bracket. Only the checked point is used as a lower witness.

For a success set the maximum candidate time from the desired ratio.
Try 1.1 ps steps, then split shift intervals and use finer steps if
needed. If no proposal covers the box, divide supply or temperature
and recurse, seeking a shorter time in each successful leaf. The
checker verifies their union and their common suffix. No fixed timing
partition or per-name parameters are loaded.

[search.cpp](search.cpp) memoizes single-bias model samples and estimates
each pin bound from corners plus padding. It uses a normalized charge
heuristic with scale 32 and count-dependent offsets. The program
bisects voltage cuts, projects neighboring faces, grows or shrinks
the trial guard and tries to tighten exits. The affine-load verifier
uses none of the heuristic offsets or padding as physical assumptions.
A failed proposal or rejected proof gives UNKNOWN. The program cannot
conclude impossibility from an unsuccessful timing search.
