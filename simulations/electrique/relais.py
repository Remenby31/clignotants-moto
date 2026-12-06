"""Étape 3 : interaction avec le relais clignotant 2 broches + fuite de D1 quand l'entrée clignotant flotte.
Usage : ../../.venv/bin/python relais.py → fig/relais_*.png, out/relais.json"""
import json, math
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import brentq
import params as P
import spicelib as S
from common import *

VB = 14.4   # V, batterie moteur tournant (régulateur 14,1-14,9 V)


def fw_load():
    """Charge « programme » : après un démarrage du MCU (3,3 V > BOD pendant ~2 ms), le firmware allume la position
    (6 LED blanches, 100 mA, PWM 30 % → 180 mA moyens sur VLED) tant que l'entrée clignotant est < 9 V."""
    return f"""
Bbd bootd 0 V = (V(vled)>2.7) ? 1 : 0
Rbd bootd boot 2meg
Cbd boot 0 1n
Bgate gated 0 V = ((V(boot)>0.63) && (V(vsense)>{9/5.545:.4f})) ? 1 : 0
Rgate gated amber_gate 10k
Cgate amber_gate 0 2n
Bposg posgd 0 V = ((V(boot)>0.63) && (V(vsense)*5.545<9)) ? 1 : 0
Rposg posgd posg 10k
Cposg posg 0 2n
Bposled vled 0 I = V(posg)*0.18*tanh(max(V(vled)-3.15,0)/0.44)
"""


def relay(edge=0.1e-6, t_on=1e-3, t_off=None, iq=0.0, vmin=2.0, vb=VB):
    """Relais électronique 2 broches : interrupteur B→L (front `edge`), + courant d'auto-alimentation iq tiré à travers
    la lampe quand il est ouvert (compliance : il lui faut au moins vmin entre B et L)."""
    ctrl = [(0, 0), (t_on, 0), (t_on + edge, 1)]
    if t_off:
        ctrl += [(t_off, 1), (t_off + edge, 0)]
    return f"""
Vbat bat 0 {vb}
Vrc rc 0 {S.pwl(ctrl)}
Brel bat lr I = V(rc)*(V(bat)-V(lr))/{P.RELAY_RON} + (1-V(rc))*{iq}*tanh(max(V(bat)-V(lr)-{vmin},0)/0.5)
Rrel bat lr 100meg
Rh lr hl {P.HARNESS_R}
Lh hl turn {P.HARNESS_L}
"""


def pos_input(on=True, vb=VB):
    if on:
        return f"Vpos bp 0 {vb}\nRhp bp hp {P.HARNESS_R}\nLhp hp pos {P.HARNESS_L}\n"
    return "Rposoff pos 0 1meg\n"


FW_GATE = "* porte ambre définie par fw_load()\n"
VEC = ["v(turn)", "v(vin)", "v(vled)", "i(VAd1)", "i(VAt2)", "v(vsense)", "i(Lh)"]


