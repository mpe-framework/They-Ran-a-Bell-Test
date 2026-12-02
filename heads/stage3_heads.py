"""Stage 3: the heads that knew -- built to heads/PREREG_003.md (approved and committed 2 Dec 2026 before
this script was run on real cases).

Definitions (from PREREG_003, unchanged):
  near-flip sentence |eps| < 1/6; far sentence |eps| > 0.9.
  E_h = dl(clean) - dl(head h mean-ablated at the [MASK] position). 144 heads.
  A = sum_h |E_h|.  Opposing head: sign(E_h) != sign(dl clean).
  Head readout eps_h: head h's output alone, added to the mean residual at that layer, read through the
  MLM head; the head "knew" the other noun if sign(eps_h) != sign(eps) and |eps_h| > 0.5.

Choices PREREG_003 leaves open, fixed here before any run on real cases:
  * Sample: from the Stage 2 sentences (bert/), 2,000 near-flip and 2,000 far sentences drawn at random
    without replacement, seed 20261203. (All 160,000 x 146 forward passes would take days on a CPU.)
  * Mean ablation: head h's 64-number context vector at [MASK] (its output before the shared output
    projection W_O) is replaced by its mean at [MASK] over 20,000 Stage 2 sentences drawn at random,
    seed 20261204. Nothing else changes; later layers are recomputed.
  * "Mean residual at that layer": the mean, over the same 20,000 sentences, of the hidden state at
    [MASK] entering layer L (the stream head h writes into). Head h's output = W_O[:, h-slice] @ context_h
    (no bias). Readout: transform (dense, GELU, LayerNorm) then the two nouns' decoder rows and biases.
    The lean of the mean residual alone is reported per layer, as a baseline.
  * C3a: all 144 heads mean-ablated at [MASK] at once; report median |dl(clean) - dl(all ablated)| and
    median |dl(clean)| on far sentences.
  * C3b: split the sample into two random halves (seed 20261205); Spearman rank correlation, over the 144
    heads, of mean |E_h| in one half against the other (and of mean signed E_h * sign(dl)).
  * T2 share: largest opposing |E_h| / A for each sentence (0 if no head opposes).
  * T3: a sentence counts if it has at least one head that knew. If several, the one with the largest
    |eps_h| is used. It "is overridden" if its |E_h| < the median |E_h| of the 12 heads in its layer, in
    that sentence. Also reported: the same over every (sentence, knowing head) pair.
  * C0 (build check): the clean dl from this layer-by-layer loop must match Stage 2's dl to < 1e-3, and
    "ablating" a head with its own clean context must leave dl unchanged to < 1e-3. Else stop.

Sentences are run in groups of equal token length, so no padding and no attention mask are needed.

Run:  python3 stage3_heads.py <stage2 out_dir> <results.json>          (full run)
      python3 stage3_heads.py <stage2 out_dir> test.json 20               (quick check, 20 + 20 sentences)
"""
import json
import os
import sys
import time

import numpy as np
import torch
from transformers import BertForMaskedLM, BertTokenizer

torch.set_num_threads(4)
N_NEAR, N_FAR, N_MEAN = 2000, 2000, 20000
SEED_SAMPLE, SEED_MEAN, SEED_HALF = 20261203, 20261204, 20261205
L_, H_, DH = 12, 12, 64

out_dir, res_path = sys.argv[1], sys.argv[2]
if len(sys.argv) > 3:                       # quick check only: python3 stage3_heads.py OUT test.json 20
    N_NEAR = N_FAR = int(sys.argv[3]); N_MEAN = 500
S = np.load(f"{out_dir}/sentences.npz")
rows = [l.rstrip("\n").split("\t") for l in open(f"{out_dir}/pairs_sample.tsv")][1:]
tok = BertTokenizer.from_pretrained("bert-base-uncased")
vocab = tok.vocab
model = BertForMaskedLM.from_pretrained("bert-base-uncased").eval()
layers = model.bert.encoder.layer
head = model.cls.predictions
W = head.decoder.weight.detach(); bvec = head.bias.detach()


def art(w):
    return "an" if w[0] in "aeiou" else "a"


def sentence(i):
    r = rows[int(S["row"][i])]
    return (f"There is {art(r[1])} {r[1]} and {art(r[2])} {r[2]}. "
            f"The [MASK] is {S['x'][i]} and the {S['conn'][i]} one is {S['y'][i]}.")


