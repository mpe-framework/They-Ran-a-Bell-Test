# PREREG_002 — Narrow-Band Glass Toy

*DRAFT. Becomes binding only when committed to the repo, dated, before any run. Supplements EXPERIMENTS.md; does not replace it. The Stage 1 null stands.*

## Why this exists

Stage 1 swept word distance over four orders of magnitude and P2 failed: distance swamped the beam. A post-hoc diagnostic suggested that in narrow distance bands, alignment carries much of what distance cannot. That diagnostic is not evidence until tested against lines fixed in advance. This file fixes them.

## Build (unchanged from Stage 1 unless stated)

- Code: toy/stage1_glass_toy.py, same equation, same pointer model, same two tests, d = 768.
- **Change:** distance D drawn uniform within a fixed band per run, not log-uniform over [0.001, 10].
- Bands (fixed now): [0.05, 0.10], [0.5, 0.6], [1.0, 2.0]. These are toy units. They are not yet tied to the distances between real BERT noun pairs; Stage 2's M1 measures the real band and maps it onto this scale.
- Beam tightness (average cosine between pointers): 0.2, 0.5, 0.8. Primary 0.5.
- Correlation between sentences ρ: 0.5, 0.8, 0.95. Primary 0.8.
- Δb = 0 primary; one run with Δb ~ N(0, 2²).
- θ: cos θ uniform on [−1, 1] primary; random word direction as a sweep.
- 20,000 cases per condition per setting. New seeds, recorded in the commit.
- Alignment predictors: |cos θ| and the projection |m · Δx|. Distance alone = cubic(D). Distance + alignment = cubic(D) + cubic(projection) + |cos θ|. The distance term is identical in both models, so the gain measures alignment and nothing else. (The 30 Nov diagnostic used cubic(D) for distance alone and cubic(log D) inside distance + alignment; that mismatch is fixed here and the code must follow this line.)

## Checks

- C1: formula ε matches direct softmax to < 1e-10. Else stop.

## Predictions (Proposed)

Named N1–N3 so they do not collide with P4 and P5 in EXPERIMENTS.md Stage 2.

Define gain = R²(distance + alignment) − R²(distance alone).

- **N1.** Beam condition: gain ≥ 0.20 for SF, in at least 2 of 3 bands at the primary setting.
- **N2.** Isotropic condition: gain ≤ 0.05 for SF in every band (alignment to a beam that does not exist should add nothing).
- **N3.** Beam gain exceeds isotropic gain by ≥ 0.15 in every band.
- Same three for Δ (CbD), reported separately.

## Kill lines

- N1 fails: alignment does not rescue prediction inside the beam; the diagnostic was noise or artefact. Report.
- N2 fails: alignment helps without a beam, so the predictor is picking up something other than the beam. Report.
- N1 holds, N3 fails: the beam effect is not distinct from the isotropic case. Report.

## Sweeps to report

All bands × beam tightness × ρ × Δb × θ mode, so it is clear whether any conclusion depends on one setting.

## Not claimed

In the toy, the beam enters the lean as μ·D·cos θ by construction, so alignment is expected to predict well inside the beam. These thresholds were set after the diagnostic was seen. Passing them shows the diagnostic reproduces on fresh seeds; it is not an independent test. The independent test is Stage 2. Passing this does not show BERT works this way. Matching published contextual rates by choice of settings is not a reproduction and will not be reported as one.

## Next if it passes

Stage 2 on bert-base-uncased: measure real pointer anisotropy (M1), per-pair alignment (M2), and regressions (M3), as in EXPERIMENTS.md.
