# Frozen test • 31 December 2026

Before running any new solver or simulator. The prior single-cell results
are known, including the 6/2/4 write and the 6/2/1 obstruction. Include
both for comparison. All other rows test transfer. No retuning these
cells, stopping criteria for scoring or goals after seeing results.

| id | PD PU AX | shunt fF | rise fall ps | supply mV | °C | ± shift mV |
|----|----------|----------|--------------|-----------|----|------------|
| A | 6 2 4 | 22 25 | 24 24 | 970 1030 | 0 85 | 25 |
| B | 4 2 3 | 24 26 | 16 18 | 950 990 | 10 70 | 20 |
| C | 5 2 5 | 30 32 | 18 14 | 1000 1040 | 0 75 | 20 |
| D | 6 3 4 | 32 35 | 25 20 | 980 1020 | 25 85 | 25 |
| E | 3 1 2 | 16 18 | 12 16 | 960 1000 | 0 60 | 15 |
| F | 8 3 6 | 36 40 | 20 24 | 990 1030 | 20 85 | 25 |
| G | 4 2 2 | 26 28 | 14 12 | 980 1020 | 0 85 | 20 |
| H | 5 2 3 | 20 22 | 20 22 | 930 970 | 15 75 | 20 |
| I | 7 3 5 | 28 31 | 16 16 | 1010 1050 | 0 70 | 25 |
| J | 6 2 1 | 22 25 | 24 24 | 970 1030 | 0 85 | 25 |
| K | 7 4 1 | 34 37 | 16 24 | 950 1000 | 0 80 | 20 |
| L | 5 3 1 | 24 28 | 22 18 | 990 1040 | 10 85 | 25 |

Use the earlier write package's 45 nm HP comparison law. PD, PU and AX
are counts of parallel 0.50 µm fingers per side. Independent shunts in
the given common interval and independent constant gate shifts per
finger. Supply and temperature fixed on a trace. Old X high, Y low,
independently 0 to 5 mV inside their rails. Mirror by symmetry. Ideal
complementary data 0,V through shutdown. Linear word rise then high
then linear fall and zero forever. Width w measured between starts of
ramps, w at least the rise. X < 300 mV and Y > 700 mV required from
shutdown (w + fall) forever. Fixed data allowed after shutdown. Try for
the stronger immediate data reuse of the prior study. All claims are
conditional on continuing solutions of that law.

A point requires either

* a checked miss at one admissible setting at w = L and checked success
  for the entire box for **all real w ≥ U**, with L < U and 5U ≤ 8L, or
* a checked obstruction at one admissible setting **for all real w ≥ rise**.
  A universal choice of width would then be impossible. No finite ratio
  assigned. This does not require every chip in the box to fail.

Use one common algorithm from the numbers alone. Include miss search,
all subdivision, certificate creation, file I/O and separate fresh
interval checking in **under 60 s elapsed per point**, cold per-cell
caches. Exclude compilation, queue before execution and additional
attacks. One serial process. Save full results, unresolved first. A
partial result, too wide a ratio or overtime scores zero. Fewer than
9 points of 12 kills the target. An accepted false claim invalidates
the corresponding proof method. Refuse invented false certificates,
including a swapped deck, broken domain cover, shortened pulse or
absent tail and a false miss. Check independently against another
computation. No conclusion about silicon or optimality. Report the
first scored batch on the complete suite separately from development
checks, and identify any later changes.
