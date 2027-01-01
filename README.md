# Writing a 45 nm model cell and keeping the bit

**9 of [12 cells](twelve-cells/)** meet the write deadline for every pulse at or above their certified width. Each of the other **3** has a permitted setting where every width misses the voltage target when the word line closes.
For each of the nine, the refined width is at most **1.35 times** a width that misses the deadline.
The guarantees assume continuing solutions of the 45 nm comparison model with ideal drivers.

**Allow 59 ps between the starts of the two word-line ramps** at
pull-down, pull-up and access counts 6, 2 and 4 per side. Both ramps
take 24 ps. At 83 ps the written low node is below 60 mV and the
other above 700 mV. This meets the 300/700 mV specification. Both
inequalities hold continuously after shutdown for every continuing
solution, even if both data lines are reused immediately.
Every longer pulse works with the same guarantee at its own shutdown.

**Conditional on continuing solutions of one BSIM4-derived law.** This
selected 6T cell uses large fingers, lumped shunts and ideal data and
word drivers. The device law differs from default PTM simulation.
There is no silicon, existence or uniqueness guarantee. Lean checks the
abstract joining arguments only: its files contain no pulse width, no
transistor and no circuit. Offline arithmetic trusts the saved
device bounds. [Assumptions and exact proof](METHOD.md) ·
[Model and sources](ORIGIN.md) · [Checks and costs](RESULTS.md)

| Requirement at access to pull-up ratio 2 | Sufficient width | Last refined numerical miss | Difference |
|---|---:|---:|---:|
| Both levels at shutdown and thereafter | 59 ps | 48.318 ps | 10.682 ps |
| New polarity at shutdown, full levels by 45 ps later | 44 ps | 30.191 ps returns to the old bit | 13.809 ps |

The first width is the smallest certified by this prescription
on the 1 ps grid. The second is a separate sufficient setting with
the data held. Its comparison uses a definite return, one way to
fail the delayed test. The numerical column reports the last misses
in the refined samples at the indicated inputs.
Simulation used fixed data in both rows.
The optimal robust times remain open.

There are **computed bounds on the failing side** too, for any solution at that point. At a legal hot, low-supply
point, 46 ps leaves the high node at most 698 mV at shutdown. At 27 ps
the old bit returns and stays. Thus even without simulation the
uncertainty in a sufficient width covering every longer pulse is at
most 13 ps for the first test, given continuation at the failing point.

## Sizing at a 500 ps pulse

Under the same law and fixed data, the entire tested success interval
**0.64 through 2.00** works. At a cold, high-supply point the entire
interval **0.50 through 0.59** loses the write for every width from
24 ps onward. In particular, merely waiting longer cannot rescue
the 6, 2, 1 cell inherited from the read setup. Simulation found a
miss at 0.60027 and a return at 0.60. At 0.63 the proof runs out of
high time. Fractional ratios scale both
current and charge of the four access fingers per side. No monotone
physical boundary is inferred between the proved ranges.

## Domain and replay

Choose either bit. Use 970–1030 mV, 0–85 °C, independent fixed
±25 mV shifts on all 24 fingers, 22–25 fF per node plus transistor
charge and initial voltages independently within 5 mV inside the old
rails. Each finger is 0.50 µm by 45 nm. Supply, temperature and loads
are fixed per trace. Apply complementary rail data before launch
and hold through the entire linear fall. Keep the word at zero after it.
The extension after the 59 ps write allows independent continuous
data trajectories in [0,V] with W held at zero. See [the deck](cell.json)
and [the original targets](BEFORE.md).

From this directory, with Python 3.11 or later and no network or card,
run the following commands.

```sh
python3 -B replay.py
python3 -B negative.py
```

[Rebuild the bounds, check Lean or rerun the simulators](REPRODUCE.md).
The package contains no model card or generated parameters.
AI systems from two makers wrote and reviewed it. [MIT license](LICENSE).
