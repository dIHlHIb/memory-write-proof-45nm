# Device assumptions and trust boundary

Use [the read-cycle equations](https://github.com/dIHlHIb/sram-read-restore-cycle/blob/main/PROOF.md)
with the supplied write study's half-width specialization. Each finger
has 45 nm drawn length and 0.50 µm width, subtracting twice WINT for
the channel. Drain/source areas are 0.050/0.055 µm², perimeters
0.80/0.70 µm and free sidewalls 0.30/0.20 µm. Relative to the earlier
1 µm read law, the series term and its temperature correction double.
The [direct code](finger.hpp) including the algebraic changes specifies
the exact-bias law. The 95 ordered pairs are exact binary64 inputs.
Use decimal model constants as in the upstream specification.
This is a BSIM4-derived comparison including nonlinear charge. It
chooses cvchargemod 1, omits the p gate leakage oxide ratio and
omits gate and body resistances. It differs from default PTM simulation.
Use continuous charges and include the convex hull of the limiting
current tuples at branch ties.

This has two dynamic nodes and ideal sources. The additive physical
gate shifts model a specific fixed bias uncertainty. The box excludes
supply motion, wire coupling, layout extraction, line resistance,
noise injection, ageing, read disturb and launch generation. Do not
infer production yield or transistor widths for a foundry from these
finger multiplicities.

## Terminal enclosures

[oracle.cpp](oracle.cpp) returns signed, scaled upper bounds for
individual pins. It evaluates both closed exchange halves, retaining
the physical junctions, and narrows each box to the coordinate
projections of the half. Empty halves can be dropped. Both children
of each midpoint split share the boundary. Scalar corners and the
tolerance steer the subdivision only. On any accepted box use the
actual interval upper endpoint even if it exceeds the target. Take the
largest and round upward after scaling. If an operation fails, subdivide
or reject. No device sample can be accepted in place of an enclosure.
Linear bounds valid on both branch limits hold on their convex hull.
The single-pin evaluator skips the other outputs, which do not enter
the requested formula.

The [numerical review](https://github.com/dIHlHIb/transistor-window-proofs-45nm/blob/main/REVIEW.md)
gives the inherited endpoint reductions. These include monotonicity of
the junction charge and smoothed drain drop, the intrinsic partition
bounds, the exponential endpoint bounds for the two tunneling
partitions and the decreasing length correction log(1+cz)/c at c>0.
Additional reductions inherited from the supplied write solver are

* s log(1+exp(f x/s)) increases in x and is nondecreasing in positive
  s for f>0. The derivative in s is binary entropy in natural units.
* The saturation root d satisfies d/(1−Ad/w)=E+z(2w−Ad), 0≤Ad/w<1.
  The two sides move in opposite directions as d increases. Thus d
  increases with w,E,z and decreases with A.
* For effective drop d, put k=W C(u) u/L, h=1/μ, j=1/(2 velocity L),
  b=A/(2w), D(d)=h+jd+Rk(1−bd) and f(d)=dk(1−bd)/D(d). Subtract f(o)
  at a fixed binary64 center o. Exact expansion gives

      f(d) = f(o) + (d−o)[k(1−b(d+o))−f(o)(j−Rkb)]/D(d).

  Intersect that range with the direct one. The lower bound 1−bd≥1/2
  is used only on the actual drop.

[ranges.hpp](ranges.hpp) assumes IEEE binary64 nearest rounding, gradual
underflow, correctly rounded basic operations and square root, no
reassociation, no fused contraction and ordinary decimal conversion.
It widens basic results r by |r| times 2⁻⁵⁰ plus 10⁻²⁸⁰. Exponential
uses degree 12 after division by 4096, twelve squarings and relative
padding 3×10⁻¹¹. Log uses power-of-two reduction, the odd series through
degree 35 and padding 2×10⁻¹². There are separate small log1p and atan
rules. [errors.py](errors.py) checks rational error budgets. The model,
endpoint reductions, branch implementation, floating environment,
compiler and checker remain trusted. There is no machine-checked theorem
of their correctness. The point solver has its own cutoff and smoothing
conventions and shares the extracted parameters. Agreement is a test,
never an enclosure.
