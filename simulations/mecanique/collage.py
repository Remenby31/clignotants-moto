"""3. Joints collés (Dow 7091) : surfaces collées mesurées sur la CAO v2.1, efforts (vibrations, précharge du pad,
pression interne) et dilatation différentielle lentille / alu (cisaillement du cordon le long de la fente).

Lancer : .venv/bin/python simulations/mecanique/collage.py -> out_collage.json, fig/collage_thermique.png
"""
import json
import numpy as np
import trimesh
from shapely.geometry import Polygon
from shapely.ops import unary_union
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from common import MAT, SNAP, FIG, HERE

G = 9.81
T_CURE = 20.0
T_MIN, T_MAX = -20.0, 100.0


def load(n):
    return trimesh.load(SNAP / f"{n}.stl")


def joint_face_area(body, cover):
    """Surface de contact capot / corps sur le plan de joint Y = -1 (intersection des 2 faces)."""
    def face_poly(m, nsign):
        sel = (np.abs(m.triangles[:, :, 1] + 1.0).max(1) < 1e-4) & (np.sign(m.face_normals[:, 1]) == nsign)
        return unary_union([Polygon(t[:, [0, 2]]).buffer(1e-6) for t in m.triangles[sel]])
    inter = face_poly(body, -1).intersection(face_poly(cover, 1))
    return inter.area


def probed_area(m, other, off, maxe=0.1):
    """Aire des faces de m qui regardent `other` à moins de `off` (sonde le long de la normale)."""
    v, f = trimesh.remesh.subdivide_to_size(m.vertices, m.faces, max_edge=maxe)
    mm = trimesh.Trimesh(v, f, process=False)
    c, n, a = mm.triangles_center, mm.face_normals, mm.area_faces
    ins = other.contains(c + n * off)
    return c[ins], n[ins], a[ins]


def lens_shear(L=55.95, A=4.3 * 2.3, E=3000.0, b=2 * 1.35, t=0.05, dalpha=47e-6, dT=80.0, gap_end=0.05, n=400):
    """Barre (lentille) sur cisaillement élastique (cordons des flancs), bout intérieur (x=0) en butée après gap_end,
    bout du dôme libre. Retourne x, glissement relatif u (mm) et distorsion du cordon gamma = u/t."""
    Gs = MAT["dow7091"]["E"] / 3
    ks = Gs * b / t                      # N/mm par mm de longueur
    h = L / n
    K = np.zeros((n + 1, n + 1))
    for i in range(n):
        K[i:i + 2, i:i + 2] += E * A / h * np.array([[1, -1], [-1, 1]])
    K += np.diag(np.full(n + 1, ks * h)); K[0, 0] -= ks * h / 2; K[-1, -1] -= ks * h / 2
    # dilatation libre imposée : effort thermique équivalent
    eps_th = dalpha * dT
    F = np.zeros(n + 1); F[0] = -E * A * eps_th; F[-1] = E * A * eps_th
    u = np.linalg.solve(K, F)
    if u[0] < -gap_end:                   # butée au bout intérieur (fond arrondi de la fente)
        Kc = K.copy(); Fc = F.copy()
        Fc -= Kc[:, 0] * (-gap_end); Kc = Kc[1:, 1:]; Fc = Fc[1:]
        u = np.r_[-gap_end, np.linalg.solve(Kc, Fc)]
    x = np.linspace(0, L, n + 1)
    lam = np.sqrt(E * A / ks)
    return x, u, np.abs(u) / t, lam