def inrush():
    cases = [("A", "relais ferme, position éteinte, front 0,1 µs, 14,4 V", dict(edge=0.1e-6), False, VB),
             ("B", "relais ferme, position éteinte, front 5 µs", dict(edge=5e-6), False, VB),
             ("C", "relais ferme, position allumée", dict(edge=0.1e-6), True, VB),
             ("D", "relais ferme sous 26 V (démarrage de secours)", dict(edge=0.1e-6, vb=26), False, 26)]
    out = []
    fig, ax = plt.subplots(3, 1, figsize=(7.2, 6.6), sharex=True)
    cols = [BLUE, ORANGE, AQUA, MAGENTA]
    for (tag, lab, kw, pos, vb), col in zip(cases, cols):
        net = S.models() + S.board() + relay(t_on=0.2e-3, **kw) + pos_input(pos, vb) + "Rpd_x turn 0 1e9\n"
        r = S.run(f"inrush_{tag}", net, VEC, "4m", "20n", "0.5u")
        t, il, vin, vl, vt = r["time"], r["i(Lh)"], r["v(vin)"], r["v(vled)"], r["v(turn)"]
        frac = led_fraction(vl)
        t90 = t[np.argmax(frac > 0.9)] - 0.2e-3 if (frac > 0.9).any() else float("nan")
        m = dict(case=tag, label=lab, i_peak=float(il.max()), vin_peak=float(vin.max()), vturn_peak=float(vt.max()),
                 tvs_peak_A=float(r["i(VAt2)"].max()), t_led90_ms=t90 * 1e3, i_steady=float(il[-1]),
                 charge_uC=float(np.trapezoid(np.clip(il[(t > 0.2e-3) & (t < 0.25e-3)], 0, None), t[(t > 0.2e-3) & (t < 0.25e-3)]) * 1e6))
        out.append(m)
        x = (t - 0.2e-3) * 1e3
        ax[0].plot(x, il, color=col, lw=1.2, label=f"{tag} : {lab}")
        ax[1].plot(x, vin, color=col, lw=1.2)
        ax[2].plot(x, vl, color=col, lw=1.2)
    ax[0].set_ylabel("courant dans le fil (A)")
    ax[0].legend(loc="upper right", fontsize=7)
    ax[0].set_title("Mise sous tension par le relais : appel de courant, VIN, VLED", loc="left", fontsize=10)
    ax[1].set_ylabel("VIN (V)")
    limit(ax[1], 60, "60 V maxi LMR16006")
    ax[2].set_ylabel("VLED (V)")
    ax[2].set_xlabel("temps après fermeture du relais (ms)")
    ax[0].set_xlim(-0.1, 3.8)
    fig.tight_layout(); fig.savefig("fig/relais_appel.png"); plt.close(fig)
    # zoom sur les 30 premières µs
    fig, ax = plt.subplots(2, 1, figsize=(7.2, 4.6), sharex=True)
    for (tag, lab, kw, pos, vb), col in zip(cases, cols):
        d = np.loadtxt(f"out/inrush_{tag}.dat", skiprows=1)
        hdr = open(f"out/inrush_{tag}.dat").readline().split()
        t = d[:, 0]; il = d[:, hdr.index("i(Lh)")]; vin = d[:, hdr.index("v(vin)")]
        sel = (t > 0.199e-3) & (t < 0.24e-3)
        ax[0].plot((t[sel] - 0.2e-3) * 1e6, il[sel], color=col, lw=1.2, label=tag)
        ax[1].plot((t[sel] - 0.2e-3) * 1e6, vin[sel], color=col, lw=1.2)
    ax[0].set_ylabel("courant (A)"); ax[0].legend(ncol=4)
    ax[0].set_title("Zoom : charge de C1/C2 par le faisceau (1,5 m, 2 µH, 0,15 Ω)", loc="left", fontsize=10)
    ax[1].set_ylabel("VIN (V)"); ax[1].set_xlabel("temps (µs)")
    fig.tight_layout(); fig.savefig("fig/relais_appel_zoom.png"); plt.close(fig)
    return out


def relay_off_current():
    """Relais ouvert qui s'alimente à travers la lampe : tension du fil clignotant et réaction de la carte."""
    res = []
    # (1) position allumée : D1 bloquée (VIN ≈ 14 V via D4), le fil ne voit que 122 kΩ (+ tirage éventuel) → analytique
    iqs = np.logspace(-5, -1.7, 200)
    pulls = [("aucun (122 kΩ seuls)", None), ("R 10 kΩ sur la carte", 10e3), ("1 kΩ dans le faisceau", 1e3),
             ("470 Ω dans le faisceau", 470.0)]
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    for (lab, rp), col in zip(pulls, [BLUE, ORANGE, AQUA, MAGENTA]):
        req = 1 / (1 / (P.R4 + P.R5) + (1 / rp if rp else 0))
        v = np.minimum(iqs * req, VB - 2.0)
        ax.semilogx(iqs * 1e3, v, color=col, label=lab)
        for iq in (1e-4, 1e-3, 3e-3, 1e-2):
            res.append(dict(position="allumée", pulldown=lab, iq_mA=iq * 1e3, v_turn_off=float(min(iq * req, VB - 2))))
    th = thresholds()
    ax.axhspan(th["v_off_min"], th["v_on_max"], color="#f2a600", alpha=0.15, lw=0)
    limit(ax, th["v_off_min"], f"{th['v_off_min']:.1f} V : seuil « fin d'éclat » le plus bas")
    ax.set_xlabel("courant d'auto-alimentation du relais ouvert (mA)")
    ax.set_ylabel("tension du fil clignotant, relais ouvert (V)")
    ax.set_title("Position allumée : le fil reste-t-il sous le seuil de fin d'éclat ?", loc="left", fontsize=10)
    ax.legend(loc="upper left")
    fig.tight_layout(); fig.savefig("fig/relais_courant_repos.png"); plt.close(fig)
    # (2) position éteinte : la carte peut-elle démarrer sur ce courant ? (ngspice, 0,6 s)
    fig, ax = plt.subplots(2, 1, figsize=(7.2, 5.2), sharex=True)
    for iq, col in zip((1e-3, 3e-3, 10e-3, 30e-3), [BLUE, ORANGE, AQUA, MAGENTA]):
        net = S.models() + S.board(gate=FW_GATE) + relay(t_on=10, iq=iq) + pos_input(False) + fw_load()
        r = S.run(f"iq_{iq*1e3:g}mA", net, VEC + ["v(boot)"], "0.6", "2u", "20u")
        t, vl, vt = r["time"], r["v(vled)"], r["v(turn)"]
        boots = int(np.sum(np.diff((r["v(boot)"] > 0.63).astype(int)) == 1))
        lit = dur_below(t, -(vl - 3.15), -0.3) / t[-1]      # fraction du temps où VLED > 3,45 V (position visible)
        res.append(dict(position="éteinte", pulldown="aucun", iq_mA=iq * 1e3, v_turn_max=float(vt.max()),
                        vled_max=float(vl.max()), boots=boots, frac_vled_gt_3v45=float(lit)))
        ax[0].plot(t, vt, color=col, lw=1.1, label=f"{iq*1e3:g} mA")
        ax[1].plot(t, vl, color=col, lw=1.1)
    ax[0].set_ylabel("fil clignotant (V)"); ax[0].legend(ncol=4, title="courant du relais ouvert", fontsize=7)
    ax[0].set_title("Position éteinte, relais ouvert : la carte se réveille-t-elle ?", loc="left", fontsize=10)
    ax[1].set_ylabel("VLED (V)"); ax[1].set_xlabel("temps (s)")
    limit(ax[1], 2.7, "2,7 V : MCU vivant")
    fig.tight_layout(); fig.savefig("fig/relais_reveil.png"); plt.close(fig)
    return res


