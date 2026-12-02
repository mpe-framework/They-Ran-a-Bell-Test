"""Stage 1b: the narrow-band glass toy -- built to toy/PREREG_002.md (committed 2 Dec 2026, before this ran).

What changes from Stage 1 (stage1_glass_toy.py), and nothing else:
  * Word distance D is drawn UNIFORM inside one fixed band per run, not log-uniform on [1e-3, 10].
    Bands: [0.05, 0.10], [0.5, 0.6], [1.0, 2.0] (toy units).
  * "Distance alone"        = cubic(D)                                (raw D, the paper's form)
    "Distance + alignment"  = cubic(D) + cubic(D*|cos theta|) + |cos theta|
    The distance term is identical in both models, so gain = R2(dist+align) - R2(dist) measures
    alignment and nothing else. (The 30 Nov diagnostic used cubic(log D) inside dist+align; fixed here.)
  * New seeds: master seed 20261202. Setting k (in the order of PLAN below) uses
    seed 20261202 + 1000*k for the isotropic condition and +1 for the beam condition.

Unchanged: d = 768, N = 20,000 cases per condition per setting, the pointer model
p_i = mu*m + sqrt(rho)*c + sqrt(1-rho)*e_i, the logit identity, eps = tanh(dl/2), the sheaf test
(SF = max|eps| < 1/6) and the CbD test (Delta = |e1-e2|+|e2-e3|+|e3+e1| < 2), C1 against a direct softmax.

Choices PREREG_002 leaves open, fixed here before the first run:
  * Sweep = the full grid PREREG_002 lists: 3 bands x beam cosine {0.2,0.5,0.8} x rho {0.5,0.8,0.95}
    x db spread {0, 2} x theta mode {spread, random} = 108 settings.
  * N1, N2 and N3 are scored at the primary setting (beam cosine 0.5, rho 0.8, db 0, theta spread),
    as N1 states and as Stage 1 scored P1-P3. For every other setting the same three lines are
    computed and the count of settings where each holds is reported, not used for the verdict.
  * C1 tolerance: 1e-10 (PREREG_002). If any setting exceeds it, the script stops.

Run:  python3 stage1b_narrow_band.py [output.json]      (from inside toy/)
"""
import itertools
import json
import sys

import numpy as np

D_DIM, N_CASES, CHUNK = 768, 20_000, 2_000
MASTER_SEED = 20261202
BANDS = [(0.05, 0.10), (0.5, 0.6), (1.0, 2.0)]
C_BEAMS, RHOS, DBS, THETAS = (0.2, 0.5, 0.8), (0.5, 0.8, 0.95), (0, 2), ("spread", "random")
PRIMARY = dict(c_beam=0.5, rho=0.8, db=0, theta="spread")
C1_TOL = 1e-10
N1_GAIN, N1_BANDS, N2_MAX, N3_MARGIN = 0.20, 2, 0.05, 0.15