def nouns(i):
    r = rows[int(S["row"][i])]
    return vocab[r[1]], vocab[r[2]]


# ---- hooks: capture (clean pass) or overwrite with the mean (all heads ablated) the per-head context at
# [MASK], entering each layer's W_O. Single-head ablations add their own hook, below.
state = {"mode": "off"}


def make_hook(L):
    def pre(mod, args):
        ctx = args[0]
        m = state["mask"]
        if state["mode"] == "capture":
            state["ctx"][L] = ctx[:, m].detach().clone()
        elif state["mode"] == "ablate_all":
            ctx = ctx.clone(); ctx[:, m] = state["mean_ctx"][L]
            return (ctx,) + tuple(args[1:])
    return pre


for L in range(L_):
    layers[L].attention.output.register_forward_pre_hook(make_hook(L))


def run_from(hid, L0):
    for L in range(L0, L_):
        hid = layers[L](hid)
        hid = hid[0] if isinstance(hid, tuple) else hid
    return hid


def dl_at(hid_mask, i1, i2):
    p = head.transform(hid_mask)
    return (p * (W[i1] - W[i2])).sum(-1) + (bvec[i1] - bvec[i2])


def clean_pass(ids):
    """Layer inputs at every layer, the per-head context at [MASK], and the final hidden state."""
    hid = model.bert.embeddings(input_ids=ids)
    ins = []
    state["mode"] = "capture"; state["ctx"] = {}
    for L in range(L_):
        ins.append(hid)
        hid = layers[L](hid); hid = hid[0] if isinstance(hid, tuple) else hid
    state["mode"] = "off"
    return ins, {L: state["ctx"][L] for L in range(L_)}, hid


