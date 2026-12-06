"""Optimisation de la lentille v3 (balayage grossier des paramètres, modèle lens3.py).

Usage : ../../.venv/bin/python lens3_opt.py → lens3_opt.json (meilleurs paramètres + historique)
"""
import itertools
import json
import sys
import time
from pathlib import Path

import numpy as np

import analyse as A
import design_space as DS
import lens3 as L
import photometry as ph
from tracer import trace

HERE = Path(__file__).parent


def grid_eval(m):
    """Pire rapport sur la grille A3-I (cd par lm/LED, ramené à l'axe) et valeurs utiles."""
    pts = {(V, H): float(A.at(m, H, V)) for (V, H) in ph.GRID}
    worst = min(pts[k] / (pct / 100) for k, pct in ph.GRID.items())
    return worst, pts


def evaluate(p, n_a=12000, n_p=12000, rng=None, pos=True):
    rng = rng or np.random.default_rng(1)
    sc = L.scene(p)
    cfg = dict(max_iter=600, surf_sigma_deg=p["ps_sigma"], frost_zmax=p["zsep"])
    a = DS.to_rays(trace(*sc, *L.emit_amber(n_a, rng), cfg, rng))
    ma = A.imap(a, A.unit_weights(a))
    worst, pts = grid_eval(ma)
    out = dict(G=worst, I0=pts[(0, 0)], ripple=DS.dots(A.lum_map(a, A.unit_weights(a)), 3.9)["dot"], amb_peak=float(ma.max()))
    if pos:
        r = DS.to_rays(trace(*sc, *L.emit_pos(n_p, rng), cfg, rng))
        mp = A.imap(r, A.unit_weights(r))
        pw, _ = grid_eval(mp)
        out.update(P_worst=pw, P_I0=float(A.at(mp, 0, 0)), P_peak=float(mp.max()),
                   P_peak_grid=max(float(A.at(mp, H, V)) for (V, H) in ph.GRID))
    return out


def main():
    hist = []
    t0 = time.time()
    base = dict(L.DEFAULT)
    # 1) coussins ambre (sans la partie position)
    best = None
    for yv, rx, rz, zc in itertools.product((1.6, 2.2, 2.8), (2.0, 3.0, 4.5), (2.0, 3.0, 4.5), (1.0, 1.5)):
        p = dict(base, yv=yv, rx=rx, rz=rz, zc=zc)
        try:
            r = evaluate(p, pos=False)
        except Exception as e:     # booléen raté
            print("échec", p, e)
            continue
        hist.append(dict(p=p, r=r))
        print(f"{time.time() - t0:5.0f}s yv {yv} rx {rx} rz {rz} zc {zc} → G {r['G']:.2f} I0 {r['I0']:.2f} ondul {r['ripple']:.0%}", flush=True)
        if r["ripple"] <= 0.15 and (best is None or r["G"] > best[1]["G"]):
            best = (p, r)
    print("meilleur coussin", best)
    (HERE / "lens3_opt.json").write_text(json.dumps(dict(best=best, hist=hist), indent=1))


if __name__ == "__main__":
    main()
