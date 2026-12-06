"""1. Vibrations : excitation moteur/route, fréquences propres lampe + tige + platine, contraintes dynamiques.

Modèle 1D (un plan de flexion) : base moto -> platine (ressort de rotation k_p + ressort de translation) ->
tige inox creuse (poutre d'Euler-Bernoulli, 6 éléments) -> liaison filetée dans la bague (ressort de rotation k_thr,
« goupille sur fondation de Winkler ») -> lampe rigide (masse, CdG, inertie tirés des STL v2.1).
Le corps de lampe lui-même est traité en 3D dans fea3d.py (ses propres modes sont bien plus hauts).

Lancer : .venv/bin/python simulations/mecanique/vibration.py  -> fig/campbell.png, fig/frf_tige.png, out_vibration.json
"""
import json
import numpy as np
import scipy.linalg as sla
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from common import (MAT, FIG, HERE, X_COLLAR, WASHER_T, STEM_I_STIFF, STEM_Z_ROOT, STEM_OD, STEM_ID, PLATE_CASES,
                    mass_props)

G = 9.81
E_ST = MAT["a2"]["E"]
E_AL = MAT["al6061"]["E"]

# ------------------------------------------------------------------ excitation
RPM_IDLE, RPM_MAX = 1200, 10_000          # ralenti ~1200, limiteur ~10 000-10 500 (MT-07 CP2)
ORDERS = {0.5: "0,5 (cycle 4 temps)", 1: "1 (couple primaire résiduel, combustion)", 1.5: "1,5",
          2: "2 (couple secondaire du 270°, combustion)", 3: "3", 4: "4"}
ROAD = (5, 50)                            # route : suspension, saut de roue, pavés


def plate_ktheta(E, t, w, L):
    """Rotation de la platine en porte-à-faux sous un moment (flexion hors plan) : k = E·I/L (N·mm/rad)."""
    return E * w * t**3 / 12 / L


def thread_ktheta(beta=0.5, L=4.2, E=E_AL):
    """Liaison filetée en flexion = goupille rigide de longueur L sur fondation de Winkler k_w = beta·E (N/mm²).
    Rotation sous moment : theta = 12 M / (k_w L³). L = 3 mm de filet plein + 1,2 mm (filet partiel côté corps +
    gorge Ø8,1 du capot remplie de Loctite 638). beta 0,25..1 (filets + film de colle : incertain, à mesurer)."""
    kw = beta * E
    return kw * L**3 / 12, kw * L       # (N·mm/rad, N/mm)


def beam_el(EI, L, mpl):
    k = EI / L**3 * np.array([[12, 6 * L, -12, 6 * L], [6 * L, 4 * L * L, -6 * L, 2 * L * L],
                              [-12, -6 * L, 12, -6 * L], [6 * L, 2 * L * L, -6 * L, 4 * L * L]])
    m = mpl * L / 420 * np.array([[156, 22 * L, 54, -13 * L], [22 * L, 4 * L * L, 13 * L, -3 * L * L],
                                  [54, 13 * L, 156, -22 * L], [-13 * L, -3 * L * L, -22 * L, 4 * L * L]])
    return k, m


def build(k_p, t_p, k_thr, kt_thr, lamp, rigid_washer=False, k_bike=np.inf, ne=6):
    """Matrices K (N/mm), M (t = 1e3 kg ; on travaille en N, mm, t) du système.
    DDL : [v_P, th_P, ..., v_S, th_S, v_L, th_L] ; P = face de l'écrou, S = milieu de l'engagement, L = lampe en S."""
    M_l, xcg, Jcg = lamp
    x_n = X_COLLAR - WASHER_T - t_p      # face d'appui de l'écrou (dos de la platine)
    x_e = -0.9                           # milieu de l'engagement fileté (x -3 .. 1,2)
    Ls = x_e - x_n
    EI = E_ST * STEM_I_STIFF * (1e4 if rigid_washer else 1.0)
    mpl = np.pi / 4 * (STEM_OD**2 - STEM_ID**2) * MAT["a2"]["rho"] * 1e-3 * 1e-3   # t/mm
    n_beam = ne + 1
    ndof = 2 * n_beam + 2
    K = np.zeros((ndof, ndof)); Mm = np.zeros((ndof, ndof))
    le = Ls / ne
    for e in range(ne):
        k, m = beam_el(EI, le, mpl)
        i = 2 * e
        K[i:i + 4, i:i + 4] += k; Mm[i:i + 4, i:i + 4] += m
    # platine (et moto en série) sur le nœud P
    kp = 1 / (1 / k_p + (0 if np.isinf(k_bike) else 1 / k_bike))
    K[0, 0] += 1e6          # translation dans le plan de la platine : très raide
    K[1, 1] += kp
    # liaison filetée S <-> L
    s, l = 2 * ne, 2 * ne + 2
    kthr = 1e12 if rigid_washer else k_thr
    ktt = 1e12 if rigid_washer else kt_thr
    for (a, b, kk) in ((s, l, ktt), (s + 1, l + 1, kthr)):
        K[a, a] += kk; K[b, b] += kk; K[a, b] -= kk; K[b, a] -= kk
    # lampe rigide, point de référence en S (x_e), CdG à e = xcg - x_e
    e = xcg - x_e
    m_t = M_l * 1e-6           # g -> t
    J_t = Jcg * 1e-6           # g·mm² -> t·mm²
    Mm[l:l + 2, l:l + 2] += np.array([[m_t, m_t * e], [m_t * e, J_t + m_t * e * e]])
    return K, Mm, dict(x_n=x_n, x_e=x_e, s=s, l=l, kp=kp, kthr=kthr, e=e)


