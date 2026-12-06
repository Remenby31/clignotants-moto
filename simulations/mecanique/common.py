"""Données communes de l'étude mécanique : matériaux, géométrie (instantané CAO v2.1), masses.

Unités internes : mm, N, MPa, g (sauf mention). Les valeurs « estimées » portent leur source ou leur hypothèse.
Le boîtier vient de hardware/boitier/out (copié dans simulations/mecanique/cad_snapshot le 2026-12-05 21:39, v2.1).
"""
from pathlib import Path
import numpy as np

HERE = Path(__file__).parent
SNAP = HERE / "cad_snapshot"
FIG = HERE / "fig"
FIG.mkdir(exist_ok=True)

# ------------------------------------------------------------------ matériaux
# E [MPa], nu, rho [g/mm3], alpha [1/K]
MAT = {
    # Al 6061-T6 : ASM / MatWeb (E 68,9 GPa, Rp0,2 276, Rm 310, cisaillement ult. 207, fatigue 96,5 MPa @ 5e8 R=-1)
    "al6061": dict(E=68_900, nu=0.33, rho=2.70e-3, alpha=23.6e-6, Rp=276, Rm=310, tau_u=207, fat=96.5),
    # Inox A2 (304) : E 193 GPa. Classes ISO 3506-1 : A2-70 Rp 450 / Rm 700 ; A2-50 Rp 210 / Rm 500
    "a2": dict(E=193_000, nu=0.29, rho=7.93e-3, alpha=17.3e-6, Rp70=450, Rm70=700, Rp50=210, Rm50=500),
    # PMMA coulé : E 3,0 GPa à 20 °C (≈ 1,5 GPa vers 80-90 °C, Tg ≈ 105 °C), alpha ≈ 70 ppm/K
    "pmma": dict(E=3_000, nu=0.37, rho=1.19e-3, alpha=70e-6),
    # Résine SLA (8001 / blanche) : E ≈ 2,5 GPa, alpha 70-100 ppm/K (hypothèse, pas de fiche CTE trouvée)
    "resin": dict(E=2_500, nu=0.38, rho=1.19e-3, alpha=85e-6),
    # FR4 4 couches 1,0 mm : E plan ≈ 22 GPa, alpha plan 14-17 ppm/K
    "fr4": dict(E=22_000, nu=0.15, rho=1.90e-3, alpha=16e-6),
    # Dow 7091 : traction 2,5 MPa, allongement 680 % (fiche Dow) ; module estimé à partir de la dureté
    # Shore A 32 (relation de Gent) ≈ 1,2 MPa ; densité 1,40
    "dow7091": dict(E=1.2, nu=0.49, rho=1.40e-3, sigma_t=2.5, elong=6.8),
}


def gent_E_from_shoreA(S):
    """Module d'Young (MPa) d'un élastomère à partir de la dureté Shore A (A. N. Gent, 1958)."""
    return 0.0981 * (56 + 7.62336 * S) / (0.137505 * (254 - 2.54 * S))


# ------------------------------------------------------------------ géométrie (repère hardware/interface-carte-boitier.md, mm)
X_COLLAR = -3.0        # face de la bague côté moto
WASHER_T = 1.5         # rondelle caoutchouc Ø11/8,2
STEM_X0, STEM_X1 = -20.0, 1.1
STEM_OD, STEM_ID = 7.97, 4.0
M8_P = 1.25
M8_D2 = 7.188          # diamètre sur flancs nominal (ISO 724)
M8_D3 = 6.466          # diamètre à fond de filet extérieur (ISO 724)
M8_AS = 36.6           # section résistante M8 pleine
THREAD_FULL = 3.0      # filet plein dans la bague (x -3..0)
THREAD_PART = 1.2      # filet partiel x 0..1,2 (moitié corps seulement, au-dessus de Y = -1)
NUT_H = 6.5            # écrou M8 ISO 4032
NUT_AF = 13.0
X_TIP = 60.0

# Platine du commerce : hypothèses (R&G IA0019BK : alu usiné ; épaisseur non publiée -> 3 à 5 mm)
PLATE_CASES = {
    # nom : (E MPa, épaisseur t, largeur w, porte-à-faux L trou M8 -> vis de fixation, mm)
    "alu 5 mm": (69_000, 5.0, 20.0, 20.0),
    "alu 3 mm": (69_000, 3.0, 20.0, 20.0),
    "acier 2 mm (tôle pliée)": (200_000, 2.0, 20.0, 25.0),
    "PETG imprimé 5 mm": (2_000, 5.0, 20.0, 20.0),
}


def tube_I(do, di):
    return np.pi / 64 * (do**4 - di**4)


