"""Étapes 4 et 5 : Monte-Carlo des tolérances (marge des LED, courant, puissance du pilote) + seuils logiques.
Usage : ../../.venv/bin/python pire_cas.py → fig/mc_*.png, out/pire_cas.json"""
import json
import numpy as np
import matplotlib.pyplot as plt
import params as P
from common import *
from relais import thresholds

rng = np.random.default_rng(7)
N = 200_000
TEMPS = np.array([-30, 0, 25, 60, 85, 110])
_kI = np.array(sorted(P.STP_VDROP)); _kV = np.array([P.STP_VDROP[k] for k in _kI])


def interp_T(table, T):
    k = np.array(sorted(table)); v = np.array([table[x] for x in k])
    return np.interp(T, k, v)


def knee(i, T, spread):
    """Tension de coude du STP16CP05 (tableau 10, typ à 3,3 V) × dispersion × échauffement (E)."""
    hot = 1 + (P.STP_VDROP_HOT - 1) * np.clip((T - 25) / 85, 0, None)
    return np.interp(i, _kI, _kV) * spread * hot


def sample(rext=P.R3, r1=P.R1, r2=P.R2):
    u = lambda a, b: rng.uniform(a, b, N)
    vfb = u(P.VFB_MIN, P.VFB_MAX)
    vl = vfb * (1 + r1 * u(0.99, 1.01) / (r2 * u(0.99, 1.01))) * u(0.995, 1.005)   # + régulation/ondulation ±0,5 % (E)
    iset = P.STP_K / (rext * u(0.99, 1.01)) * u(0.96, 1.04) * u(1 - P.STP_DBIT, 1 + P.STP_DBIT) * u(0.98, 1.02)  # IC, sortie, dérive T (E)
    bins = rng.integers(0, 4, N)
    vf140_ly = 2.05 + 0.15 * bins + u(0, 0.15)        # un groupe VF par bobine ; les 2 LED d'un segment du même groupe
    dvf_pair = u(-0.03, 0.03)                         # écart entre les 2 LED d'un même groupe (E)
    vf140_lw = rng.choice([2.90, 3.20, 3.50, 3.80], N) + u(0, 0.30)
    vf140_ls = u(*P.LS_VF140[::2])
    spread = u(0.9, 1.25)
    return dict(vl=vl, iset=iset, vf_ly=vf140_ly, dvf_pair=dvf_pair, vf_lw=vf140_lw, vf_ls=vf140_ls, spread=spread)


def evaluate(s, T, self_heat=10.0):
    """Renvoie marges et puissances à la température de carte T (Tj LED = T + self_heat)."""
    i = np.minimum(s["iset"], 0.11)
    tj = T + self_heat
    vf_ly = s["vf_ly"] + 2.0 * (i - 0.14) + interp_T(P.LY_DVF_T, tj)      # 2 Ω dynamique (courbe IF=f(VF))
    vpair = 2 * vf_ly + s["dvf_pair"]
    vo = s["vl"] - vpair
    vk = knee(i, T, s["spread"])
    i_real = i * np.tanh(np.maximum(vo, 0) / (vk / 2))
    vf_lw = s["vf_lw"] + 3.0 * (i - 0.14) + P.LW_TC * (tj - 25)
    vf_ls = s["vf_ls"] + 2.0 * (i - 0.14) + interp_T(P.LY_DVF_T, tj)
    return dict(vo=vo, vk=vk, margin=vo - vk, i=i_real, iset=s["iset"],
                p_amb=6 * np.maximum(vo, 0) * i_real,
                vo_lw=s["vl"] - vf_lw, p_lw=6 * (s["vl"] - vf_lw) * i,
                vo_ls=s["vl"] - vf_ls, p_ls=6 * (s["vl"] - vf_ls) * i,
                iout_buck=6 * i_real + P.I_3V3)


