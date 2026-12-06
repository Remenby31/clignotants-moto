"""Étape 2 : impulsions ISO 7637-2 / ISO 16750-2 sur les deux entrées. Usage : ../../.venv/bin/python pulses.py
Sorties : fig/pulse_*.png, out/pulses.json, tableau imprimé (repris dans rapport.md)."""
import json, math
import numpy as np
import matplotlib.pyplot as plt
import params as P
import spicelib as S
from common import *

UA = P.UA
AN = """
* réseau artificiel ISO 7637-2 (5 µH) côté batterie
"""

# coins TVS : « bas » = Vbr mini à froid (plus de courant), « haut » = Vbr maxi à chaud (+85 °C, tension la plus haute)
CORNERS = {"bas": dict(vbr=P.TVS_VBR_MIN, t=-30.0), "haut": dict(vbr=P.TVS_VBR_MAX, t=85.0)}


def inputs(which, bat_pts, gen_pts, ri, disc=None, rec=None, use_an=True, other_ua=UA):
    """Construit les sources sur les entrées. which = 'both' | 'turn' : entrées qui reçoivent l'impulsion.
    bat_pts : PWL de la batterie ; gen_pts : PWL du générateur (en série avec ri) ; disc/rec : ouverture/fermeture batterie."""
    net = ".model swb sw vt=0.5 vh=0.1 ron=0.01 roff=1e8\n"
    for x in ("turn", "pos"):
        pulsed = which == "both" or x == which
        if pulsed and bat_pts is None:     # générateur seul (2a, délestage) : il porte aussi UA
            net += f"Vg_{x} g_{x} 0 {S.pwl(gen_pts)}\nRg_{x} g_{x} {x} {ri}\n"
        elif pulsed:
            net += f"Vb_{x} b_{x} 0 {S.pwl(bat_pts)}\n"
            if disc is not None:
                ctrl = [(0, 1), (disc, 1), (disc + 1e-9, 0)] + ([(rec, 0), (rec + 1e-9, 1)] if rec else [])
                net += f"Vc_{x} c_{x} 0 {S.pwl(ctrl)}\nSb_{x} b_{x} s_{x} c_{x} 0 swb\n"
            else:
                net += f"Rb0_{x} b_{x} s_{x} 1m\n"
            if use_an:
                net += f"Lan_{x} s_{x} an_{x} 5u\nRlan_{x} s_{x} an_{x} 1k\nRan_{x} an_{x} {x} 10m\nCanm_{x} {x} anm_{x} 0.1u\nRanm_{x} anm_{x} 0 50\n"
            else:
                net += f"Rh_{x} s_{x} h_{x} {P.HARNESS_R}\nLh_{x} h_{x} {x} {P.HARNESS_L}\n"
            if gen_pts is not None:
                net += f"Vg_{x} g_{x} 0 {S.pwl(gen_pts)}\nRg_{x} g_{x} {x} {ri}\n"
        else:   # entrée non perturbée : batterie propre via faisceau
            net += f"Vb_{x} b_{x} 0 {other_ua}\nRh_{x} b_{x} h_{x} {P.HARNESS_R}\nLh_{x} h_{x} {x} {P.HARNESS_L}\n"
    return net


VEC = ["v(turn)", "v(pos)", "v(vin)", "v(vled)", "i(VAt2)", "i(VAt5)", "i(VAd1)", "i(VAd4)", "v(vsense)"]