with torch.no_grad():
    # ---- means over 20,000 Stage 2 sentences
    rng = np.random.default_rng(SEED_MEAN)
    mean_idx = rng.choice(len(S["eps"]), N_MEAN, replace=False)
    t0 = time.time()
    sum_ctx = torch.zeros(L_, 768, dtype=torch.float64); sum_in = torch.zeros(L_, 768, dtype=torch.float64)
    groups = {}
    for i in mean_idx:
        ids = tok(sentence(i))["input_ids"]; groups.setdefault(len(ids), []).append(ids)
    for n, lst in groups.items():
        for s in range(0, len(lst), 256):
            ids = torch.tensor(lst[s:s + 256]); m = int((ids[0] == tok.mask_token_id).nonzero()[0, 0])
            state["mask"] = m
            ins, ctx, _ = clean_pass(ids)
            for L in range(L_):
                sum_ctx[L] += ctx[L].double().sum(0); sum_in[L] += ins[L][:, m].double().sum(0)
    mean_ctx = (sum_ctx / N_MEAN).float(); mean_in = (sum_in / N_MEAN).float()
    state["mean_ctx"] = mean_ctx
    print(f"means over {N_MEAN:,} sentences: {time.time() - t0:.0f} s", flush=True)

    # ---- the sample
    eps_all = S["eps"]
    rng = np.random.default_rng(SEED_SAMPLE)
    near = rng.choice(np.nonzero(np.abs(eps_all) < 1 / 6)[0], N_NEAR, replace=False)
    far = rng.choice(np.nonzero(np.abs(eps_all) > 0.9)[0], N_FAR, replace=False)
    sample = np.concatenate([near, far]); kind = np.array(["near"] * N_NEAR + ["far"] * N_FAR)
    print(f"near-flip pool {int(np.sum(np.abs(eps_all) < 1 / 6)):,}, far pool {int(np.sum(np.abs(eps_all) > 0.9)):,}", flush=True)

    ckpt = res_path + ".partial.npz"
    E = np.full((len(sample), L_ * H_), np.nan); EPSH = np.full((len(sample), L_ * H_), np.nan)
    DLC = np.full(len(sample), np.nan); DLALL = np.full(len(sample), np.nan); C0 = np.full((len(sample), 2), np.nan)
    if os.path.exists(ckpt):
        c = np.load(ckpt); E, EPSH, DLC, DLALL, C0 = c["E"], c["EPSH"], c["DLC"], c["DLALL"], c["C0"]
        print(f"resuming: {int(np.sum(~np.isnan(DLC))):,} done", flush=True)

    groups = {}
    for k, i in enumerate(sample):
        if np.isnan(DLC[k]):
            ids = tok(sentence(i))["input_ids"]; groups.setdefault(len(ids), []).append((k, ids))
    t0 = time.time(); done0 = int(np.sum(~np.isnan(DLC))); done = done0
    B = 8                                                   # sentences per batch (x 12 heads per layer)
    for n, lst in groups.items():
        for s in range(0, len(lst), B):
            chunk = lst[s:s + B]; ks = [k for k, _ in chunk]
            ids = torch.tensor([x for _, x in chunk]); b = len(chunk)
            m = int((ids[0] == tok.mask_token_id).nonzero()[0, 0]); state["mask"] = m
            i1 = torch.tensor([nouns(sample[k])[0] for k in ks]); i2 = torch.tensor([nouns(sample[k])[1] for k in ks])
            ins, ctx, fin = clean_pass(ids)
            dlc = dl_at(fin[:, m], i1, i2)
            # all heads ablated at once (C3a)
            state["mode"] = "ablate_all"
            dla = dl_at(run_from(model.bert.embeddings(input_ids=ids), 0)[:, m], i1, i2)
            state["mode"] = "off"
            E_k = torch.zeros(b, L_ * H_); EPS_k = torch.zeros(b, L_ * H_)
            I1 = i1.repeat_interleave(H_); I2 = i2.repeat_interleave(H_)
            for L in range(L_):
                hid = ins[L].repeat_interleave(H_, dim=0)                       # row k*12+h
                repl = mean_ctx[L].view(H_, DH)

                def pre_override(mod, args, L=L):
                    c = args[0].clone()
                    for h in range(H_):
                        c[h::H_, m, h * DH:(h + 1) * DH] = repl[h]
                    return (c,) + tuple(args[1:])
                hk = layers[L].attention.output.register_forward_pre_hook(pre_override, prepend=True)
                out = run_from(hid, L)
                hk.remove()
                dlab = dl_at(out[:, m], I1, I2).view(b, H_)
                E_k[:, L * H_:(L + 1) * H_] = dlc[:, None] - dlab
                # readouts: head output alone added to the mean residual entering layer L
                Wo = layers[L].attention.output.dense.weight                    # (768, 768)
                cx = ctx[L].view(b, H_, DH)
                ho = torch.einsum("dhk,bhk->bhd", Wo.view(768, H_, DH), cx)    # (b, 12, 768)
                r = mean_in[L][None, None, :] + ho
                dlh = dl_at(r.reshape(b * H_, 768), I1, I2).view(b, H_)
                EPS_k[:, L * H_:(L + 1) * H_] = torch.tanh(dlh / 2)
            # C0: the loop's clean dl vs Stage 2; and "ablating" layer 0 head 0 with its own context
            for j, k in enumerate(ks):
                DLC[k] = float(dlc[j]); DLALL[k] = float(dla[j])
                E[k] = E_k[j].numpy(); EPSH[k] = EPS_k[j].numpy()
                C0[k, 0] = abs(float(dlc[j]) - float(S["dl"][sample[k]]))
            # identity ablation check on the first sentence of the batch, layer 5
            Lc = 5; own = ctx[Lc][0]

            def pre_id(mod, args):
                c = args[0].clone(); c[:, m] = own; return (c,) + tuple(args[1:])
            hk = layers[Lc].attention.output.register_forward_pre_hook(pre_id, prepend=True)
            out = run_from(ins[Lc][:1], Lc); hk.remove()
            C0[ks[0], 1] = abs(float(dl_at(out[:1, m], i1[:1], i2[:1])[0]) - float(dlc[0]))
            done += b
            if (done // B) % 25 == 0:
                print(f"  {done:,}/{len(sample):,}  {(done - done0) / (time.time() - t0):.2f} sentences/s", flush=True)
                np.savez(ckpt, E=E, EPSH=EPSH, DLC=DLC, DLALL=DLALL, C0=C0)
    np.savez(ckpt, E=E, EPSH=EPSH, DLC=DLC, DLALL=DLALL, C0=C0)

# ---- analysis
c0a, c0b = float(np.nanmax(C0[:, 0])), float(np.nanmax(C0[:, 1]))
if c0a >= 1e-3 or c0b >= 1e-3:
    sys.exit(f"C0 FAILED: clean dl vs Stage 2 {c0a:.2e}, identity ablation {c0b:.2e}. Build is wrong; stopping.")
eps = np.tanh(DLC / 2)
A = np.abs(E).sum(1)
sgn = np.sign(DLC)[:, None]
opp = np.sign(E) * sgn < 0
share = np.where(opp, np.abs(E), 0).max(1) / A
knew = (np.sign(EPSH) * np.sign(eps)[:, None] < 0) & (np.abs(EPSH) > 0.5)
isnear, isfar = kind == "near", kind == "far"


def spearman(a, b):
    ra, rb = np.argsort(np.argsort(a)), np.argsort(np.argsort(b))
    return float(np.corrcoef(ra, rb)[0, 1])


rng = np.random.default_rng(SEED_HALF)
half = rng.permutation(len(sample)) < len(sample) // 2
c3b_abs = spearman(np.abs(E[half]).mean(0), np.abs(E[~half]).mean(0))
c3b_signed = spearman((E * sgn)[half].mean(0), (E * sgn)[~half].mean(0))

# T3
over_primary, over_all = [], []
for k in np.nonzero(isnear & knew.any(1))[0]:
    hs = np.nonzero(knew[k])[0]
    for h in hs:
        L = h // H_
        over_all.append(abs(E[k, h]) < np.median(np.abs(E[k, L * H_:(L + 1) * H_])))
    h = hs[np.argmax(np.abs(EPSH[k, hs]))]; L = h // H_
    over_primary.append(abs(E[k, h]) < np.median(np.abs(E[k, L * H_:(L + 1) * H_])))
frac_knew_near = float(np.mean(knew[isnear].any(1)))
medA_near, medA_far = float(np.median(A[isnear])), float(np.median(A[isfar]))
medS_near, medS_far = float(np.median(share[isnear])), float(np.median(share[isfar]))
t3_testable = frac_knew_near >= 0.05
t3_frac = float(np.mean(over_primary)) if over_primary else float("nan")

# per-layer summaries
per_layer = []
for L in range(L_):
    sl = slice(L * H_, (L + 1) * H_)
    per_layer.append({"layer": L,
                      "median_abs_E_near": float(np.median(np.abs(E[isnear, sl]))),
                      "median_abs_E_far": float(np.median(np.abs(E[isfar, sl]))),
                      "share_of_near_sentences_with_a_knowing_head_here": float(np.mean(knew[isnear, sl].any(1)))})
top = np.argsort(-np.abs(E).mean(0))[:10]
res = {
    "n_near": int(isnear.sum()), "n_far": int(isfar.sum()),
    "C0_clean_vs_stage2_max": c0a, "C0_identity_ablation_max": c0b,
    "C3a_far_median_abs_change_all_heads": float(np.median(np.abs(DLC - DLALL)[isfar])),
    "C3a_far_median_abs_dl_clean": float(np.median(np.abs(DLC[isfar]))),
    "C3a_far_share_flipped_sign": float(np.mean(np.sign(DLC[isfar]) != np.sign(DLALL[isfar]))),
    "C3b_spearman_mean_abs_E": c3b_abs, "C3b_spearman_mean_signed_E": c3b_signed,
    "T1": {"median_A_near": medA_near, "median_A_far": medA_far, "ratio": medA_near / medA_far,
           "holds": medA_near >= 0.5 * medA_far},
    "T2": {"median_share_near": medS_near, "median_share_far": medS_far,
           "ratio": medS_near / medS_far if medS_far > 0 else float("inf"),
           "holds": medS_near >= 1.5 * medS_far,
           "share_with_any_opposing_head_near": float(np.mean(opp[isnear].any(1))),
           "share_with_any_opposing_head_far": float(np.mean(opp[isfar].any(1)))},
    "T3": {"share_of_near_with_a_knowing_head": frac_knew_near, "testable": t3_testable,
           "n_cases": len(over_primary), "share_overridden_primary": t3_frac,
           "share_overridden_all_pairs": float(np.mean(over_all)) if over_all else float("nan"),
           "n_pairs_all": len(over_all),
           "holds": bool(t3_testable and t3_frac >= 0.6),
           "share_of_far_with_a_knowing_head": float(np.mean(knew[isfar].any(1)))},
    "median_abs_dl_near": float(np.median(np.abs(DLC[isnear]))),
    "per_layer": per_layer,
    "top10_heads_by_mean_abs_E": [{"layer": int(h // H_), "head": int(h % H_), "mean_abs_E": float(np.abs(E[:, h]).mean())} for h in top],
}
json.dump(res, open(res_path, "w"), indent=1)
print(json.dumps(res, indent=1))
