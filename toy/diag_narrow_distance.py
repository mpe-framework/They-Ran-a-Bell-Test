"""Diagnostic (NOT pre-registered; added 30 Nov 2026 after Stage 1 ran).
Stage 1 swept D over four decades, as the spec asked. Real noun pairs sit in a narrow band of
distances. Question: with D confined to a narrow band, does distance stay a strong predictor
(isotropic) and does alignment then matter inside the beam?"""
import numpy as np, stage1_glass_toy as t

def cases_band(rng, lo, hi, beam, rho=0.8, c_beam=0.5):
    class Proxy:                                    # swaps only the D draw in make_cases
        def __getattr__(self, k): return getattr(rng, k)
        def uniform(self, a, b=None, size=None):
            if (a, b) == (-3, 1):
                return np.log10(rng.uniform(lo, hi, size))
            return rng.uniform(a, b, size)
    return t.make_cases(Proxy(), rho, c_beam, 0, "spread", beam)

for lo, hi in [(1.0, 2.0), (0.05, 0.10), (0.5, 0.6)]:
    A = t.analyse(cases_band(np.random.default_rng(7), lo, hi, False))
    B = t.analyse(cases_band(np.random.default_rng(8), lo, hi, True))
    print(f"D in [{lo},{hi}]  A: sheaf {A['sheaf_rate']*100:.1f}% cbd {A['cbd_rate']*100:.1f}% "
          f"R2(SF|dist)={A['SF']['R2_dist_rawcubic']:.3f}  |  B: sheaf {B['sheaf_rate']*100:.1f}% cbd {B['cbd_rate']*100:.1f}% "
          f"R2(SF|dist)={B['SF']['R2_dist_rawcubic']:.3f} R2(SF|dist+align)={B['SF']['R2_dist_plus_align']:.3f} "
          f"R2(Delta|dist)={B['Delta']['R2_dist_rawcubic']:.3f} R2(Delta|dist+align)={B['Delta']['R2_dist_plus_align']:.3f}")