def scenario(name, title, which, bat_pts, gen_pts, ri, tstop, tmax, corner="haut", disc=None, rec=None,
             use_an=True, tstep="0.1u", tunit=1e-3, tlabel="ms", plot=True):
    c = CORNERS[corner]
    net = S.models(vbr=c["vbr"], t=c["t"]) + S.board() + inputs(which, bat_pts, gen_pts, ri, disc, rec, use_an)
    r = S.run(f"{name}_{corner}", net, VEC, tstop, tstep, tmax)
    t = r["time"]
    vt, vp, vin, vl = r["v(turn)"], r["v(pos)"], r["v(vin)"], r["v(vled)"]
    it2, it5 = r["i(VAt2)"], r["i(VAt5)"]
    ppk2, e2, teff2 = tvs_metrics(t, vt, it2)
    ppk5, e5, teff5 = tvs_metrics(t, vp, it5)
    ppk, e, teff = max((ppk2, e2, teff2), (ppk5, e5, teff5))
    vr_d1 = (vin - vt).max()
    vr_d4 = (vin - vp).max()
    ifwd = max(r["i(VAd1)"].max(), r["i(VAd4)"].max())
    frac = led_fraction(vl)
    t_skip = t > t[0] + 0.3e-3          # ignorer le démarrage
    nom = frac[np.searchsorted(t, t[0] + 0.3e-3)]
    dim = dur_below(t[t_skip], frac[t_skip], 0.9 * nom) if nom > 0.5 else float("nan")
    reset = bool((v3v3(vl[t_skip]) < P.BOD).any())
    inj = injection(vt)
    m = dict(name=name, corner=corner, title=title, vturn_max=float(vt.max()), vturn_min=float(vt.min()),
             vin_max=float(vin.max()), vin_min=float(vin[t_skip].min()), vled_min=float(vl[t_skip].min()),
             vled_max=float(vl.max()), tvs_ppk=float(ppk), tvs_e=float(e), tvs_teff=float(teff),
             tvs_allow25=tvs_rating(teff, 25) if ppk > 1 else None, tvs_allow85=tvs_rating(teff, 85) if ppk > 1 else None,
             vr_d1=float(vr_d1), vr_d4=float(vr_d4), if_max=float(ifwd), led_dim_s=dim, mcu_reset=reset,
             inj_pos_mA=inj[0] * 1e3, inj_neg_mA=inj[1] * 1e3)
    if plot:
        fig, ax = plt.subplots(4, 1, figsize=(7.2, 7.8), sharex=True, gridspec_kw=dict(height_ratios=[3, 2, 2, 1.6]))
        x = t / tunit
        ax[0].plot(x, vt, color=BLUE, label="entrée clignotant (TURN_RAW)")
        if which == "both":
            ax[0].plot(x, vp, color=AQUA, lw=1.0, ls=":", label="entrée position (POS_RAW)")
        ax[0].plot(x, vin, color=ORANGE, label="VIN (broche de l'abaisseur)")
        limit(ax[0], 60, "60 V : VIN maxi LMR16006")
        if vt.min() < -5:
            limit(ax[0], -P.VDD, "", color="#bbbbbb", ls=":")
        ax[0].set_ylabel("tension (V)")
        ax[0].legend(loc="upper left", ncol=1)
        ax[0].set_title(title + f"  ·  coin TVS {corner}", loc="left", fontsize=10)
        ax[1].plot(x, np.abs(vt * it2), color=BLUE, label=f"TVS D2 : crête {ppk2:.0f} W, {e2*1e3:.1f} mJ")
        if which == "both":
            ax[1].plot(x, np.abs(vp * it5), color=AQUA, lw=1.0, ls=":", label=f"TVS D5 : crête {ppk5:.0f} W")
        if ppk > 1:
            limit(ax[1], tvs_rating(teff, 25), f"admissible pour τ = {teff*1e6:.0f} µs, 25 °C")
        ax[1].set_ylim(-0.03 * max(10, ax[1].get_ylim()[1]), max(10, ax[1].get_ylim()[1]))
        ax[1].set_ylabel("puissance TVS (W)")
        ax[1].legend(loc="upper left")
        ax[2].plot(x, vl, color=ORANGE, label="VLED (sortie abaisseur)")
        ax[2].plot(x, v3v3(vl), color=BLUE, lw=1.0, label="3,3 V logique")
        limit(ax[2], P.BOD, "2,6 V : reset (BOD)")
        ax[2].set_ylabel("tension (V)")
        ax[2].set_ylim(0, 8)
        ax[2].legend(loc="lower left", ncol=2)
        ax[3].plot(x, 100 * frac, color=GREEN)
        ax[3].set_ylim(-5, 110)
        ax[3].set_ylabel("courant LED\n(% nominal)")
        ax[3].set_xlabel(f"temps ({tlabel})")
        fig.tight_layout()
        fig.savefig(f"fig/{name}_{corner}.png")
        plt.close(fig)
    return m


