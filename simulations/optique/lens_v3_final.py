"""Valeurs finales firmware (lentilles v3 avant et arrière réelles, LED de position P2720 en 3 paires, 85 mA crête)."""
import json
from pathlib import Path

import numpy as np
import trimesh

import analyse as A
import design_space as DS
import lens3 as L
import lens3_opt as O
import options as OP
import photometry as ph
from tracer import trace

HERE = Path(__file__).parent
LV3 = HERE.parents[1] / "hardware" / "boitier" / "lens_v3"
I = 85.0
DER = 0.88
AMB_MIN = OP.p2720_flux(I, "min_chaud") * DER
AMB_MAX = 118.0 * np.interp(99.5, OP.P_I, OP.P_REL)                      # 8KF, 99,5 mA, froid
WHITE_MIN = 212 * 0.16 * DER                                              # KW DMLS31.SG 6MF, 85 mA (courbe fiche)
WHITE_MAX = 334 * 0.185                                                   # 5NF, 99,5 mA
RED = {"5L7L (C50094142)": (112 * 0.15 * DER, 159 * 0.15 * 99.5 / 85), "5K8L (C2899701)": (71 * 0.15 * DER, 180 * 0.15 * 99.5 / 85)}


def run(lens, rib, mode, n=120000, seed=5):
    P = json.loads((LV3 / ("lens_v3_params.json" if mode == "avant" else "lens_v3_rear_params.json")).read_text())
    p = dict(L.DEFAULT, zsep=P["zsep"], gap=P["gap"])
    sc = L.scene_v3b(p, lens=trimesh.load(LV3 / lens), rib=trimesh.load(LV3 / rib))
    cfg = dict(max_iter=1500, surf_sigma_deg=P["position"]["ps_sigma"], frost_zmax=P["zsep"])
    rng = np.random.default_rng(seed)
    a = DS.to_rays(trace(*sc, *L.emit_amber(n, rng), cfg, rng))
    r = DS.to_rays(trace(*sc, *L.emit_pos_p2720(n, rng), cfg, rng))
    ma, mp = A.imap(a, A.unit_weights(a)), A.imap(r, A.unit_weights(r))
    return ma, mp


def worst(m, imin):
    return min(float(A.at(m, H, V)) / (imin * pct / 100) for (V, H), pct in ph.GRID.items())


def fieldmin(m):
    hs, vs = (A.HC >= -20) & (A.HC <= 80), (A.VC >= -15) & (A.VC <= 15)
    return float(m[np.ix_(hs, vs)].min())


def peak(m):
    return float(m[:, np.abs(A.VC) <= 75].max())


def main():
    out = {}
    ma, mp = run("lens_v3.stl", "rib_v3.stl", "avant")
    wa = worst(ma, 90) * AMB_MIN
    out["avant"] = dict(amber_pwm=1.2 / wa, amber_worst100=wa, amber_peak_max=peak(ma) * AMB_MAX,
                        white_pwm_min=4.8 / (worst(mp, 1) * WHITE_MIN), white_pwm_max=140 / (peak(mp) * WHITE_MAX),
                        white_field_min_at_pwm=None, P_worst=worst(mp, 1), P_peak=peak(mp))
    ma2, mp2 = run("lens_v3_rear.stl", "rib_v3_rear.stl", "arriere")
    wr = worst(ma2, 50) * AMB_MIN
    out["arriere"] = dict(amber_pwm=1.2 / wr, amber_worst100=wr, amber_peak_max=peak(ma2) * AMB_MAX, P_worst=worst(mp2, 1), P_peak=peak(mp2),
                          P_peak_grid=max(float(A.at(mp2, H, V)) for (V, H) in ph.GRID), field_unit=fieldmin(mp2))
    for k, (lo, hi) in RED.items():
        out["arriere"][k] = dict(pwm_min_1p2=4.8 / (worst(mp2, 1) * lo), pwm_min_1p0=4.0 / (worst(mp2, 1) * lo),
                                 pwm_max=17 / (peak(mp2) * hi))
    (HERE / "lens_v3_final.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
