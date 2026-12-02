# Stage 1 Results: The Glass Toy

*Run 30 November 2026 against EXPERIMENTS.md (pre-registered 25 November 2026). Predictions and kill lines unchanged. NumPy only, d = 768, 20,000 cases per condition per setting.*

## Implementation choices the spec left open

Fixed in the header of `stage1_glass_toy.py` before the first run.

- Distance D drawn log-uniform on [0.001, 10], so the lean ε runs from near 0 to near ±1 in both conditions, as the spec asks. "Distance alone" is a cubic in log D (raw-D cubic and linear also reported).
- Pointers: p_i = μm + √ρ·c + √(1−ρ)·e_i. The beam axis m is one fixed direction for all cases. Isotropic means μ = 0.
- Beam tightness: Ethayarajh (2019) shows BERT is anisotropic in every layer, but the BERT value appears only in his Figure 1 and is measured on hidden states, not the post-head pointer. The average cosine between pointers of different cases is therefore bracketed at 0.2 / 0.5 / 0.8, primary 0.5. Stage 2's M1 measures the real value.
- θ (angle between beam and word arrow): primary = cos θ uniform on [−1, 1]. Sweep = word arrow in a random direction in 768 dimensions.
- P3 scoring: lost = R²(A) − R²(B, distance); recovered = R²(B, distance + alignment) − R²(B, distance). Passes if recovered ≥ lost / 2.

## Checks

**C1 passes.** ε from the formula matches the direct two-word softmax to within 3.5 × 10⁻¹⁴ in every setting.

**C2 passes.** Under isotropic pointers, closer pairs are more contextual on both tests.

## Predictions (pre-registered lines, not moved)

Primary setting: ρ = 0.8, beam cosine 0.5, Δb = 0.

| Test | R², isotropic, distance | R², beam, distance | R², beam, distance + alignment | P1 | P2 | P3 |
| --- | --- | --- | --- | --- | --- | --- |
| SF | 0.902 | 0.888 | 0.932 | holds | fails | moot |
| Δ (CbD) | 0.822 | 0.888 | 0.930 | holds | fails | moot |

P2 fails in all seven settings: every ρ, every beam tightness, both θ distributions, and with Δb spread. **Kill line triggered:** as specified, the beam is not enough to weaken the law in this toy. P3 is moot, because nothing was lost to recover.

With Δb spread (s = 2), distance weakens in both conditions (SF R² 0.21 isotropic, 0.37 beam) and P1 fails. The bias offsets alone weaken the law.

## Diagnostic (not pre-registered; added after the run)

D spanned four orders of magnitude. Across a range that wide, distance swamps everything else. Real noun pairs sit in a narrow band. `diag_narrow_distance.py` repeats the primary setting with D confined to narrow bands.

| D band | R², isotropic, distance (SF) | R², beam, distance (SF) | R², beam, distance + alignment (SF) |
| --- | --- | --- | --- |
| 0.05–0.10 | 0.111 | 0.078 | 0.986 |
| 0.5–0.6 | 0.009 | 0.000 | 0.845 |
| 1.0–2.0 | 0.101 | 0.005 | 0.422 |

**Reading.** In a narrow band, distance is a weak predictor even with isotropic pointers. Inside the beam it falls to near zero, and alignment carries most of what is predictable. In this toy the weak law has two sources: the narrow spread of real distances, and the beam.

**Not a fit.** In the 1.0–2.0 band the beam condition gave 0.1% sheaf and 73.7% CbD, close to the published 0.148% and 71.1%. That comes from hand-chosen settings. It is a coincidence, not a reproduction, and should not be cited as one.

## What this changes

House rule 2: the D range was badly chosen for P1 and P2 as written. The original lines stay, and so does the null. A narrow-band version is pre-registered separately (PREREG_002). Stage 2 on BERT decides what is actually true.

---

# Stage 1b Results: The Narrow-Band Glass Toy (PREREG_002)

*Run 2 December 2026 against [PREREG_002.md](PREREG_002.md), committed the same day before the run (commit order: PREREG_002, then `stage1b_narrow_band.py`, then this run). Thresholds unchanged. NumPy 2.5.3, d = 768, 20,000 cases per condition per setting, master seed 20261202. Full output: `runs/stage1b_run_2026-12-02.log` and `runs/stage1b_results_2026-12-02.json`. Run time 7.5 minutes on four cores.*

## Choices PREREG_002 left open (fixed in the script header before the run)

