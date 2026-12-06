"""Lance toutes les configurations optiques et met les rayons sortis en cache (simulations/optique/cache/*.npz).

Usage : ../../.venv/bin/python run_sims.py [--fast] [nom_config ...]
Une simulation par configuration ; la teinte fumée T et les flux LED sont appliqués après coup (analyse.py).
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

from geom import AMBER, POSL, build_scene
from tracer import emit, trace

HERE = Path(__file__).parent
CACHE = HERE / "cache"
XC = AMBER[:, 0]


def configs():
    c = {"clair": dict(label="lentille claire polie (sans diffuseur)")}
    for g in (0.0, 0.6, 0.85):
        for musr, tag in ((0.3, "leger"), (1.0, "fort")):
            c[f"vol_g{g:g}_{tag}"] = dict(label=f"diffuseur volume g={g:g}, μs'={musr:g}/mm ({tag})",
                                          mus=musr / (1 - g), g=g)
    c["surf_s10"] = dict(label="face intérieure dépolie σ=10° (diffuseur de surface)", surf_sigma_deg=10.0)
    c["clair_pcbblanc"] = dict(label="lentille claire + vernis carte blanc (ρ 0,8)", rho_pcb=0.8)
    c["fresnelZ"] = dict(label="claire + Fresnel cylindrique idéal (fz 2,5 mm) sur face intérieure",
                         ideal=dict(fz=2.5, z0=1.5))
    c["fresnelZX_blanc"] = dict(label="claire + lentilles idéales Z (2,5) et X (3 mm) par LED + carte blanche",
                                ideal=dict(fz=2.5, z0=1.5, fx=3.0, xc=XC), rho_pcb=0.8)
    c["fresnelZX_blanc_s5"] = dict(label="idem + face intérieure légèrement dépolie σ=5°",
                                   ideal=dict(fz=2.5, z0=1.5, fx=3.0, xc=XC), rho_pcb=0.8, surf_sigma_deg=5.0)
    c["fresnelZX_2zones"] = dict(label="2 zones : Fresnel idéal Z+X pour Z > -0,6 (ambre) ; bande basse Z < -0,6 dépolie σ=25° (position) + carte blanche",
                                 ideal=dict(fz=2.5, z0=1.5, fx=3.0, xc=XC, zmin=-0.6), rho_pcb=0.8, surf_sigma_deg=25.0, frost_zmax=-0.6)
    c["vol_g0.6_fort_peigneSLA"] = dict(label="diffuseur g=0,6 fort + peigne SLA translucide (diaphonie)",
                                        mus=1.0 / 0.4, g=0.6, rho_comb=0.82, tau_comb=0.30)
    c["clair_peigneSLA"] = dict(label="lentille claire + peigne SLA translucide (diaphonie)", rho_comb=0.82, tau_comb=0.30)
    c["clair_combSTL"] = dict(label="lentille claire, peigne = comb.stl v2.1 tel quel (défauts CAO)", comb_source="stl")
    c["vol_g0.6_fort_combSTL"] = dict(label="diffuseur g=0,6 fort, peigne = comb.stl v2.1 tel quel", mus=1.0 / 0.4, g=0.6,
                                      comb_source="stl")
    return c


def run(name, cfg, n_amb, n_pos, scene, rng):
    out = {}
    t0 = time.time()
    for grp, centers, n in (("amb", AMBER, n_amb), ("pos", POSL, n_pos)):
        pos, d, src = emit(centers, n, rng)
        tc = {k: v for k, v in cfg.items() if k not in ("label", "comb_source")}
        tc.setdefault("max_iter", 1500)
        r = trace(*scene, pos, d, src, tc, rng)
        for k in ("dir", "exitp", "path", "layer"):
            out[f"{grp}_{k}"] = r[k].astype(np.float16)
        out[f"{grp}_src"] = r["src"].astype(np.int8)
        out[f"{grp}_nper"] = r["n_per"]
        out[f"{grp}_stats"] = json.dumps({k: int(v) for k, v in r["stats"].items()})
    dt = time.time() - t0
    out["label"] = cfg["label"]
    out["runtime_s"] = dt
    CACHE.mkdir(exist_ok=True)
    np.savez_compressed(CACHE / f"{name}.npz", **out)
    esc = len(out["amb_src"]) / out["amb_nper"].sum()
    print(f"{name:26s} {dt:6.1f} s  sortie ambre {esc:.3f}  {out['amb_stats']}", flush=True)


if __name__ == "__main__":
    fast = "--fast" in sys.argv
    names = [a for a in sys.argv[1:] if not a.startswith("--")]
    n_amb, n_pos = (8000, 8000) if fast else (150000, 60000)
    scenes = {}
    rng = np.random.default_rng(20261205)
    for name, cfg in configs().items():
        if names and name not in names:
            continue
        src = cfg.get("comb_source", "design")
        if src not in scenes:
            scenes[src] = build_scene(src)
        run(name, cfg, n_amb, n_pos, scenes[src], rng)