# section de la tige filetée creuse : rigidité avec d ≈ (d2+d3)/2, contrainte au fond de filet d3
STEM_D_STIFF = (M8_D2 + M8_D3) / 2
STEM_I_STIFF = tube_I(STEM_D_STIFF, STEM_ID)
STEM_I_ROOT = tube_I(M8_D3, STEM_ID)
STEM_Z_ROOT = STEM_I_ROOT / (M8_D3 / 2)
STEM_A_ROOT = M8_AS - np.pi / 4 * STEM_ID**2   # section résistante en traction (As - alésage)


# ------------------------------------------------------------------ masses (STL + estimations)
DENS = dict(body=2.70e-3, cover=2.70e-3, lens=1.19e-3, comb=1.19e-3, stem=7.93e-3, pad=3.0e-3, washer=1.2e-3)


def mass_props(x_cut=None):
    """Masse (g), centre de gravité (mm) et inertie (g·mm², au CdG) de la lampe.

    x_cut : on ne garde de la tige que la partie x > x_cut (la partie serrée dans la platine ne bouge pas).
    Retourne aussi le détail par pièce.
    """
    import trimesh
    items = []
    for n, rho in DENS.items():
        if n == "washer" or (n == "stem" and x_cut is not None):
            continue
        m = trimesh.load(SNAP / f"{n}.stl")
        mp = m.mass_properties  # densité 1
        items.append((n, mp["mass"] * rho, np.array(mp["center_mass"]), np.array(mp["inertia"]) * rho))
    if x_cut is not None:   # tige = tube Ø7,97/Ø4 de x_cut à 1,1 (analytique)
        L = STEM_X1 - x_cut
        ms = np.pi / 4 * (STEM_OD**2 - STEM_ID**2) * L * DENS["stem"]
        r2 = (STEM_OD**2 + STEM_ID**2) / 16
        Is = np.diag([ms * 2 * r2, ms * (r2 + L * L / 12), ms * (r2 + L * L / 12)])
        items.append(("stem", ms, np.array([(x_cut + STEM_X1) / 2, 0, 0]), Is))
    # carte FR4 51,5 x 8,4 x 1,0 (x 3..54,5, y -1..0)
    def box_item(name, mass, x0, x1, y0, y1, z0, z1):
        c = np.array([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2])
        a, b, h = x1 - x0, y1 - y0, z1 - z0
        I = mass / 12 * np.diag([b * b + h * h, a * a + h * h, a * a + b * b])
        return (name, mass, c, I)
    items.append(box_item("carte FR4", 51.5 * 8.4 * 1.0 * 1.9e-3, 3.0, 54.5, -1.0, 0.0, -4.2, 4.2))
    # 18 LED G6SP ~0,035 g (boîtier PLCC 3,5x3,2x2,1 : estimation) ; composants arrière ~0,45 g ; soudure 0,1 g
    items.append(box_item("LED (18)", 18 * 0.035, 3.25, 54.25, 0.0, 2.1, -4.25, 3.1))
    items.append(box_item("composants arrière + soudure", 0.55, 3.0, 54.5, -3.2, -1.0, -3.65, 3.65))
    # colle 7091 (cordons capot + lentille) ~0,15 cm3 -> 0,2 g, répartie sur la longueur
    items.append(box_item("colle 7091", 0.20, 0.0, 60.0, -1.5, 5.0, -5.0, 5.0))
    # fils dans la lampe (3 x AWG26 silicone, ~3 g/m, ~15 mm) ~0,13 g
    items.append(box_item("fils internes", 0.13, -3.0, 5.0, -1.5, 0.0, -3.0, 3.0))
    M = sum(i[1] for i in items)
    cg = sum(i[1] * i[2] for i in items) / M
    J = np.zeros((3, 3))
    for _, m, c, I in items:
        d = c - cg
        J += I + m * (np.dot(d, d) * np.eye(3) - np.outer(d, d))
    return M, cg, J, items


if __name__ == "__main__":
    xc = X_COLLAR - WASHER_T
    M, cg, J, items = mass_props(x_cut=xc)
    for n, m, c, _ in items:
        print(f"  {n:30s} {m:6.2f} g   CdG x {c[0]:6.1f}")
    print(f"Lampe (tige coupée à x = {xc}) : {M:.2f} g, CdG {cg.round(2)}, J_cg diag {np.diag(J).round(0)} g·mm²")
    Mt, cgt, _, _ = mass_props()
    print(f"Lampe + tige complète : {Mt:.2f} g")
    print(f"Tige : I rigidité {STEM_I_STIFF:.1f} mm4, I fond de filet {STEM_I_ROOT:.1f} mm4, "
          f"W {STEM_Z_ROOT:.1f} mm3, A traction {STEM_A_ROOT:.1f} mm2")
    print(f"Gent : Shore A 32 -> E = {gent_E_from_shoreA(32):.2f} MPa")
