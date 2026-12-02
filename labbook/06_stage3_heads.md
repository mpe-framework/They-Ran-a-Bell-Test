# 06 — Stage 3: The Heads That Knew

*Open the model near the point where its choice flips. Are its heads pulling hard in both directions, or barely pulling at all? And when a head on its own favors the other noun, does removing it matter?*

## What Was Done

The predictions for this stage, T1 to T3, were drafted, approved as written, and committed as [heads/PREREG_003.md](../heads/PREREG_003.md) before any of its code touched a real sentence. Then `heads/stage3_heads.py` was committed and run. It took 2,000 sentences from Stage 2 where BERT is nearly undecided between the two nouns, and 2,000 where it is nearly certain. For each sentence, it removed each of BERT's 144 attention heads in turn, at the hidden word only, and measured how far the logit gap moved. It also asked each head, on its own, which noun it favored.

## Why

The essay ends on a question: inside a model, some parts sometimes hold an answer that the finished model does not give. Near the flip line, where the margin is thinnest, that is where it should show if it shows anywhere. Stage 2 found that the gap decides contextuality. Stage 3 asks what the gap is made of.

## Why Ablation, Not Adding Up

In some models, each head's contribution to the final score can be read off directly, because the contributions simply add up. BERT does not allow that. After every layer it applies a LayerNorm, which rescales the whole vector, and the prediction head applies another, plus a non-linear switch (GELU), before scoring words. A head's push on the final score depends on everything else in the vector at the time.

So each head is measured by **ablation**: replace its output with its average output, run the rest of the model, and see how much the answer moves. That is a causal measurement. It says what the model does without the head, not what the head looks like.

## The Measures

- **E_h**, the head's effect: the clean gap minus the gap with head h replaced by its mean, at the hidden word only. Positive means the head was pushing toward the first noun.
- **A**, activity: the sum of |E_h| over all 144 heads. A large A means the heads are pushing hard; a small one means they barely matter.
- **Opposing head**: a head whose effect points against the final answer.
- **Readout ε_h**: the head's output on its own, added to the model's average state at that layer, passed through BERT's prediction head. A head **knew the other noun** if its readout favors the noun the model did not pick, by a lean of more than 0.5.

## The Predictions

- **T1, tug-of-war.** Near the flip line, the heads still push hard: median A is at least half its value far from the line. If not, the edge is a shrug.
- **T2, opposition.** Near the flip line, the strongest opposing head carries a bigger share of the activity, at least 1.5 times its share far from the line.
- **T3, overridden.** Where a head knew the other noun, removing it moves the answer less than a typical head in the same layer, in at least 60% of cases. True locally, lost in the gluing.

## Run It Yourself

You need the Stage 2 outputs (`sentences.npz` and `pairs_sample.tsv`) in a folder `OUT`; see entry 05. Then, from inside `heads/`:

```
python3 stage3_heads.py OUT test.json 20                     # quick check: 20 + 20 sentences, a few minutes
python3 stage3_heads.py OUT runs/stage3_results.json         # the full run: about 90 minutes on 4 cores
```

The full run saves a checkpoint as it goes and resumes from it if stopped.

## What the Code Does

**Hooks.** PyTorch lets a function run just before any part of a model. Here, a hook sits in front of each layer's output projection, the matrix that mixes the 12 heads' 64-number outputs back into one 768-number vector. The hook can copy the heads' outputs (to record them) or overwrite one head's slice, at the hidden word's position only (to ablate it).

**The means.** First, a clean pass over 20,000 Stage 2 sentences records each head's average output at the hidden word, and the model's average state entering each layer.

**One sentence, 146 versions.** For each sentence: one clean run, one with all 144 heads replaced at once (a check that ablation does something), and 144 with one head replaced. Ablating a head in layer 7 cannot change layers 0 to 6, so those 144 runs start from the clean state saved at the right layer and recompute only the layers above. Sentences of the same length are processed together, so no padding is needed.

**Build checks (C0).** The layer-by-layer loop must reproduce Stage 2's gap for every sentence, and replacing a head with its own clean output must change nothing. If either fails, the script stops.

## What Came Out

[RESULTS PENDING]

*Measure a part by removing it. A part that can be read is not yet a part that is used.*
