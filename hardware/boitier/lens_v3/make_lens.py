"""Lentille v3 « perles » (option A) — solide build123d → lens_v3.step / lens_v3.stl (+ rib_v3.step : nervure à ajouter au peigne).

Conçue et vérifiée par simulations/optique (lens3.py, lens_v3_verif.py, rapport simulations/optique/lens_v3.md).
Base = make_lens() de hardware/boitier/boitier_fine.py (bande |Z| ≤ 1,95, peau R 5,5, bouchon du dôme), non modifié, auquel on ajoute
sur la face intérieure (Y < 4,0) :
  - 12 coussins asphériques (surface biconique, un par LED ambre P2720, convexes vers la LED, sommet Y ≈ 2,0) pour Z ≥ zsep ;
  - 6 bandes « position » (cylindre asphérique en Z sous la bande, Z ≤ zsep − gap), entre les cloisons du peigne.
Tout est recoupé par la fente de bande (bout intérieur arrondi compris). Paramètres : lens_v3_params.json.

Lancer : .venv/bin/python hardware/boitier/lens_v3/make_lens.py
"""
import json
import sys
from pathlib import Path

import numpy as np
from build123d import Edge, Face, Solid, Vector, Wire, export_step, export_stl, extrude

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
import boitier_fine as BF  # noqa: E402  (lecture seule : on n'utilise que ses fonctions de forme)

P = json.loads((HERE / "lens_v3_params.json").read_text())
A, PS = P["amber"], P["position"]
ZSEP, GAP, Y_IN = P["zsep"], P["gap"], P["y_in"]
HB = BF.BAND_H - BF.LENS_GAP                     # 1,95
Y_TOP = Y_IN + 0.10                              # recouvrement avec la base
XA = [x for x, _ in BF.AMBER]
DIV = BF.DIVIDERS
CLR = P["cell_clear_div"]


def sag(d, r, k):
    c = 1.0 / r
    return c * d ** 2 / (1 + np.sqrt(np.maximum(1 - (1 + k) * c ** 2 * d ** 2, 1e-9)))


def amber_F(x, z, xc):
    """Surface biconique (flèche combinée en X et Z, pas la somme de deux flèches), plafonnée sous Y_TOP."""
    cx, cz = 1 / A["rx"], 1 / A["rz"]
    dx, dz = x - xc, z - A["zc"]
    disc = 1 - (1 + A["kx"]) * cx ** 2 * dx ** 2 - (1 + A["kz"]) * cz ** 2 * dz ** 2
    s = (cx * dx ** 2 + cz * dz ** 2) / (1 + np.sqrt(np.maximum(disc, 1e-9)))
    s = np.where(disc > 0, s, 9.0)
    return np.minimum(A["yv"] + s + A["pz"] * dz, Y_TOP - 0.04)


