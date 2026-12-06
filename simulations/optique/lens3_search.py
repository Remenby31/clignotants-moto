"""Recherche locale (Nelder-Mead, graine fixe) des coussins asphériques ambre. Usage : python lens3_search.py [ZA]"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

import lens3 as L
import lens3_opt as O

HERE = Path(__file__).parent
KEYS = ("yv", "rx", "rz", "kx", "kz", "zc", "pz")


def run(za=1.5, zsep=-1.95, start=None, n=15000, maxfev=70, tag="ambre"):
    L.ZA = za
    orig = L.lens_mesh
    L.lens_mesh = lambda q: L.lens_mesh_asph(q)
    base = dict(L.DEFAULT, zsep=zsep, rib=False, rx=1.6, rz=2.0, kx=-2.2, kz=-2.2, yv=1.6, zc=za, pz=0.0)
    if start:
        base.update(start)
    hist = []

    def f(v):
        p = dict(base, **dict(zip(KEYS, v)))
        if not (0.9 <= p["yv"] <= 3.2 and 0.8 <= p["rx"] <= 6 and 0.8 <= p["rz"] <= 6 and -6 < p["kx"] < 0 and -6 < p["kz"] < 0):
            return 0.0
        try:
            r = O.evaluate(p, n_a=n, pos=False, rng=np.random.default_rng(5))
        except Exception:
            return 0.0
        score = r["G"] - 20 * max(0.0, r["ripple"] - 0.15)
        hist.append(dict(p={k: p[k] for k in KEYS}, r=r))
        print(f"G {r['G']:.2f} I0 {r['I0']:.2f} ondul {r['ripple']:.0%}  " + " ".join(f"{k} {p[k]:.2f}" for k in KEYS), flush=True)
        return -score

    x0 = [base[k] for k in KEYS]
    steps = np.array([0.3, 0.3, 0.4, 0.6, 0.6, 0.3, 0.15])
    sim = np.array([x0] + [x0 + np.eye(len(x0))[i] * steps[i] for i in range(len(x0))])
    res = minimize(f, x0, method="Nelder-Mead", options=dict(maxfev=maxfev, initial_simplex=sim, xatol=0.02, fatol=0.02))
    L.lens_mesh = orig
    best = max(hist, key=lambda h: h["r"]["G"] - 20 * max(0, h["r"]["ripple"] - 0.15))
    out = HERE / f"lens3_search_{tag}_za{za:g}.json"
    out.write_text(json.dumps(dict(best=best, hist=hist), indent=1, default=float))
    print("MEILLEUR", best)
    return best


if __name__ == "__main__":
    run(za=float(sys.argv[1]) if len(sys.argv) > 1 else 1.5)
