"""Options de conception (suite de l'étude) : LED × hauteur de bande × lentille → cd avant, courant, puissance, look.

Lit design_space.json (design_space.py). Écrit options_tables.md et fig_options.png.
Toutes les intensités sont le « pire point de la grille R148 ramené à l'axe » (cd axe équivalent), en cd par lm émis par LED,
× calage CAO (0,95) × rendement réel d'une Fresnel usinée (0,85, estimé) pour les lentilles Fresnel.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).parent
R = json.loads((HERE / "design_space.json").read_text())
CAL = 0.95          # modèle paramétrique → modèle CAO complet (4,4 mm : clair 1,00 ; Fresnel 0,97 ; diffuseur 0,96)
FRESNEL_REAL = 0.85  # pertes de facettes / tolérances d'une vraie Fresnel (estimé)
MARGIN = 1.2         # marge visée sur 90 cd au pire cas
BANDS = (4.4, 6.0, 8.0, 10.0)

# --- LED (fiches lues : datasheets OSRAM via LCSC)
# KY DMLQ31.FY (Synios P2720, jaune converti = « PC amber ») : 59,4-118 lm à 300 mA (groupes 7JF..8KF), le stock LCSC
# annonce 59,4-66,9 lm (groupe 7JF) ; Vf 2,95 V typ à 300 mA ; Φ(85 °C)/Φ(25 °C) ≈ 0,93 (courbe) ; Imax 400 mA ; AEC-Q102.
P_I = np.array([10, 50, 100, 150, 200, 250, 300, 400.0])          # mA (courbe Φ/Φ(300 mA) lue sur la fiche)
P_REL = np.array([0.07, 0.21, 0.40, 0.55, 0.70, 0.85, 1.00, 1.25])
P_VF = np.array([2.62, 2.72, 2.80, 2.84, 2.88, 2.92, 2.95, 3.00])
P_MIN, P_TYP, P_HOT = 59.4, 63.0, 0.93
# LY G6SP-CBEB (actuelle) : Φ = π Iv ; 3,55 / 4,5 cd à 140 mA ; × 0,70 à 94 mA ; × 0,70 à chaud ; Vf ~2,15 V à 94 mA
G_MIN, G_TYP, G_K94, G_HOT = np.pi * 3.55, np.pi * 4.5, 0.70, 0.70


def p2720_flux(i, case):
    base = P_MIN * P_HOT if case == "min_chaud" else P_TYP
    return base * np.interp(i, P_I, P_REL)


def current_for(phi_needed_hot_min):
    """Courant P2720 pour atteindre un flux/LED au pire cas (groupe 7JF min, chaud). None si > 400 mA."""
    rel = phi_needed_hot_min / (P_MIN * P_HOT)
    return None if rel > P_REL[-1] else float(np.interp(rel, P_REL, P_I))


def power(i_ma, led="P2720"):
    """Puissance électrique pendant l'éclat, par feu : LED seules, et entrée 12 V (VLED = 2 Vf + 0,6 V, buck 85 %)."""
    vf = float(np.interp(i_ma, P_I, P_VF)) if led == "P2720" else 2.15
    p_led = 12 * i_ma / 1e3 * vf
    p_in = 6 * i_ma / 1e3 * (2 * vf + 0.6) / 0.85 + 0.05
    return p_led, p_in


def gain(band, led, lens):
    """cd (pire point ramené à l'axe) par lm/LED, modèle calé."""
    if led == "P2720" and lens.startswith("diff") and lens != "diff1":
        k = R[f"{band:g}|P2720|diff1"]["I0"] / R[f"{band:g}|G6SP|diff1"]["I0"]
        r = R[f"{band:g}|G6SP|{lens}"]
        return r["worst_eq"] * k * CAL, r
    r = R[f"{band:g}|{led}|{lens}"]
    return r["worst_eq"] * CAL * (FRESNEL_REAL if lens.startswith("fresnel") else 1.0), r


def no_dots(r):
    """Aspect « sans points » : ondulation au pas des LED ≤ ±8 % et ≥ 70 % de la hauteur de bande éclairée.
    (seuil calé à l'œil sur fig_options_aspect.png : ±10-13 % = 12 taches encore nettement visibles)"""
    return r["dot"] <= 0.08 and r["fill"] >= 0.7


