# Glossary

*Working definitions for the terms this experiment uses. Plain language first. Precise enough to follow the work, not complete.*

For more on the inside of a model (layers, the residual stream, steering vectors), see the [Seam Test glossary](https://github.com/mpe-framework/seam-test/blob/main/labbook/GLOSSARY.md).

## The Physics Picture

**Bell test.** An experiment on two separated particles. Each side picks one of two settings and records a result. Bell showed that if each particle carried a written-in answer for every setting, the results could only agree or disagree within certain limits. Entangled particles break those limits.

**Local hidden variables, master sheet.** The idea that every answer is written in before anyone looks, like a glove packed left or right before the boxes are shipped. The essay's picture is a spreadsheet: one master sheet with every answer filled in, from which each experiment just reads some columns. Bell's result says no such sheet exists for entangled particles.

**Contextuality.** The general name for that failure: local views that each make sense, with no single global sheet behind them. Abramsky and Brandenburger showed it can be defined for any system, not just particles.

**Signalling, direct influence.** When the answer about one thing changes depending on what else is asked alongside it. Particles cannot do this (nothing travels between them in time). Sentences do it constantly: changing one clue changes how the other is read. Both contextuality tests below are built to allow for it.

## The Model

**Language model.** A program that reads text and gives a probability for every possible next (or missing) word.

**BERT, bert-base-uncased.** The model the paper used. It is trained to fill in hidden words from both sides. "Base" is its size: 12 layers, 768 numbers per word, about 110 million parameters. "Uncased" means it ignores capital letters.

**Token, vocabulary.** The units the model reads, from a fixed list of about 30,000 (its vocabulary). Common words are one token each. Only nouns that are single tokens can be used in the puzzle.

**[MASK].** The special token that stands in for a hidden word. BERT's job is to say what belongs there.

**Word embedding table.** The table that turns each token into a vector of 768 numbers. BERT uses the same table at the output to score candidate words, so a word's row in this table is both how it is read and how it is scored.

**Vector, direction.** A list of numbers, which can be pictured as an arrow in a space with 768 dimensions. A direction is where the arrow points; its length is how far.

**Dot product.** Multiply two vectors number by number and add up. It measures how far one arrow reaches along another. Arrows at right angles have a dot product of zero.

**Cosine.** The dot product of two arrows after scaling both to length 1. It is 1 if they point the same way, 0 at right angles, −1 opposite. It ignores length and keeps only angle.

**Logit, softmax.** A logit is a word's raw score. Softmax turns all the scores into probabilities that add up to 1. Bigger score, bigger probability.

**Prediction head.** The last few steps of BERT, between its final layer and the word scores: a dense layer, a GELU (a smooth on/off switch), and a LayerNorm. Its output is the pointer.

**LayerNorm, post-LayerNorm.** LayerNorm rescales a vector so its numbers have a fixed average and spread. BERT applies it *after* adding each layer's contribution (post-LayerNorm). That makes the final score a non-linear function of each part's contribution, which is why Stage 3 measures parts by removing them rather than by adding up their contributions.

**Attention head.** One of BERT's 144 small units (12 per layer) that each look at the other words in the sentence and pass on a summary. Each head offers a partial view; the layers fuse them.

## The Equation

**Pointer, p.** The vector BERT builds at the hidden word, after the prediction head. One arrow that points the way the sentence leans, as strongly as it leans.

**Word line, Δx.** The difference between the two candidate words' vectors, e_O1 − e_O2. An arrow from one word to the other.

**Distance, D.** The length of the word line, |Δx|. How far apart the two nouns sit in the word table.

**Bias offset, Δb.** BERT adds a small fixed number to each word's score. Δb is the difference between the two nouns' numbers.

**Logit gap, Δl.** The difference between the two nouns' scores. The paper's Proposition 7.1: Δl = p · Δx + Δb. Exact.

**Lean, ε.** How strongly the model favors one noun over the other, from −1 to +1: ε = P(O1) − P(O2) after renormalising over the two nouns. It equals tanh(Δl / 2).

**tanh, the S-curve.** A smooth S-shaped function. At zero gap the lean is zero (even odds). As the gap grows either way, the lean flattens out toward certainty.

**Flip line, flip sheet.** The set of pointers where Δl = 0 and the model's choice flips from one noun to the other. Contextuality gathers near it.

## The Two Tests

**Sheaf test, SF.** The strict test. SF is the largest of the three |ε|. A case is sheaf-contextual if SF < 1/6: the model is between about 42% and 58% in all three sentences.

**Contextuality-by-Default, CbD, Δ.** The loose test. Δ = |ε₁ − ε₂| + |ε₂ − ε₃| + |ε₃ + ε₁|. A case is CbD-contextual if Δ < 2. A model fully certain of the same noun everywhere sits exactly at Δ = 2, which is why so many cases land just inside.

## The Geometry

**Isotropic.** Spread evenly in every direction, with no favored direction. The paper's link from equation to distance assumes the pointers are isotropic.

**Anisotropic, beam.** Crowded toward some directions. Ethayarajh (2019) found BERT's vectors crowd into a narrow cone. This repository calls it the beam, after a flashlight.

**Beam tightness, average cosine.** How narrow the beam is, measured as the average cosine between pointers from different sentences. 0 means no beam; 1 means every pointer points the same way.

**Alignment, θ, |cos θ|.** The angle between the beam and the word line. A word line lying along the beam gets a big gap from small pointer changes; one lying across it gets little. |cos θ| is 1 when aligned, 0 at right angles.

**Projection.** D·|cos θ|: the length of the word line's shadow along the beam.

## The Method

**Pre-registration.** Writing down predictions, analysis and kill lines before any data exist, and committing them publicly so the date is on record.

**Kill line.** The result that would count against a prediction, written in advance.

**Null result.** A result showing no effect, or a prediction that failed. Kept and reported with its numbers.

**Tier labels.** Every claim carries one. **Established**: supported by a cited source. **Reading**: a synthesis of established pieces. **Proposed**: a connection that still needs a test.

**Didactic.** A model built to teach and to check an idea, not to measure the real thing. The glass toy is a didactic.

**Seed.** The number that starts a random-number generator. The same seed gives the same "random" numbers, so a run can be repeated exactly.

**R².** The share of the variation in an outcome that a predictor explains. 0 means none, 1 means all. It depends on how much the predictor varies in the sample: spread a predictor widely enough and its R² rises.

**Cubic regression.** Fitting the outcome with x, x² and x³, so a curved relationship can be captured, not only a straight line. The paper reported both linear and cubic fits for distance.

**Gain.** In PREREG_002: R²(distance + alignment) − R²(distance alone). How much adding alignment helps.

**Band.** A narrow range that the word distance is confined to in the narrow-band toy.

**ρ (rho).** In the toy, how much the three sentences of one case share. 0.8 means 80% of each pointer's spread is common to all three.

**C1.** The check that the equation's lean matches the lean computed the long way, from a softmax. If C1 fails, the build is wrong and nothing else is trusted.

**Ablation.** Removing a part of a model (for example, replacing a head's output with its average) and measuring what changes. A causal test: it shows what a part does, not only what can be read from it.

**Mean ablation.** Replacing a part's output with its average output over many inputs, then running the rest of the model. Gentler than setting it to zero, which may be a value the part never produces.

**Near-flip, far.** In Stage 3: a sentence is near the flip line if its lean is under 1/6 either way (the model is between about 42% and 58%), and far if its lean is over 0.9 (more than 95% sure).

**Activity, opposing head.** In Stage 3: activity is the total size of all heads' effects on the gap. An opposing head is one whose effect points against the model's final answer.

**Hook.** A function PyTorch runs just before or after a part of a model. Used here to record or overwrite one head's output without editing the model's code.

**Logit lens, J-lens.** Ways to read what a model "would say" from the middle of its stack, by passing a middle layer's vector through the output step. The logit lens assumes every layer speaks the same coordinates, which is often false in the middle layers. The Jacobian lens (Gurnee et al., 2026) corrects for that.

*A word is defined where it is first needed. This page collects them.*
