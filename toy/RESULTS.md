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
