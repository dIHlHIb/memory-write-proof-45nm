# Model, arithmetic and prior work

## Device identity

The circuit uses the exact-bias comparison equations in section 1 of
[the read-cycle law](https://github.com/dIHlHIb/sram-read-restore-cycle/blob/main/PROOF.md)
with [pinned source](UPSTREAM.sha256) and the SENSE half-width adaptation.
The inputs are the 95 ordered n,p binary64 parameter pairs of the
[PTM 45 nm HP bulk model](https://mec.umn.edu/ptm/). Their digest, including
the field names, is
`0724eba9bb125061eeddb3f6b26936503b414cfd3d398d5330e643decc3d0f8b`.
The upstream reference card digest is
`c9ed2e513523c57a76912a35b2860cb85e4aaa3402b69757d84efa9cc2fb8410`.
A [public mirror](https://github.com/CMU-SAFARI/CROW/blob/master/SPICESim/PTM_transistors/HP/45nm_HP.pm)
is identified in the [published comparison study](https://github.com/dIHlHIb/transistor-window-proofs-45nm).
The original runs used existing normalized inputs from that line
of work. The independent replay used text from the public mirror.
Both readers agreed on all 95 ordered pairs. Text extraction can
change byte layout. The raw file digest above is an upstream
reference only. Unused fields are outside the identity check.

The law selects cvchargemod 1, omits an oxide ratio multiplier in p gate
leakage and omits gate and body resistance relative to default simulation.
Drawn width is 0.50 µm, length 45 nm. Effective channel width subtracts
twice WINT. The drawn junction width is 0.50 µm. Areas are 0.050/0.055 µm²,
perimeters 0.80/0.70 µm, free sidewalls 0.30/0.20 µm for drain/source.
The original 1 µm series term and its thermal derivative are doubled
for the selected inverse-width law. Other geometric terms include fixed
pieces. [stage.py](stage.py) applies the pinned changes to the derivative
source. [model/finger.hpp](model/finger.hpp) implements the equations
separately and also supplies the scalar implicit solver. The numerical
derivative solver uses the upstream second implementation, the effective
field adapter in [prepare.py](prepare.py) and the same extracted pairs.
That adapter supplies remaining constants of this comparison law only.

## Trusted numerical reasoning

[cover.cpp](cover.cpp) evaluates the closed D ≥ S and D ≤ S halves and
retains the physical junction labels. A box is accepted only when the
outward upper endpoint, including sign and multiplication by a million,
is at most the proposed integer. Otherwise it is bisected or refused.
Children cover the parent with shared boundaries. Branch ties may be
tested twice. A linear functional valid on both limits is valid on their
convex hull. Failed arithmetic or a subdivision budget cannot turn a
miss into a proof. [hints.cpp](hints.cpp) samples corners to propose
ceilings. It need not find extrema. The saved subdivision counts and
maxima are receipts, not a tree of independently checkable interval leaves.

[ranges.hpp](model/ranges.hpp) uses binary64, round to nearest, gradual
underflow, correctly rounded square root, no contraction or reassociation.
A basic result is expanded by 2⁻⁵⁰ times its magnitude plus 10⁻²⁸⁰.
For exp, divide by 4096, use degree 12 on magnitude below 0.1, then
square 12 times. For log, reduce by powers of two and sum the odd
series to degree 35 with argument magnitude at most 1/5. Small log1p
uses the ratio x/(2+x). [errors.py](model/errors.py) checks the
rational budgets, including the short arctangent series. Constants
follow the model convention for decimal and binary inputs.

The endpoint reductions in the independent read-window review carry
over. In particular junction charge is increasing in the bias variable
on both branches. Smoothed drain drop is increasing in drain span and
saturation voltage, with each derivative between zero and one. Its
fraction of saturation decreases with saturation voltage. The intrinsic
partition functions are increasing in one minus that fraction. For the
gate tunneling partitions, integrate t exp(−t) and (d−t) exp(−t) from
0 to d, bounding the exponential by its endpoint values. The length
correction log(1+cz)/c decreases in c > 0 by integrating 1/(1+ct).
Use the equation branches only on their checked device domains.

[term.py](term.py) retains three dependency reductions from the running
differential study. For positive s, the derivative of s log(1+exp(u/s))
in s is binary entropy, hence nonnegative. For saturation write d for the
smaller-root voltage, f = Ad/w, 0 ≤ f < 1. It solves

    d/(1−Ad/w) = E + z(2w−Ad).

On this domain the left side increases in d and the right side decreases.
Consequently d increases in w, E and z, and decreases in A. Finally for
the transport term g(d) = d k(1−bd)/(h+jd+Rk(1−bd)) expand around o.
Subtract g(o), factor d−o and divide by the same denominator. Intersect
this interval with the direct expression. The two formulas coincide for
all admissible inputs. The unused drain-plus-source option is inherited
from work on the sense circuit. This proof requests individual pins only.

For the ratio and weak-access proofs [jac.py](jac.py) retains just the
charge part of the upstream interval gradient evaluator. It rebuilds
thermal constants for each shared-endpoint band and uses the pinned
jet, clipping and interval code. The arithmetic assumptions and centered
enclosures of that different library are those in the
[upstream numerical argument](https://github.com/dIHlHIb/sram-voltage-temperature-read-window/blob/main/EVIDENCE.md).
[jac.cpp](jac.cpp) splits a derivative query until all requested
inequalities hold throughout. Inverter D and shifted G span
[−250,1280] and [−275,1305] mV with S = 0. For the access fingers S spans
[−250,1280], shifted G spans [945,1055], D is 0 or in [970,1030] mV.
Those derivative bounds are used only with the word fully high.
The conversion of device formulas, physical assumptions, interval
identities and floating-point environment remain trusted. The numerical
stress checks can expose discrepancies but cannot certify these premises.

## Prior work and code lineage

[Wei Dong, Peng Li and Garng M. Huang](https://www.cecs.uci.edu/~papers/iccad08/PDFs/Papers/05C.1.pdf)
study dynamic SRAM stability through separatrix crossing.
[Yang Song, Hao Yu and Sai Manoj Pudukotai DinakarRao](https://mason.gmu.edu/~spudukot/Files/TCAD14.pdf)
analyze SRAM write and read robustness under process variation with
zonotope reachability. [Seng Oon Toh](https://escholarship.org/uc/item/6c77c95k)
reports 45 nm SRAM measurements with swept word pulses in chapter 2
of *Nanoscale SRAM Variability and Optimization*. For predictive models
see [W. Zhao and Y. Cao](https://doi.org/10.1109/ISQED.2006.91).
Dynamic write metrics, 45 nm write studies, sensitivity to sizing and
reachability are established.

The [published windows](https://github.com/dIHlHIb/transistor-window-proofs-45nm)
and [read-cycle proof](https://github.com/dIHlHIb/sram-read-restore-cycle)
by dIHlHIb supply the finite contact lemmas, the interval library
and the device-law lineage. The read proof also uses moving charge
references. Earlier work on sensing supplied the symmetric inverter,
shifts, shunts and junctions. A differential study supplied the signed
charge budget, interval improvements, normalized model adapter and
basis for the challenges. This package adapts code from both studies.
No prior timing or sizing decision is
a numerical premise. MIT notices appear in [LICENSE](LICENSE) and
[LICENSE.upstream](LICENSE.upstream). Obtain the upstream source and
card separately under their terms.

This package adds joint voltage and charge contact with conditional
cross-node projection, shift centering, a moving pair of physical reference
charges, duration-independent success and failure tests under the same
law, and comparisons with adversarial simulation. The literature search
was limited. No priority, speed comparison to another solver, fabrication
or silicon validation claim is intended. Produced by AI systems without
human engineering review.
