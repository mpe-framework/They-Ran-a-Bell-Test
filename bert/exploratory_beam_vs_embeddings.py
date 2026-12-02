"""Exploratory, NOT pre-registered (added 2 Dec 2026 after Stage 2 results were seen).
Question: why do real word lines sit almost square to the pointer beam? Reading to check: the beam
lines up with a direction every word vector shares, and a shared direction cancels in e_O1 - e_O2.
Run:  python3 exploratory_beam_vs_embeddings.py <out_dir>"""
import sys
import numpy as np
from transformers import BertForMaskedLM, BertTokenizer

out = sys.argv[1]
S = np.load(f"{out}/sentences.npz")
rows = [l.rstrip("\n").split("\t") for l in open(f"{out}/pairs_sample.tsv")][1:]
full = np.array([rows[int(r)][0] == "full" for r in S["row"]])
P = S["P"][full].astype(np.float64)
m = P.mean(0); m /= np.linalg.norm(m)
E = BertForMaskedLM.from_pretrained("bert-base-uncased").bert.embeddings.word_embeddings.weight.detach().numpy().astype(np.float64)
vocab = BertTokenizer.from_pretrained("bert-base-uncased").vocab
nouns = sorted({r[1] for r in rows} | {r[2] for r in rows})
V = E[[vocab[n] for n in nouns]]
mu = V.mean(0)
print(f"cosine(mean pointer, mean noun vector):            {m @ mu / np.linalg.norm(mu):.3f}")
Vn = V / np.linalg.norm(V, axis=1, keepdims=True)
print(f"median |cos(noun vector, mean pointer)|:            {np.median(np.abs(Vn @ m)):.3f}")
print(f"median cos between two noun vectors (raw):          {np.median((Vn[:500] @ Vn[:500].T)[np.triu_indices(500, 1)]):.3f}")
proj = (V @ m)
print(f"noun vectors' component along the beam: mean {proj.mean():.3f}, sd {proj.std():.3f} "
      f"(share of the mean that is common to all nouns: {proj.mean()**2 / (proj**2).mean():.3f})")
rng = np.random.default_rng(0)
i, j = rng.integers(0, len(V), 20000), rng.integers(0, len(V), 20000)
d = V[i] - V[j]; d = d[np.linalg.norm(d, axis=1) > 0]
print(f"median |cos(random noun difference, mean pointer)|: {np.median(np.abs(d @ m) / np.linalg.norm(d, axis=1)):.3f}"
      f"   (random direction in 768-d: about {np.sqrt(2 / np.pi / 768):.3f})")