def thresholds(vdd=P.VDD, tol=P.VDD_TOL, r=0.01, lsb=P.ADC_TUE_LSB):
    """Seuils réels (tension du fil) des comparaisons firmware, au pire des tolérances."""
    def v(code, vdd_, r4, r5, dl):
        return (code + dl) / 1024 * vdd_ * (r4 + r5) / r5
    vals_on, vals_off = [], []
    for s1 in (-1, 1):
        for s2 in (-1, 1):
            for s3 in (-1, 1):
                for s4 in (-1, 1):
                    args = (vdd * (1 + s1 * tol), P.R4 * (1 + s2 * r), P.R5 * (1 + s3 * r), s4 * lsb)
                    vals_on.append(v(P.VIN_ON_ADC + 1, *args))
                    vals_off.append(v(P.VIN_OFF_ADC, *args))
    nom_on = v(P.VIN_ON_ADC + 1, vdd, P.R4, P.R5, 0)
    nom_off = v(P.VIN_OFF_ADC, vdd, P.R4, P.R5, 0)
    return dict(v_on_nom=nom_on, v_on_min=min(vals_on), v_on_max=max(vals_on),
                v_off_nom=nom_off, v_off_min=min(vals_off), v_off_max=max(vals_off),
                v_sat_min=1023 / 1024 * vdd * (1 - tol) * (P.R4 * (1 - r) + P.R5 * (1 + r)) / (P.R5 * (1 + r)))


