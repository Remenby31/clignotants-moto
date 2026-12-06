"""Aspect de la bande allumée pour les 3 combinaisons (vue de face, 20° vers l'extérieur, 10° vers le haut).

Usage : ../../.venv/bin/python aspect.py → fig_options_aspect.png, aspect.json
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import ndimage

import analyse as A
import design_space as DS
from tracer import emit, trace

HERE = Path(__file__).parent
COMBOS = [("A · bande 4,4 (boîtier actuel), P2720, Fresnel+lentilles", 4.4, "P2720", "fresnel"),
          ("B · bande 6, P2720, Fresnel+lentilles", 6.0, "P2720", "fresnel"),
          ("C · bande 10, P2720, diffuseur g 0,85 léger", 10.0, "P2720", "diff0.3")]
VIEWS = [("face", 0, 0), ("20° extérieur", 20, 0), ("10° haut", 0, 10)]


def lum_view(a, H, V, cone=8.0):
    u = np.array([np.cos(np.radians(V)) * np.sin(np.radians(H)), np.cos(np.radians(V)) * np.cos(np.radians(H)), np.sin(np.radians(V))])
    c = a["dir"] @ u
    s = c > np.cos(np.radians(cone))
    om = 2 * np.pi * (1 - np.cos(np.radians(cone)))
    w = A.unit_weights(a)
    h, _, _ = np.histogram2d(a["exitp"][s, 0], a["exitp"][s, 2], bins=(A.XB, A.ZB), weights=w[s])
    return h / (0.25e-3 ** 2 * om * max(u[1], 1e-3))


def main():
    rng = np.random.default_rng(11)
    A.ZB = np.arange(-5.25, 5.2501, 0.25)      # fenêtre assez haute pour la bande de 10 mm
    fig, axs = plt.subplots(len(COMBOS), len(VIEWS), figsize=(16, 2.0 * len(COMBOS) + 0.6))
    out = {}
    for i, (title, band, led, lens) in enumerate(COMBOS):
        scene, geo = DS.build(band, led)
        cfg = DS.lens_cfgs(band, led, geo)[lens]
        pos, d, src = emit(np.c_[DS.XA, np.full(12, geo["za"])], 80000, rng, emit_r=DS.LEDS[led]["er"], led_top=DS.LEDS[led]["h"])
        a = DS.to_rays(trace(*scene, pos, d, src, {**cfg, "max_iter": 1500}, rng))
        Ls = [ndimage.gaussian_filter(lum_view(a, H, V), 4) for _, H, V in VIEWS]
        vmax = max(np.percentile(L, 99.5) for L in Ls)
        for j, ((vn, H, V), L) in enumerate(zip(VIEWS, Ls)):
            ax = axs[i, j]
            ax.imshow(L.T, origin="lower", extent=(A.XB[0], A.XB[-1], A.ZB[0], A.ZB[-1]), cmap="inferno", vmin=0, vmax=vmax, aspect="equal")
            ax.set_ylim(-band / 2 - 0.3, band / 2 + 0.3)
            m = DS.dots(lum_view(a, H, V), band)
            out[f"{title}|{vn}"] = m
            ax.set_title(f"{title}\n{vn} : ondulation au pas des LED ±{m['dot']:.0%}, hauteur éclairée {m['fill']:.0%}, moyenne rel. {L.mean() / Ls[0].mean():.2f}",
                         fontsize=7.5, loc="left")
            ax.set_yticks([])
    fig.suptitle("Aspect de la bande allumée (luminance, même échelle par ligne ; lentille idéale, modèle paramétrique)", fontsize=9)
    fig.tight_layout()
    fig.savefig(HERE / "fig_options_aspect.png", dpi=130)
    (HERE / "aspect.json").write_text(json.dumps(out, indent=1))
    for k, v in out.items():
        print(k, {a: round(b, 2) for a, b in v.items()})


if __name__ == "__main__":
    main()