def main():
    r = {}
    body, cover, lens, stem = load("body"), load("cover"), load("lens"), load("stem")
    A_cov = joint_face_area(body, cover)
    c, nrm, a = probed_area(lens, body, 0.07)
    flank = np.abs(nrm[:, 2]) > 0.7
    seat = nrm[:, 1] < -0.7
    _, _, a_sg = probed_area(stem, cover, 0.1, 0.2)
    r["surfaces_mm2"] = dict(capot_plan_de_joint=A_cov, lentille_total=float(a.sum()), lentille_flancs=float(a[flank].sum()),
                             lentille_siege_dome=float(a[seat].sum()), lentille_bout_arrondi=float(a[~flank & ~seat].sum()),
                             tige_gorge_capot=float(a_sg.sum()))
    A_lens = a.sum()
    # ---------------- efforts
    m_lens, m_cov = lens.volume * 1.19e-3, cover.volume * 2.70e-3       # g
    acc = {"10 g sinus (prudent)": 10.0, "10 g x Q=12 (résonance platine)": 120.0}
    r["vibrations_MPa"] = {k: dict(lentille=m_lens * 1e-3 * g * G / A_lens, capot=m_cov * 1e-3 * g * G / A_cov)
                           for k, g in acc.items()}
    # précharge du pad thermique : 2 bandes 0,35 x 51,5, écrasées de 0,5 à 0,3 (40 %) -> 0,15..0,7 MPa (hypothèse :
    # pads silicone mous 3 W/m·K, courbes pression/écrasement des fabricants, bande étroite donc peu confinée)
    A_pad = 2 * 0.35 * 51.5
    F_pad = [A_pad * p for p in (0.15, 0.7)]
    r["pad"] = dict(A_mm2=A_pad, F_N=F_pad, sigma_colle_capot_MPa=[f / A_cov for f in F_pad])
    # pression interne (boîtier étanche fermé à 20 °C / 1013 hPa) : voir etancheite.py ; borne haute +0,5 bar
    # (100 °C et col à 2000 m) ; projections : capot ≈ 58 x 8,6 ; lentille ≈ 4,3 x 52
    for dp in (0.028, 0.05):
        r[f"pression_{dp}MPa"] = dict(capot=dp * 58 * 8.6 / A_cov, lentille=dp * 4.3 * 52 / A_lens)
    s_max = r["pad"]["sigma_colle_capot_MPa"][1] + r["pression_0.05MPa"]["capot"]
    r["capot_permanent_max_MPa"] = s_max
    r["capot_SF_rupture"] = MAT["dow7091"]["sigma_t"] / s_max
    # ---------------- dilatation lentille / alu
    cases = {}
    for name, da in (("PMMA (70 ppm/K)", 70e-6 - 23.6e-6), ("résine 8001 (~85 ppm/K, hyp.)", 85e-6 - 23.6e-6)):
        for dT, lab in ((T_MAX - T_CURE, "chaud +100 °C"), (T_MIN - T_CURE, "froid -20 °C")):
            for t, ge in ((0.05, 0.05), (0.25, 0.05), (0.25, 0.3), (0.4, 0.3)):
                x, u, gam, lam = lens_shear(dalpha=da, dT=dT, t=t, E=3000 if dT < 0 else 2000, gap_end=ge)
                cases[f"{name} | {lab} | cordon {t} mm, jeu bout {ge}"] = dict(glissement_max_mm=float(np.abs(u).max()),
                                                                 gamma_max=float(gam.max()), shear_lag_mm=float(lam))
    r["thermique_lentille"] = cases
    r["largeur_lentille"] = dict(
        deformation_cordon_flanc=(70e-6 - 23.6e-6) * 80 * 4.3 / 2 / 0.05,
        note="variation de largeur 4,3 mm partagée sur 2 cordons de 0,05")
    # ---------------- figure
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.6))
    for t, ge, col in ((0.05, 0.05, "#c0392b"), (0.25, 0.3, "#e67e22"), (0.4, 0.3, "#27ae60")):
        for dT, ls in ((80, "-"), (-40, "--")):
            x, u, gam, _ = lens_shear(dalpha=70e-6 - 23.6e-6, dT=dT, t=t, E=3000 if dT < 0 else 2000, gap_end=ge)
            ax[0].plot(x + 4.05, gam * 100, color=col, ls=ls,
                       label=f"cordon {t}, jeu bout {ge} mm, {'+100 °C' if dT > 0 else '-20 °C'}")
    ax[0].axhspan(0, 25, color="#27ae60", alpha=0.12, lw=0)
    ax[0].axhline(25, color="#27ae60", lw=0.8); ax[0].text(5, 27, "±25 % : mouvement cyclique admis (mastics classe 25)",
                                                          fontsize=7, color="#1e8449")
    ax[0].axhline(680, color="k", lw=0.8); ax[0].text(30, 560, "rupture en traction simple 680 % (fiche 7091)", fontsize=7)
    ax[0].set_yscale("log"); ax[0].set_ylim(1, 1500)
    ax[0].set_xlabel("x le long de la lentille (mm)"); ax[0].set_ylabel("distorsion du cordon de flanc (%)")
    ax[0].set_title("Lentille PMMA dans la fente alu : cisaillement des cordons (collée à 20 °C)", fontsize=9)
    ax[0].legend(fontsize=6.5, ncol=2, loc="upper left", bbox_to_anchor=(0, 0.93)); ax[0].grid(alpha=0.3, which="both")
    tt = np.linspace(0.03, 0.6, 60)
    for name, da, col in (("PMMA", 70e-6 - 23.6e-6, "#2471a3"), ("résine 8001 (hyp. 85 ppm/K)", 85e-6 - 23.6e-6, "#7d3c98")):
        for ge, ls in ((0.05, ":"), (0.3, "-")):
            gm = [lens_shear(dalpha=da, dT=80, t=t, E=2000, gap_end=ge)[2].max() * 100 for t in tt]
            ax[1].plot(tt, gm, color=col, ls=ls, label=f"{name}, +100 °C, jeu en bout {ge} mm")
    ax[1].axhline(25, color="#27ae60", lw=1); ax[1].axhline(50, color="#e67e22", lw=1, ls="--")
    ax[1].text(0.35, 52, "±50 % (silicones haut de gamme)", fontsize=7, color="#e67e22")
    ax[1].axvline(0.05, color="#c0392b", lw=1, ls=":"); ax[1].text(0.055, 400, "CAO v2.1 : 0,05", fontsize=7, color="#c0392b")
    ax[1].set_yscale("log"); ax[1].set_xlabel("épaisseur du cordon de flanc (mm)"); ax[1].set_ylabel("distorsion max (%)")
    ax[1].set_title("Épaisseur de cordon nécessaire", fontsize=9); ax[1].legend(fontsize=8); ax[1].grid(alpha=0.3, which="both")
    fig.tight_layout(); fig.savefig(FIG / "collage_thermique.png", dpi=140); plt.close(fig)
    (HERE / "out_collage.json").write_text(json.dumps(r, indent=1, ensure_ascii=False, default=float))
    return r


if __name__ == "__main__":
    print(json.dumps(main(), indent=1, ensure_ascii=False, default=lambda v: round(float(v), 4)))
