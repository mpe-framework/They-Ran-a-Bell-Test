# Stage 2 Results: BERT Itself

*Run 2 December 2026 against [EXPERIMENTS.md](../EXPERIMENTS.md) Stage 2 (pre-registered 25 November 2026). Open choices were fixed in the script headers and committed before any BERT run (commit "Add Stage 2 pipeline", 2 Dec 2026). Predictions and thresholds unchanged. bert-base-uncased, CPU, PyTorch 2 / transformers 5, 160,000 sentences in 25.6 minutes. Output: `runs/` and `data/`.*

## The sample

| | This run | Paper |
| --- | --- | --- |
| Corpus | Simple English Wikipedia, 1 Nov 2023 dump (documented substitute) | Simple English Wikipedia, March 2022 |
| Adjective-noun phrases | 221,998 | 219,633 |
| Nouns / adjectives | 9,419 / 19,862 | 9,521 / 21,152 |
| Noun pairs sharing ≥ 5 adjectives | 1,816,262 | 866,108 |
| Cases analysed | 240,000 (4,000 pairs × 60) | 51,966,480 |

The paper does not state how it formed noun pairs. The rule fixed here before the run (two nouns pair if they share at least five adjectives; the five with the highest combined count are used) gives about twice as many pairs. The rule was kept. The phrase table matches the paper closely.

Two samples of 2,000 pairs each, seed 20261202: **full**, drawn uniformly from all eligible pairs, and **similar**, drawn from the top 1% by cosine in BERT's word table (cosine ≥ 0.499).

## Schema reproduction

| Sample | Sheaf-contextual (95% CI) | Published | CbD-contextual (95% CI) | Published | Large mismatch? |
| --- | --- | --- | --- | --- | --- |
| Full | 0.119% (0.101–0.140%) | 0.148% | 69.4% (69.2–69.7%) | 71.1% | no |
| Similar | 0.418% (0.383–0.456%) | 0.50% | 78.4% (78.2–78.6%) | 81.83% | no |

The rule fixed in advance was: a sheaf rate off by more than a factor of 2, or a CbD rate off by more than 10 points, is a large mismatch. Neither sample comes close. Both rates sit slightly below the published ones, in both samples, which fits a slightly different pair rule and corpus. The rise from the full to the similar sample is reproduced under both tests.

Distance as a predictor, compared with the paper's Tables 4 and 6:

| | SF, linear | SF, cubic | Δ, linear | Δ, cubic |
| --- | --- | --- | --- | --- |
| Full, this run | 0.0017 | 0.0041 | 0.0006 | 0.0013 |
| Full, paper | 0.0065 | 0.0092 | 0.0035 | 0.0050 |
| Similar, this run | 0.074 | 0.077 | 0.039 | 0.040 |
| Similar, paper | 0.078 | 0.080 | 0.057 | 0.058 |

