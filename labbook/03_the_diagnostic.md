# 03 — The Diagnostic, and Why It Is Not Evidence

*After a null, it is tempting to look around until something works. That is allowed, as long as what turns up is labeled for what it is.*

## What Was Done

After Stage 1 failed, a short script, `toy/diag_narrow_distance.py`, re-ran the primary setting with the word distance confined to narrow bands instead of four orders of magnitude. In narrow bands the picture changed completely: distance predicted almost nothing, and inside the beam the angle predicted most of it. This was not pre-registered. It was written after the null was seen. So it is a lead to test, not a finding.

## Why Look at All

A null result has two possible meanings. Either the idea is wrong, or the test could not see it. Stage 1's test had an obvious weakness: the distance range was far wider than anything real. Checking whether that weakness decided the outcome is ordinary diligence.

But a look taken after seeing the data is exactly the kind of choice pre-registration exists to guard against. Bands, settings and predictors can all be adjusted until something looks good. So the rule is simple: whatever the diagnostic shows gets a new, dated pre-registration with fresh seeds, and only that counts.

## Run It Yourself

From inside `toy/`:

```
python3 diag_narrow_distance.py
```

It takes about 12 seconds and imports `stage1_glass_toy.py`, so run it from the same folder.

## What the Code Does

It reuses Stage 1's `make_cases` but swaps the line that draws D. It does this with a small wrapper around the random-number generator: when `make_cases` asks for the log-uniform draw over [−3, 1], the wrapper hands back the logarithm of a uniform draw inside the chosen band instead. Everything else is Stage 1 unchanged. That trick keeps the diagnostic honest about using the same machinery, but it is hard to read. The pre-registered rerun in entry 04 replaces it with a plain copy of `make_cases` in which only the D line differs.

## What Came Out

| D band | R², isotropic, distance (SF) | R², beam, distance (SF) | R², beam, distance + alignment (SF) |
| --- | --- | --- | --- |
| 0.05–0.10 | 0.111 | 0.078 | 0.986 |
| 0.5–0.6 | 0.009 | 0.000 | 0.845 |
| 1.0–2.0 | 0.101 | 0.005 | 0.422 |

Re-run on 2 December 2026: identical to the last digit (`toy/runs/diag_rerun_2026-12-02.log`).

**Reading.** In a narrow band, distance is a weak predictor even with no beam at all. Inside the beam it falls to near zero, and alignment carries most of what is predictable. In this toy, the weak law has two sources: the narrow spread of real distances, and the beam.

## Three Things That Went Wrong, and What They Taught

**The two models measured distance differently.** "Distance alone" used a cubic in raw D. "Distance + alignment" used a cubic in log D. So the gain from adding alignment partly measured the switch from raw to log distance. In a narrow band the two are nearly the same, so the effect is small, but a comparison should change one thing at a time. PREREG_002 fixes this: both models use the same distance term.

**One band reproduced the paper's numbers, by coincidence.** In the 1.0–2.0 band with the beam, the toy gave 0.1% sheaf-contextual and 73.7% CbD-contextual, close to the published 0.148% and 71.1%. It is tempting to call that a reproduction. It is not. The band, the beam tightness and the correlation were all chosen by hand, and with enough knobs almost any pair of rates can be hit. It is recorded here so nobody cites it.

**An earlier script was discarded.** Before the version in this repository, a script written by an AI agent used random word vectors with no controlled distance, an invented rule in place of the CbD test, a new beam direction for every pair (which is no beam at all), and no C1 check. It produced numbers. They meant nothing. It was thrown away and the toy was rebuilt from the specification. The lesson: check generated code line by line against the specification, and never skip the check that compares the shortcut with the long way.

## What It Means

There is a specific, testable lead: in narrow distance bands, alignment with the beam should add a lot to distance, and should add nothing when there is no beam.

## What It Does Not Mean

It is not evidence. The settings were chosen after the null was seen, and in the toy the beam enters the lean by construction (the lean contains μ·D·cos θ directly), so alignment is *expected* to predict well inside the beam. Even a clean pre-registered pass in the toy shows only that the diagnostic holds up on fresh seeds. The independent test is BERT.

*Look after a null if you must. Label what you find, and test it again from scratch.*
