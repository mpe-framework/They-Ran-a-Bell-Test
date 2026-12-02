"""Stage 2, step 3: run bert-base-uncased on every sentence of the sample.

Sentence template (paper, Definition 5.1 and Section 5.1), one input per context:
    "There is a(n) O1 and a(n) O2. The [MASK] is X and the same one is Y."     (contexts 1 and 2)
    "There is a(n) O1 and a(n) O2. The [MASK] is X and the other one is Y."    (context 3)
Article: "an" before a vowel letter, else "a" (the paper's examples are not consistent on this).

For each sentence the script keeps:
  * p   = the vector at [MASK] after the prediction head's transform (dense, GELU, LayerNorm), i.e. the
          exact input to the final vocabulary projection;
  * dl  = p . (e_O1 - e_O2) + (b_O1 - b_O2), computed here in float64 from p, the tied word-embedding
          table and the prediction-head bias (the paper's Proposition 7.1);
  * eps = tanh(dl / 2);
  * eps_direct = P(O1) - P(O2) after renormalising the model's own full-vocabulary softmax over the two
          nouns. C1 compares eps with eps_direct.

Run:  python3 03_run_bert.py <out_dir>     (reads out_dir/pairs_sample.tsv)
Writes out_dir/sentences.npz (p as float16, dl, eps, eps_direct, keys) and prints timing.
"""
import itertools
import os
import sys
import time

import numpy as np
import torch
from transformers import BertForMaskedLM, BertTokenizer

torch.manual_seed(0)
torch.set_num_threads(4)
BATCH = 128

out_dir = sys.argv[1]
rows = [l.rstrip("\n").split("\t") for l in open(f"{out_dir}/pairs_sample.tsv")][1:]
tok = BertTokenizer.from_pretrained("bert-base-uncased")
model = BertForMaskedLM.from_pretrained("bert-base-uncased").eval()
W = model.cls.predictions.decoder.weight.detach().double()          # tied to the word-embedding table
bias = model.cls.predictions.bias.detach().double()
assert torch.equal(model.cls.predictions.decoder.weight, model.bert.embeddings.word_embeddings.weight)


def art(w):
    return "an" if w[0] in "aeiou" else "a"


sents, keys = [], []          # key: (row index, X, Y, connective)
for r, row in enumerate(rows):
    o1, o2, adjs = row[1], row[2], row[3:8]
    pre = f"There is {art(o1)} {o1} and {art(o2)} {o2}."
    for x, y in itertools.permutations(adjs, 2):
        for conn in ("same", "other"):
            sents.append(f"{pre} The [MASK] is {x} and the {conn} one is {y}.")
            keys.append((r, x, y, conn))
print(f"{len(rows):,} pairs, {len(sents):,} sentences", flush=True)

P = np.zeros((len(sents), 768), dtype=np.float16)
dl = np.zeros(len(sents)); eps_direct = np.zeros(len(sents))
vocab = tok.vocab                              # build once: each tok.vocab call rebuilds the dict
i1_all = np.array([vocab[rows[k[0]][1]] for k in keys]); i2_all = np.array([vocab[rows[k[0]][2]] for k in keys])
ckpt = f"{out_dir}/sentences_partial.npz"
start = 0
if os.path.exists(ckpt):                       # resume a run that was stopped part-way
    c = np.load(ckpt)
    start = int(c["done"]); P[:start] = c["P"][:start]; dl[:start] = c["dl"][:start]; eps_direct[:start] = c["eps_direct"][:start]
    print(f"resuming at sentence {start:,}", flush=True)
t0 = time.time()
with torch.no_grad():
    for s in range(start, len(sents), BATCH):
        enc = tok(sents[s:s + BATCH], return_tensors="pt", padding=True)
        hid = model.bert(**enc).last_hidden_state
        pos = (enc["input_ids"] == tok.mask_token_id).nonzero()
        assert len(pos) == hid.shape[0]
        h = hid[pos[:, 0], pos[:, 1]]
        p = model.cls.predictions.transform(h)
        logits = model.cls.predictions.decoder(p)                       # the model's own float32 path
        prob = torch.softmax(logits.double(), dim=-1)                   # float64 so tiny probabilities survive
        n = p.shape[0]
        i1 = torch.from_numpy(i1_all[s:s + n]); i2 = torch.from_numpy(i2_all[s:s + n])
        dl[s:s + n] = ((p.double() * (W[i1] - W[i2])).sum(1) + (bias[i1] - bias[i2])).numpy()
        a1 = prob[torch.arange(n), i1]; a2 = prob[torch.arange(n), i2]
        eps_direct[s:s + n] = ((a1 - a2) / (a1 + a2)).numpy()
        P[s:s + n] = p.numpy().astype(np.float16)
        if (s // BATCH) % 50 == 0 or s + n == len(sents):
            done = s + n
            print(f"  {done:,}/{len(sents):,}  {(done - start) / (time.time() - t0):.0f} sentences/s", flush=True)
            np.savez(ckpt, P=P, dl=dl, eps_direct=eps_direct, done=done)
np.savez(f"{out_dir}/sentences.npz", P=P, dl=dl, eps=np.tanh(dl / 2), eps_direct=eps_direct,
         row=np.array([k[0] for k in keys]), x=np.array([k[1] for k in keys]), y=np.array([k[2] for k in keys]),
         conn=np.array([k[3] for k in keys]))
print(f"done in {time.time() - t0:.0f} s")
