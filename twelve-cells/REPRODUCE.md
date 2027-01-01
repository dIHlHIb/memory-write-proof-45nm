# Reproduction

Work from this folder. Use Python 3.11 or newer and a C++17 compiler
with IEEE binary64 and strict floating-point evaluation. Run serially.
Use a new, private build directory, outside the whole repository.
All paths below are local. No command fetches a file.

## Obtain the device input

Supply a local copy of the [PTM 45 nm HP bulk model](https://mec.umn.edu/ptm/)
under its own terms. See the [CROW mirror](https://github.com/CMU-SAFARI/CROW/blob/master/SPICESim/PTM_transistors/HP/45nm_HP.pm)
identified in the [prior study](https://github.com/dIHlHIb/transistor-window-proofs-45nm/blob/main/ORIGIN.md).
The upstream raw reference SHA-256 is
`c9ed2e513523c57a76912a35b2860cb85e4aaa3402b69757d84efa9cc2fb8410`.
The reader requires the 95 used pairs, including field names, to match
`0724eba9bb125061eeddb3f6b26936503b414cfd3d398d5330e643decc3d0f8b`.
The build checks the resulting header bytes too. The runs here started
from that exact private header supplied with the automated read study.
Do not redistribute cards, generated headers or compiled libraries.

```sh
set -eu
export BUILD="$PWD/../../twelve-cells-build"
export CARD=/absolute/path/to/45nm_HP.pm
python3 -B prepare.py
sh build.sh oracle search
python3 -B write.py cells/A.json "$BUILD/my-proof.json"
python3 -B check.py cells/A.json "$BUILD/my-proof.json"
python3 -B batch.py "$BUILD/my-batch"
```

Use a fresh proof filename and a fresh batch folder. The CLI publishes
a proof at the given path only after a successful independent check.
A .pending file can be left from an unsuccessful attempt. Discard it.
An invalid input, lost enclosure or unsuccessful plan is UNKNOWN. A
batch row also records whether the time and ratio pass the separate
scoring rule. A correct proof can miss a performance goal.

## Check without the generator

Only oracle is needed to re-evaluate a certificate. The frozen set uses
the same path as new inputs. The following example checks one and then
builds a new archive of all device answers.

```sh
sh build.sh oracle
python3 -B check.py cells/J.json proofs/J.json
python3 -B archive.py build proofs "$BUILD/new-bounds"
```

The archive is optional. Run `python3 -B archive.py` with no arguments
for an arithmetic replay with **trusted archived device answers**.
Each .bin file holds a 32-byte SHA-256 followed by big-endian signed
32-bit upper bounds on first requests in a 120000-entry LRU cache.
Hash the ordered requests (13 big-endian signed integers per request)
then all the answer bytes. This binds the whole request stream. It
cannot establish correctness of a replaced archive or validate an
interval leaf. Use the fresh checker for that. Never use the archived
answers to check a new proof.

## Negative tests and numerical challenges

For refusal tests use `python3 -B negative.py proofs` after building
oracle and search. For the numerical test also place the unmodified
`second/mos.hpp` from the [read-cycle source](https://github.com/dIHlHIb/sram-read-restore-cycle)
at `$BUILD/mos.hpp`. The adapter checks SHA-256
`85cf12af2464d6ca1fa614ddbd6488cb5745e164d55e8ea02ed300c8405e0f5e`,
writes the equivalent input for this comparison law and adapts the
raw-card length check to 130 fields.

```sh
sh build.sh challenge
python3 -B challenge.py proofs
```

The independent solver stamps derivative matrices at physical X,Y
and uses classical RK4, including feedthrough from W and the changing
data. Its cutoff conventions differ slightly. It checks the declared
miss point with two step sizes. At the claimed upper width and longer
pulses, the two data lines swap in 2 ps immediately after shutdown,
stay reversed for 40 ps, swap back in 2 ps and stay for 60 ps.
These finite samples are attempts at falsification.

For a worked breakdown of the three all-width obstructions run
`python3 -B barriers.py`. This reads the trusted archives only after
their query streams have been checked. For the optional second run use
[the refinement commands](TIGHT.md).
