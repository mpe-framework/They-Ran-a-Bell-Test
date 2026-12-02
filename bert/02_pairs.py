"""Stage 2, step 2: noun pairs, their five shared adjectives, and the sample.

The paper (Section 6.1) says only that it "chose the 5 most frequent common adjectives for the noun
pair" and that this gave 866,108 pairs. It does not say how pairs were formed. Fixed here, before any
BERT run (2 Dec 2026):
  * A noun pair is eligible if the two nouns share at least 5 adjectives (each adjective seen with both
    nouns in the phrase table). Nouns in a pair are put in alphabetical order: O1 < O2.
  * The 5 adjectives are the shared ones with the highest combined count c(a, O1) + c(a, O2); ties
    broken alphabetically.
  * Distance  = Euclidean distance between the two nouns' rows of BERT's word-embedding table
    (the same table the output layer uses, so this is |dx| in the logit identity).
  * Similarity = cosine between the same two rows. The similar-pair subset is the top 1% of eligible
    pairs by this cosine (the paper's subset was a cut on pairs: 519,660 cases = 8,661 pairs x 60).
  * Sample: 2,000 pairs drawn uniformly at random from all eligible pairs ("full" sample) and 2,000 from
    the top-1% subset ("similar" sample), seed 20261202. Each pair gives 60 cases (5 x 4 x 3 ordered
    choices of three distinct adjectives), from 40 distinct sentences.

Run:  python3 02_pairs.py <out_dir>        (reads out_dir/phrases.tsv.gz)
Writes out_dir/pairs_sample.tsv and prints the eligible-pair count (paper: 866,108).
"""
import collections
import gzip
import sys

import numpy as np
from transformers import BertForMaskedLM, BertTokenizer

SEED, N_PER_SET, K_ADJ, TOP_FRAC = 20261202, 2000, 5, 0.01

out_dir = sys.argv[1]
cnt = collections.defaultdict(dict)
for line in gzip.open(f"{out_dir}/phrases.tsv.gz", "rt"):
    a, n, c = line.rstrip("\n").split("\t")
    cnt[n][a] = int(c)
nouns = sorted(cnt)
adjs = sorted({a for d in cnt.values() for a in d})
ai = {a: i for i, a in enumerate(adjs)}
print(f"nouns {len(nouns):,}  adjectives {len(adjs):,}", flush=True)

# shared-adjective counts for every noun pair: B (nouns x adjs, 0/1) times its transpose, in blocks
B = np.zeros((len(nouns), len(adjs)), dtype=np.float32)   # ~0.75 GB; freed before BERT loads
for i, n in enumerate(nouns):
    for a in cnt[n]:
        B[i, ai[a]] = 1
pairs_i, pairs_j = [], []
for s in range(0, len(nouns), 1000):
    S = B[s:s + 1000] @ B.T
    ii, jj = np.nonzero(S >= K_ADJ)
    keep = jj > ii + s
    pairs_i.append(ii[keep] + s); pairs_j.append(jj[keep])
pi, pj = np.concatenate(pairs_i), np.concatenate(pairs_j)
del B, S
print(f"eligible pairs (share >= {K_ADJ} adjectives): {len(pi):,} (paper 866,108)", flush=True)

tok = BertTokenizer.from_pretrained("bert-base-uncased")
E = BertForMaskedLM.from_pretrained("bert-base-uncased").bert.embeddings.word_embeddings.weight.detach().numpy().astype(np.float64)
ids = np.array([tok.vocab[n] for n in nouns])
V = E[ids]
Vn = V / np.linalg.norm(V, axis=1, keepdims=True)
dist, cos = np.empty(len(pi)), np.empty(len(pi))
for s in range(0, len(pi), 100_000):                  # in chunks: all pairs at once needs ~20 GB
    a, b = pi[s:s + 100_000], pj[s:s + 100_000]
    dist[s:s + 100_000] = np.linalg.norm(V[a] - V[b], axis=1)
    cos[s:s + 100_000] = np.einsum("nd,nd->n", Vn[a], Vn[b])
cut = np.quantile(cos, 1 - TOP_FRAC)
top = np.nonzero(cos >= cut)[0]
print(f"similar subset: cosine >= {cut:.4f}, {len(top):,} pairs", flush=True)
print(f"distance over all eligible pairs: median {np.median(dist):.3f}, 5-95% [{np.quantile(dist, .05):.3f}, {np.quantile(dist, .95):.3f}]")

rng = np.random.default_rng(SEED)
full = rng.choice(len(pi), N_PER_SET, replace=False)
sim = rng.choice(top, N_PER_SET, replace=False)
with open(f"{out_dir}/pairs_sample.tsv", "w") as f:
    f.write("set\tO1\tO2\tadj1\tadj2\tadj3\tadj4\tadj5\tcosine\tdistance\n")
    for name, idx in (("full", full), ("similar", sim)):
        for k in idx:
            o1, o2 = nouns[pi[k]], nouns[pj[k]]
            shared = sorted(set(cnt[o1]) & set(cnt[o2]), key=lambda a: (-(cnt[o1][a] + cnt[o2][a]), a))[:K_ADJ]
            f.write("\t".join([name, o1, o2, *shared, f"{cos[k]:.6f}", f"{dist[k]:.6f}"]) + "\n")
np.savez_compressed(f"{out_dir}/all_pairs_cos_dist.npz", cos=cos.astype(np.float32), dist=dist.astype(np.float32))
print("wrote pairs_sample.tsv")
