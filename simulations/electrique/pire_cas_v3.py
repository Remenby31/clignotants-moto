"""v3 : LED SYNIOS P2720 (ambre KY DMLQ31.FY ×2 par segment, position KW/KR en 3 paires), R3 221 Ω, VLED 6,8 V.
Usage : ../../.venv/bin/python pire_cas_v3.py [R1_ohms ...] → out/pire_cas_v3.json, fig/v3_marge.png"""
import sys, json
import numpy as np
import matplotlib.pyplot as plt
import params as P
from common import *
from pire_cas import knee, interp_T

rng = np.random.default_rng(3)
N = 200_000
TEMPS = np.array([-30, 0, 25, 60, 85, 100])
# KY DMLQ31.FY (v1.12) : groupes 8E-8G = 2,75-3,50 V à 300 mA ; courbe IF(VF) : 2,92 V @300 → 2,765 V @85 mA (−0,155 V)
KY_DVF_85 = -0.155
KY_DVF_T = {-40: 0.16, -30: 0.13, -20: 0.10, 0: 0.05, 25: 0.0, 60: -0.06, 85: -0.10, 100: -0.125, 110: -0.14, 140: -0.17}
KY_FLUX_T = {-40: 1.03, 0: 1.01, 25: 1.0, 60: 0.97, 85: 0.93, 100: 0.88, 110: 0.85}   # flux relatif (courbe), LED PC : pas de gain à froid
# KW DMLQ31.SG : mêmes groupes 2,75-3,50 V mais à 350 mA ; même puce bleue [est] → −0,19 V à 85 mA, même ΔVF(T)
KW_DVF_85 = -0.19
# KR DMLS31.23 : 2,15-2,75 V à 700 mA ; courbe : ~2,50 V @700 → ~1,88 V @85 mA (−0,62 V) ; ΔVF(T) pris comme AlInGaP LY [est]
KR_DVF_85 = -0.62
SELF_HEAT = 5.0   # K, Tj − carte à 85 mA (≈0,25 W × ~14 K/W + carte) [est]


def run(r1, rext=221.0):
    u = lambda a, b: rng.uniform(a, b, N)
    vl = rng.uniform(P.VFB_MIN, P.VFB_MAX, N) * (1 + r1 * u(0.99, 1.01) / (P.R2 * u(0.99, 1.01))) * u(0.995, 1.005)
    iset = P.STP_K / (rext * u(0.99, 1.01)) * u(0.96, 1.04) * u(1 - P.STP_DBIT, 1 + P.STP_DBIT) * u(0.98, 1.02)
    i = iset
    ky = rng.choice([2.75, 3.00, 3.25], N) + u(0, 0.25)          # une bobine = un groupe ; les 2 LED d'un segment du même groupe
    kw = rng.choice([2.75, 3.00, 3.25], N) + u(0, 0.25)
    kr = u(2.15, 2.75)
    spread = u(0.9, 1.25)
    rows = []
    for T in TEMPS:
        tj = T + SELF_HEAT
        dvf = 2.0 * (i - 0.085)                                   # ~1 Ω dynamique par LED autour de 85 mA (courbe) ×2
        pair_ky = 2 * (ky + KY_DVF_85 + interp_T(KY_DVF_T, tj)) + dvf + u(-0.03, 0.03)
        pair_kw = 2 * (kw + KW_DVF_85 + interp_T(KY_DVF_T, tj)) + dvf
        pair_kr = 2 * (kr + KR_DVF_85 + interp_T(P.LY_DVF_T, tj)) + dvf
        vk = knee(i, T, spread)
        res = {}
        for name, pair in (("ambre", pair_ky), ("blanc", pair_kw), ("rouge", pair_kr)):
            vo = vl - pair
            ir = i * np.tanh(np.maximum(vo, 0) / (vk / 2))
            res[name] = dict(vo_min=float(vo.min()), marge_min=float((vo - vk).min()), pct_sous_coude=float((vo < vk).mean() * 100),
                             i_ratio_min=float((ir / i).min()), p_ch_max=float((np.maximum(vo, 0) * ir).max()),
                             p_ch_p50=float(np.median(np.maximum(vo, 0) * ir)), i_ch=ir)
        lum = res["ambre"]["i_ratio_min"] * interp_T(KY_FLUX_T, tj)
        p_flash = 6 * np.maximum(vl - pair_ky, 0) * res["ambre"]["i_ch"]
        p_w = 3 * np.maximum(vl - pair_kw, 0) * res["blanc"]["i_ch"]
        p_r = 3 * np.maximum(vl - pair_kr, 0) * res["rouge"]["i_ch"]
        io_flash = 6 * res["ambre"]["i_ch"] + P.I_3V3
        rows.append(dict(T=int(T), **{f"{k}_{kk}": v for k, d in res.items() for kk, v in d.items() if kk != "i_ch"},
                         lum_ambre_min=float(lum),
                         p_pilote_flash_max=float(p_flash.max()), p_pilote_flash_p50=float(np.median(p_flash)),
                         p_pilote_blanc_max=float(p_w.max()), p_pilote_rouge_max=float(p_r.max()),
                         iout_flash_max=float(io_flash.max()), iout_flash_p50=float(np.median(io_flash)),
                         iout_pos_max=float((3 * i).max() + P.I_3V3)))
    return dict(r1=r1, vled_min=float(vl.min()), vled_nom=float(P.VFB_TYP * (1 + r1 / P.R2)), vled_max=float(vl.max()),
                iset_min=float(i.min()), iset_max=float(i.max()), rows=rows)