- The sweep is the full grid PREREG_002 lists: 3 bands × beam cosine {0.2, 0.5, 0.8} × ρ {0.5, 0.8, 0.95} × Δb spread {0, 2} × θ mode {spread, random}, 108 settings.
- N1–N3 are scored at the primary setting (beam cosine 0.5, ρ 0.8, Δb = 0, θ spread). The other 35 combinations are reported as counts, not used for the verdict.

## Check

**C1 passes.** Largest difference between the formula's lean and the direct softmax over all 216 runs: 1.7 × 10⁻¹⁴ (tolerance 10⁻¹⁰).

## Primary setting, per band

gain = R²(distance + alignment) − R²(distance alone). Distance is cubic(D) in both models.

| D band | Condition | Sheaf rate | CbD rate | SF: R² distance | SF: R² + alignment | SF gain | Δ: R² distance | Δ: R² + alignment | Δ gain |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.05–0.10 | isotropic | 100.0% | 100.0% | 0.110 | 0.111 | 0.001 | 0.117 | 0.117 | 0.000 |
| 0.05–0.10 | beam | 15.2% | 100.0% | 0.071 | 0.987 | **0.915** | 0.073 | 0.985 | **0.913** |
| 0.5–0.6 | isotropic | 21.4% | 100.0% | 0.012 | 0.012 | 0.000 | 0.012 | 0.012 | 0.000 |
| 0.5–0.6 | beam | 0.9% | 99.3% | 0.000 | 0.848 | **0.847** | 0.000 | 0.824 | **0.824** |
| 1.0–2.0 | isotropic | 2.3% | 90.6% | 0.104 | 0.104 | 0.000 | 0.097 | 0.098 | 0.001 |
| 1.0–2.0 | beam | 0.1% | 73.5% | 0.004 | 0.407 | **0.403** | 0.005 | 0.284 | **0.280** |

## Verdicts (primary setting)

| Prediction | Line | SF | Δ (CbD) |
| --- | --- | --- | --- |
| N1 | beam gain ≥ 0.20 in at least 2 of 3 bands | **holds** (0.915, 0.847, 0.403: all 3) | **holds** (0.913, 0.824, 0.280: all 3) |
| N2 | isotropic gain ≤ 0.05 in every band | **holds** (max 0.001) | **holds** (max 0.001) |
| N3 | beam gain exceeds isotropic gain by ≥ 0.15 in every band | **holds** (smallest margin 0.403) | **holds** (smallest margin 0.279) |

No kill line is triggered. On fresh seeds, the 30 November diagnostic reproduces: in narrow distance bands, distance alone predicts little, and inside the beam alignment carries most of what is predictable. Alignment adds nothing when there is no beam.

## Across the sweep

Number of the 36 combinations (each scored over its three bands) in which each line holds:

| Line | SF | Δ |
| --- | --- | --- |
| N1 | 24 / 36 | 17 / 36 |
| N2 | 36 / 36 | 36 / 36 |
| N3 | 12 / 36 | 8 / 36 |

N2 holds everywhere: alignment to a beam that does not exist never helps. N1 and N3 depend on two settings:

- **θ random** (word line drawn in a random direction in 768 dimensions). A random direction is almost square to any fixed axis (typical |cos θ| about 0.03), so the beam barely touches the lean. Beam gain collapses to about 0.03–0.05 at beam cosine 0.2 and about 0.2 at 0.5. Only the tightest beam (0.8) keeps gains of 0.3–0.6. SF N1 holds in 6 of 18 random-θ combinations, all at beam cosine 0.5 or 0.8 with Δb = 0.
- **Δb spread 2.** A random offset between the two words' scores is noise that neither distance nor alignment can see. In the narrowest band it erases the gain (0.00–0.13); in the wider bands gains of 0.2–0.45 survive. With Δb spread and θ random together, N1 fails in every combination.

**Reading.** In the toy, the beam explains the weak law only when word lines have a real component along the beam and bias offsets are small. Both are measurable in BERT. Stage 2 measures them: M2 is the alignment of real word lines with the mean pointer, and the regressions are reported with and without Δb.

## Not claimed (from PREREG_002, repeated)

In the toy the beam enters the lean as μ·D·cos θ by construction, so alignment is expected to predict well inside the beam. These thresholds were set after the diagnostic was seen. Passing them shows the diagnostic reproduces on fresh seeds; it is not an independent test, and it does not show BERT works this way. The bands are toy units; Stage 2's M1 maps them onto BERT. The beam condition in the 1.0–2.0 band again gives rates near the published ones (0.1% sheaf, 73.5% CbD). As before, that is a consequence of hand-chosen settings, not a reproduction.
