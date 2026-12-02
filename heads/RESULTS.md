# Stage 3 Results: The Heads That Knew

*Run 2 December 2026 against [PREREG_003.md](PREREG_003.md), approved by Troy Teno and committed the same day before any Stage 3 code ran on real cases (commit order: PREREG_003, then `stage3_heads.py`, then this run). Thresholds unchanged. bert-base-uncased, CPU, 4,000 sentences × 146 forward passes in 63 minutes. Output: `runs/stage3_results.json`, `runs/stage3_run.log`.*

## Sample

From the Stage 2 sentences (160,000; 10,880 near-flip, 75,195 far): 2,000 near-flip sentences (|ε| < 1/6) and 2,000 far sentences (|ε| > 0.9), seed 20261203. Mean ablation and the mean residual use 20,000 random Stage 2 sentences, seed 20261204. Near-flip sentences have a median |Δl| of 0.17.

## Checks

| Check | Result | |
| --- | --- | --- |
| C0, the layer-by-layer loop reproduces Stage 2's gap | max difference 4.5 × 10⁻⁵ | passes (< 10⁻³) |
| C0, "ablating" a head with its own clean output changes nothing | max difference 2.1 × 10⁻⁵ | passes (< 10⁻³) |
| C3a, ablating all 144 heads at [MASK], far sentences | median change in Δl 4.0, against a median clean \|Δl\| of 5.2; the sign flips in 24% | the ablation does something substantial |
| C3b, stability across two random halves (Spearman over 144 heads) | mean \|E_h\|: 0.9996; mean signed E_h (aligned with the answer): 0.81 | stable |

## Verdicts

| Prediction | Line | Result | Verdict |
| --- | --- | --- | --- |
| T1, tug-of-war | median activity A near-flip ≥ half its far value | near 9.66, far 10.17 (ratio 0.95) | **holds** |
| T2, opposition | median share of A carried by the largest opposing head, near-flip ≥ 1.5 × far | near 0.087, far 0.060 (ratio 1.45) | **fails** (narrowly) |
| T3, overridden | among near-flip sentences with a head that knew the other noun, that head's \|E_h\| is below its layer's median in ≥ 60% of cases | 19.3% of 1,662 cases | **fails** |

T3 was testable. 83.1% of near-flip sentences had at least one head that knew the other noun, well above the 5% floor.

**Kill lines triggered.** T2: "no excess opposition near the flip line. Report." The excess is there (1.45×) but short of the pre-registered 1.5×. T3: "the heads that knew are used, not overridden; removing them moves the answer at least as much as a typical head. That is a result, not a dead end. Report it, with numbers." In 80.7% of cases, the strongest head that knew the other noun moved the answer *more* than the median head of its layer.

## Further numbers

- Every sentence, near and far, had at least one opposing head (100% in both).
- Near the flip line, the heads' total push (median A 9.7) is about 57 times the net gap that remains (median |Δl| 0.17). The pushes nearly cancel.
- Counting every (sentence, knowing head) pair rather than one head per sentence: 50.1% of 86,407 pairs fall below their layer's median, the rate expected if knowing says nothing about effect.
- Heads that knew the other noun, by the readout defined in PREREG_003, also appear in 60.3% of far sentences, where BERT is more than 95% sure.
- Effects grow with depth. Median |E_h| rises from 0.002 in layer 0 to 0.09 in layer 11, and the ten largest heads are all in layers 9 to 11 (largest: layer 11 head 11, mean |E_h| 0.77; layer 10 head 9, 0.62). Per-layer medians are nearly the same near and far from the flip line.

## Reading

**Near the flip line, BERT is in a tug-of-war, not a shrug.** The heads push about as hard as they do when the model is certain. The pushes run in both directions and nearly cancel, leaving a gap about one-sixtieth of their total size. Opposing heads carry somewhat more of the load near the line (1.45×), short of the line set in advance. (Reading)

**The heads that "knew" are not overridden.** Where a head's own readout favors the other noun, removing that head usually moves the answer more than a typical head in its layer. These are working heads on the losing side of the tug-of-war, not idle ones whose knowledge was discarded. "True locally, lost in the gluing" is not what this measurement shows. (Reading)

**The readout is a weak instrument here, and that limits T3.** The readout calls 60% of far sentences "knowing" too, where nothing is close. It reads one head's output added to the average state and passed through BERT's prediction head, and that tests what the head *could* say from an average starting point, not what it says in this sentence. The logit-lens family assumes layers share one coordinate system, which is often false in the middle layers. No Jacobian lens or tuned lens was built for BERT here, so the middle-layer readouts are weak evidence, as PREREG_003 anticipated. Picking the head with the strongest readout also tends to pick a large, late head, which pushes the T3 comparison against "overridden." The ablation numbers themselves (T1, T2, C3a, C3b) do not depend on the readout. (Reading)

## What this does not establish

Results are for bert-base-uncased on this schema, with mean ablation at the [MASK] position only and one readout. Another ablation (zero, resampling) or a better lens could give different T3 numbers. Nothing here shows that any head "knows" anything in a sense beyond the readout defined above. A readable signal is not a used one, and here the heads with a readable signal for the other noun turned out to be used.