def main():
    res = []
    flat = [(0, UA), (10, UA)]
    for corner in ("haut", "bas"):
        # ---- impulsion 1 : coupure d'alimentation + pointe négative (Ri 10 Ω, td 2 ms, tr 1 µs). Batterie coupée de 0,5 à 20 ms (norme : 200 ms)
        for us in (75, 100):
            gen = [(0, 0)] + S.iso_exp_pulse(0.6e-3, -us, 1e-6, 2e-3)
            res.append(scenario(f"p1_{us}V", f"ISO 7637-2 impulsion 1, −{us} V, Ri 10 Ω, 2 ms (deux entrées)", "both",
                                flat, gen, 10, "30m", "5u", corner, disc=0.5e-3, rec=20e-3))
        gen = [(0, 0)] + S.iso_exp_pulse(0.6e-3, -100, 1e-6, 2e-3)
        res.append(scenario("p1_100V_turnseul", "Impulsion 1, −100 V sur le seul fil clignotant (position à 13,5 V)", "turn",
                            flat, gen, 10, "30m", "5u", corner, disc=0.5e-3, rec=20e-3))
        # ---- impulsion 2a : +37 / +50 V superposée à UA, Ri 2 Ω, td 50 µs, tr 1 µs
        for us in (37, 50):
            ua = UA + 0.17 * 2      # UA compensée de la chute dans Ri (≈ 0,17 A par entrée)
            gen = [(0, ua)] + [(t, ua + v) for t, v in S.iso_exp_pulse(0.2e-3, us, 1e-6, 50e-6)]
            res.append(scenario(f"p2a_{us}V", f"ISO 7637-2 impulsion 2a, +{us} V, Ri 2 Ω, 50 µs", "both",
                                None, gen, 2, "1m", "0.5u", corner, tunit=1e-6, tlabel="µs"))
        # ---- impulsions 3a / 3b : ±150 V, Ri 50 Ω, tr 5 ns, td 100 ns ; 5 impulsions à 100 µs d'intervalle
        for sgn in (-1, 1):
            gen = [(0, UA)]
            for k in range(5):
                gen += [(t, UA + v) for t, v in S.iso_exp_pulse(50e-6 + k * 100e-6, sgn * 150, 5e-9, 100e-9, n=40)]
            lab = "3a" if sgn < 0 else "3b"
            res.append(scenario(f"p{lab}", f"ISO 7637-2 impulsion {lab}, {sgn*150:+d} V, Ri 50 Ω, salves 100 ns", "both",
                                flat, gen, 50, "0.55m", "1u", corner, tstep="1n", tunit=1e-6, tlabel="µs"))
        # ---- délestage ISO 16750-2 essai B (écrêté 35 V), Ri 0,5 et 4 Ω, td 400 ms, tr 10 ms
        for ri in (0.5, 4.0):
            us = 101.0
            ua = UA + 0.17 * ri
            gen = [(0, ua)] + [(t, min(ua + v, 35.0)) for t, v in S.iso_exp_pulse(0.05, us - UA, 10e-3, 400e-3, n=200)]
            res.append(scenario(f"ldB_Ri{ri:g}", f"ISO 16750-2 délestage essai B, écrêté 35 V, Ri {ri:g} Ω, 400 ms", "both",
                                None, gen, ri, "1.0", "0.5m", corner, tstep="10u", tunit=1, tlabel="s"))
        # ---- batterie inversée −14 V (régime établi ; 60 s = statique)
        res.append(scenario("inverse_14V", "Batterie inversée −14 V (régime établi)", "both",
                            [(0, 0), (1e-3, -14), (1, -14)], None, 0, "20m", "20u", corner, use_an=False))
        # ---- démarrage de secours 26 V (couvre 24 V) : régime établi
        res.append(scenario("jump_26V", "Démarrage avec batterie d'appoint +26 V (régime établi)", "both",
                            [(0, UA), (2e-3, UA), (2.5e-3, 26), (1, 26)], None, 0, "20m", "20u", corner, use_an=False))
        # ---- démarrage à froid ISO 16750-2 : 12,5 V → 6 V (15 ms) → 6,5 V (1 s, norme 10 s) → 12,5 V en 100 ms
        crank = [(0, 12.5), (0.05, 12.5), (0.055, 6.0), (0.070, 6.0), (0.075, 6.5), (1.075, 6.5), (1.175, 12.5), (1.4, 12.5)]
        res.append(scenario("crank_6V", "Démarrage à froid : chute à 6 V puis 6,5 V (ISO 16750-2)", "both",
                            crank, None, 0, "1.4", "0.2m", corner, use_an=False, tstep="10u", tunit=1, tlabel="s"))
    # ---- sensibilité : C1 réduit (100 V X7R 1206 à ~50 V : E ≈ −55 %) ou absent (fissuré) sur l'impulsion 2a +50 V
    c1_nom = P.C1
    for c1, tag in ((2.2e-6 * 0.45, "C1_1u"), (1e-12, "sansC1")):
        P.C1 = c1
        ua = UA + 0.34
        gen = [(0, ua)] + [(t, ua + v) for t, v in S.iso_exp_pulse(0.2e-3, 50, 1e-6, 50e-6)]
        res.append(scenario(f"p2a_50V_{tag}", f"Impulsion 2a +50 V, {tag}", "both", None, gen, 2, "1m", "0.5u", "haut",
                            tunit=1e-6, tlabel="µs"))
    P.C1 = c1_nom
    json.dump(res, open("out/pulses.json", "w"), indent=1, ensure_ascii=False)
    hdr = ("scénario", "coin", "VTURN max/min", "VIN max", "VIN min", "TVS crête W", "TVS mJ", "τ µs", "admis 25/85 °C W",
           "VR D1/D4", "IF max A", "VLED min", "LED <90 % (ms)", "reset", "inj. mA")
    print(" | ".join(hdr))
    for m in res:
        allow = f"{m['tvs_allow25']:.0f}/{m['tvs_allow85']:.0f}" if m["tvs_allow25"] else "—"
        print(f"{m['name']} | {m['corner']} | {m['vturn_max']:.1f}/{m['vturn_min']:.1f} | {m['vin_max']:.1f} | {m['vin_min']:.1f} | "
              f"{m['tvs_ppk']:.0f} | {m['tvs_e']*1e3:.2f} | {m['tvs_teff']*1e6:.0f} | {allow} | {m['vr_d1']:.1f}/{m['vr_d4']:.1f} | "
              f"{m['if_max']:.2f} | {m['vled_min']:.2f} | {m['led_dim_s']*1e3:.2f} | {m['mcu_reset']} | "
              f"{m['inj_pos_mA']:.2f}/{m['inj_neg_mA']:.2f}")


if __name__ == "__main__":
    main()
