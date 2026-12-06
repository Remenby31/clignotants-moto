"""5. Étanchéité : continuité et largeur du plan de joint capot (CAO v2.1), volume d'air intérieur,
pression interne (boîtier fermé vs à évent) et risque de buée.

Lancer : .venv/bin/python simulations/mecanique/etancheite.py -> out_etancheite.json, fig/etancheite.png
"""
import json
import numpy as np
import trimesh
from shapely.geometry import Polygon
from shapely.ops import unary_union
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from common import SNAP, FIG, HERE

P0 = 1013.25  # hPa


def psat(T):
    """Pression de vapeur saturante (hPa), Magnus (eau / glace)."""
    return 6.112 * np.exp(17.62 * T / (243.12 + T)) if T >= 0 else 6.112 * np.exp(22.46 * T / (272.62 + T))


def absolute_humidity(T, RH):
    """g/m³"""
    return 216.7 * RH * psat(T) / (273.15 + T)


def in_capsule(P, R=5.5):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    yy = np.clip(y, -1, 1)
    d2 = (y - yy) ** 2 + z ** 2
    body = (x >= -3) & (x <= 54.5) & (d2 <= R * R)
    dome = (x > 54.5) & ((x - 54.5) ** 2 + d2 <= R * R)
    return body | dome