def make_cases(rng, band, rho, c_beam, db_spread, theta_mode, beam):
    """Same as stage1_glass_toy.make_cases except for the one D line (marked)."""
    m = np.zeros(D_DIM); m[0] = 1.0
    mu = np.sqrt(c_beam * D_DIM / (1 - c_beam)) if beam else 0.0
    out = {k: [] for k in ["D", "cos", "eps", "eps_direct", "dl"]}
    for _ in range(N_CASES // CHUNK):
        n = CHUNK
        D = rng.uniform(band[0], band[1], n)                     # <-- the only change from Stage 1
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
        e1 = rng.normal(size=(n, D_DIM)) / np.sqrt(D_DIM)
        e2 = e1 - dx
        b1 = rng.normal(0, db_spread, n) if db_spread > 0 else np.zeros(n)
        b2 = np.zeros(n)
        c = rng.normal(size=(n, D_DIM))
        eps, eps_d, dls = [], [], []
        for i in range(3):
            p = mu * m + np.sqrt(rho) * c + np.sqrt(1 - rho) * rng.normal(size=(n, D_DIM))
            dl = np.einsum("nd,nd->n", p, dx) + (b1 - b2)
            eps.append(np.tanh(dl / 2))
            l1 = np.einsum("nd,nd->n", p, e1) + b1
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
    D, ac = cs["D"], np.abs(cs["cos"])
    res = {"C1_max_abs_err": float(np.max(np.abs(cs["eps"] - cs["eps_direct"]))),
           "sheaf_rate": float(np.mean(SF < 1 / 6)), "cbd_rate": float(np.mean(DL < 2))}
    for name, y in [("SF", SF), ("Delta", DL)]:
        rd = r2(cubic(D), y)
        ra = r2(np.column_stack([cubic(D), cubic(D * ac), ac]), y)
        res[name] = {"R2_dist": rd, "R2_dist_plus_align": ra, "gain": ra - rd}
    return res


def run_setting(k, band, c_beam, rho, db, theta):
    seed = MASTER_SEED + 1000 * k
    A = analyse(make_cases(np.random.default_rng(seed), band, rho, c_beam, db, theta, beam=False))
    B = analyse(make_cases(np.random.default_rng(seed + 1), band, rho, c_beam, db, theta, beam=True))
    err = max(A["C1_max_abs_err"], B["C1_max_abs_err"])
    if err >= C1_TOL:
        sys.exit(f"C1 FAILED at setting {k}: max |eps - eps_direct| = {err:.2e}. Build is wrong; stopping.")
    return {"k": k, "seed_isotropic": seed, "seed_beam": seed + 1, "band": band, "c_beam": c_beam,
            "rho": rho, "db_spread": db, "theta": theta, "A_isotropic": A, "B_beam": B}


def verdicts(rows):
    """N1-N3 for one group of three rows (one per band, same other settings)."""
    out = {}
    for t in ("SF", "Delta"):
        gb = [r["B_beam"][t]["gain"] for r in rows]
        ga = [r["A_isotropic"][t]["gain"] for r in rows]
        out[t] = {"beam_gain": gb, "iso_gain": ga,
                  "N1": sum(g >= N1_GAIN for g in gb) >= N1_BANDS,
                  "N2": all(g <= N2_MAX for g in ga),
                  "N3": all(b - a >= N3_MARGIN for b, a in zip(gb, ga))}
    return out


def fmt(r):
    A, B = r["A_isotropic"], r["B_beam"]
    return (f"D={str(r['band']):<12} c={r['c_beam']:<3} rho={r['rho']:<4} db={r['db_spread']} th={r['theta']:<6} | "
            f"C1 {max(A['C1_max_abs_err'], B['C1_max_abs_err']):.1e} | "
            f"A sheaf {A['sheaf_rate']*100:5.1f}% cbd {A['cbd_rate']*100:5.1f}%  B sheaf {B['sheaf_rate']*100:5.1f}% cbd {B['cbd_rate']*100:5.1f}% | "
            f"SF  A {A['SF']['R2_dist']:.3f}->{A['SF']['R2_dist_plus_align']:.3f}  B {B['SF']['R2_dist']:.3f}->{B['SF']['R2_dist_plus_align']:.3f} | "
            f"Del A {A['Delta']['R2_dist']:.3f}->{A['Delta']['R2_dist_plus_align']:.3f}  B {B['Delta']['R2_dist']:.3f}->{B['Delta']['R2_dist_plus_align']:.3f}")


if __name__ == "__main__":
    grid = list(itertools.product(C_BEAMS, RHOS, DBS, THETAS))
    prim = (PRIMARY["c_beam"], PRIMARY["rho"], PRIMARY["db"], PRIMARY["theta"])
    grid.remove(prim); grid.insert(0, prim)                       # primary runs first
    rows, k = [], 0
    for c_beam, rho, db, theta in grid:
        for band in BANDS:
            r = run_setting(k, band, c_beam, rho, db, theta); k += 1
            rows.append(r)
            print(("PRIMARY " if (c_beam, rho, db, theta) == prim else "sweep   ") + fmt(r), flush=True)
    groups = [rows[i:i + 3] for i in range(0, len(rows), 3)]
    summary = {"primary": verdicts(groups[0]), "sweep_counts": {}}
    allv = [verdicts(g) for g in groups]
    for t in ("SF", "Delta"):
        summary["sweep_counts"][t] = {n: f"{sum(v[t][n] for v in allv)}/{len(allv)}" for n in ("N1", "N2", "N3")}
    print("\nVERDICT at the primary setting (beam cosine 0.5, rho 0.8, db 0, theta spread):")
    for t in ("SF", "Delta"):
        v = summary["primary"][t]
        print(f"  {t:<5} beam gain by band {[round(g, 3) for g in v['beam_gain']]}  "
              f"isotropic gain {[round(g, 3) for g in v['iso_gain']]}  N1={v['N1']} N2={v['N2']} N3={v['N3']}")
    print("Settings (of 36) where each line holds:", summary["sweep_counts"])
    json.dump({"rows": rows, "summary": summary}, open(sys.argv[1] if len(sys.argv) > 1 else "stage1b_results.json", "w"),
              indent=1, default=float)