def leakage():
    """Entrée clignotant en l'air, position allumée (VIN ≈ 13,9 V) : la fuite inverse de D1 remonte le fil.
    Équilibre : I_R(VIN − V) = V / R_bas. Modèle de fuite E (voir params)."""
    vin = VB - 0.5
    temps = np.linspace(-30, 125, 63)

    def ir(vr, T, typ, kind):
        if kind == "schottky":
            i0 = P.D_IR_100V_25C * (P.D_IR_TYP_FACTOR if typ else 1)
            return i0 * (max(vr, 0) / 100) ** P.D_IR_VEXP * 2 ** ((T - 25) / P.D_IR_DOUBLING_K)
        # diode silicium 1 A type 1N4007W / S1M en SOD-123F : 5 µA max à 25 °C et VRRM, ×10 à 100 °C (E)
        i0 = 5e-6 * (0.2 if typ else 1)
        return i0 * (max(vr, 0) / 1000) ** 0.3 * 10 ** ((T - 25) / 75)

    def v_eq(T, typ, rpd, kind):
        f = lambda v: ir(vin - v, T, typ, kind) - v / rpd
        return brentq(f, 0, vin)

    th = thresholds()
    opts = [("DS110W, 122 kΩ (actuel), fuite maxi", "schottky", False, None, BLUE, "-"),
            ("DS110W, 122 kΩ (actuel), fuite typique", "schottky", True, None, BLUE, ":"),
            ("DS110W + 10 kΩ, fuite maxi", "schottky", False, 10e3, ORANGE, "-"),
            ("DS110W + 10 kΩ, fuite typique", "schottky", True, 10e3, ORANGE, ":"),
            ("diode Si 1 A (S1M/1N4007W), 122 kΩ, maxi", "si", False, None, GREEN, "-")]
    res = {}
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    for lab, kind, typ, rp, col, ls in opts:
        req = 1 / (1 / (P.R4 + P.R5) + (1 / rp if rp else 0))
        v = np.array([v_eq(T, typ, req, kind) for T in temps])
        ax.plot(temps, v, color=col, ls=ls, label=lab)
        cross = temps[np.argmax(v > th["v_on_min"])] if (v > th["v_on_min"]).any() else None
        res[lab] = dict(v25=float(v[np.argmin(abs(temps - 25))]), v85=float(v[np.argmin(abs(temps - 85))]),
                        v110=float(v[np.argmin(abs(temps - 110))]), T_fausse_detection=None if cross is None else float(cross))
    ax.axhspan(th["v_on_min"], vin, color=CRIT, alpha=0.08, lw=0)
    limit(ax, th["v_on_min"], f"{th['v_on_min']:.1f} V : faux « éclat » possible au-dessus")
    ax.set_xlabel("température de la carte (°C)")
    ax.set_ylabel("tension du fil clignotant en l'air (V)")
    ax.set_title("Position allumée, fil clignotant en l'air : fuite inverse de D1", loc="left", fontsize=10)
    ax.legend(loc="upper left", fontsize=7)
    fig.tight_layout(); fig.savefig("fig/fuite_D1.png"); plt.close(fig)
    return res


def input_iv():
    """Courant tiré sur le fil clignotant quand on monte lentement sa tension (position éteinte), firmware compris."""
    net = S.models() + S.board(gate=FW_GATE) + f"Vt ts 0 PWL(0 0 2 16)\nRts ts turn 0.05\n" + pos_input(False) + fw_load()
    r = S.run("iv_entree", net, ["v(turn)", "i(Vt)", "v(vin)", "v(vled)", "v(boot)"], "2", "20u", "200u")
    v, i = r["v(turn)"], -r["i(Vt)"]
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    ax.semilogy(v, np.maximum(i, 1e-7) * 1e3, color=BLUE)
    ax.set_xlabel("tension du fil clignotant (V), montée lente 8 V/s")
    ax.set_ylabel("courant tiré (mA)")
    ax.set_title("Impédance d'entrée de la carte (position éteinte)", loc="left", fontsize=10)
    fig.tight_layout(); fig.savefig("fig/entree_iv.png"); plt.close(fig)
    pts = {}
    for vv in (1, 2, 3, 3.8, 4.5, 6, 9, 12, 14):
        k = np.argmin(abs(v - vv)); pts[f"{vv:g} V"] = float(i[k] * 1e3)
    return pts


def relay_open():
    """Ouverture du relais en plein éclat (position éteinte) : retour inductif du faisceau sur TURN_RAW, chute de VIN."""
    net = S.models() + S.board() + relay(t_on=0.1e-3, t_off=2e-3, edge=0.1e-6) + pos_input(False)
    r = S.run("relais_ouverture", net, VEC, "3m", "10n", "0.5u")
    t, vt, vin, vl = r["time"], r["v(turn)"], r["v(vin)"], r["v(vled)"]
    sel = t > 2e-3
    frac = led_fraction(vl)
    t_off_led = t[sel][np.argmax(frac[sel] < 0.1)] - 2e-3 if (frac[sel] < 0.1).any() else float("nan")
    t_vs = t[sel][np.argmax(vt[sel] < 6.67)] - 2e-3 if (vt[sel] < 6.67).any() else float("nan")
    return dict(vturn_min=float(vt[sel].min()), inj_neg_mA=injection(vt[sel])[1] * 1e3,
                t_led_off_us=t_off_led * 1e6, t_turn_below_6v67_us=t_vs * 1e6)


def main():
    out = dict(ouverture=relay_open(), inrush=inrush(), relay_off=relay_off_current(), thresholds=thresholds(), leakage=leakage(), iv=input_iv())
    json.dump(out, open("out/relais.json", "w"), indent=1, ensure_ascii=False)
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