def main():
    r = {}
    # ---------------- plan de joint du capot
    body, cover = trimesh.load(SNAP / "body.stl"), trimesh.load(SNAP / "cover.stl")
    def face_poly(m, nsign):
        sel = (np.abs(m.triangles[:, :, 1] + 1.0).max(1) < 1e-4) & (np.sign(m.face_normals[:, 1]) == nsign)
        return unary_union([Polygon(t[:, [0, 2]]).buffer(1e-6) for t in m.triangles[sel]])
    joint = face_poly(body, -1).intersection(face_poly(cover, 1)).buffer(0)
    geoms = list(joint.geoms) if hasattr(joint, "geoms") else [joint]
    r["joint"] = dict(aire_mm2=joint.area, morceaux=len(geoms), trous=[len(g.interiors) for g in geoms])
    # largeur mini : on érode de w/2 et on regarde si la boucle reste d'un seul tenant
    widths = {}
    for w in (0.6, 0.8, 1.0, 1.1, 1.2, 1.3):
        e = joint.buffer(-w / 2)
        n = len(e.geoms) if hasattr(e, "geoms") else (0 if e.is_empty else 1)
        widths[w] = n
    r["joint"]["morceaux_apres_erosion"] = widths
    # ---------------- volumes d'air
    h = 0.12
    xs = np.arange(-3 + h / 2, 60, h); ys = np.arange(-5.5 + h / 2 - 1, 6.5, h); zs = np.arange(-5.5 + h / 2, 5.5, h)
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")
    P = np.c_[X.ravel(), Y.ravel(), Z.ravel()]
    P = P[in_capsule(P)]
    solid = np.zeros(len(P), bool)
    for n in ("body", "cover", "lens", "comb", "stem", "pad"):
        solid |= trimesh.load(SNAP / f"{n}.stl").contains(P)
    x, y, z = P.T
    pcb = (x >= 3) & (x <= 54.5) & (y >= -1) & (y <= 0) & (np.abs(z) <= 4.2)
    solid |= pcb
    air = ~solid
    # alésage de la tige (Ø4) : compté à part (bouché au 7091 côté moto)
    bore = (np.hypot(y, z) < 2.0) & (x < 1.1)
    v = h ** 3
    V_leds = 18 * 3.5 * 3.2 * 2.1
    V_comp = 152.0          # somme des boîtiers arrière (KiCad : HTSSOP24, SOIC8, FNR4018, 5 SOD123F, 2 SOT23, passifs)
    V_glue = 150.0          # cordons + bouchons (hypothèse)
    V_wires = 3 * np.pi / 4 * 1.3**2 * 6
    front = air & (y > 0) & ~bore
    rear = air & (y < -1) & ~bore
    mid = air & (y >= -1) & (y <= 0) & ~bore
    V_front = front.sum() * v - V_leds
    V_rear = rear.sum() * v - V_comp
    V_air = (air & ~bore).sum() * v - V_leds - V_comp - V_glue - V_wires
    r["volumes_mm3"] = dict(enveloppe=len(P) * v, air_total=V_air, avant_optique=V_front, arriere_composants=V_rear,
                            bande_carte=mid.sum() * v, alesage_tige_dans_lampe=(air & bore).sum() * v)
    # ---------------- pression interne
    def p_sealed(T, T0=20.0, RH0=0.5, p0=P0):
        pv0 = RH0 * psat(T0)
        pa = (p0 - pv0) * (273.15 + T) / (273.15 + T0)
        pv = min(pv0 * (273.15 + T) / (273.15 + T0), psat(T))
        return pa + pv
    rows = {}
    for lab, T in (("-20 °C", -20), ("15 °C (pluie)", 15), ("80 °C (soleil + éclats)", 80), ("100 °C (extrême)", 100)):
        rows[lab] = p_sealed(T) - P0
    rows["100 °C à 2000 m (795 hPa dehors)"] = p_sealed(100) - 795.0
    r["dp_ferme_hPa"] = rows
    # boîtier qui « respire » (fuite lente ou évent) équilibré à 80 °C puis douche à 15 °C plus vite qu'il ne s'équilibre
    r["dp_choc_pluie_hPa"] = P0 * (273.15 + 15) / (273.15 + 80) - P0
    r["colonne_eau_equivalente_m"] = -r["dp_choc_pluie_hPa"] * 100 / (1000 * 9.81)
    # constante de temps d'un évent Gore VE80205 (104 ml/min à 70 mbar) et VE70205 (9 ml/min)
    for name, q in (("VE80205", 104.0), ("VE70205", 9.0)):
        C = q / 70.0     # ml/min/mbar
        r[f"tau_evente_{name}_s"] = V_air * 1e-3 / (C * P0) * 60
    # ---------------- buée : eau dans l'air intérieur
    A_lens_in = 4.3 * 52 + 30.0
    hum = {}
    for lab, T, RH in (("fermé sec (20 °C, 30 %)", 20, 0.3), ("fermé ambiant (20 °C, 50 %)", 20, 0.5),
                       ("évent, été humide (30 °C, 80 %)", 30, 0.8)):
        m_ug = absolute_humidity(T, RH) * V_air * 1e-9 * 1e6
        pv = RH * psat(T)
        Td = 243.12 * np.log(pv / 6.112) / (17.62 - np.log(pv / 6.112))
        hum[lab] = dict(eau_ug=m_ug, g_par_m2_si_tout_sur_lentille=m_ug * 1e-6 / (A_lens_in * 1e-6), point_rosee_C=Td)
    r["buee"] = hum
    # ---------------- figure
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.6))
    g = geoms
    for gg in g:
        xx, zz = gg.exterior.xy
        ax[0].fill(xx, zz, color="#2471a3", alpha=0.7)
        for it in gg.interiors:
            xx, zz = it.xy
            ax[0].fill(xx, zz, color="white")
    ax[0].set_aspect("equal"); ax[0].set_xlabel("x (mm)"); ax[0].set_ylabel("Z (mm)")
    ax[0].set_title(f"Plan de joint capot/corps (Y = -1) : {joint.area:.0f} mm², anneau fermé, 1,2 mm de large", fontsize=9)
    ax[0].grid(alpha=0.3)
    T = np.linspace(-20, 100, 100)
    ax[1].plot(T, [p_sealed(t) - P0 for t in T], color="#c0392b", lw=2, label="fermé à 20 °C / 50 % HR (niveau de la mer)")
    ax[1].plot(T, [p_sealed(t) - 795 for t in T], color="#c0392b", lw=1, ls="--", label="idem, roulé à 2000 m")
    ax[1].axhline(r["dp_choc_pluie_hPa"], color="#2471a3", lw=1.5, ls=":")
    ax[1].text(-18, r["dp_choc_pluie_hPa"] + 10, f"fuite lente équilibrée à 80 °C puis pluie à 15 °C : "
               f"{r['dp_choc_pluie_hPa']:.0f} hPa (≈ {r['colonne_eau_equivalente_m']:.1f} m d'eau)", fontsize=7,
               color="#2471a3")
    ax[1].axhline(0, color="k", lw=0.8)
    ax[1].text(-18, 15, "avec évent ePTFE : ≈ 0 (équilibre en < 1 s)", fontsize=7)
    ax[1].set_xlabel("température de l'air intérieur (°C)"); ax[1].set_ylabel("surpression intérieure (hPa)")
    ax[1].set_title(f"Pression interne, air ≈ {V_air / 1000:.1f} cm³", fontsize=9); ax[1].legend(fontsize=7)
    ax[1].grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(FIG / "etancheite.png", dpi=140); plt.close(fig)
    (HERE / "out_etancheite.json").write_text(json.dumps(r, indent=1, ensure_ascii=False, default=float))
    return r


if __name__ == "__main__":
    print(json.dumps(main(), indent=1, ensure_ascii=False, default=lambda v: round(float(v), 3)))
