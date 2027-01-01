# Sources and scope of the contribution

A limited pre-experiment search used public terms for SRAM dynamic
write stability, pulse width, reachability, variation, formal verification
and interval models. Bibliographic details were checked separately.

* Jiajing Wang, Satyanand Nalam and Benton H. Calhoun,
  [Analyzing Static and Dynamic Write Margin for Nanometer SRAMs](https://doi.org/10.1145/1393921.1393954),
  ISLPED 2008, pp. 129–134. Critical pulse width is an established metric.
* Wei Dong, Peng Li and Garng M. Huang,
  [SRAM Dynamic Stability: Theory, Variability and Analysis](https://doi.org/10.1109/ICCAD.2008.4681601),
  ICCAD 2008, pp. 378–385. Their timing analysis uses the separatrix
  of the bistable system. Crossing it and meeting both specified voltage
  levels at shutoff are different tests.
* Seng Oon Toh, Zheng Guo, Tsu-Jae King Liu and Borivoje Nikolić,
  [Characterization of Dynamic SRAM Stability in 45 nm CMOS](https://doi.org/10.1109/JSSC.2011.2164300),
  IEEE Journal of Solid-State Circuits 46(11), 2011, pp. 2702–2712.
  Pulsed word lines were already used in a 45 nm test chip. The data
  here come from a different, predictive model.
* Yang Song, Hao Yu, Sai Manoj Pudukotai Dinakarrao and Guoyong Shi,
  [SRAM Dynamic Stability Verification by Reachability Analysis with Consideration of Threshold Voltage Variation](https://mason.gmu.edu/~spudukot/Files/Conferences/ISPD13.pdf),
  [ISPD 2013, pp. 43–49](https://doi.org/10.1145/2451916.2451927).
  Yang Song, Hao Yu and Sai Manoj Pudukotai DinakarRao,
  [Reachability-Based Robustness Verification and Optimization of SRAM Dynamic Stability Under Process Variations](https://doi.org/10.1109/TCAD.2014.2304704),
  IEEE Transactions on Computer-Aided Design of Integrated Circuits
  and Systems 33(4), 2014, pp. 585–598. These works propagate zonotopes
  under variation and address write failure and sizing. The journal
  paper describes the effect of trajectory truncation on coverage
  in its write experiments on p. 594. It treats individual write pulses
  of 25, 29 and 50 ps with a BSIM3 model and threshold variation entered
  as a noise current. Here a missing region causes the checker to refuse
  the proof.
* Chao Yan and Mark R. Greenstreet, Circuit Level Verification of a
  High-Speed Toggle, FMCAD 2007
  ([slides](https://cs.utexas.edu/~hunt/FMCAD/2007/presentations/fmcad07-yan-greenstree-talk.pdf)).
  Outward-rounded reachability for transistor-level differential
  equations, applied to a toggle flip-flop. Conservative proofs about
  transistor circuits are therefore not new here.
* James Boley, Vikas Chandra, Robert Aitken and Benton Calhoun,
  [Leveraging Sensitivity Analysis for Fast, Accurate Estimation of SRAM Dynamic Write VMIN](https://past.date-conference.com/date17/files/proceedings/2013/pdffiles/12.5_2.PDF),
  DATE 2013. Estimates write failure against pulse width statistically.
  Its static write VMIN is the voltage at which even an infinitely long
  word pulse fails. Cells that no width can write are therefore a known
  class. Here one such setting is proved for the model, not estimated.
* Amin Maher and Hossam A. H. Fahmy,
  [Using range arithmetic in evaluation of compact models](https://www.informatik.uni-wuerzburg.de/fileadmin/10030000/scan2014/talks/F1_3.pdf),
  SCAN 2014 (slides). Interval circuit simulation, steady state and
  transient, with BSIM4 named as unfinished. Interval evaluation of
  compact transistor models is therefore not new here.
* Wei Zhao and Yu Cao, [New Generation of Predictive Technology Model for Sub-45nm Design Exploration](https://doi.org/10.1109/ISQED.2006.91),
  ISQED 2006, pp. 585–590, for the predictive model family.

## Direct predecessors

Both MIT studies credit dIHlHIb.

* [Writing a 45 nm model cell and keeping the bit](../README.md) supplied the circuit,
  thresholds, gate offset centering idea, four signed charge comparisons,
  conditional projection, arbitrary dwell and reuse argument, corner
  patterns and known outcomes on one strong and one weak sizing.
  We reuse its half-width finger, ranges, error budgets, input reader,
  algebraic reductions and adapt its numerical challenge. Its fixed timing
  bands, derivative calculations, stationary pairs and proof data are
  absent here.
* *From a MOS netlist to a crossing window* supplied the separation of
  planner from fresh reconstruction, adaptive terminal enclosure code,
  header identity check and adapter for an independent numerical solver.
  Neither its read paths nor its device geometry are used as write proofs.

The published lineage includes dIHlHIb's
[switched-circuit charge comparison](https://github.com/dIHlHIb/switched-circuit-charge-comparison),
[transistor window proofs at 45 nm](https://github.com/dIHlHIb/transistor-window-proofs-45nm)
and [SRAM read and restore cycle](https://github.com/dIHlHIb/sram-read-restore-cycle).
See the [upstream device specification](https://github.com/dIHlHIb/sram-read-restore-cycle/blob/main/PROOF.md)
and [numerical review](https://github.com/dIHlHIb/transistor-window-proofs-45nm/blob/main/REVIEW.md).
Retain the [MIT notice](LICENSE). The separate PTM input stays under its
own terms.

The question here is whether a single search from cell numbers can
synthesize a pair of proofs or an all-duration obstruction, including
continuous parameter coverage, release of the data lines and fresh
checking inside the same timing budget. The studies above are not
head-to-head baselines. No priority or solver speedup claim.
