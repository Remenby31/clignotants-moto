"""Variante ARRIÈRE de la lentille v3 : coussins ambre pour Z ≥ 0, bande rouge haute (Z ≤ −0,7), nervure droite.
Recherche : une seule PWM valable pour tout le groupe rouge (faible → ≥ 4,8 cd au pire point ; fort → ≤ 17 cd partout)."""
import json
from pathlib import Path

import numpy as np
import trimesh
from scipy.optimize import minimize

import analyse as A
import design_space as DS
import lens3 as L
import lens3_opt as O
from tracer import trace

HERE = Path(__file__).parent
LV3 = HERE.parents[1] / "hardware" / "boitier" / "lens_v3"
FRONT = json.loads((LV3 / "lens_v3_params.json").read_text())
RED_MIN = 71 * 0.15 * 0.88      # KR DMLS31.23-5K8L à 85 mA, groupe 5K, pièce réelle (lm)
RED_MAX = 180 * 0.15            # groupe 8L, sans déclassement (lm)
KEYS = ("ps_y", "ps_r", "ps_k", "ps_zc", "ps_t", "ps_sigma")


def params(**kw):
    p = dict(L.DEFAULT, **FRONT["amber"], rib=True, v3=True, zsep=0.0, gap=0.7, rib_y=3.9,
             ps_y=2.0, ps_r=50.0, ps_k=0.0, ps_zc=-1.3, ps_t=0.0, ps_sigma=30.0)
    p.update(kw)
    return p


def evaluate(p, n=15000, seed=4, amber=False, lens=None, rib=None):
    rng = np.random.default_rng(seed)
    sc = L.scene_v3b(p, lens=lens if lens is not None else L.lens_mesh_rear3(p), rib=rib if rib is not None else L.rib_mesh_rear3(p))
    cfg = dict(max_iter=1000, surf_sigma_deg=p["ps_sigma"], frost_zmax=p["zsep"])
    r = DS.to_rays(trace(*sc, *L.emit_pos_p2720(n, rng), cfg, rng))
    m = A.imap(r, A.unit_weights(r))
    pw, pts = O.grid_eval(m)
    peak = float(m[:, np.abs(A.VC) <= 75].max())
    out = dict(P_worst=pw, P_I0=pts[(0, 0)], P_peak=peak, P_peak_grid=max(pts.values()),
               pwm_min=4.8 / (pw * RED_MIN), pwm_max=17 / (peak * RED_MAX))
    if amber:
        a = DS.to_rays(trace(*sc, *L.emit_amber(n, rng), cfg, rng))
        out["G"], _ = O.grid_eval(A.imap(a, A.unit_weights(a)))
    return out


def main():
    hist = []

    def f(v):
        p = params(**dict(zip(KEYS, v)))
        if not (1.0 <= p["ps_y"] <= 3.6 and 0.4 <= p["ps_r"] <= 200 and -6 < p["ps_k"] < 2 and -0.6 <= p["ps_t"] <= 0.6
                and 0 <= p["ps_sigma"] <= 45):
            return 0.0
        try:
            r = evaluate(p)
        except Exception as e:
            print("échec", e)
            return 0.0
        score = min(r["pwm_max"], 1.0) / r["pwm_min"]
        hist.append(dict(p={k: p[k] for k in KEYS}, r=r))
        print(f"Pw {r['P_worst']:.3f} pic {r['P_peak']:.3f} PWM {r['pwm_min']:.0%}..{r['pwm_max']:.0%}  " + " ".join(f"{k} {p[k]:.2f}" for k in KEYS), flush=True)
        return -score

    x0 = [params()[k] for k in KEYS]
    steps = np.array([0.4, 40.0, 1.0, 0.4, 0.2, 10.0])
    sim = np.array([x0] + [x0 + np.eye(len(x0))[i] * steps[i] for i in range(len(x0))])
    minimize(f, x0, method="Nelder-Mead", options=dict(maxfev=50, initial_simplex=sim))
    best = max(hist, key=lambda h: min(h["r"]["pwm_max"], 1) / h["r"]["pwm_min"])
    best["r_check"] = evaluate(params(**best["p"]), n=40000, seed=9, amber=True)
    (HERE / "lens3_rear.json").write_text(json.dumps(dict(best=best, hist=hist), indent=1, default=float))
    print("MEILLEUR", best)


if __name__ == "__main__":
    main()
