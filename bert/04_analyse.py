"""Stage 2, step 4: checks, measurements M1-M3, and predictions P4-P5 (EXPERIMENTS.md, pre-registered
25 Nov 2026). Choices EXPERIMENTS.md leaves open are fixed here, committed 2 Dec 2026 before any run:

Cases. For each pair and each ordered choice (X1, X2, X3) of three distinct adjectives from its five:
  s1 = (X1, X2, same), s2 = (X2, X3, same), s3 = (X3, X1, other).  SF = max_i |eps_i| (sheaf-contextual
  iff SF < 1/6); Delta = |e1 - e2| + |e2 - e3| + |e3 + e1| (CbD-contextual iff Delta < 2).

Schema reproduction. Rates are reported with 95% Wilson intervals, for the full sample against the
  published 0.148% sheaf / 71.1% CbD, and for the similar sample against 0.50% / 81.83%.
  A "large mismatch" is a sheaf rate off by more than a factor of 2 either way, or a CbD rate off by
  more than 10 percentage points. A large mismatch is reported and explained before P4 and P5.

C1 on real cases. max |eps - eps_direct| over all sentences. Pass if < 1e-4 (the forward pass is
  float32; the identity itself is exact).

M1. Average cosine between pointers p of different sentences (all sentences of the full sample).
  Principal directions of the pointers: share of the total second moment carried by the mean direction,
  and the variance shares of the top 5 centred principal components. Pointer norms.
  Typical |dx| of real noun pairs, and its toy-scale equivalent: D_toy = |dx| * s, where s is the
  root-mean-square spread of one coordinate of p around the mean pointer (the toy's pointers have
  s = 1 by construction). This is what maps PREREG_002's bands onto BERT.

M2. Alignment per pair: |cos| of the angle between dx and the mean pointer m (primary, the toy's beam
  axis), and between dx and the first centred principal component (secondary).

M3. Regressions over cases, separately in the full and similar samples, for y = SF and y = Delta:
  distance alone       = cubic(|dx|)                         (also linear, the paper's two forms)
  distance + alignment = cubic(|dx|) + cubic(|dx| |cos|) + |cos|      (the toy's form, raw distance)
  ceiling              = cubic(log10 of the mean |dl| over the case's three sentences)
  Also reported: the same with the bias difference db added to both models (BERT's db is not zero).

P4 holds if the average pointer cosine (M1) is >= 0.2 (the bottom of the toy's bracket; pointers with
  no preferred direction in 768 dimensions give about 0).
P5 holds if R2(distance + alignment) >= 1.5 x R2(distance alone) for SF, in the full sample AND in the
  similar sample (primary alignment: the mean pointer). Delta is reported the same way, separately.

Run:  python3 04_analyse.py <out_dir>      Writes out_dir/stage2_results.json and prints a report.
"""
import itertools
import json
import math
import sys

import numpy as np
from transformers import BertForMaskedLM, BertTokenizer

out_dir = sys.argv[1]
S = np.load(f"{out_dir}/sentences.npz")
rows = [l.rstrip("\n").split("\t") for l in open(f"{out_dir}/pairs_sample.tsv")][1:]
P = S["P"].astype(np.float64)
eps, dl = S["eps"], S["dl"]
index = {(int(r), x, y, c): i for i, (r, x, y, c) in enumerate(zip(S["row"], S["x"], S["y"], S["conn"]))}

tok = BertTokenizer.from_pretrained("bert-base-uncased")
vocab = tok.vocab                      # build once: each tok.vocab call rebuilds the dict
m_ = BertForMaskedLM.from_pretrained("bert-base-uncased")
W = m_.cls.predictions.decoder.weight.detach().numpy().astype(np.float64)
bias = m_.cls.predictions.bias.detach().numpy().astype(np.float64)


def wilson(k, n):
    if n == 0:
        return (float("nan"),) * 2
    p, z = k / n, 1.96
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (c - h, c + h)


def r2(X, y):
    X = np.column_stack([np.ones(len(y)), X])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    res = y - X @ beta
    return float(1 - res @ res / np.sum((y - y.mean()) ** 2))


def cubic(x):
    x = (x - x.mean()) / (x.std() + 1e-12)
    return np.column_stack([x, x ** 2, x ** 3])


res = {}
# ---- C1
c1 = float(np.max(np.abs(S["eps"] - S["eps_direct"])))
res["C1_max_abs_err"] = c1
res["C1_pass"] = c1 < 1e-4