def summarize(s, label):
    rows = []
    for T in TEMPS:
        e = evaluate(s, T)
        lum = e["i"] / e["iset"]
        rows.append(dict(T=int(T), vo_min=float(e["vo"].min()), vo_p01=float(np.percentile(e["vo"], 0.1)),
                         margin_min=float(e["margin"].min()), frac_below_knee=float((e["margin"] < 0).mean()),
                         frac_below_1v3=float((e["vo"] < P.STP_VO_SPEC).mean()),
                         i_ratio_min=float(lum.min()), i_ratio_p01=float(np.percentile(lum, 0.1)),
                         iv_rel_min=float(lum.min() * interp_T(P.LY_IV_T, T + 10)),
                         p_amb_max=float(e["p_amb"].max()), p_amb_p50=float(np.median(e["p_amb"])),
                         vo_lw_min=float(e["vo_lw"].min()), p_lw_max=float(e["p_lw"].max()),
                         vo_ls_min=float(e["vo_ls"].min()), p_ls_max=float(e["p_ls"].max()),
                         iout_max=float(e["iout_buck"].max()), iout_p50=float(np.median(e["iout_buck"]))))
    return dict(label=label, iset_min=float(s["iset"].min()), iset_max=float(s["iset"].max()),
                iset_p999=float(np.percentile(s["iset"], 99.9)), frac_iset_gt_100=float((s["iset"] > P.STP_IO_ABS).mean()),
                vled_min=float(s["vl"].min()), vled_max=float(s["vl"].max()), rows=rows)