def modes(K, Mm):
    w2, V = sla.eigh(K, Mm)
    return np.sqrt(np.abs(w2)) / (2 * np.pi), V


def frf(K, Mm, info, f, zeta=0.03, k_p=None):
    """Réponse à 1 g de base (translation latérale). Retourne |M_écrou| et |M_filet| (N·mm/g), |a_lampe| (g/g)."""
    w2, V = sla.eigh(K, Mm)
    r = np.zeros(len(K)); r[0::2] = 1.0       # translation rigide
    gam = V.T @ Mm @ r
    out_nut, out_thr, out_acc = [], [], []
    s, l = info["s"], info["l"]
    for fi in f:
        w = 2 * np.pi * fi
        q = -gam * G * 1e3 / (w2 - w * w + 2j * zeta * np.sqrt(np.abs(w2)) * w)   # 1 g = 9810 mm/s²
        u = V @ q                                       # déplacement relatif
        out_nut.append(abs(info["kp"] * u[1]))          # moment transmis à la platine = moment au pied de tige
        out_thr.append(abs(info["kthr"] * (u[l + 1] - u[s + 1])) if info["kthr"] < 1e11 else np.nan)
        v_cg = u[l] + info["e"] * u[l + 1]               # déplacement relatif du CdG
        out_acc.append(abs(1 + (-w * w * v_cg) / (G * 1e3)))   # accélération absolue du CdG de la lampe (g)
    return np.array(out_nut), np.array(out_thr), np.array(out_acc)