def main():
    rows = []
    for band in BANDS:
        for led in ("G6SP", "P2720"):
            for lens in ("fresnel", "fresnel_s15", "diff0.3", "diff1", "diff2.5"):
                key = f"{band:g}|{'G6SP' if lens.startswith('diff') and led == 'P2720' else led}|{lens}"
                if key not in R:
                    continue
                g, r = gain(band, led, lens)
                if led == "G6SP":
                    cd94 = g * G_MIN * G_K94 * G_HOT
                    cd140 = cd94 / G_K94
                    rows.append(dict(band=band, led=led, lens=lens, g=g, look=no_dots(r), dot=r["dot"], fill=r["fill"], xt=r["xt"],
                                     worst=cd94, worst140=cd140, typ=g * G_TYP * G_K94, i=None))
                else:
                    need = 90 * MARGIN / g
                    i = current_for(need)
                    i_ref = 100.0
                    rows.append(dict(band=band, led=led, lens=lens, g=g, look=no_dots(r), dot=r["dot"], fill=r["fill"], xt=r["xt"],
                                     worst=g * p2720_flux(i_ref, "min_chaud"), typ=g * p2720_flux(i_ref, "typ"), i=i,
                                     typ_at_i=None if i is None else g * p2720_flux(i, "typ"),
                                     worst_at_i=None if i is None else g * p2720_flux(i, "min_chaud"),
                                     p=None if i is None else power(i)))
    lines = ["## Espace de conception — clignotant avant (pire point de la grille R148, cd)\n",
             "Pire cas = LED du groupe le plus faible, à chaud. G6SP à 94 mA ; P2720 = KY DMLQ31.FY à 100 mA (référence). "
             "« Sans points » = ondulation de luminance au pas des LED (4,3 mm) ≤ ±8 % ET ≥ 70 % de la hauteur éclairée (vue de face, lissage 1 mm).\n",
             "| bande (mm) | corps H × P (mm) | LED | lentille | sans points ? | ondulation / hauteur éclairée | pire cas (cd) | typ froid (cd) | G6SP à 140 mA pire cas | P2720 : courant pour 90 cd × 1,2 au pire cas | P LED / P entrée pendant l'éclat (W) |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        hb = r["band"] + 6.6
        lens = {"fresnel": "Fresnel + lentilles (idéal × 0,85)", "fresnel_s15": "Fresnel + lentilles + dépoli 15°", "diff0.3": "diffuseur g 0,85 léger", "diff1": "diffuseur g 0,85 moyen",
                "diff2.5": "diffuseur g 0,85 fort"}[r["lens"]]
        g140 = f"{r['worst140']:.0f}" if r["led"] == "G6SP" else ""
        cur = ""
        pw = ""
        if r["led"] == "P2720":
            cur = "> 400 mA (impossible)" if r["i"] is None else f"{r['i']:.0f} mA"
            pw = "" if r["i"] is None else f"{r['p'][0]:.1f} / {r['p'][1]:.1f}"
        lines.append(f"| {r['band']:g} | {hb:.1f} × {hb + 2:.1f} | {r['led']} | {lens} | {'✅' if r['look'] else ('⚠️ points légers' if r['dot'] <= 0.15 and r['fill'] >= 0.7 else '❌ points')} | ±{r['dot']:.0%} / {r['fill']:.0%} | "
                     f"{r['worst']:.0f} {'✅' if r['worst'] >= 90 else '❌'} | {r['typ']:.0f} | {g140} | {cur} | {pw} |")
    (HERE / "options_tables.md").write_text("\n".join(lines) + "\n")
    (HERE / "options_rows.json").write_text(json.dumps(rows, indent=1, default=float))

    # --- figure
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 4.8))
    styles = {("G6SP", "fresnel"): ("C0", "-"), ("G6SP", "diff0.3"): ("C0", "--"), ("G6SP", "diff1"): ("C0", ":"),
              ("P2720", "fresnel"): ("C3", "-"), ("P2720", "fresnel_s15"): ("C2", "-."), ("P2720", "diff0.3"): ("C3", "--"), ("P2720", "diff1"): ("C3", ":")}
    names = {"fresnel": "Fresnel+lentilles", "fresnel_s15": "Fresnel+lentilles+dépoli 15°", "diff0.3": "diffuseur léger", "diff1": "diffuseur moyen"}
    for (led, lens), (col, ls) in styles.items():
        sel = [r for r in rows if r["led"] == led and r["lens"] == lens]
        x = [r["band"] for r in sel]
        y = [r["worst"] for r in sel]
        a1.plot(x, y, color=col, ls=ls, label=f"{'LY G6SP 94 mA' if led == 'G6SP' else 'P2720 PC-ambre 100 mA'} · {names[lens]}")
        for r in sel:
            a1.plot(r["band"], r["worst"], "o", color=col, mfc=col if r["look"] else "white", ms=7)
    a1.axhline(90, color="k", lw=1)
    a1.text(4.5, 95, "90 cd (cat. 11)", fontsize=8)
    a1.set_yscale("log")
    a1.set_xlabel("hauteur de la bande lumineuse (mm) — corps = bande + 6,6 mm")
    a1.set_ylabel("pire point grille R148 ramené à l'axe (cd), LED faibles à chaud")
    a1.set_title("Clignotant avant : ● plein = aspect sans points, ○ = points/bande inégale", fontsize=9)
    a1.legend(fontsize=6.5, loc="lower right")
    a1.grid(alpha=0.3, which="both")
    for lens, ls, col in (("fresnel", "-", "C3"), ("fresnel_s15", "-.", "C2"), ("diff0.3", "--", "C3")):
        sel = [r for r in rows if r["led"] == "P2720" and r["lens"] == lens]
        x = [r["band"] for r in sel]
        y = [r["i"] if r["i"] is not None else np.nan for r in sel]
        a2.plot(x, y, color=col, ls=ls, marker="o", label=f"P2720 · {names[lens]}" + (" (> 400 mA sauf bande 10)" if lens == "diff0.3" else ""))
        for r in sel:
            if r["i"] is not None:
                a2.annotate(f"{r['p'][1]:.1f} W", (r["band"], r["i"]), fontsize=7, xytext=(3, 4), textcoords="offset points")
    a2.axhline(100, color="gray", ls="--", lw=1)
    a2.text(4.4, 104, "limite du pilote actuel STP16CP05 (100 mA)", fontsize=7, color="gray")
    a2.axhline(400, color="k", ls="--", lw=1)
    a2.text(4.4, 410, "courant max LED (400 mA)", fontsize=7)
    a2.set_yscale("log")
    a2.set_xlabel("hauteur de la bande (mm)")
    a2.set_ylabel("courant par LED (mA) pour 90 cd × 1,2 au pire cas")
    a2.set_title("Courant nécessaire avec P2720 PC-ambre (étiquette : puissance d'entrée par feu pendant l'éclat)", fontsize=9)
    a2.legend(fontsize=7, loc="center right")
    a2.grid(alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig(HERE / "fig_options.png", dpi=150)
    for r in rows:
        print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()})


if __name__ == "__main__":
    main()
