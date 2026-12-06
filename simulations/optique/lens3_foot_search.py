"""Pied collecteur pour LED de position au format P2720 : maximise le pire point de grille (cd par lm/LED)."""
import json
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

import analyse as A
import design_space as DS
import lens3 as L
import lens3_opt as O
from tracer import trace

HERE = Path(__file__).parent
KEYS = ("ps_y", "ps_r", "ps_k", "ps_zc", "zb", "ps_sigma")
BASE = json.loads((HERE.parents[1] / "hardware" / "boitier" / "lens_v3" / "lens_v3_params.json").read_text())


def evaluate(p, n=15000, seed=4, amber=False):
    rng = np.random.default_rng(seed)
    sc = L.scene_v3b(p)
    cfg = dict(max_iter=800, surf_sigma_deg=p["ps_sigma"], frost_zmax=p["zsep"])
    r = DS.to_rays(trace(*sc, *L.emit_pos_p2720(n, rng), cfg, rng))
    m = A.imap(r, A.unit_weights(r))
    pw, pts = O.grid_eval(m)
    out = dict(P_worst=pw, P_I0=pts[(0, 0)], P_peak=float(m[:, np.abs(A.VC) <= 75].max()), P_peak_grid=max(pts.values()))
    if amber:
        a = DS.to_rays(trace(*sc, *L.emit_amber(n, rng), cfg, rng))
        out["G"], _ = O.grid_eval(A.imap(a, A.unit_weights(a)))
    return out


def main():
    base = dict(L.DEFAULT, **BASE["amber"], rib=True, v3=True, zsep=BASE["zsep"], gap=BASE["gap"], rib_y=3.9,
                ps_y=1.6, ps_r=1.2, ps_k=-2.0, ps_zc=-2.5, zb=-3.4, ps_sigma=8.0)
    hist = []

    def f(v):
        p = dict(base, **dict(zip(KEYS, v)))
        if not (0.9 <= p["ps_y"] <= 3.0 and 0.4 <= p["ps_r"] <= 6 and -6 < p["ps_k"] < 1 and -3.6 <= p["zb"] <= -2.0
                and 0 <= p["ps_sigma"] <= 40):
            return 0.0
        try:
            r = evaluate(p)
        except Exception as e:
            print("échec", e)
            return 0.0
        ratio = r["P_peak"] / max(r["P_worst"], 1e-6)
        score = r["P_worst"] - 0.15 * max(0.0, ratio - 3.0)
        hist.append(dict(p={k: p[k] for k in KEYS}, r=r))
        print(f"Pw {r['P_worst']:.3f} I0 {r['P_I0']:.3f} pic {r['P_peak']:.2f} ratio {ratio:.1f}  " + " ".join(f"{k} {p[k]:.2f}" for k in KEYS), flush=True)
        return -score

    x0 = [base[k] for k in KEYS]
    steps = np.array([0.4, 0.5, 1.0, 0.4, 0.4, 10.0])
    sim = np.array([x0] + [x0 + np.eye(len(x0))[i] * steps[i] for i in range(len(x0))])
    minimize(f, x0, method="Nelder-Mead", options=dict(maxfev=55, initial_simplex=sim))
    best = max(hist, key=lambda h: h["r"]["P_worst"] - 0.15 * max(0, h["r"]["P_peak"] / max(h["r"]["P_worst"], 1e-6) - 3.0))
    bp = dict(base, **best["p"])
    best["r_amber"] = evaluate(bp, n=20000, amber=True)
    (HERE / "lens3_foot.json").write_text(json.dumps(dict(best=best, hist=hist), indent=1, default=float))
    print("MEILLEUR", best)


if __name__ == "__main__":
    main()
