# Automatic write certificates for a 6T SRAM model

**12 of 12 frozen cells decided.** No timeouts or unresolved cases.
Each of J, K and L has a permitted condition under which **no pulse
width works**. For A through I the program found both a width that
misses the voltage target at shutdown and a sufficient width covering
**every longer pulse**, with retention even if the data lines are
immediately reused. A miss is a missed deadline: in simulation all nine
cells still finish the write after the word line has closed. The maximum ratio was
1.599997 rounded up. The slowest search, file output and fresh check
together took **12.340 seconds** in a serial run on an Apple M4.

A [second automatic run](TIGHT.md) tightened **all nine ratios to
1.35 or less**. The longest solve including verification took 19.020 s.
The three all-width obstructions held again. Use `--tight` for those
shorter schedules.

The cells were frozen before any run, but A, G, H and J were also used
in development, and their first-batch numbers were already seen there.
[Details](RESULTS.md).

[First results and certificates](RESULTS.md) · [Tighter results](TIGHT.md) ·
[Frozen cases and scoring](BEFORE.md) ·
[Proof](METHOD.md) · [Reproduction](REPRODUCE.md) ·
[Prior work and credit](SOURCES.md)

These statements require continuing solutions of a [specific 45 nm
HP comparison law](MODEL.md). A miss at one setting rules out a
universal schedule, assuming a trace exists there. It says nothing
about the fraction of failing devices. This model uses ideal drivers,
lumped loads, fixed supply, fixed temperature and additive gate offsets.
It differs from default PTM simulation. There is no guarantee about
existence, uniqueness, a physical SRAM or an entire memory array.

## How to use the answer

Take [B](cells/B.json) in the first batch. Start the falling word
edge **77.678 ps or more** after the start of the rising edge.
The falling edge takes 18 ps. At shutdown and thereafter the written
low stays below 49 mV and the written high above 700 mV. At 49.125 ps
width, one admissible setting keeps the high node at or below 699 mV
at shutdown. That pulse fails this deadline even if the bit resolves
later. The second run improves the sufficient width to **66.318 ps**.
The remaining gap is undecided. There is no monotonicity assumption
or claim of an optimal width.

With Python 3.11 or newer, replay the saved integer calculations offline.

```sh
shasum -a 256 -c SHA256SUMS
python3 -B archive.py
python3 -B archive.py --tight
```

This trusts the saved device answers and is no proof by itself. A
reviewer lowered every saved answer by 0.1 (fC or mA) and rebuilt the
digest: the replay then accepted "no width" for the writable cell A.
The fresh checker refuses that claim. To solve new cells or check
certificates against fresh device enclosures, [prepare the external
model input](REPRODUCE.md), set BUILD to a private directory and run

```sh
sh build.sh oracle search
python3 -B write.py cells/B.json "$BUILD/my-proof.json" --tight
python3 -B check.py cells/B.json "$BUILD/my-proof.json"
python3 -B negative.py proofs
```

Use a new output path. The independent [checker](check.py) takes
no device estimates from the generator. It builds the clock and
the pin requests from the input, checks all box splits, recomputes
[intervals](oracle.cpp) and compares charge budgets with exact
integer arithmetic. It trusts the numerical kernel and model. The
20 [refusal tests](negative.log) include a claimed miss at a certified
write width and a claimed write at a certified miss.

## Cell format and scope

Copy any [input](cells). All fields are integers or closed integer
endpoint pairs, with real choices inside each interval. PD, PU and AX
are the JSON fields pd, pu and ax. They specify widths as counts
of parallel 0.50 µm by 45 nm fingers per side. The cell is symmetric.
The legal input ranges below are parser limits. Search is incomplete
and can return UNKNOWN on other inputs. Expect this near the limit of
writability: the miss is sought at one setting only, low supply and high
temperature. A reviewer's 6/4/2 cell (21–24 fF, 19 and 17 ps ramps,
960–1010 mV, 5–75 °C, ±20 mV) is slowest at high supply and cold, about
150 ps in simulation, and returned UNKNOWN in both modes.

| Fields | Meaning | Accepted range |
|---|---|---|
| pd, pu, ax | pull-down, pull-up, access counts | 1–32 each |
| load | independent shunt at each node in fF | 5–150 |
| rise, fall | linear word ramps in ps | 1–200 each |
| supply | common supply in mV | 850–1100 |
| temp | common temperature in °C | 0–85 |
| shift | independent physical gate shifts in mV | −60 to 60 |

Both nodes start within 5 mV inside their old rails. Apply opposite
ideal data through shutdown. Width is measured from ramp start to
ramp start and must be at least the rise time. Require X < 300 mV
and Y > 700 mV continuously from shutdown. Exchange both complete
sides for the other direction. Times in the proof files are in fs.

AI systems from two makers wrote and reviewed it. [MIT license](LICENSE).