def main():
    variants = [("actuel : R3 200 Ω, VLED 6,36 V", dict()),
                ("R3 210 Ω, VLED 6,36 V", dict(rext=210.0)),
                ("R3 221 Ω, VLED 6,36 V", dict(rext=221.0)),
                ("R3 221 Ω, R1 76,8 kΩ (VLED 6,64 V)", dict(rext=221.0, r1=76.8e3))]
    out = dict(variants=[], logic=None)
    samples = {}
    for lab, kw in variants:
        s = sample(**kw); samples[lab] = s
        out["variants"].append(summarize(s, lab))
    # ---- figure 1 : marge du pilote (VO − coude) en fonction de la température, design actuel
    s = samples[variants[0][0]]
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    for T, col in zip(TEMPS, [BLUE, AQUA, GREEN, YELLOW, ORANGE, MAGENTA]):
        e = evaluate(s, T)
        h, b = np.histogram(e["vo"], bins=120, range=(0, 3.2), density=True)
        ax.plot((b[1:] + b[:-1]) / 2, h, color=col, lw=1.3, label=f"{T:+d} °C")
    ax.axvspan(0, np.interp(0.1, _kI, _kV), color=CRIT, alpha=0.08, lw=0)
    ax.axvline(np.interp(0.1, _kI, _kV), color=CRIT, ls="--", lw=1)
    ax.axvline(P.STP_VO_SPEC, color=TXT2, ls=":", lw=1)
    top = ax.get_ylim()[1]; ax.set_ylim(0, top * 1.35)
    ax.annotate("coude typ. 0,88 V\n(le courant chute en dessous)", xy=(0.86, top * 1.12), ha="right", fontsize=7.5, color=CRIT)
    ax.annotate("1,3 V : précision\ngarantie", xy=(1.33, top * 1.12), fontsize=7.5, color=TXT2)
    ax.set_xlabel("tension restante sur la sortie du pilote VO = VLED − 2·VF (V)")
    ax.set_ylabel("densité (Monte-Carlo, 200 000 tirages)")
    ax.set_title("Segment ambre : marge du pilote selon la température (design actuel)", loc="left", fontsize=10)
    ax.legend(title="carte", ncol=3, loc="upper right")
    fig.tight_layout(); fig.savefig("fig/mc_marge_ambre.png"); plt.close(fig)
    # ---- figure 2 : puissance pilote max vs température, 3 variantes, 3 modes
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    for v, col in zip(out["variants"], [BLUE, ORANGE, AQUA, MAGENTA]):
        Ts = [r["T"] for r in v["rows"]]
        ax.plot(Ts, [r["p_amb_max"] for r in v["rows"]], color=col, marker="o", ms=4, label=f"{v['label']} · éclat ambre (6 sorties)")
    v0 = out["variants"][0]
    ax.plot([r["T"] for r in v0["rows"]], [0.30 * r["p_lw_max"] for r in v0["rows"]], color=BLUE, ls=":", marker="s", ms=4,
            label="actuel · position blanche 30 % (moyenne)")
    ax.plot([r["T"] for r in v0["rows"]], [0.25 * r["p_ls_max"] for r in v0["rows"]], color=BLUE, ls="--", marker="^", ms=4,
            label="actuel · position rouge 25 % (moyenne)")
    ax.set_xlabel("température de la carte (°C)"); ax.set_ylabel("puissance max dans STP16CP05 (W)")
    ax.set_title("Puissance dissipée par le pilote, pire tirage", loc="left", fontsize=10)
    ax.legend(fontsize=7); ax.set_ylim(0, None)
    fig.tight_layout(); fig.savefig("fig/mc_puissance_pilote.png"); plt.close(fig)
    # ---- logique : seuils ADC
    th = thresholds()
    u = lambda a, b: rng.uniform(a, b, N)
    k = P.R5 * u(0.99, 1.01) / (P.R5 * u(0.99, 1.01) + P.R4 * u(0.99, 1.01))
    vdd = P.VDD * u(1 - P.VDD_TOL, 1 + P.VDD_TOL)
    dl = rng.integers(-P.ADC_TUE_LSB, P.ADC_TUE_LSB + 1, N)
    code = lambda v: np.clip(np.floor(v * k / vdd * 1024) + dl, 0, 1023)
    logic = dict(thresholds=th)
    for vt in (6.0, 7.0, 9.0, 10.0, 11.0, 12.0, 14.9, 15.0, 16.0, 18.0):
        c = code(vt)
        logic[f"{vt:g} V"] = dict(code_min=int(c.min()), code_max=int(c.max()),
                                 p_on=float((c > P.VIN_ON_ADC).mean()), p_off=float((c < P.VIN_OFF_ADC).mean()))
    out["logic"] = logic
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    vv = np.linspace(4, 19, 400)
    ax.fill_between(vv, 0, 1, where=(vv > th["v_on_max"]), color=GREEN, alpha=0.12, lw=0, step="mid")
    ax.fill_between(vv, 0, 1, where=(vv < th["v_off_min"]), color=BLUE, alpha=0.10, lw=0, step="mid")
    for x, lab in ((th["v_off_min"], "fin d'éclat sûre\nsous {:.2f} V"), (th["v_on_max"], "éclat sûr\nau-dessus de {:.2f} V")):
        ax.axvline(x, color=TXT2, ls="--", lw=1); ax.annotate(lab.format(x), xy=(x + 0.1, 0.62), fontsize=7.5, color=TXT2)
    for x, lab in ((11, "11 V moteur\narrêté"), (14.9, "14,9 V\nrégulateur max"), (th["v_sat_min"], "saturation ADC")):
        ax.axvline(x, color=ORANGE, lw=1.2); ax.annotate(lab, xy=(x + 0.1, 0.15), fontsize=7.5, color="#191919")
    ax.set_yticks([]); ax.set_xlabel("tension du fil clignotant (V)")
    ax.set_title("Seuils du firmware avec tolérances (VDD ±2 %, pont 1 %, ADC ±4 LSB)", loc="left", fontsize=10)
    fig.tight_layout(); fig.savefig("fig/seuils_logique.png"); plt.close(fig)
    json.dump(out, open("out/pire_cas.json", "w"), indent=1, ensure_ascii=False)
    for v in out["variants"]:
        print(f"\n== {v['label']}  Iset {v['iset_min']*1e3:.1f}-{v['iset_max']*1e3:.1f} mA (P99,9 {v['iset_p999']*1e3:.1f}), "
              f">100 mA : {v['frac_iset_gt_100']*100:.1f} %, VLED {v['vled_min']:.3f}-{v['vled_max']:.3f} V")
        print("T | VO min | marge min | %<coude | %<1,3V | I/Iset min | Iv rel min | P amb max | VO blanc min | P blanc max | VO rouge min | P rouge max | Iout buck max")
        for r in v["rows"]:
            print(f"{r['T']:+d} | {r['vo_min']:.2f} | {r['margin_min']:+.2f} | {r['frac_below_knee']*100:.1f} | {r['frac_below_1v3']*100:.0f} | "
                  f"{r['i_ratio_min']:.2f} | {r['iv_rel_min']:.2f} | {r['p_amb_max']:.2f} | {r['vo_lw_min']:.2f} | {r['p_lw_max']:.2f} | "
                  f"{r['vo_ls_min']:.2f} | {r['p_ls_max']:.2f} | {r['iout_max']*1e3:.0f} | P50 amb {r['p_amb_p50']:.2f} | Iout p50 {r['iout_p50']*1e3:.0f}")
    print(json.dumps(logic, indent=0))


if __name__ == "__main__":
    main()
