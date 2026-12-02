# PREREG_003 — The Heads That Knew (Stage 3)

*Status: APPROVED by Troy Teno on 2 December 2026, numbers as written. Committed 2 December 2026, before any Stage 3 code ran on real cases. The text below is the approved draft, unchanged except for this status line, which replaces the draft notice.*

## Question

Near the flip line, are the model's heads in a tug-of-war (strong pushes toward both nouns that nearly cancel) or a shrug (weak pushes all round)? And when a head's own readout favors the noun the model does not pick, does that head causally matter?

## Prerequisite

Stage 2 must have run, reproduced the schema, and passed its C1 check on real cases. Stage 3 uses the Stage 2 sample.

## Technical constraint (read before building)

BERT is a post-LayerNorm model, and the pointer p passes through the prediction head (dense, GELU, LayerNorm) before the vocabulary projection. A head's output therefore does not add linearly into Δl. "Direct logit attribution" as used for pre-LN decoder models is not exact here and must not be reported as if it were. All per-head effects below are measured causally, by ablation. Gradient × activation may be used to screen heads, never as the reported effect.

Intermediate-layer readouts: apply BERT's own MLM head to each layer's hidden state (logit lens). The logit lens assumes all layers share one coordinate system, which is often false in middle layers. Anthropic's Jacobian lens (Gurnee et al., 2026) corrects for this; if a J-lens or tuned-lens implementation for BERT is practical, report it beside the logit lens. If not, say so, and treat middle-layer readouts as weak evidence.

## Definitions

- Near-flip sentence: |ε| < 1/6 (the sheaf band). Far sentence: |ε| > 0.9.
- Head effect E_h = Δl(clean) − Δl(head h mean-ablated at the mask position), mean taken over the Stage 2 sample. 144 heads (12 layers × 12).
- Activity A = Σ_h |E_h|.
- Opposing head: E_h has the opposite sign to the final Δl.
- Head readout ε_h: the lean along Δx when head h's output alone is added to the mean residual at that layer and read through the MLM head. A head "knew" the other noun if ε_h has the opposite sign to the final ε and |ε_h| > 0.5.

## Checks

- C3a: ablating all 144 heads changes Δl substantially on far sentences (the ablation does something). Report the size.
- C3b: E_h is stable across two random halves of the sample (rank correlation reported).

## Predictions (Proposed; numbers for Troy to confirm)

- **T1, tug-of-war.** Median activity A on near-flip sentences is at least half the median on far sentences.
- **T2, opposition.** The largest opposing |E_h|, as a share of A, has a median at least 1.5× larger on near-flip sentences than on far sentences.
- **T3, the heads that knew are overridden.** Among near-flip sentences with at least one head that knew the other noun, that head's ablation effect |E_h| is smaller than the median |E_h| of heads in the same layer, in at least 60% of cases. In words: the head's readout favors the other noun, but removing it barely moves the answer. That is "true locally, lost in the gluing." This is the causal test.

## Kill lines

- T1 fails: the edge is a shrug, not a tug-of-war. The "heads that knew" framing is not supported in BERT for this task. Report.
- T2 fails: no excess opposition near the flip line. Report.
- T3 fails: the heads that knew are used, not overridden; removing them moves the answer at least as much as a typical head. That is a result, not a dead end. Report it, with numbers.
- Fewer than 5% of near-flip sentences have any head that knew: T3 is untestable at this threshold. Report the count; do not lower the 0.5 threshold after seeing it.

## Not claimed

A readable signal is not a used one; only ablation results count. Results are for bert-base-uncased on this schema only. Nothing here shows that idle or opposing heads "know" anything in a sense beyond the readout defined above.