The weak law reproduces: under 1% across all pairs, several percent among the most similar. (The paper's Table 5 correlations imply smaller subset R² than its Table 6 reports; the comparison above uses Table 6.)

## C1 on real cases

**Passes.** For all 160,000 sentences, the lean from the equation, tanh((p · Δx + Δb) / 2), with p taken after the prediction head's transform, matches the lean from BERT's own full-vocabulary softmax to within 6.4 × 10⁻⁶ (tolerance 10⁻⁴; the forward pass is float32). Proposition 7.1 holds exactly on the real model.

## M1: the beam

| Measure | Value |
| --- | --- |
| Average cosine between pointers of different sentences | **0.424** |
| Share of the pointers' total size along their mean direction | 0.428 |
| Variance shares of the top 5 centred principal components | 0.072, 0.057, 0.045, 0.036, 0.033 |
| Median pointer length / length of the mean pointer | 39.9 / 26.1 |
| Spread of one pointer coordinate around the mean (s) | 1.10 |

The pointers crowd strongly into one beam. The real tightness, 0.42, sits between the toy's brackets of 0.2 and 0.5, near its primary value. Around the beam, the remaining spread has no dominant second direction.

**Mapping the toy's bands onto BERT** (promised in PREREG_002). Real word distances, converted to toy units by the pointer spread s:

| Sample | Real distance, median (5–95%) | In toy units |
| --- | --- | --- |
| Full | 1.42 (1.28–1.58) | 1.57 (1.41–1.74) |
| Similar | 1.26 (1.06–1.40) | 1.39 (1.17–1.54) |

Real noun pairs sit inside the toy's 1.0–2.0 band, the widest of the three, and the narrowest spread in real distances is about 1.2× from bottom to top. Distance hardly varies between real pairs at all.

## M2: alignment

| Sample | Median \|cos θ\| between the word line and the mean pointer |
| --- | --- |
| Full | 0.047 |
| Similar | 0.038 |

A direction chosen at random in 768 dimensions gives about 0.03. Real word lines lie almost square to the beam. This is the toy's "θ random" setting, the one in which the narrow-band toy's beam effect mostly vanished.

Median |Δb|: 0.17 (full), 0.06 (similar).

## M3: regressions

R² for predicting SF and Δ over cases:

| Sample | Outcome | Distance alone (cubic) | + alignment | + alignment (PC1) | Distance + Δb | Distance + Δb + alignment | Ceiling: the gap itself |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Full | SF | 0.0041 | 0.0127 | 0.0051 | 0.0045 | 0.0132 | 0.870 |
| Full | Δ | 0.0013 | 0.0019 | 0.0016 | 0.0016 | 0.0022 | 0.148 |
| Similar | SF | 0.077 | 0.090 | 0.085 | 0.081 | 0.095 | 0.911 |
| Similar | Δ | 0.040 | 0.043 | 0.045 | 0.042 | 0.044 | 0.364 |

## Verdicts

| Prediction | Line | Result | Verdict |
| --- | --- | --- | --- |
| P4 | Pointers strongly anisotropic: average cosine ≥ 0.2 | 0.424 | **holds** |
| P5 (SF) | Adding alignment raises R² by ≥ 50% over distance alone, in the full sample AND the similar sample | full: × 3.06 (0.0041 → 0.0127); similar: × 1.18 (0.077 → 0.090) | **fails** |
| P5 (Δ) | the same, for Δ | full: × 1.51; similar: × 1.07 | **fails** |

P5 fails. The null EXPERIMENTS.md anticipated applies: "alignment adds little. Then the isotropy assumption does less harm than we expect, and the weak law needs another explanation. That is a reportable result."

In the full sample, alignment triples the R² for SF, but from 0.4% to 1.3% of the variation. That passes the ratio in one sample and is still almost nothing in absolute terms. In the similar sample, where distance does predict something, alignment adds 1.4 points.

## Reading

**The beam is real, and it barely touches the choice.** BERT's pointers crowd into a tight beam, so the paper's isotropy assumption is false as stated. It does little harm, though, because the beam points almost square to the line between any two nouns. A pointer's component along the beam then adds almost the same score to both nouns, and a choice between two words cannot see a shift that both share. (Reading)

**The gap decides, but neither distance nor the beam sets the gap.** The gap itself predicts 87–91% of the variation in SF. Contextuality is fixed almost entirely by how close Δl sits to zero, as the paper's reasoning says. But distance varies by only about 1.2× across real pairs, and the beam is nearly orthogonal to every word line, so neither one controls the gap. What does is the sentence's own pointer along the specific word line: the part of p that the adjectives and the connective move, sentence by sentence. The weak law is weak because the thing that matters is set per sentence, not per pair. (Reading)

**The toy saw this coming, in its sweep.** At beam tightness 0.5 in the 1.0–2.0 band, with word lines in random directions, the narrow-band toy's SF gain from alignment fell to 0.12–0.14, compared with 0.40 when the angles were spread evenly. Real BERT sits in that random-direction corner, and the real gain is smaller still (0.009 full, 0.014 similar). The primary toy setting, with angles spread evenly, does not describe BERT. (Reading)

## Exploratory (not pre-registered)

`exploratory_beam_vs_embeddings.py`, written after the results above, tested one guess: that the beam is the direction all word vectors share, which would cancel in the difference between two words. **The guess is wrong.** The mean pointer's cosine with the mean noun vector is −0.09. Noun vectors share a direction with each other (median cosine 0.33 between two nouns), but it is not the beam. The noun vectors themselves lie almost square to the beam (median |cos| 0.057), not just their differences (0.044, against about 0.03 for a random direction). So the beam lives in directions the word table barely uses. Why the prediction head pushes every pointer that way is open. Output: `runs/exploratory_beam_vs_embeddings.log`.

## What this does not establish

These results are for bert-base-uncased on this schema, with this sample and pair rule. Alignment was measured against one global direction, the mean pointer, and its first principal component. A sentence-specific or pair-specific direction could still matter. That is not what P5 tested, and it is not claimed. The full sample is 2,000 of 1.8 million eligible pairs. Its rates have tight intervals, but rare-case structure could be missed. Nothing here bears on Stage 3.
