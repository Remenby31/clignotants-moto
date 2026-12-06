"""Vérification de la lentille v3 réelle (hardware/boitier/lens_v3/lens_v3.stl, build123d) dans la scène CAO v3 + nervure du peigne.

Usage : ../../.venv/bin/python lens_v3_verif.py → lens_v3_results.json, fig_v3_perles.png, fig_v3_grilles.png
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh
from scipy import ndimage

import analyse as A
import design_space as DS
import lens3 as L
import options as OP
import photometry as ph
from geom import LENS, COMB, BLACK, PCB, LEDPKG, _box, capsule_dist
from tracer import trace

HERE = Path(__file__).parent
LV3 = HERE.parents[1] / "hardware" / "boitier" / "lens_v3"
PRM = json.loads((LV3 / "lens_v3_params.json").read_text())
DERATE = 0.88          # pièce réelle : forme/polissage des coussins (−8 %), absorption résine claire (−2 à −4 %) — estimé
I_LED = 85.0           # mA crête (R3 = 221 Ω : ~85 mA nominal, ≤ 99,5 mA au pire ; une seule Rext pour les 16 sorties du STP16)
# position (fiches LCSC) : LW G6SP-EAFA 7,1-14 cd @140 mA ; LS G6SP.01-5D7E 14,3-28,5 lm @140 mA ; ×0,72 / ×0,70 à 94 mA
WHITE = (np.pi * 7.1 * 0.72 * 85 / 94, np.pi * 14.0 * 0.72 * 85 / 94)
RED = (14.3 * 0.70 * 85 / 94, 28.5 * 0.70 * 85 / 94)


def scene():
    parts, mats = [], []

    def add(m, k):
        parts.append(m)
        mats.append(np.full(len(m.faces), k, np.int8))

    add(trimesh.load(LV3 / "lens_v3.stl"), LENS)
    add(trimesh.load(L.CADV3 / "comb.stl"), COMB)
    add(trimesh.load(LV3 / "rib_v3.stl"), COMB)
    add(trimesh.load(L.CADV3 / "body.stl"), BLACK)
    add(trimesh.load(L.CADV3 / "cover.stl"), BLACK)
    add(_box(3.0, 54.5, -1.0, 0.0, -4.2, 4.2), PCB)
    for x in L.XA:
        add(_box(x - 1.0, x + 1.0, 0.0, 0.6, L.ZA - 1.375, L.ZA + 1.375), LEDPKG)
    for x in L.XP:
        add(_box(x - 1.6, x + 1.6, 0.0, 2.1, L.ZP - 1.75, L.ZP + 1.75), LEDPKG)
    sc = trimesh.util.concatenate(parts)
    mat = np.concatenate(mats)
    outer = (mat == LENS) & (np.abs(capsule_dist(sc.triangles_center) - 5.5) < 0.12)
    return sc, mat, outer


def gridvals(m, flux):
    return {(V, H): float(A.at(m, H, V)) * flux for (V, H) in ph.GRID}


def check(m, flux, imin, imax, floor, Vlim=75):
    g = gridvals(m, flux)
    worst = min(g[k] / (imin * pct / 100) for k, pct in ph.GRID.items())
    hs = (A.HC >= -20) & (A.HC <= 80)
    vs = (A.VC >= -15) & (A.VC <= 15)
    fmin = float((m * flux)[np.ix_(hs, vs)].min())
    vall = np.abs(A.VC) <= Vlim
    peak = float((m * flux)[:, vall].max())
    peak_grid = max(g.values())
    return dict(I0=g[(0, 0)], worst=worst, field_min=fmin, peak=peak, peak_grid=peak_grid,
                ok=worst >= 1 and fmin >= floor and peak <= imax, grid=g)


def main():
    rng = np.random.default_rng(2026)
    sc = scene()
    cfg = dict(max_iter=1500, surf_sigma_deg=PRM["position"]["ps_sigma"], frost_zmax=PRM["zsep"])
    a = DS.to_rays(trace(*sc, *L.emit_amber(150000, rng), cfg, rng))
    p = DS.to_rays(trace(*sc, *L.emit_pos(150000, rng), cfg, rng))
    ma, mp = A.imap(a, A.unit_weights(a)), A.imap(p, A.unit_weights(p))
    res = {}
    # ---------------- ambre
    phi_min = OP.p2720_flux(I_LED, "min_chaud") * DERATE
    phi_typ = OP.p2720_flux(I_LED, "typ") * DERATE
    phi_max = 118.0 * np.interp(I_LED, OP.P_I, OP.P_REL) * DERATE      # groupe 8KF, froid
    fr100 = check(ma, phi_min, 90, 1000, 0.3)
    pwm_front = min(1.0, 1.2 / fr100["worst"])
    res["avant"] = dict(phi_min=phi_min, phi_typ=phi_typ, a100_min_chaud=fr100, a100_typ=check(ma, phi_typ, 90, 1000, 0.3),
                        pwm=pwm_front, a_pwm_min_chaud=check(ma, phi_min * pwm_front, 90, 1000, 0.3),
                        peak_max_groupe=float(ma[:, np.abs(A.VC) <= 75].max() * phi_max))
    # fumée : T le plus sombre qui passe encore la grille à 100 % (LED min chaudes) — dans la masse
    lo, hi = 0.05, 1.0
    for _ in range(14):
        mid = 0.5 * (lo + hi)
        ok = check(A.imap(a, A.unit_weights(a, mid)), phi_min, 90, 1000, 0.0)["worst"] >= 1
        lo, hi = (lo, mid) if ok else (mid, hi)
    res["avant"]["T_min_100"] = hi
    lo, hi = 0.05, 1.0
    for _ in range(14):
        mid = 0.5 * (lo + hi)
        ok = check(A.imap(a, A.unit_weights(a, mid, "surface")), phi_min, 90, 1000, 0.0)["worst"] >= 1
        lo, hi = (lo, mid) if ok else (mid, hi)
    res["avant"]["T_min_100_surface"] = hi
    rr50 = check(ma, phi_min * 0.5, 50, 500, 0.3)
    res["arriere"] = dict(pwm50_min_chaud=rr50, pwm_needed=min(1.0, 1.2 / check(ma, phi_min, 50, 500, 0.3)["worst"]))
    # ---------------- position
    w = check(mp, 1.0, 4, 140, 0.05)
    r = check(mp, 1.0, 4, 17, 0.05)
    res["pos_unit"] = dict(worst_cd_per_lm=min(w["grid"][k] / (pct / 100) for k, pct in ph.GRID.items()),
                           I0=w["I0"], peak=w["peak"], peak_grid=w["peak_grid"], field_min=w["field_min"])
    pw = res["pos_unit"]["worst_cd_per_lm"]
    res["blanc"] = dict(pwm_min=4 * 1.2 / (pw * WHITE[0]), pwm_max=140 / (w["peak"] * WHITE[1]))
    res["rouge"] = dict(pwm_min_groupe_faible=4 * 1.2 / (pw * RED[0]), pwm_min_groupe_fort=4 * 1.2 / (pw * RED[1]),
                        pwm_max_grille_groupe_fort=17 / (w["peak_grid"] * RED[1]), pwm_max_partout_groupe_fort=17 / (w["peak"] * RED[1]),
                        pwm_max_partout_groupe_faible=17 / (w["peak"] * RED[0]),
                        ratio_pic_pire=w["peak"] / pw, ratio_pic_grille_pire=w["peak_grid"] / pw)
    lk = A.rear_leak(p, A.unit_weights(p) * WHITE[1] * 0.6)
    res["blanc_arriere_pwm60_groupe_fort"] = lk
    # ---------------- aspect (perles)
    La = A.lum_map(a, A.unit_weights(a)) * phi_typ
    res["perles"] = DS.dots(La, 3.9)
    res["perles"]["L_moy_kcd"] = float(La[La > 0.05 * La.max()].mean() / 1e3)
    (HERE / "lens_v3_results.json").write_text(json.dumps(A._clean(res), indent=1, default=float))
    figs(a, ma, mp, res, phi_min, phi_typ, pwm_front)
    s = res
    print(json.dumps(A._clean({k: v for k, v in s.items() if k not in ("avant", "arriere")}), indent=1, default=float)[:3000]); print("arriere", {k: (round(v["worst"], 2), round(v["I0"], 1)) if isinstance(v, dict) else round(v, 2) for k, v in s["arriere"].items()})
    print("avant :", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in s["avant"].items() if not isinstance(v, dict)},
          "worst100", round(s["avant"]["a100_min_chaud"]["worst"], 3), "I0", round(s["avant"]["a100_min_chaud"]["I0"], 1),
          "champ", round(s["avant"]["a100_min_chaud"]["field_min"], 2))


def figs(a, ma, mp, res, phi_min, phi_typ, pwm_front):
    # perles : vue de face et à 20°
    import aspect as AS
    A.ZB = np.arange(-2.5, 2.5001, 0.25)
    fig, axs = plt.subplots(3, 1, figsize=(12, 5.4))
    for ax, (t, H, V) in zip(axs, (("face", 0, 0), ("20° vers l'extérieur", 20, 0), ("10° vers le haut", 0, 10))):
        Lv = ndimage.gaussian_filter(AS.lum_view(a, H, V) * phi_typ, 2) / 1e3
        im = ax.imshow(Lv.T, origin="lower", extent=(A.XB[0], A.XB[-1], A.ZB[0], A.ZB[-1]), cmap="inferno", aspect="equal",
                       vmin=0, vmax=np.percentile(Lv, 99.7))
        ax.set_ylim(-2.1, 2.1)
        ax.set_title(f"vue {t}", fontsize=8, loc="left")
        plt.colorbar(im, ax=ax, fraction=0.02, pad=0.01, label="kcd/m²")
    pr = res["perles"]
    fig.suptitle(f"Lentille v3 allumée (12 P2720 typ. à 94 mA, sans fumée) — ondulation au pas des LED ±{pr['dot']:.0%}, "
                 f"bande éclairée {pr['fill']:.0%}", fontsize=9)
    fig.tight_layout()
    fig.savefig(HERE / "fig_v3_perles.png", dpi=150)
    plt.close(fig)
    # grilles
    pw_w = float(np.clip(np.ceil(100 * res["blanc"]["pwm_min"]) / 100, 0, 1))
    pw_r = float(np.clip(np.ceil(100 * res["rouge"]["pwm_min_groupe_faible"]) / 100, 0, 1))
    cases = [(f"avant ambre cat. 11 — PWM {pwm_front:.0%}, LED 7JF chaudes", check(ma, phi_min * pwm_front, 90, 1000, 0.3), 90),
             ("arrière ambre cat. 12 — PWM 50 %, LED 7JF chaudes", check(ma, phi_min * 0.5, 50, 500, 0.3), 50),
             (f"blanc avant — PWM {pw_w:.0%}, groupe faible", check(mp, WHITE[0] * pw_w, 4, 140, 0.05), 4),
             (f"rouge arrière — PWM {pw_r:.0%}, groupe faible", check(mp, RED[0] * pw_r, 4, 17, 0.05), 4),
             ("rouge arrière — PWM 85 %, groupe fort (max 17)", check(mp, RED[1] * 0.85, 4, 17, 0.05), 4)]
    fig, axs = plt.subplots(1, len(cases), figsize=(4.1 * len(cases), 3.6))
    Hs, Vs = [-20, -10, -5, 0, 5, 10, 20], [10, 5, 0, -5, -10]
    for ax, (t, ev, imin) in zip(axs, cases):
        M = np.full((len(Vs), len(Hs)), np.nan)
        for (V, H), val in ev["grid"].items():
            M[Vs.index(V), Hs.index(H)] = val / (imin * ph.GRID[(V, H)] / 100)
        ax.imshow(np.ma.masked_invalid(np.where(np.isnan(M), np.nan, (M >= 1).astype(float))), cmap="RdYlGn", vmin=0, vmax=1, aspect="auto")
        for i in range(len(Vs)):
            for j in range(len(Hs)):
                if not np.isnan(M[i, j]):
                    ax.text(j, i, f"{M[i, j]:.2f}", ha="center", va="center", fontsize=7)
        ax.set_xticks(range(len(Hs)), [f"{h:+d}" for h in Hs], fontsize=7)
        ax.set_yticks(range(len(Vs)), [f"{v:+d}" for v in Vs], fontsize=7)
        ok = "CONFORME" if ev["ok"] else "NON conforme"
        ax.set_title(f"{t}\naxe {ev['I0']:.1f} cd · pic {ev['peak']:.1f} (grille {ev['peak_grid']:.1f}) · champ min {ev['field_min']:.2f}\n→ {ok}",
                     fontsize=6.8)
    fig.suptitle(f"Lentille v3 réelle (STL build123d) — mesuré / minimum R148 par point, pièce réelle × {DERATE}", fontsize=9)
    fig.tight_layout()
    fig.savefig(HERE / "fig_v3_grilles.png", dpi=150)
    plt.close(fig)
    # polaires
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 3.6))
    hh = np.arange(-90, 91)
    vv = np.arange(-60, 61)
    a1.plot(hh, [A.at(ma, h, 0) * phi_min * pwm_front for h in hh], label=f"ambre avant (7JF chaud, PWM {pwm_front:.0%})")
    a1.plot(hh, [A.at(mp, h, 0) * RED[1] * pw_r for h in hh], label=f"rouge groupe fort PWM {pw_r:.0%}")
    a1.plot(hh, [A.at(mp, h, 0) * WHITE[0] * pw_w for h in hh], label=f"blanc groupe faible PWM {pw_w:.0%}")
    a2.plot(vv, [A.at(ma, 0, v) * phi_min * pwm_front for v in vv])
    a2.plot(vv, [A.at(mp, 0, v) * RED[1] * pw_r for v in vv])
    a2.plot(vv, [A.at(mp, 0, v) * WHITE[0] * pw_w for v in vv])
    for ax, t in ((a1, "plan horizontal V = 0 (H > 0 extérieur)"), (a2, "plan vertical H = 0 (V > 0 haut)")):
        ax.axhline(90, color="r", ls="--", lw=0.8)
        ax.axhline(17, color="k", ls=":", lw=0.8)
        ax.set_yscale("log")
        ax.set_ylim(0.1, 400)
        ax.set_title(t, fontsize=9)
        ax.grid(alpha=0.3)
        ax.set_xlabel("angle (°)")
    a1.set_ylabel("cd")
    a1.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(HERE / "fig_v3_polaires.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
