"""Recherche de la bande « position » (zsep fixé) : maximise le pire point de grille, crête ≤ 4 × pire point."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

import lens3 as L
import lens3_opt as O

HERE = Path(__file__).parent
KEYS = ("ps_y", "ps_r", "ps_k", "ps_zc", "ps_sigma")


def main(zsep=-0.9, gap=0.5):
    b = json.loads((HERE / "lens3_search_ambre_za1.5.json").read_text())["best"]["p"]
    base = dict(L.DEFAULT, **b, rib=True, v3=True, zsep=zsep, gap=gap, rib_y=3.9, ps_y=2.4, ps_r=0.9, ps_k=-2.0, ps_zc=-2.3, ps_sigma=10.0)
    hist = []

    def f(v):
        p = dict(base, **dict(zip(KEYS, v)))
        if not (2.2 <= p["ps_y"] <= 3.6 and 0.3 <= p["ps_r"] <= 5 and -5 < p["ps_k"] < 1 and 0 <= p["ps_sigma"] <= 40):
            return 0.0
        try:
            r = O.evaluate(p, n_a=3000, n_p=20000, rng=np.random.default_rng(4))
        except Exception:
            return 0.0
        ratio = max(r["P_peak_grid"], 0.7 * r["P_peak"]) / max(r["P_worst"], 1e-6)
        score = r["P_worst"] - 0.1 * max(0.0, ratio - 3.5)
        hist.append(dict(p={k: p[k] for k in KEYS}, r=r))
        print(f"Pw {r['P_worst']:.3f} I0 {r['P_I0']:.3f} pic {r['P_peak']:.2f} grille {r['P_peak_grid']:.2f}  " + " ".join(f"{k} {p[k]:.2f}" for k in KEYS), flush=True)
        return -score

    x0 = [base[k] for k in KEYS]
    steps = np.array([0.3, 0.4, 0.8, 0.4, 8.0])
    sim = np.array([x0] + [x0 + np.eye(len(x0))[i] * steps[i] for i in range(len(x0))])
    minimize(f, x0, method="Nelder-Mead", options=dict(maxfev=45, initial_simplex=sim))
    best = max(hist, key=lambda h: h["r"]["P_worst"] - 0.1 * max(0, max(h["r"]["P_peak_grid"], 0.7 * h["r"]["P_peak"]) / max(h["r"]["P_worst"], 1e-6) - 3.5))
    (HERE / f"lens3_pos_zsep{zsep:g}.json").write_text(json.dumps(dict(best=best, hist=hist), indent=1, default=float))
    print("MEILLEUR", best)


if __name__ == "__main__":
    main(float(sys.argv[1]) if len(sys.argv) > 1 else -0.9)