def main():
    M_l, cg, J, _ = mass_props(x_cut=X_COLLAR - WASHER_T)
    lamp = (M_l, cg[0], J[1, 1])           # flexion : inertie autour de Y (≈ Z)
    res = dict(lamp_mass_g=M_l, lamp_cg_x=cg[0], J_cg_gmm2=J[1, 1])
    k_thr, kt_thr = thread_ktheta(0.5)
    k_thr_lo, kt_lo = thread_ktheta(0.25)
    k_thr_hi, kt_hi = thread_ktheta(1.0)
    res["k_thread_Nm_per_rad"] = [k_thr_lo / 1e3, k_thr / 1e3, k_thr_hi / 1e3]
    res["k_stem_Nm_per_rad"] = E_ST * STEM_I_STIFF / 5.5 / 1e3

    cases = []
    for name, (E, t, w, L) in PLATE_CASES.items():
        kp = plate_ktheta(E, t, w, L)
        row = dict(plate=name, k_plate_Nm=kp / 1e3)
        for wname, rigid in (("rondelle caoutchouc", False), ("rondelle rigide", True)):
            fs = []
            for (kt, ktt) in ((k_thr_lo, kt_lo), (k_thr, kt_thr), (k_thr_hi, kt_hi)):
                K, Mm, info = build(kp, t, kt, ktt, lamp, rigid_washer=rigid)
                f, _ = modes(K, Mm)
                fs.append(f[0])
                if rigid:
                    break
            row[wname] = fs
        # platine infiniment raide : limite haute (tige + filet seuls)
        cases.append(row)
    K, Mm, info = build(1e12, 4.0, k_thr, kt_thr, lamp)
    res["f1_platine_infinie_caoutchouc"] = modes(K, Mm)[0][0]
    K, Mm, info = build(1e12, 4.0, k_thr, kt_thr, lamp, rigid_washer=True)
    res["f1_platine_infinie_rigide"] = modes(K, Mm)[0][0]
    res["cases"] = cases

    # ---------------- balayage : f1 en fonction de la raideur de la platine (+ support moto)
    kps = np.logspace(1, 4, 60) * 1e3     # 10 .. 10 000 N·m/rad
    f_soft = [modes(*build(k, 4.0, k_thr, kt_thr, lamp)[:2])[0][0] for k in kps]
    f_soft_lo = [modes(*build(k, 4.0, k_thr_lo, kt_lo, lamp)[:2])[0][0] for k in kps]
    f_rig = [modes(*build(k, 4.0, k_thr, kt_thr, lamp, rigid_washer=True)[:2])[0][0] for k in kps]

    # ---------------- Campbell
    rpm = np.linspace(RPM_IDLE, RPM_MAX, 200)
    fig, ax = plt.subplots(1, 2, figsize=(13, 5.2), gridspec_kw=dict(width_ratios=[1.15, 1]))
    a = ax[0]
    for o, lab in ORDERS.items():
        a.plot(rpm, o * rpm / 60, lw=2.2 if o in (1, 2) else 1, color="#c0392b" if o in (1, 2) else "#999",
               ls="-" if o in (1, 2) else "--")
        a.text(RPM_MAX + 80, o * RPM_MAX / 60, f"ordre {o:g}", va="center", fontsize=8)
    a.axhspan(*ROAD, color="#7fb3d5", alpha=0.35, lw=0)
    a.text(1300, 30, "route 5-50 Hz", fontsize=8, color="#1f4e79")
    colors = {"alu 5 mm": "#1e8449", "alu 3 mm": "#27ae60", "acier 2 mm (tôle pliée)": "#2471a3",
              "PETG imprimé 5 mm": "#d35400"}
    for c in cases:
        lo, mid, hi = c["rondelle caoutchouc"]
        a.axhspan(lo, hi, color=colors[c["plate"]], alpha=0.18, lw=0)
        a.axhline(mid, color=colors[c["plate"]], lw=1.6,
                  label=f"f1 {c['plate']} + rondelle caoutchouc : {mid:.0f} Hz ({lo:.0f}-{hi:.0f})")
    a.legend(fontsize=7, loc="lower right")
    a.set_yscale("log"); a.set_ylim(5, 3000); a.set_xlim(1000, 11800)
    a.set_xlabel("régime moteur (tr/min)"); a.set_ylabel("fréquence (Hz)")
    a.set_title("Campbell : ordres moteur CP2 vs 1er mode de la lampe sur sa platine", fontsize=10)
    a.grid(alpha=0.3, which="both")
    b = ax[1]
    b.plot(kps / 1e3, f_soft, color="#7d3c98", lw=2, label="rondelle caoutchouc, filet β = 0,5")
    b.plot(kps / 1e3, f_soft_lo, color="#7d3c98", lw=1, ls="--", label="rondelle caoutchouc, filet β = 0,25")
    b.plot(kps / 1e3, f_rig, color="#1e8449", lw=2, label="rondelle rigide (bague plaquée)")
    b.axhspan(20, 333, color="#c0392b", alpha=0.12, lw=0)
    b.text(12, 230, "ordres 1 et 2 : 20-333 Hz", color="#c0392b", fontsize=8)
    b.axhline(333 * 1.41, color="#c0392b", ls=":", lw=1)
    b.text(12, 333 * 1.41 * 1.05, "√2 × 333 Hz", color="#c0392b", fontsize=8)
    for c in cases:
        b.axvline(c["k_plate_Nm"], color=colors[c["plate"]], lw=1, ls="-.")
        b.text(c["k_plate_Nm"] * 1.05, 12, c["plate"], rotation=90, fontsize=7, color=colors[c["plate"]])
    b.set_xscale("log"); b.set_yscale("log"); b.set_ylim(10, 5000)
    b.set_xlabel("raideur en rotation platine + support moto (N·m/rad)"); b.set_ylabel("f1 (Hz)")
    b.set_title("1er mode selon la raideur de la platine", fontsize=10)
    b.legend(fontsize=8, loc="lower right"); b.grid(alpha=0.3, which="both")
    fig.tight_layout(); fig.savefig(FIG / "campbell.png", dpi=150); plt.close(fig)

    # ---------------- réponse dynamique et fatigue
    f = np.logspace(np.log10(5), np.log10(2000), 600)
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.8))
    fr = {}
    for name in ("alu 5 mm", "alu 3 mm", "PETG imprimé 5 mm"):
        E, t, w, L = PLATE_CASES[name]
        kp = plate_ktheta(E, t, w, L)
        K, Mm, info = build(kp, t, k_thr, kt_thr, lamp)
        mn, mt, acc = frf(K, Mm, info, f)
        fr[name] = dict(M_nut_peak=float(mn.max()), f_peak=float(f[mn.argmax()]), M_thr_peak=float(np.nanmax(mt)),
                        Q=float(acc.max()), M_nut_quasistatic=float(mn[0]))
        ax[0].loglog(f, mn / STEM_Z_ROOT, color=colors[name], label=f"{name} : contrainte pied de tige")
        ax[1].loglog(f, acc, color=colors[name], label=name)
    ax[0].axvspan(20, 333, color="#c0392b", alpha=0.10, lw=0)
    ax[0].set_xlabel("fréquence (Hz)"); ax[0].set_ylabel("σ nominale au fond de filet (MPa par g d'entrée)")
    ax[0].set_title("Flexion de la tige pour 1 g sinus à la base (ζ = 3 %)", fontsize=10)
    ax[0].grid(alpha=0.3, which="both"); ax[0].legend(fontsize=8)
    ax[1].axvspan(20, 333, color="#c0392b", alpha=0.10, lw=0)
    ax[1].set_xlabel("fréquence (Hz)"); ax[1].set_ylabel("accélération de la lampe / accélération de base")
    ax[1].set_title("Transmissibilité (amplification au CdG de la lampe)", fontsize=10)
    ax[1].grid(alpha=0.3, which="both"); ax[1].legend(fontsize=8)
    fig.tight_layout(); fig.savefig(FIG / "frf_tige.png", dpi=150); plt.close(fig)
    res["frf_1g"] = fr

    # quasi-statique et pire cas en résonance
    Kf = 4.0                     # facteur d'entaille de fatigue d'un filet (roulé 3, taillé 4 : prudent)
    sig_allow_a = 40.0           # amplitude admissible nominale d'un filet inox (VDI 2230 ~54 MPa acier roulé ; -25 %)
    lev = 10.0                   # 10 g sinus (niveau prudent demandé)
    # pire cas réaliste : 3 g à la base (crêtes moto) amplifiés par Q en résonance (platine imprimée)
    out = {}
    for name, d in fr.items():
        sig_qs = d["M_nut_quasistatic"] / STEM_Z_ROOT * lev
        sig_res = d["M_nut_peak"] / STEM_Z_ROOT * 3.0
        out[name] = dict(sigma_10g_quasistatic=sig_qs, sigma_3g_resonance=sig_res,
                         marge_10g=sig_allow_a / sig_qs, marge_3g_res=sig_allow_a / sig_res)
    res["fatigue_tige"] = dict(Kf=Kf, sigma_a_admissible_nominale=sig_allow_a, cas=out)

    # ---------------- bague alu : moment au filet -> contrainte dans la paroi (section bague, W mini 134 mm3)
    W_collar = 134.5
    m10 = M_l * 1e-3 * 10 * G * (cg[0] - (-0.9))         # N·mm sous 10 g (g -> kg, mm)
    res["bague"] = dict(M_10g_Nmm=m10, sigma_nom=m10 / W_collar, sigma_loc_Kt3=3 * m10 / W_collar,
                        pression_filet_10g=6 * m10 / (8 * 4.2**2))
    (HERE / "out_vibration.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float))
    return res


if __name__ == "__main__":
    r = main()
    print(f"Lampe mobile {r['lamp_mass_g']:.2f} g, CdG x = {r['lamp_cg_x']:.1f} mm, J_cg = {r['J_cg_gmm2']:.0f} g·mm²")
    print(f"k filet (β .25/.5/1) = {np.round(r['k_thread_Nm_per_rad'], 0)} N·m/rad ; k tige seule (5,5 mm) = "
          f"{r['k_stem_Nm_per_rad']:.0f} N·m/rad")
    print(f"f1 platine infiniment raide : caoutchouc {r['f1_platine_infinie_caoutchouc']:.0f} Hz, "
          f"rigide {r['f1_platine_infinie_rigide']:.0f} Hz")
    for c in r["cases"]:
        lo, mid, hi = c["rondelle caoutchouc"]
        print(f"  {c['plate']:26s} k_p = {c['k_plate_Nm']:7.1f} N·m/rad  f1 caoutchouc {mid:5.0f} Hz ({lo:.0f}-{hi:.0f})"
              f"  rigide {c['rondelle rigide'][0]:5.0f} Hz")
    for n, d in r["frf_1g"].items():
        print(f"  FRF {n:20s} pic {d['f_peak']:.0f} Hz, Q = {d['Q']:.1f}, M pied {d['M_nut_peak']:.0f} N·mm/g "
              f"(quasi-statique {d['M_nut_quasistatic']:.1f})")
    print(json.dumps(r["fatigue_tige"], indent=1, default=float))
    print(r["bague"])