def cell_ranges():
    out = []
    for i, x in enumerate(XA):
        lo = BF.BAND_X0 + BF.LENS_END_GAP if i == 0 else (x - 2.15 if i % 2 == 1 else DIV[i // 2 - 1] + CLR)
        hi = BF.X_DOME - 0.1 if i == 11 else (x + 2.15 if i % 2 == 0 else DIV[i // 2] - CLR)
        out.append((lo, hi))
    return out


def section(x, zs, ys):
    """Profil fermé dans le plan X = x : courbe basse (z, y) puis retour par le haut (Y_TOP)."""
    pts = [Vector(x, float(y), float(z)) for z, y in zip(zs, ys)]
    edges = [Edge.make_spline(pts),
             Edge.make_line(pts[-1], Vector(x, Y_TOP, zs[-1])),
             Edge.make_line(Vector(x, Y_TOP, zs[-1]), Vector(x, Y_TOP, zs[0])),
             Edge.make_line(Vector(x, Y_TOP, zs[0]), pts[0])]
    return Wire(edges)


def amber_lenslet(i):
    lo, hi = cell_ranges()[i]
    zs = np.linspace(ZSEP, HB, 25)
    secs = [section(x, zs, amber_F(x, zs, XA[i])) for x in np.linspace(lo, hi, 15)]
    return Solid.make_loft(secs)


def position_strip(a, b):
    zs = np.linspace(-HB, ZSEP - GAP, 12)
    ys = np.minimum(PS["ps_y"] + sag(zs - PS["ps_zc"], PS["ps_r"], PS["ps_k"]), Y_TOP - 0.04)
    return extrude(Face(section(a, zs, ys)), amount=b - a, dir=(1, 0, 0))


def make_lens_v3():
    lens = BF.make_lens()
    for i in range(12):
        lens = lens + amber_lenslet(i)
    edges = [(BF.BAND_X0 + BF.LENS_END_GAP + 0.3, DIV[0] - CLR)] + [(DIV[k] + CLR, DIV[k + 1] - CLR) for k in range(4)] + \
            [(DIV[4] + CLR, BF.X_DOME - 0.1)]
    for a, b in edges:
        lens = lens + position_strip(a, b)
    clip = BF.band_prism(HB, BF.Y_SLOT + BF.LENS_GAP, 10) & BF.box(BF.BAND_X0 + BF.LENS_END_GAP, 70, -10, 10, -10, 10)
    lens = lens & clip & BF.ENV
    sol = lens.solids()
    return sol[0] if len(sol) == 1 else max(sol, key=lambda s: s.volume)


def make_rib():
    """Nervure séparatrice blanche à ajouter au peigne (même résine) : entre les cloisons de chaque case.
    Section : Z −0,6..−0,1 au ras de la carte (entre boîtiers ambre et position), puis Z (zsep−gap+0,05)..(zsep−0,05)
    dès Y 2,9 (sous les coussins ambre, qui descendent à Y ≈ 3,0 en Z = zsep) jusqu’à Y 3,9 (0,1 sous la face intérieure)."""
    zt0, zt1 = ZSEP - GAP + 0.05, ZSEP - 0.05
    pts = [(0.0, -0.6), (0.0, -0.1), (2.15, -0.1), (2.9, zt1), (3.9, zt1), (3.9, zt0), (2.9, zt0 + 0.05), (2.15, -0.6)]
    ribs = []
    starts = [3.15] + [d + BF.DIV_FUN / 2 for d in DIV]
    ends = [d - BF.DIV_FUN / 2 for d in DIV] + [BF.PCB_X1]
    for a, b in zip(starts, ends):
        w = Wire.make_polygon([Vector(a, y, z) for y, z in pts], close=True)
        ribs.append(extrude(Face(w), amount=b - a, dir=(1, 0, 0)))
    r = ribs[0]
    for s in ribs[1:]:
        r = r + s
    return r


if __name__ == "__main__":
    lens = make_lens_v3()
    print(f"lentille v3 : valide={lens.is_valid} volume {lens.volume:.1f} mm³ ({lens.volume * 1.19e-3:.2f} g PMMA) "
          f"bornes {lens.bounding_box().min} → {lens.bounding_box().max}")
    export_step(lens, str(HERE / "lens_v3.step"))
    export_stl(lens, str(HERE / "lens_v3.stl"), tolerance=0.005, angular_tolerance=0.1)
    rib = make_rib()
    print(f"nervure peigne : valide={rib.is_valid} volume {rib.volume:.1f} mm³")
    export_step(rib, str(HERE / "rib_v3.step"))
    export_stl(rib, str(HERE / "rib_v3.stl"), tolerance=0.01)


# ================================================================ variante ARRIÈRE (lens_v3_rear) — rouge de position plus haut

def make_lens_v3_rear():
    """Même extérieur et mêmes coussins ambre (limités à Z ≥ 0,6), bande rouge plate dépolie Z −1,95..−0,1 (face Y 3,2,
    texture ~σ 25°), rainure Z −0,05..0,55 jusqu'à 1,2 mm sous la peau (reçoit la nervure du peigne)."""
    global ZSEP, GAP, PS
    Rp = json.loads((HERE / "lens_v3_rear_params.json").read_text())
    ZSEP, GAP, PS = Rp["zsep"], Rp["gap"], Rp["position"]
    lens = BF.make_lens()
    for i in range(12):
        lens = lens + amber_lenslet(i)
    edges = [(BF.BAND_X0 + BF.LENS_END_GAP + 0.3, DIV[0] - CLR)] + [(DIV[k] + CLR, DIV[k + 1] - CLR) for k in range(4)] + \
            [(DIV[4] + CLR, BF.X_DOME - 0.1)]
    for a, b in edges:
        lens = lens + position_strip(a, b)
    g = Rp["groove"]
    ytop = 1.0 + float(np.sqrt(5.5 ** 2 - max(abs(g["z0"]), abs(g["z1"])) ** 2)) - g["bridge"]
    lens = lens - BF.box(BF.BAND_X0, 56.0, 1.0, ytop, g["z0"], g["z1"])
    clip = BF.band_prism(HB, BF.Y_SLOT + BF.LENS_GAP, 10) & BF.box(BF.BAND_X0 + BF.LENS_END_GAP, 70, -10, 10, -10, 10)
    lens = lens & clip & BF.ENV
    sol = lens.solids()
    return (sol[0] if len(sol) == 1 else max(sol, key=lambda s: s.volume)), Rp, ytop


def make_rib_rear(Rp, ytop):
    """Nervure arrière : lame Z 0..0,5 de Y 0,7 (au-dessus des P2720 ambre, Y ≤ 0,6) jusqu'à 0,1 sous le fond de rainure,
    entre les cloisons (attachée à leurs flancs)."""
    r = Rp["rib"]
    ribs = []
    starts = [3.15] + [d + BF.DIV_FUN / 2 for d in DIV]
    ends = [d - BF.DIV_FUN / 2 for d in DIV] + [BF.PCB_X1]
    for a, b in zip(starts, ends):
        ribs.append(BF.box(a, b, r["y0"], ytop - 0.1, r["z0"], r["z1"]))
    out = ribs[0]
    for s in ribs[1:]:
        out = out + s
    return out


if __name__ == "__main__":
    lr, Rp, ytop = make_lens_v3_rear()
    print(f"lentille v3 arrière : valide={lr.is_valid} volume {lr.volume:.1f} mm³")
    export_step(lr, str(HERE / "lens_v3_rear.step"))
    export_stl(lr, str(HERE / "lens_v3_rear.stl"), tolerance=0.005, angular_tolerance=0.1)
    rr = make_rib_rear(Rp, ytop)
    print(f"nervure arrière : valide={rr.is_valid} volume {rr.volume:.1f} mm³")
    export_step(rr, str(HERE / "rib_v3_rear.step"))
    export_stl(rr, str(HERE / "rib_v3_rear.stl"), tolerance=0.01)
