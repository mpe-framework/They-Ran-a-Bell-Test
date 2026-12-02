# 02 — Stage 1: The Glass Toy

*Build the paper's equation by hand, with every number visible, and see whether a beam alone can weaken the distance law. It could not, as specified. That null result stands.*

## What Was Done

`toy/stage1_glass_toy.py` builds thousands of fake versions of the apple-and-strawberry puzzle out of random numbers, using the paper's exact equation. It runs them twice: once with the sentence vectors pointing in every direction (isotropic), once with them crowded into a beam. In each, it asks how well the distance between the two words predicts contextuality. The pre-registered prediction was that the beam would cut distance's predictive power at least in half. It did not. The run was made on 30 November 2026 and repeated on 2 December 2026 with identical numbers.

## Why a Toy First

BERT is a hundred million numbers trained on billions of words. If an experiment on BERT gives a surprising answer, it is hard to tell whether the idea is wrong, the code is wrong, or BERT is doing something unexpected. A toy removes two of those three. In the toy, the true answer is known, because the toy was built to have it. If the analysis cannot find a beam effect in a world made with a beam in it, the analysis is the problem.

The toy is a **didactic**. It can show whether the idea hangs together. It cannot show what BERT does.

## Run It Yourself

You need Python 3 and NumPy. Nothing else.

```
git clone https://github.com/mpe-framework/They-Ran-a-Bell-Test
cd They-Ran-a-Bell-Test/toy
pip install numpy
python3 stage1_glass_toy.py my_results.json
```

It takes about 30 seconds on a laptop and prints one line per setting. The first line, marked `PRIMARY`, is the one the predictions are judged on. The versions used here were Python 3.13 and NumPy 2.5.3. The seeds are fixed in the script (100, 110, 120, …), so the same command gives the same numbers.

## What the Code Does

The script has four parts.

**Making one case (`make_cases`).** A case is one puzzle: two words and three sentences.

- The two words are vectors `e1` and `e2` in 768 dimensions, the size BERT uses. The line between them is `dx = e1 − e2`. Its length `D` is the distance between the words. `D` is drawn so that it spreads evenly over four orders of magnitude, from 0.001 to 10. That range was chosen so the lean runs from near zero to near certainty, as the specification asked.
- Each of the three sentences gets a **pointer** `p`, the vector the model builds at the hidden word. It has three parts: `p = μ·m + √ρ·c + √(1−ρ)·e`. Here `c` is shared by all three sentences (real sentences in one puzzle share most of their words), `e` is fresh for each sentence, and `ρ` sets how much they share. The term `μ·m` is the beam: `m` is one fixed direction, the same for every case, and `μ` sets how hard everything leans that way. With `μ = 0` the pointers are isotropic.
- The **lean** for each sentence comes from the paper's equation: `Δl = p · dx + Δb`, then `ε = tanh(Δl / 2)`. A lean of +1 means certain of word 1, −1 certain of word 2, 0 a coin toss.

**Check C1.** The same lean is also computed the long way: score both words, take a softmax over just those two, and subtract. If the shortcut and the long way disagree beyond rounding error, the build is wrong. They agreed to within 3.5 × 10⁻¹⁴, which is rounding error.

**The two tests (`analyse`).** For each case:

- **SF** = the largest of the three |ε|. Sheaf-contextual if SF < 1/6, meaning the model is between about 42% and 58% in all three sentences.
- **Δ** = |ε₁ − ε₂| + |ε₂ − ε₃| + |ε₃ + ε₁|. CbD-contextual if Δ < 2.

Then it fits straight-line regressions and reports **R²**, the share of the variation in SF (or Δ) that a predictor explains. "Distance alone" uses a cubic in log D. "Distance + alignment" adds the angle between the beam and the word line.

**Scoring (`score`).** The three predictions, exactly as written on 25 November:

- P1: with isotropic pointers, distance predicts SF with R² ≥ 0.5.
- P2: inside the beam, that R² falls to half or less.
- P3: adding alignment recovers at least half of what P2 lost.

## What Came Out

Primary setting: ρ = 0.8, beam tightness (average cosine between pointers) 0.5, Δb = 0.

| Test | R², isotropic, distance | R², beam, distance | R², beam, distance + alignment | P1 | P2 | P3 |
| --- | --- | --- | --- | --- | --- | --- |
| SF | 0.902 | 0.888 | 0.932 | holds | **fails** | moot |
| Δ (CbD) | 0.822 | 0.888 | 0.930 | holds | **fails** | moot |

P2 failed in all seven settings: every ρ, every beam tightness, both ways of drawing the angle, and with Δb spread. The kill line for P2 reads: "the beam is not enough to weaken the law in this toy; report it." That is the result. P3 is moot, because nothing was lost for alignment to recover. (The script's own P3 flag prints `True` for SF, because 0.014 was "lost" and more than half of that was recovered. A loss that small is not what P3 was about, and the results file calls it moot.)

Full output: `toy/runs/stage1_rerun_2026-12-02.log`. Written results: [toy/RESULTS.md](../toy/RESULTS.md).

## Why It Failed

The distance was swept over four orders of magnitude. Across a range that wide, distance swamps everything else. A word pair at distance 10 is far more decided than one at 0.001, whatever the beam does. The beam changes the angle term by a factor of a few; the distance changes the gap by a factor of ten thousand.

That is a lesson about design, not about BERT. A predictor's R² depends on how much the predictor varies in the sample. Spread anything wide enough and it will look important.

## What It Means

The equation, the two tests and the checks work, and the toy computes what the paper computes. As pre-registered, the beam did not weaken the distance law in the toy. The original lines stay as they were, and so does the null.

## What It Does Not Mean

It does not mean the beam is irrelevant in BERT. Real noun pairs do not span four orders of magnitude in distance. The specification asked for a wide range, and the wide range decided the answer. Whether a narrower, more realistic range changes the picture is a new question, and it gets its own pre-registration (entry 04).

## Pitfalls

**With bias offsets, distance weakens for a different reason.** In the setting with Δb spread (s = 2), R² for SF fell to 0.21 with isotropic pointers and P1 failed. The random offset between the two words' scores is noise from distance's point of view. Real BERT has nonzero offsets, so Stage 2 reports models with and without them.

*Report the null with its numbers. Then ask why.*