# ---- M1 on the full sample's sentences
full_rows = {i for i, r in enumerate(rows) if r[0] == "full"}
fmask = np.array([int(r) in full_rows for r in S["row"]])
Pf = P[fmask]
U = Pf / np.linalg.norm(Pf, axis=1, keepdims=True)
n = len(U); su = U.sum(0)
avg_cos = float((su @ su - n) / (n * (n - 1)))
mean_p = Pf.mean(0); m_hat = mean_p / np.linalg.norm(mean_p)
second = float(np.sum(Pf ** 2) / n)
C = np.cov(Pf.T)
evals, evecs = np.linalg.eigh(C); evals, evecs = evals[::-1], evecs[:, ::-1]
pc1 = evecs[:, 0]
s_coord = float(np.sqrt(np.trace(C) / 768))
res["M1"] = {"avg_cosine_between_pointers": avg_cos,
             "share_of_second_moment_on_mean_direction": float((Pf @ m_hat) @ (Pf @ m_hat) / n / second),
             "top5_centred_pc_variance_shares": [float(v) for v in evals[:5] / evals.sum()],
             "pointer_norm_median": float(np.median(np.linalg.norm(Pf, axis=1))),
             "mean_pointer_norm": float(np.linalg.norm(mean_p)),
             "per_coordinate_rms_spread_s": s_coord, "n_sentences": int(n)}

# ---- cases
cases = {"full": [], "similar": []}
for r, row in enumerate(rows):
    o1, o2, adjs = row[1], row[2], row[3:8]
    i1, i2 = vocab[o1], vocab[o2]
    dx = W[i1] - W[i2]; D = float(np.linalg.norm(dx)); db = float(bias[i1] - bias[i2])
    cos_m = abs(float(dx @ m_hat) / D); cos_pc = abs(float(dx @ pc1) / D)
    for x1, x2, x3 in itertools.permutations(adjs, 3):
        k = [index[(r, x1, x2, "same")], index[(r, x2, x3, "same")], index[(r, x3, x1, "other")]]
        e = eps[k]
        cases[row[0]].append((max(abs(e)), abs(e[0] - e[1]) + abs(e[1] - e[2]) + abs(e[2] + e[0]),
                              D, cos_m, cos_pc, db, float(np.mean(np.abs(dl[k]))), float(row[8])))
pub = {"full": (0.00148, 0.711), "similar": (0.0050, 0.8183)}
for name, cs in cases.items():
    a = np.array(cs)
    SF, DL, D, cm, cp, db, mdl = (a[:, i] for i in range(7))
    ns, nc, N = int(np.sum(SF < 1 / 6)), int(np.sum(DL < 2)), len(a)
    out = {"n_cases": N, "n_pairs": N // 60,
           "sheaf_rate": ns / N, "sheaf_ci95": wilson(ns, N), "cbd_rate": nc / N, "cbd_ci95": wilson(nc, N),
           "published": {"sheaf": pub[name][0], "cbd": pub[name][1]},
           "distance_median": float(np.median(D)), "distance_5_95": [float(np.quantile(D, .05)), float(np.quantile(D, .95))],
           "distance_toy_scale_median": float(np.median(D) * s_coord),
           "distance_toy_scale_5_95": [float(np.quantile(D, .05) * s_coord), float(np.quantile(D, .95) * s_coord)],
           "abs_cos_mean_pointer_median": float(np.median(cm)),
           "db_abs_median": float(np.median(np.abs(db)))}
    sh_ratio = out["sheaf_rate"] / pub[name][0] if out["sheaf_rate"] > 0 else float("inf")
    out["large_mismatch"] = bool(sh_ratio > 2 or sh_ratio < 0.5 or abs(out["cbd_rate"] - pub[name][1]) > 0.10)
    for t, y in (("SF", SF), ("Delta", DL)):
        out[t] = {"R2_dist_linear": r2(D[:, None], y), "R2_dist_cubic": r2(cubic(D), y),
                  "R2_dist_plus_align": r2(np.column_stack([cubic(D), cubic(D * cm), cm]), y),
                  "R2_dist_plus_align_pc1": r2(np.column_stack([cubic(D), cubic(D * cp), cp]), y),
                  "R2_dist_db": r2(np.column_stack([cubic(D), db]), y),
                  "R2_dist_db_plus_align": r2(np.column_stack([cubic(D), db, cubic(D * cm), cm]), y),
                  "R2_ceiling_dl": r2(cubic(np.log10(mdl + 1e-12)), y)}
        o = out[t]
        o["ratio_align_over_dist"] = o["R2_dist_plus_align"] / o["R2_dist_cubic"] if o["R2_dist_cubic"] > 0 else float("inf")
    res[name] = out

res["P4_holds"] = avg_cos >= 0.2
for t in ("SF", "Delta"):
    res[f"P5_{t}_holds"] = all(res[s][t]["R2_dist_plus_align"] >= 1.5 * res[s][t]["R2_dist_cubic"] for s in ("full", "similar"))
json.dump(res, open(f"{out_dir}/stage2_results.json", "w"), indent=1, default=float)
print(json.dumps(res, indent=1, default=lambda v: float(v) if isinstance(v, (np.floating, np.bool_)) else str(v)))
