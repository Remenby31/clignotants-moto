"""4. Carte et soudures : fréquence propre de la carte tenue par ses bords, règle de Steinberg pour les composants,
fils AWG 26 (fréquence propre d'un bout de fil libre, maintien).

Lancer : .venv/bin/python simulations/mecanique/pcb_fils.py -> out_pcb_fils.json, fig/fils.png
"""
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from common import MAT, FIG, HERE

IN = 25.4


def plate_ss(a, b, h, E, nu, m_area):
    """Plaque rectangulaire simplement appuyée sur ses 4 bords : f11 (Hz). mm, MPa, t/mm²."""
    D = E * h**3 / (12 * (1 - nu**2))
    return np.pi / 2 * (1 / a**2 + 1 / b**2) * np.sqrt(D / m_area)


def strip_cc(b, h, E, nu, m_area):
    """Bande infinie encastrée sur ses 2 grands bords (largeur b) : f1 = 22,37/(2π b²)·sqrt(D/m)."""
    D = E * h**3 / (12 * (1 - nu**2))
    return 22.37 / (2 * np.pi * b**2) * np.sqrt(D / m_area)


def steinberg_Zlim(B, L, h, C, r=1.0):
    """Flèche admissible (mm) au centre de la carte, 2e7 cycles (Steinberg 1988) ; entrées en mm."""
    return 0.00022 * (B / IN) / (C * (h / IN) * r * np.sqrt(L / IN)) * IN


def main():
    fr4 = MAT["fr4"]
    m_board = 0.82 + 0.63 + 0.55                  # g : FR4 + LED + composants (common.mass_props)
    a, b, h = 51.5, 8.4, 1.0
    m_area = m_board * 1e-6 / (a * b)             # t/mm²
    r = {}
    r["carte"] = dict(masse_g=m_board,
                      f_4_bords_appuyes=plate_ss(a, b, h, fr4["E"], fr4["nu"], m_area),
                      f_2_bords_appuyes_portee_7_7=plate_ss(a, 7.7, h, fr4["E"], fr4["nu"], m_area),
                      f_cases_peigne_8_6x8_4=plate_ss(8.6, 8.4, h, fr4["E"], fr4["nu"], m_area),
                      f_bande_encastree=strip_cc(7.7, h, fr4["E"], fr4["nu"], m_area))
    # carte posée sur le pad sans précharge (pad tassé) : masse sur ressort
    for Ep in (0.3, 1.0):
        k = Ep * 2 * 0.35 * 51.5 / 0.3               # N/mm
        r["carte"][f"f_sur_pad_seul_E{Ep}MPa"] = np.sqrt(k / (m_board * 1e-6)) / (2 * np.pi)
    # précharge du pad (0,15..0,7 MPa sur 36 mm²) / poids apparent de la carte à 120 g (10 g x Q 12)
    r["carte"]["precharge_N"] = [0.15 * 36.05, 0.7 * 36.05]
    r["carte"]["effort_inertie_120g_N"] = m_board * 1e-3 * 120 * 9.81
    # Steinberg : flèche réponse Z = 9,8·G/f² (pouces) ; on prend la carte la plus souple (2 bords appuyés)
    f_b = r["carte"]["f_2_bords_appuyes_portee_7_7"]
    G_in = 120.0                                  # g au niveau de la lampe (10 g x Q 12, pessimiste)
    Q_b = np.sqrt(f_b)                            # Q ≈ √f (Steinberg, cartes)
    Z = 9.8 * G_in * Q_b / f_b**2 * IN            # mm, en résonance de la carte (cas absurde mais majorant)
    comps = {"L1 FNR4018S (4 mm)": (4.0, 1.0), "U4 HTSSOP-24 (7,8 mm)": (7.8, 1.26), "U3 SOIC-8 (4,9 mm)": (4.9, 1.26),
             "LED G6SP (3,5 mm)": (3.5, 1.0), "C1 1206 (3,2 mm)": (3.2, 0.75)}
    r["steinberg"] = {"Z_reponse_mm": Z, "f_carte": f_b, "Q": Q_b,
                      **{k: dict(Z_adm_mm=steinberg_Zlim(a, L, h, C), marge=steinberg_Zlim(a, L, h, C) / Z)
                         for k, (L, C) in comps.items()}}
    # inertie des composants lourds sur leurs soudures (10 g x Q 12)
    r["inertie_composants_N"] = {"L1 ~0,12 g": 0.12e-3 * 120 * 9.81, "U4 ~0,10 g": 0.10e-3 * 120 * 9.81}
    # ---------------- fils AWG 26 silicone (7 brins de 0,16 mm, gaine Ø1,3)
    E_cu = 117_000
    EI = 7 * E_cu * np.pi * 0.16**4 / 64 + 5.0 * np.pi * (1.3**4 - 0.48**4) / 64      # N·mm²
    mpl = (7 * np.pi / 4 * 0.16**2 * 8.96e-3 + (np.pi / 4 * (1.3**2 - 0.48**2)) * 1.2e-3) * 1e-6   # t/mm
    L = np.linspace(3, 30, 100)
    f_cant = 1.875**2 / (2 * np.pi) * np.sqrt(EI / (mpl * L**4))
    f_pp = 4.730**2 / (2 * np.pi) * np.sqrt(EI / (mpl * L**4))      # encastré-encastré (fil tenu aux 2 bouts)
    r["fil"] = dict(EI_Nmm2=EI, masse_g_par_mm=mpl * 1e6,
                    f_porte_a_faux={f"{l} mm": float(1.875**2 / (2 * np.pi) * np.sqrt(EI / (mpl * l**4))) for l in (5, 8, 15, 25)},
                    L_max_pour_f_sup_700Hz_portafaux=float(np.sqrt(1.875**2 / (2 * np.pi * 700) * np.sqrt(EI / mpl))))
    # contrainte dans les brins au ras du ménisque de soudure, porte-à-faux de 15 mm, 120 g
    Lw = 15.0
    M = mpl * 120 * 9810 * Lw**2 / 2              # N·mm
    sig = M / EI * E_cu * 0.08                    # brin extérieur (r = 0,08 mm) : σ = M/EI · E · r (flexion de brins indépendants)
    r["fil"]["sigma_brin_15mm_120g_MPa"] = sig
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.loglog(L, f_cant, color="#c0392b", lw=2, label="fil libre en porte-à-faux depuis la pastille")
    ax.loglog(L, f_pp, color="#27ae60", lw=2, label="fil tenu aux 2 bouts (point de colle)")
    ax.axhspan(20, 333, color="#c0392b", alpha=0.10, lw=0); ax.text(3.2, 60, "ordres moteur 1-2", color="#c0392b", fontsize=8)
    ax.axhspan(333, 667, color="#e67e22", alpha=0.08, lw=0); ax.text(3.2, 420, "ordres 3-4", color="#e67e22", fontsize=8)
    ax.set_xlabel("longueur libre du fil (mm)"); ax.set_ylabel("1re fréquence propre (Hz)")
    ax.set_title("Fil AWG 26 silicone : rester court ou tenu (point de colle à ≤ 3-4 mm de la soudure)", fontsize=9)
    ax.grid(alpha=0.3, which="both"); ax.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(FIG / "fils.png", dpi=140); plt.close(fig)
    (HERE / "out_pcb_fils.json").write_text(json.dumps(r, indent=1, ensure_ascii=False, default=float))
    return r


if __name__ == "__main__":
    print(json.dumps(main(), indent=1, ensure_ascii=False, default=lambda v: round(float(v), 4)))
