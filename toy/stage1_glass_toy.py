"""Stage 1: The glass toy -- built to EXPERIMENTS.md (pre-registered 25 Nov 2026).

Implementation choices where the spec is silent, fixed HERE before the first run (30 Nov 2026):
  * d = 768. N = 20,000 cases per setting.
  * Distance D = |dx| drawn log-uniform on [1e-3, 10], so eps spans ~0 to ~+-1 in both conditions.
    "Distance alone" is fitted as a cubic in log D (primary) and a cubic in raw D (paper's form, reported).
  * Pointers: p_i = mu*m + sqrt(rho)*c + sqrt(1-rho)*e_i, with c, e_i ~ N(0, I_d) fresh per case.
      Condition A (isotropic): mu = 0.
      Condition B (beam): m is ONE fixed unit vector for all cases (the whole vocabulary leans one way);
      mu set so the average cosine between pointers of DIFFERENT cases equals c_beam:
      mu^2 / (mu^2 + d) = c_beam.
  * c_beam: Ethayarajh (2019) shows BERT is anisotropic in every layer; the BERT value is read off his
    Fig. 1 and is not stated in the text, and his measure is on hidden states, not the post-head pointer.
    So c_beam is BRACKETED: {0.2, 0.5, 0.8}, primary 0.5. Stage 2 (M1) measures the real value.
  * Angle theta between m and dx: primary = cos(theta) uniform on [-1, 1] (theta spread across pairs).
    Secondary sweep = dx direction uniform in R^768 (nearly perpendicular to m).
  * "Alignment" predictors (P3): |cos theta| and the projection a = D*|cos theta| (|m . dx|),
    model = cubic(log D) + cubic(a) + |cos theta|.
  * P3 scoring: lost = R2_A - R2_B(dist); recovered = R2_B(dist+align) - R2_B(dist); pass if recovered >= lost/2.
  * Primary setting: rho = 0.8, c_beam = 0.5, db = 0. Sweeps: rho {0.5, 0.8, 0.95}, c_beam {0.2, 0.5, 0.8},
    db spread {0, 2} (db ~ N(0, s^2)), theta distribution {spread, random-direction}.
"""
import json
import sys

import numpy as np

D_DIM, N_CASES, CHUNK = 768, 20_000, 2_000
P1_MIN = 0.5


