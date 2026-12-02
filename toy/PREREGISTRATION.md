# Stage 1 Pre-Registration (copy)

*Copy of the Stage 1 section of [EXPERIMENTS.md](../EXPERIMENTS.md), pre-registered 25 November 2026 before any experiment was run. The original stays in EXPERIMENTS.md and its commit date is the record. This copy is placed here because EXPERIMENTS.md's repo layout calls for it. The text below is unchanged.*

---

## Stage 1: The glass toy (NumPy only)

**Purpose.** A didactic. It shows, with every number visible, whether the beam alone is enough to make distance a weak predictor. It cannot show that this is what happens in BERT. That is Stage 2.

**Build.**

- Dimension d = 768 (allow smaller for speed; report which).
- A word pair: Δx with controlled length D. Sweep D over a range wide enough that ε runs from near 0 to near ±1. Δb = 0 by default; one run with Δb drawn from a spread.
- Three pointers per case, p_1, p_2, p_3. Give them a shared component plus a per-sentence component, with correlation ρ between sentences as a parameter (real sentences share most of their words).
- Condition A, isotropic: pointers drawn with no preferred direction.
- Condition B, beam: pointers = common beam vector m + spread. Set m so the average cosine between pointers matches a realistic value (report the value and where it came from). The angle θ between m and Δx varies from pair to pair.
- For each case compute ε_i, SF, Δ, and both contextual flags.

**Checks.**

- C1. ε_i from the formula equals ε_i from a direct two-word softmax, to floating-point precision. If not, the build is wrong; stop.
- C2. With isotropic pointers, the toy's contextual rates move with D in the direction the paper reports (closer pairs, more contextual).

**Predictions (Proposed, written before running).**

- P1. Condition A: distance alone predicts SF with R² ≥ 0.5.
- P2. Condition B: distance alone predicts SF with R² no more than half its Condition A value.
- P3. Condition B: adding alignment, |cos θ| or the projection of m onto Δx, recovers at least half of what P2 lost.
- Same three for Δ, reported separately.

**Kill lines.** If C1 fails, fix the code. If P2 fails (distance predicts just as well inside the beam), the beam is not enough to weaken the law in this toy; report it. If P2 holds and P3 fails, the beam weakens the law but alignment is not the missing piece; report it.

**Sweeps to report.** Results across ρ, beam tightness, and Δb spread, so it is clear whether any conclusion depends on one setting.