def main():
    r1s = [float(x) for x in sys.argv[1:]] or [78.7e3, 84.5e3, 86.6e3, 88.7e3]
    out = [run(r1) for r1 in r1s]
    for o in out:
        print(f"\n== R1 {o['r1']/1e3:.1f} k : VLED {o['vled_min']:.2f} / {o['vled_nom']:.2f} / {o['vled_max']:.2f} V, Iset {o['iset_min']*1e3:.1f}-{o['iset_max']*1e3:.1f} mA")
        print("T | ambre VOmin marge min %sous | I/Iset min | flux min | blanc VOmin marge | rouge VOmin | P flash max/p50 | P blanc max | P rouge max | Iout flash max/p50")
        for r in o["rows"]:
            print(f"{r['T']:+d} | {r['ambre_vo_min']:.2f} {r['ambre_marge_min']:+.2f} {r['ambre_pct_sous_coude']:.1f} | {r['ambre_i_ratio_min']:.2f} | "
                  f"{r['lum_ambre_min']:.2f} | {r['blanc_vo_min']:.2f} {r['blanc_marge_min']:+.2f} | {r['rouge_vo_min']:.2f} | "
                  f"{r['p_pilote_flash_max']:.2f}/{r['p_pilote_flash_p50']:.2f} | {r['p_pilote_blanc_max']:.2f} | {r['p_pilote_rouge_max']:.2f} | "
                  f"{r['iout_flash_max']*1e3:.0f}/{r['iout_flash_p50']*1e3:.0f}")
    json.dump(out, open("out/pire_cas_v3.json", "w"), indent=1)
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    for o, col in zip(out, [BLUE, ORANGE, AQUA, MAGENTA]):
        ax.plot([r["T"] for r in o["rows"]], [r["ambre_marge_min"] for r in o["rows"]], color=col, marker="o", ms=4,
                label=f"R1 {o['r1']/1e3:.1f} kΩ (VLED {o['vled_min']:.2f}-{o['vled_max']:.2f} V)")
    ax.axhline(0, color=CRIT, ls="--", lw=1)
    ax.set_xlabel("température de la carte (°C)"); ax.set_ylabel("marge min VO − coude (V), pire tirage")
    ax.set_title("v3 : segment ambre (2 × KY DMLQ31.FY, 85 mA), marge au pire", loc="left", fontsize=10)
    ax.legend(fontsize=7); fig.tight_layout(); fig.savefig("fig/v3_marge.png"); plt.close(fig)


if __name__ == "__main__":
    main()