def make_cases(rng, rho, c_beam, db_spread, theta_mode, beam):
    m = np.zeros(D_DIM); m[0] = 1.0          # fixed beam axis (any fixed direction is equivalent)
    mu = np.sqrt(c_beam * D_DIM / (1 - c_beam)) if beam else 0.0
    out = {k: [] for k in ["D", "cos", "eps", "eps_direct", "dl"]}
    for _ in range(N_CASES // CHUNK):
        n = CHUNK
        D = 10 ** rng.uniform(-3, 1, n)
        if theta_mode == "spread":
            cos = rng.uniform(-1, 1, n)
            u = rng.normal(size=(n, D_DIM)); u[:, 0] = 0
            u /= np.linalg.norm(u, axis=1, keepdims=True)
            dirn = cos[:, None] * m + np.sqrt(1 - cos ** 2)[:, None] * u
        else:
            dirn = rng.normal(size=(n, D_DIM))
            dirn /= np.linalg.norm(dirn, axis=1, keepdims=True)
            cos = dirn @ m
        dx = D[:, None] * dirn
        e1 = rng.normal(size=(n, D_DIM)) / np.sqrt(D_DIM)     # word O1's vector
        e2 = e1 - dx                                          # word O2's vector, so dx = e1 - e2
        b1 = rng.normal(0, db_spread, n) if db_spread > 0 else np.zeros(n)
        b2 = np.zeros(n)
        c = rng.normal(size=(n, D_DIM))
        eps, eps_d, dls = [], [], []
        for i in range(3):
            p = mu * m + np.sqrt(rho) * c + np.sqrt(1 - rho) * rng.normal(size=(n, D_DIM))
            dl = np.einsum("nd,nd->n", p, dx) + (b1 - b2)
            eps.append(np.tanh(dl / 2))
            l1 = np.einsum("nd,nd->n", p, e1) + b1          # C1: direct two-word softmax
            l2 = np.einsum("nd,nd->n", p, e2) + b2
            mx = np.maximum(l1, l2)
            P1 = np.exp(l1 - mx) / (np.exp(l1 - mx) + np.exp(l2 - mx))
            eps_d.append(2 * P1 - 1)
            dls.append(dl)
        out["D"].append(D); out["cos"].append(cos)
        out["eps"].append(np.stack(eps, 1)); out["eps_direct"].append(np.stack(eps_d, 1))
        out["dl"].append(np.stack(dls, 1))
    return {k: np.concatenate(v) for k, v in out.items()}


def r2(X, y):
    X = np.column_stack([np.ones(len(y)), X])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    res = y - X @ beta
    return float(1 - res @ res / np.sum((y - y.mean()) ** 2))


def cubic(x):
    x = (x - x.mean()) / (x.std() + 1e-12)
    return np.column_stack([x, x ** 2, x ** 3])


def analyse(cs):
    e = cs["eps"]
    SF = np.max(np.abs(e), axis=1)
    DL = np.abs(e[:, 0] - e[:, 1]) + np.abs(e[:, 1] - e[:, 2]) + np.abs(e[:, 2] + e[:, 0])
    logD, D, ac = np.log10(cs["D"]), cs["D"], np.abs(cs["cos"])
    a = D * ac
    res = {
        "C1_max_abs_err": float(np.max(np.abs(cs["eps"] - cs["eps_direct"]))),
        "sheaf_rate": float(np.mean(SF < 1 / 6)),
        "cbd_rate": float(np.mean(DL < 2)),
    }
    bins = np.quantile(D, [0, .25, .5, .75, 1])
    res["sheaf_rate_by_D_quartile"] = [float(np.mean(SF[(D >= lo) & (D <= hi)] < 1 / 6)) for lo, hi in zip(bins[:-1], bins[1:])]
    res["cbd_rate_by_D_quartile"] = [float(np.mean(DL[(D >= lo) & (D <= hi)] < 2)) for lo, hi in zip(bins[:-1], bins[1:])]
    ceil = np.log10(np.mean(np.abs(cs["dl"]), axis=1) + 1e-12)
    for name, y in [("SF", SF), ("Delta", DL)]:
        res[name] = {
            "R2_dist_logcubic": r2(cubic(logD), y),
            "R2_dist_rawcubic": r2(cubic(D), y),
            "R2_dist_rawlinear": r2(D[:, None], y),
            "R2_dist_plus_align": r2(np.column_stack([cubic(logD), cubic(a), ac]), y),
            "R2_ceiling_dl": r2(cubic(ceil), y),
        }
    return res


def score(A, B):
    out = {}
    for t in ["SF", "Delta"]:
        rA, rB, rBa = A[t]["R2_dist_logcubic"], B[t]["R2_dist_logcubic"], B[t]["R2_dist_plus_align"]
        lost = rA - rB
        rec = rBa - rB
        out[t] = {"P1": rA >= P1_MIN, "P2": rB <= rA / 2,
                  "P3": (lost > 0 and rec >= lost / 2), "lost": lost, "recovered": rec}
    return out


def setting(rho, c_beam, db, theta, seed):
    A = analyse(make_cases(np.random.default_rng(seed), rho, c_beam, db, theta, beam=False))
    B = analyse(make_cases(np.random.default_rng(seed + 1), rho, c_beam, db, theta, beam=True))
    return {"rho": rho, "c_beam": c_beam, "db_spread": db, "theta": theta, "A_isotropic": A, "B_beam": B, "verdict": score(A, B)}


def line(r):
    v, A, B = r["verdict"], r["A_isotropic"], r["B_beam"]
    return (f"rho={r['rho']:<4} c={r['c_beam']:<3} db={r['db_spread']} theta={r['theta']:<6} | "
            f"C1err={max(A['C1_max_abs_err'], B['C1_max_abs_err']):.1e} | "
            f"rates A sheaf {A['sheaf_rate']*100:.1f}% cbd {A['cbd_rate']*100:.1f}%  B sheaf {B['sheaf_rate']*100:.1f}% cbd {B['cbd_rate']*100:.1f}% | "
            f"SF R2 A={A['SF']['R2_dist_logcubic']:.3f} B={B['SF']['R2_dist_logcubic']:.3f} B+align={B['SF']['R2_dist_plus_align']:.3f} ceil={B['SF']['R2_ceiling_dl']:.3f} "
            f"P1={v['SF']['P1']} P2={v['SF']['P2']} P3={v['SF']['P3']} | "
            f"Delta R2 A={A['Delta']['R2_dist_logcubic']:.3f} B={B['Delta']['R2_dist_logcubic']:.3f} B+align={B['Delta']['R2_dist_plus_align']:.3f} "
            f"P1={v['Delta']['P1']} P2={v['Delta']['P2']} P3={v['Delta']['P3']}")


if __name__ == "__main__":
    runs, seed = [], 100
    plan = [(0.8, 0.5, 0, "spread")]                                   # primary
    plan += [(r, 0.5, 0, "spread") for r in (0.5, 0.95)]
    plan += [(0.8, c, 0, "spread") for c in (0.2, 0.8)]
    plan += [(0.8, 0.5, 2, "spread"), (0.8, 0.5, 0, "random")]
    for i, (rho, c, db, th) in enumerate(plan):
        r = setting(rho, c, db, th, seed + 10 * i)
        runs.append(r)
        print(("PRIMARY  " if i == 0 else "sweep    ") + line(r), flush=True)
    json.dump(runs, open(sys.argv[1] if len(sys.argv) > 1 else "stage1_results.json", "w"), indent=1, default=float)
