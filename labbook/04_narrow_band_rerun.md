# 04 — The Narrow-Band Rerun (PREREG_002)

*Turn the diagnostic's lead into a pre-registered test, with new seeds and lines fixed in advance. It passed at the primary setting, and the sweep showed exactly where it stops working.*

## What Was Done

The diagnostic's pattern was written up as three predictions, N1 to N3, in [toy/PREREG_002.md](../toy/PREREG_002.md). That file was committed on 2 December 2026. Then the script `toy/stage1b_narrow_band.py` was committed, and only then run. It repeats the glass toy with the word distance confined to three narrow bands, across every combination of settings, 108 in all. All three predictions held at the primary setting. Across the sweep, the beam effect disappears in two specific conditions, and both can be measured in BERT.

## Why

Entry 03 found a pattern after looking. Looking after the fact can always find something, so the pattern had to be tested again from scratch: thresholds written down first, new random seeds, and one known flaw fixed (the diagnostic measured distance one way in one model and another way in the other).

The commit order is the record. Anyone can check on GitHub that `PREREG_002.md` came before `stage1b_narrow_band.py`, and both came before the results.

## The Predictions

**Gain** = R²(distance + alignment) − R²(distance alone). Both models use exactly the same distance term, a cubic in raw D. The gain therefore measures what alignment adds, and nothing else.

- **N1.** With the beam, gain ≥ 0.20 for SF in at least 2 of the 3 bands.
- **N2.** With no beam, gain ≤ 0.05 in every band. Alignment to a beam that does not exist should add nothing.
- **N3.** In every band, the beam gain exceeds the no-beam gain by at least 0.15.

The same three lines are scored for Δ (CbD), separately.

## Run It Yourself

From inside `toy/`:

```
python3 stage1b_narrow_band.py my_results.json
```

It needs only NumPy. It takes about 7.5 minutes on four cores and prints one line per band per setting, then the verdict. The master seed is 20261202. Setting number k uses seed 20261202 + 1000k for the no-beam condition and one more for the beam condition, so every line can be reproduced on its own.

## What the Code Does

It is Stage 1's code with one line changed and the scoring rewritten.

**The one changed line.** In `make_cases`, Stage 1 drew D log-uniformly over [0.001, 10]. Here it is `D = rng.uniform(band[0], band[1], n)`. Everything else in `make_cases` (pointers, beam, angle, offsets, the equation, the C1 comparison) is copied unchanged. The copy is deliberate: the diagnostic swapped the draw with a wrapper around the random-number generator, which worked but was hard to read.

**The regressions (`analyse`).** For each case it computes SF and Δ as before. Then it fits "distance alone" as cubic(D), and "distance + alignment" as cubic(D) + cubic(D·|cos θ|) + |cos θ|. It reports both R² values and their difference, the gain.

**The guard.** If any setting's C1 error reaches 10⁻¹⁰, the script stops. A wrong build must not produce results.

**The verdict (`verdicts`).** It scores N1 to N3 on the primary setting's three bands, then counts how many of the other combinations pass each line.

## What Came Out

At the primary setting (beam cosine 0.5, ρ = 0.8, no bias offset, angle spread evenly):

| Band | Gain with beam (SF) | Gain with no beam (SF) | Gain with beam (Δ) | Gain with no beam (Δ) |
| --- | --- | --- | --- | --- |
| 0.05–0.10 | 0.915 | 0.001 | 0.913 | 0.000 |
| 0.5–0.6 | 0.847 | 0.000 | 0.824 | 0.000 |
| 1.0–2.0 | 0.403 | 0.000 | 0.280 | 0.001 |

N1, N2 and N3 all hold, for SF and for Δ. C1 passed everywhere, with a largest error of 1.7 × 10⁻¹⁴. Full tables: [toy/RESULTS.md](../toy/RESULTS.md).

Across the sweep, N2 held in all 36 combinations. N1 held in 24 of 36 for SF and N3 in 12. The failures follow two settings:

**When the word line points in a random direction.** In 768 dimensions, a randomly chosen direction is almost exactly at right angles to any fixed axis. The typical |cos θ| is about 1/√768 ≈ 0.036. A word line square to the beam barely feels it, so alignment has almost nothing to add. Only the tightest beam kept a real gain.

**When the two words have random score offsets.** A random Δb shifts every lean by an amount neither distance nor alignment can see. In the narrowest band, where leans are small to begin with, it erased the gain.

## What It Means

In the toy, the diagnostic was not a fluke of its seeds or its mixed distance measure. In narrow bands, alignment with a beam carries what distance cannot, and only when there is a beam.

The sweep turns this into two concrete questions for BERT. Do real word lines have a meaningful component along the beam, or do they sit almost square to it, like random directions? And how large are real bias offsets? Stage 2 measures both.

## What It Does Not Mean

It is not an independent test. In the toy, the beam enters the lean as μ·D·cos θ by construction, so alignment *must* help inside the beam if the code is right. The thresholds were also set after the diagnostic was seen. What the rerun shows is that the pattern is stable and that the analysis can find an effect that is known to be there. It says nothing yet about BERT.

## Pitfalls

**A wide sweep takes a while.** 108 settings × 2 conditions × 20,000 cases is about 7.5 minutes on four cores. To check the code first, edit `N_CASES` to 2,000. The numbers will be noisier, but the run takes under a minute. Run small before running big.

*Fix the lines, change the seeds, run it again. Then look at where it breaks.*
