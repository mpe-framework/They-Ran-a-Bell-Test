# 05 — Stage 2: BERT Itself

*Leave the toy. Rebuild the paper's puzzle on the real model, check the equation on real sentences, and measure the beam and the angles directly.*

## What Was Done

The paper's recipe was rebuilt from scratch: adjective-noun phrases from Simple English Wikipedia, noun pairs that share at least five adjectives, and the three-sentence puzzle for every ordering of three of those adjectives. A sample of 4,000 noun pairs (2,000 drawn from all pairs, 2,000 from the most similar 1%) gave 240,000 puzzles from 160,000 sentences, each run through bert-base-uncased on a CPU. The contextual rates were compared with the published ones, the paper's equation was checked on every real sentence, and the two remaining predictions of EXPERIMENTS.md, P4 and P5, were scored.

## Why

The toy showed the beam idea hangs together, but the toy has the beam built into its equation. Only the real model can say whether its pointers crowd into a beam, how real word lines sit relative to that beam, and whether the angle adds anything to distance in predicting contextuality.

## Run It Yourself

You need Python 3 and five packages:

```
pip install torch transformers nltk pyarrow numpy
```

NLTK needs two data files, a sentence splitter and the part-of-speech tagger:

```
python3 -c "import nltk; nltk.download('punkt_tab'); nltk.download('averaged_perceptron_tagger_eng')"
```

Download Simple English Wikipedia (1 November 2023 dump, 157 MB) from Hugging Face: `wikimedia/wikipedia`, file `20231101.simple/train-00000-of-00001.parquet`. Then, from inside `bert/`, with `OUT` a folder of your choice:

```
python3 01_phrases.py simplewiki.parquet OUT      # about 6 minutes on 4 cores
python3 02_pairs.py OUT                           # about 2 minutes
python3 03_run_bert.py OUT                        # the long step: 160,000 sentences
python3 04_analyse.py OUT                         # a few minutes
```

To save time, steps 1 and 2 can be skipped: their outputs, `phrases.tsv.gz` and `pairs_sample.tsv`, are committed in `bert/data/`. Copy them into `OUT` and start at step 3. For a quick look, cut `pairs_sample.tsv` down to a few hundred lines (keep the header and some rows of each set); every number will be noisier, but the whole pipeline runs in minutes.

The sample is fixed by seed 20261202 in `02_pairs.py`. BERT itself has no randomness at inference.

## What the Code Does

**Step 1, phrases (`01_phrases.py`).** Each Wikipedia article is split into sentences, each sentence into words, and each word is tagged with its part of speech by NLTK's default tagger, as in the paper. Wherever an adjective (tag JJ) sits right before a singular noun (tag NN), the pair is counted. One-letter words and anything with digits are dropped, and so are nouns that are not a single token in BERT's vocabulary. The work is split across four processes, one article at a time.

**Step 2, pairs (`02_pairs.py`).** Every noun gets the set of adjectives seen with it. Two nouns form a pair if they share at least five adjectives. With about 9,400 nouns there are about 44 million possible pairs, too many to check one by one. The script does it as one matrix multiplication: a table of nouns × adjectives with a 1 wherever the phrase was seen, multiplied by its own transpose, gives the number of shared adjectives for every pair at once. For each pair it keeps the five shared adjectives with the highest combined count, the distance between the two nouns in BERT's word table, and their cosine. Then it draws the sample.

**Step 3, BERT (`03_run_bert.py`).** For each pair it writes the 40 distinct sentences the 60 puzzles need (5 × 4 ordered adjective pairs, each with "the same one" and "the other one"):

```
There is a brother and a fur. The [MASK] is little and the same one is white.
```

BERT reads each sentence. The script takes BERT's vector at [MASK], passes it through the prediction head, and keeps the result: the pointer p. It computes the paper's logit gap, Δl = p · Δx + Δb, itself, in double precision, from p, the word table and the head's bias. Separately, it lets BERT finish the job its own way, scoring all 30,522 words with a softmax, and takes the two nouns' probabilities from that. C1 compares the two.

**Step 4, analysis (`04_analyse.py`).** It assembles each puzzle's three leans and computes SF and Δ. It measures the beam (M1): the average cosine between pointers of different sentences, and how much of the pointers' size lies along their mean direction. It measures each pair's alignment with that direction (M2). It runs the same regressions as the toy (M3): distance alone, distance plus alignment, and the gap itself as a ceiling. It also converts real distances into the toy's units, so PREREG_002's bands can be placed on BERT's scale.

## What Came Out

[RESULTS PENDING]

## Pitfalls

**Downloads can fail behind a restrictive network.** Hugging Face serves large files from a separate CDN host, and newer versions of its library try a third host for a faster transfer protocol. If the model or the Wikipedia file will not download, setting `HF_HUB_DISABLE_XET=1` makes the library fall back to plain downloads. NLTK's own downloader may also refuse to work through a proxy; the two data files can be fetched directly from `raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/` and unzipped into `~/nltk_data/tokenizers/` and `~/nltk_data/taggers/`.

**Memory.** The first version of step 2 computed the distance for all 1.8 million pairs in one go and ran out of memory (it needed about 20 GB). The fix computes them in chunks of 100,000. The rule was not changed; the commit history shows both versions.

**A long job that saves only at the end can lose everything.** The first full BERT run was stopped by a 30-minute limit on background jobs, just short of finishing, and had written nothing to disk. Its progress messages were also stuck in a pipe's buffer, so there was no way to see how far it had got. The fix: save a checkpoint every 50 batches, resume from it automatically, and print progress unbuffered (`python3 -u`).

**A one-word property can hide a slow loop.** The second run stalled before its first batch. A stack dump (`py-spy dump --pid …`) showed why: in recent versions of `transformers`, `tok.vocab` rebuilds the whole 30,522-word dictionary on every call, and the script called it 320,000 times. Reading it once into a variable fixed it. When a script is slow, look at where it actually is before guessing.

*Leave the toy when it has taught what it can. Then measure the real thing.*
