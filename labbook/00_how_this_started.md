# 00 — How This Started

*Before any code: a published result, an essay about it, and a written plan. Why the plan came first.*

## What Was Done

A 2025 paper reported that a language model fails a Bell-type test. An essay, *They Ran a Bell Test on a Language Model* (this repository's README), explained why that result should be expected, and singled out one assumption in the paper that might be wrong. On 25 November 2026 a plan to test that assumption was written down and committed as [EXPERIMENTS.md](../EXPERIMENTS.md), before any experiment existed. Nothing in it has been edited since.

## The Paper

Lo, Sadrzadeh and Mansfield (*Proceedings of the Royal Society A*, 2025; arXiv:2412.16806) built a small puzzle out of three sentences:

```
There is an apple and a strawberry. The [MASK] is red and the same one is round.
There is an apple and a strawberry. The [MASK] is round and the same one is sweet.
There is an apple and a strawberry. The [MASK] is sweet and the other one is red.
```

Each sentence is fed to BERT, a language model trained to fill in a hidden word. For each one, BERT gives a probability for "apple" and one for "strawberry." No fixed choice of nouns can satisfy all three sentences at once: if red and round are the same fruit, and round and sweet are the same, then sweet and red are the same, and the third sentence says they are not. The contradiction is built into the wording.

The paper then asks whether BERT's three answers can be explained away by ordinary means, using two tests from the mathematics of contextuality (see the [glossary](GLOSSARY.md)). Over 51,966,480 versions of the puzzle, built from noun pairs and adjectives found in Simple English Wikipedia, 0.148% passed the strict test (the sheaf test) and 71.1% passed the loose one (Contextuality-by-Default).

The paper also derived an exact equation for BERT's lean between the two nouns (its Proposition 7.1), and found that the distance between the two nouns in BERT's word table predicts contextuality only weakly: it explains under 1% of the variation across all cases, and about 6 to 8% among the most similar pairs.

## The Question

The paper links its equation to distance through one assumption, which it calls an approximation: that the vectors BERT builds at the hidden word point in every direction equally often. The word for that is **isotropic**.

Earlier work (Ethayarajh, 2019) found that BERT's internal vectors do not spread evenly. They crowd into a narrow cone, like the beam of a flashlight. If the vectors that decide the answer crowd into a beam, then the angle between the beam and the line joining the two nouns could matter as much as the length of that line. Distance alone would then predict contextuality badly. That would explain why the law is weak.

That is the question this repository tests: **is the weak distance law explained by the beam?**

## Why the Plan Came First

An experiment can go wrong quietly. Run it, look at the data, and then choose the analysis that makes the result look best. Nobody has to intend this for it to happen. Small choices, such as which threshold, which subset or which measure, drift toward the hoped-for answer.

Pre-registration is the guard. Every prediction is written down before there is data, along with the result that would count against it (a **kill line**). The file is committed publicly, so its date is on record. Afterwards, anyone can compare what was planned with what was done. A plan can still change, but only in a new, dated file with a reason, and the old one stays.

EXPERIMENTS.md fixed three stages:

| Stage | What it is | Predictions |
| --- | --- | --- |
| 1 | The glass toy: the paper's equation built from scratch in NumPy, every number visible | P1–P3 |
| 2 | The same measurements on BERT itself | P4–P5 |
| 3 | The heads that knew: what happens inside the model near the point where its choice flips | none yet |

## Read It Yourself

There is nothing to run yet. Read these, in order:

1. `README.md`, the essay. It explains the idea in pictures: the spreadsheet, the gloves, the flashlight beam.
2. `EXPERIMENTS.md`, the specification. It is short and exact.
3. The paper, sections 5 to 7, if you want the original equations.

## What It Means

The questions were fixed and public before any answer existed. Everything after this can be checked against them.

## What It Does Not Mean

It does not mean the question is a good one, or that the beam explains anything. A plan makes the test honest. It does not make the guess right.

*Write the question down first. Then go and look.*
