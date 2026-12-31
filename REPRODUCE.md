# Serial replay

Work inside this distribution. No command needs a network connection.
Use trusted inputs. Python 3.11 or later with the standard library is
sufficient for the saved evidence. For other steps use stock Lean
4.19.0 and a C++17 compiler with strict IEEE binary64 semantics. The
experiments ran on an Apple silicon Mac. Keep all outputs outside
the distribution. Run each shell block with `set -e` and check every exit status.

## No card needed

```sh
python3 -B replay.py
python3 -B negative.py
export BUILD="$PWD/../private-build"
mkdir -p "$BUILD"
LEAN=lean sh lean.sh
```

The first command checks the local manifest and the complete file set
for each group. For each case it reconstructs the terminal requests,
replays signed budgets and checks a second physical stamping calculation
with rational arithmetic. It reads the saved gradient receipts and tests
the numerical brackets. The mutation tests change coverage, clocks,
device requests, projections, guard bounds, reference steps and other
evidence in memory. Lean checks theorems, with no Mathlib build and no
numerical files imported. Neither the trusted manifest nor these commands
establish the original terminal bounds. See [the proof boundary](METHOD.md).

## Rebuild the intervals

Use an empty private BUILD, an independent local copy of the
[upstream checkout and model input](ORIGIN.md) and the following commands.
Do not distribute generated headers, normalized data, temporary model
files or executables. The card reader and derivative code are pinned.
The original machine already had the normalized private inputs. Its
fresh builds started at that point.

```sh
export BUILD="$PWD/../interval-build"
export SRAM=/absolute/path/to/sram-read-restore-cycle
export CARD=/absolute/path/to/45nm_HP.pm
python3 -B stage.py
python3 -B model/prepare.py
sh build.sh jac hints cover
"$BUILD/jac" 10 > "$BUILD/gradients.log"
python3 -B -c 'from replay import *; derivatives(Path(os.environ["BUILD"])/"gradients.log")'
python3 -B generate.py "$BUILD/fresh"
python3 -B replay.py "$BUILD/fresh"
```

The gradient command must exit successfully. The Python check covers
all 36 cumulative records. The last replay checks the freshly generated
terminal evidence against the same gradient limits used by the
distributed proof.

When an alternative folder supplies a terminal row absent from
the corresponding trusted file, replay additionally requires the
private cover library and recomputes that row, including its counts
and largest rounded endpoint. The other rows still depend on the
trusted local receipts. The gradient limits and saved summary still
belong to the distribution. A local manifest checks integrity given
a trusted distribution. It cannot authenticate itself.
Compare the two gradient logs directly for
bit-for-bit replication on a matching host.

To recompute all terminal enclosures on the saved proposals without
running proposal search, use `python3 -B recheck.py`. Append `write` to
restrict that operation to the strict width with free data after shutdown.
Check the gradient limits separately as above for strength and weak-cell
claims.

To rebuild a single group, append one or more names to the generate
command. The groups are write (strict), flip (delayed levels), ratio
and upper (two adjacent access intervals), and loss (three failure
proofs). A failed enclosure, exception, bad deadline or incomplete
directory means unknown. Use a fresh directory when changing proposals.
Each .json.gz is a complete case checkpoint. Elapsed times include
proposal search within the fixed schedule, interval evaluation, local
integer replay and compressed output. They exclude queue time, compilation,
separate derivative precomputation, exploratory searches, challenges,
the second audit and Lean. Resource tests are refusal checks, not a
process timeout. The full sweep executes cases one at a time.

## Simulation and attacks on the result

```sh
sh build.sh sim sample
python3 -B grid.py
python3 -B ratio_grid.py
python3 -B search.py "$BUILD/new-adversary.json"
python3 -B refine.py "$BUILD/new-refined.json"
python3 -B check_samples.py
```

The width search reuses the common prefix proposal from the limiting
case and makes new proposals for the suffix. It needs the hints library.
Only an accepted interval proof gives a positive answer. The search
for failing inputs uses a fixed random seed. The refinement script uses
the **distributed** [adversary](adversary.json) so the reported comparison
can be repeated independently of search ordering. Compare the new search
file before interpreting any different input. The stress checker uses the
upstream scalar law on the **distributed** terminal requests.

## File format

Each [compressed case](evidence) is one JSON object. A terminal row
stores lower and upper Celsius endpoints, polarity (1 for p), D/G/S
index 0/1/2, signed direction, charge flag, three pairs of normalized
mV bounds, proposal padding, integer ceiling, subdivision visits, accepted
leaves and the largest outward endpoint rounded up. The ceiling and rounded
endpoint use micro-fC or micro-mA. Counts include both exchange
roots. After projection every split creates two feasible children.
Thus visits are even and leaves equal half the visits plus one
when the drain and source intervals intersect, including a tie.
For disjoint intervals one of the two roots is empty and leaves
equal half the visits. In a timed case read the seed, then
rows of phase, duration in fs (null for arbitrary), word interval, guard
faces, exit faces, four updates and guard slacks. Each update stores cut,
signed rate, optional cut charge, optional projection and exit charge.
A ratio path has vertices and separate rates and costs for the two ratio
endpoints. The physical time of a move is the larger of their durations.
The exact operations are in [the method](METHOD.md).
