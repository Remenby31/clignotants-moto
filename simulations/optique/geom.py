"""Scène optique de la Capsule Fine (repère hardware/interface-carte-boitier.md : X le long, +X vers l'extérieur, Y avant, Z haut ; mm).

Pièces chargées depuis hardware/boitier/out/*.stl (lentille, peigne, corps, capot) + carte et boîtiers LED ajoutés en boîtes.
Chaque triangle porte un matériau. Rien n'est écrit hors de simulations/optique/.
"""
from pathlib import Path

import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[2]
CAD = Path(__file__).resolve().parent / "cad_snapshot"   # copie figée de hardware/boitier/out (v2.1, 2026-12-05 21:39)
# comb.stl v2.1 ne correspond pas à make_comb() (entonnoirs décalés de ~+0,9 mm en X, cloison X = 37,25 absente au-dessus
# des LED, 6e case non creusée, paroi d'extrémité ouverte) → on reconstruit le peigne « tel que dessiné » à partir des cotes
# de hardware/boitier/boitier_fine.py. COMB_SOURCE = "stl" pour simuler le fichier tel quel.
COMB_SOURCE = "design"

LENS, COMB, BLACK, PCB, LEDPKG = 0, 1, 2, 3, 4
MAT_NAMES = {LENS: "lentille", COMB: "peigne", BLACK: "alu noir", PCB: "carte", LEDPKG: "boîtier LED"}

# hardware/interface-carte-boitier.md
AMBER = np.array([(5.0 + 4.3 * i, 1.5) for i in range(12)])            # (x, z)
POSL = np.array([(5.0 + (2 * k + 0.5) * 4.3, -2.5) for k in range(6)])  # (x, z)
DIVIDERS = np.array([5.0 + (2 * k - 0.5) * 4.3 for k in range(1, 6)])   # 11.45 .. 45.85
CELL_EDGES = np.r_[4.05, DIVIDERS, 60.0]                                 # bornes en X des 6 cases, vues sur la lentille
LED_TOP = 2.1
EMIT_R = 1.2            # surface émettrice ~ Ø 2,4 mm (brief)
BAND_H = 2.15           # demi-hauteur de la lentille (fente 2,2 - colle 0,05)
LENS_T_NOM = 2.3        # épaisseur nominale de la partie droite (2,08 .. 2,50 d'après checks.txt)


def _box(x0, x1, y0, y1, z0, z1):
    b = trimesh.creation.box(extents=(x1 - x0, y1 - y0, z1 - z0))
    b.apply_translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    return b


def capsule_dist(p):
    """Distance d'un point à l'âme de la gélule (segment Y ∈ [-1, 1] ; dôme centré x = 54,5). Peau extérieure : 5,5."""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    dy = np.maximum(np.abs(y) - 1.0, 0.0)
    dx = np.maximum(x - 54.5, 0.0)
    return np.sqrt(dx ** 2 + dy ** 2 + z ** 2)


def funnel_prism(fa, fb):
    """Entonnoir d'une case (même polygone que make_comb de boitier_fine.py), extrudé de fa à fb en X."""
    yz = [(2.19, -3.9), (2.19, 3.2), (3.9, 2.2), (4.2, 2.2), (4.2, -2.2), (3.9, -2.2)]
    pts = [(x, y, z) for x in (fa, fb) for y, z in yz]
    return trimesh.convex.convex_hull(np.array(pts))


def comb_design():
    """Peigne reconstruit d'après make_comb() (boitier_fine.py v2.1) : gélule R 4,25 ∩ Y 0..3,9 ∩ Z ≤ 3,55,
    moins fenêtres LED (Y < 2,2) et entonnoirs (Z -3,9..3,2 à Y 2,19 → ±2,2 à Y 3,9) ; cloisons 0,6 / 0,9."""
    from shapely.geometry import LineString, box as sbox
    sec = LineString([(-1, 0), (1, 0)]).buffer(4.25, quad_segs=48).intersection(sbox(0.0, -10, 3.9, 3.55))
    rot = np.array([[0, 0, 1, 2.35], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])
    prism = trimesh.creation.extrude_polygon(sec, 54.5 - 2.35, transform=rot)
    cuts = []
    starts, ends = np.r_[3.15, DIVIDERS], np.r_[DIVIDERS, 60.0]
    for i, (a, b) in enumerate(zip(starts, ends)):
        la, lb = (a if i == 0 else a + 0.3), b - 0.3
        cuts.append(_box(la, lb, -0.1, 2.2, -4.5, 3.7))
        fa, fb = (a if i == 0 else a + 0.45), b - 0.45
        cuts.append(funnel_prism(fa, fb))
    return trimesh.boolean.difference([prism] + cuts, engine="manifold")


def load_comb(source=None):
    if (source or COMB_SOURCE) == "stl":
        return trimesh.load(CAD / "comb.stl")
    return comb_design()


def build_scene(comb_source=None):
    parts, mats = [], []

    def add(mesh, mat):
        parts.append(mesh)
        mats.append(np.full(len(mesh.faces), mat, np.int8))

    add(trimesh.load(CAD / "lens.stl"), LENS)
    add(load_comb(comb_source), COMB)
    add(trimesh.load(CAD / "body.stl"), BLACK)
    add(trimesh.load(CAD / "cover.stl"), BLACK)
    add(_box(3.0, 54.5, -1.0, 0.0, -4.2, 4.2), PCB)                     # carte, face LED à Y = 0
    for x, z in AMBER:                                                  # LY G6SP 3,5 (X) × 3,2 (Z) × 2,1
        add(_box(x - 1.75, x + 1.75, 0.0, LED_TOP, z - 1.6, z + 1.6), LEDPKG)
    for x, z in POSL:                                                   # LW/LS G6SP tournées : 3,2 (X) × 3,5 (Z)
        add(_box(x - 1.6, x + 1.6, 0.0, LED_TOP, z - 1.75, z + 1.75), LEDPKG)
    scene = trimesh.util.concatenate(parts)
    mat = np.concatenate(mats)
    # faces de la lentille sur la peau extérieure (gélule R 5,5) : c'est là que la fumée « de surface » agit
    c = scene.triangles_center
    outer = (mat == LENS) & (np.abs(capsule_dist(c) - 5.5) < 0.12)
    return scene, mat, outer


if __name__ == "__main__":
    s, m, o = build_scene()
    for k, v in MAT_NAMES.items():
        print(f"{v:12s} {np.sum(m == k):6d} triangles")
    print("faces extérieures de la lentille :", o.sum(), "aire", s.area_faces[o].sum().round(1), "mm²")
