"""Boîtier fabricable de la « Capsule Fine » (contrat hardware/interface-carte-boitier.md v2, plan design/plan_fine.py) — build123d.

Repère (hardware/interface-carte-boitier.md) : X le long (0 = face de la bague côté moto, +X vers l'extérieur), Y vers l'avant (face
éclairée), Z haut. mm.

Pièces fabriquées :
  body   : coque avant alu 6061 (JLCCNC, 3 axes) : bague, fente de lentille, dôme ; ouverte derrière sur Y = -1
  cover  : capot arrière alu 6061 (JLCCNC), demi-gélule Y < -1, collé Dow 7091, rails qui pressent la carte (pad)
  lens   : lentille une pièce (JLC3DP 8001 claire, puis teintée fumée), affleurante, s'enroule sur le dôme (Y > 0)
  comb   : peigne réflecteur blanc 6 cases en entonnoir (JLC3DP résine blanche)
  stem   : tige M8 x 1,25 creuse Ø4 (tige filetée inox DIN 976 percée), vissée + Loctite 638
Achetés (modélisés pour les contrôles) : pad thermique (2 bandes), gel thermique (2 bandes), rondelle rigide noire.

Lancer : .venv/bin/python hardware/boitier/boitier_fine.py  -> hardware/boitier/out/
"""
from pathlib import Path
import math
import numpy as np
from build123d import (Box, Cylinder, Sphere, Circle, Rectangle, SlotCenterToCenter, Pos, Rot, Align, Axis,
                       Plane, Polygon, Solid, Compound, Color, extrude, revolve, export_step, export_stl)

OUT = Path(__file__).parent / "out"
CULL = 1
MIN3 = (Align.MIN,) * 3

# ---------------- Extérieur (plan_fine.py / hardware/interface-carte-boitier.md, figé) ----------------
# Paramètres de forme faciles à changer (bande plus haute / corps plus haut : relancer, tous les contrôles suivent)
BODY_H, BODY_W = 11.0, 13.0     # hauteur (Z) et profondeur (Y) de la gélule
R = BODY_H / 2          # rayon unique
HALF_FLAT = (BODY_W - BODY_H) / 2   # méplat 2 mm : la section est l'offset R du segment Y ∈ [-1, 1]
X_DOME = 54.5           # centre du dôme ; bout à x = 60
X_COLLAR = -3.0         # bague x -3..0
BAND_H, BAND_X0 = 2.2, 4.0      # demi-hauteur de bande : |Z| ≤ 2,2 depuis x = 4 (bout intérieur R = BAND_H)
WALL = 1.2

# ---------------- Contrat carte (hardware/interface-carte-boitier.md) ----------------
PCB_X0, PCB_X1, PCB_Z, PCB_YF, PCB_T = 3.0, 54.5, 4.2, 0.0, 1.0
# LED position v3.2 : SYNIOS P2720 non tournées, 2,0 (X) x 2,75 (Z) x 0,6 (ancien LW/LS G6SP tourné : 3.2, 3.5, 2.1)
POS_W, POS_HZ, POS_H = 2.0, 2.75, 0.6
LED_H = POS_H
AMBER_W, AMBER_HZ, AMBER_H = 2.0, 2.75, 0.6   # v3 : ambre OSRAM P2720, 2,0 (X) x 2,75 (Z) x 0,6 de haut
AMBER = [(5.0 + 4.3 * i, 1.5) for i in range(12)]                 # (x, z)
POS = [(5.0 + (2 * k + 0.5) * 4.3, -2.5) for k in range(6)]       # tournées : 3,2 (X) x 3,5 (Z)
DIVIDERS = [5.0 + (2 * k - 0.5) * 4.3 for k in range(1, 6)]       # 11.45 20.05 28.65 37.25 45.85
Y_COMP = -3.2                                                     # composants arrière Y -1 .. -3,2
WIRE_D = 1.3

# ---------------- Choix boîtier ----------------
R_IN = R - WALL         # 4,3 : cavité = offset concentrique, paroi 1,2 partout
X_CAV = 1.2             # fond de la cavité (paroi d'extrémité x -3 .. 1,2, porte le taraudage M8)
GROOVE_W, GROOVE_D = 0.5, 0.3   # rainure nette à x = 0 (0,3 : garde 1,2 entre fond de rainure et filet M8)
Y_SPLIT = -1.0          # joint capot sur la ligne de tangence
LENS_GAP = 0.25         # v3 : joint silicone 7091 lentille (flancs, siège du dôme), 0,25..0,4
LENS_END_GAP = 0.3      # v3 : jeu au bout intérieur (dilatation PMMA / alu)
BOND = 0.12             # v3 : joint époxy structural capot (DP490 / EA 9497), 0,10..0,15
Y_LENS_IN = 4.0         # face intérieure de la lentille (partie droite)
X_LENS_PLUG = 54.6      # au-delà, la lentille remplit le dôme (bouchon) jusqu'au fond de fente
Y_SLOT = 1.0            # v2.2 : fond de fente au dôme = ligne de tangence Y = +1 : lentille en Y > 1, masque alu noir dessous
Y_COMB_TOP = 3.9        # avant du peigne (0,1 sous la lentille : le peigne ne pousse pas la lentille)
COMB_X0 = 2.35          # début du peigne (paroi d'extrémité 0,8 avant la 1re LED)
COMB_CLR = 0.05         # jeu peigne / alu
DIV_LED, DIV_FUN = 0.9, 0.9     # épaisseur des cloisons au niveau des LED / dans l'entonnoir
PAD_T = 0.3             # pad thermique 0,5 mm comprimé à 0,3
RAIL_Z0 = 3.85          # v2.1 : rails du capot |Z| 3,85..4,2 seulement (bandes de bord sans composants, 0,35)
COVER_KEEP_Y = -3.4     # v2.1 : rien du capot au-dessus de Y -3,4 dans |Z| ≤ 3,65 (0,2 sur les composants)
COMP_SIDE = 3.75        # v2.1 : jeu latéral 0,1 aux composants (|Z| ≤ 3,65) jusqu'à Y -3,25
LEDGE_Z = 3.6           # v2.1 : épaulement alu sur la face avant de la carte, |Z| 3,6..4,2 en haut (2e chemin thermique)
STEM_X1, STEM_X0 = 1.1, -20.0   # tige : bout intérieur x = 1,1 ; dépasse de 17 mm derrière la bague
STEM_OD, BORE_D = 7.97, 4.0
M8_HOLE = 8.0           # taraudage M8x1,25 (représenté au Ø nominal)
COVER_STEM_CLR = 8.1    # gorge Ø8,1 dans le capot autour de la tige (collée Loctite 638)
RELIEF_Y = 2.15         # dégagement des 6 LED position dans la paroi (voir NOTES : conflit contrat)
COMP_X = (3.0, 54.5)    # v2.1 : composants arrière sur toute la longueur (pastilles des fils comprises)
COMP_Z = 3.65
WIRE_PADS = (3.7, 5.2, (-2.85, 0.0, 2.85))   # pastilles SMD 1,5 x 1,5 face arrière


# ================================================================ helpers

def box(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=MIN3)


def cyl_x(x0, x1, d, y=0.0, z=0.0):
    return Pos(x0, y, z) * Rot(0, 90, 0) * Cylinder(d / 2, x1 - x0, align=(Align.CENTER, Align.CENTER, Align.MIN))


def stadium_prism(r, x0, x1):
    """Section gélule (offset r du segment Y ∈ [-1,1]) extrudée de x0 à x1."""
    return extrude(Plane.YZ.offset(x0) * SlotCenterToCenter(2 * HALF_FLAT, 2 * r), amount=x1 - x0, dir=(1, 0, 0))


def capsule(r, x0):
    """Gélule de rayon r de x0 au dôme (dôme = offset r du segment (x=54,5, Y∈[-1,1]), bout à 54,5 + r)."""
    body = stadium_prism(r, x0, X_DOME)
    half = SlotCenterToCenter(2 * HALF_FLAT, 2 * r) & Pos(0, r / 2 + 0.5) * Rectangle(4 * r, r + 1)
    dome = revolve(Plane.YZ.offset(X_DOME) * half, Axis((X_DOME, 0, 0), (0, 1, 0)), 180)
    return body + dome


def band_prism(h, y0, y1):
    """Bande de la lentille vue de face (|Z| ≤ h, bout intérieur arrondi R h centré x = 4 + 2,2) extrudée en Y."""
    xc = BAND_X0 + BAND_H
    sk = Pos(xc + 35, 0) * Rectangle(70, 2 * h) + Pos(xc, 0) * Circle(h)
    pl = Plane(origin=(0, y0, 0), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
    return extrude(pl * sk, amount=y1 - y0, dir=(0, 1, 0))


def seg_cyl(p0, p1, r):
    p0, p1 = np.array(p0, float), np.array(p1, float)
    d = p1 - p0
    return Solid.make_cylinder(r, float(np.linalg.norm(d)), Plane(origin=tuple(p0), z_dir=tuple(d)))


def polyline_wire(pts, d):
    r = d / 2
    s = Pos(*pts[0]) * Sphere(r)
    for a, b in zip(pts, pts[1:]):
        s = s + seg_cyl(a, b, r) + Pos(*b) * Sphere(r)
    return s


# ================================================================ géométrie commune

ENV = capsule(R, X_COLLAR)                                         # extérieur complet x -3 .. 60
GROOVE = stadium_prism(R + 1, -GROOVE_W / 2, GROOVE_W / 2) - stadium_prism(R - GROOVE_D, -1, 1)
CAV = capsule(R_IN, X_CAV)                                         # cavité x 1,2 .. 58,8
M8 = cyl_x(X_COLLAR - 0.1, X_CAV + 0.05, M8_HOLE)
_pz = abs(POS[0][1]) + POS_HZ / 2                                  # bas de la LED position
_need_relief = (math.hypot(max(POS_H - HALF_FLAT, 0), _pz) > R_IN - 0.05)
RELIEFS = [box(x - 1.75, x + 1.75, 0.5, RELIEF_Y, -R_IN - 1e-3, -3.0) for x, _ in POS] if _need_relief else []
# peigne : fenêtres LED jusqu'à 0,1 au-dessus de la plus haute LED, puis entonnoir blanc dès ce niveau
COMB_WIN_Y = max(AMBER_H, POS_H) + 0.1
FUN_ZT = AMBER[0][1] + AMBER_HZ / 2 + 0.125                       # haut de l'entonnoir au pied (ambre)
FUN_ZB = -(abs(POS[0][1]) + POS_HZ / 2 + 0.1)                     # bas de l'entonnoir au pied (position)
# v2.1 : poche du capot au-dessus des composants (en plus de l'arc R 4,3)
COVER_POCKETS = [box(X_CAV, PCB_X1 + 0.05, COVER_KEEP_Y, Y_SPLIT, -COMP_Z, COMP_Z),
                 box(X_CAV, PCB_X1 + 0.05, Y_COMP - 0.05, Y_SPLIT, -COMP_SIDE, COMP_SIDE)]


def make_body():
    b = ENV & (box(-10, 70, Y_SPLIT, 10, -10, 10) + box(-10, 0, -10, 10, -10, 10))   # moitié avant + bague
    b = b - CAV - GROOVE - M8
    for r in RELIEFS:
        b = b - r
    b = b + (ENV & box(X_CAV, PCB_X1, PCB_YF, 10, LEDGE_Z, 10))    # épaulement haut : appui + chaleur face avant
    return b - band_prism(BAND_H, Y_SLOT, 10)                      # fente de lentille, depuis l'avant, jusqu'à Y = 0,2


def make_cover():
    c = ENV & box(BOND, 70, -10, Y_SPLIT - BOND, -10, 10)          # joint époxy 0,12 sur Y = -1 et contre la bague
    c = c - CAV - GROOVE - cyl_x(-1, X_CAV + 0.05, COVER_STEM_CLR)
    for pk in COVER_POCKETS:
        c = c - pk
    for s in (1, -1):   # rails : pressent le bord arrière de la carte (|Z| 3,85..4,2) via le pad
        z0, z1 = sorted((s * RAIL_Z0, s * (R_IN + 0.2)))
        c = c + (ENV & box(PCB_X0, PCB_X1, -10, Y_SPLIT - PAD_T, z0, z1)
                 & box(BOND, 70, -10, Y_SPLIT - BOND, -10, 10))
    return c


def make_lens():
    keep = box(0, 70, Y_LENS_IN, 10, -10, 10) + box(X_LENS_PLUG, 70, Y_SLOT + LENS_GAP, 10, -10, 10)
    band = band_prism(BAND_H - LENS_GAP, Y_SLOT + LENS_GAP, 10) & box(BAND_X0 + LENS_END_GAP, 70, -10, 10, -10, 10)
    return ENV & band & keep


LENS_V3 = Path(__file__).parent / "lens_v3" / "lens_v3.step"
LENS_V3_REAR = Path(__file__).parent / "lens_v3" / "lens_v3_rear.step"   # variante arrière (bande rouge plus haute)
RIB_V3 = Path(__file__).parent / "lens_v3" / "rib_v3.step"       # nervure blanche ambre / position (notes optique)
RIB_V3_REAR = Path(__file__).parent / "lens_v3" / "rib_v3_rear.step"  # nervure de la variante arrière


# Résistances 0603 face avant entre les rangées de LED (carte réelle, KiCad) : R7, R8, R9 en repère lampe
R0603_FRONT = [(6.35, 7.95), (23.55, 25.15), (40.75, 42.35)]
R0603_Z, R0603_H = (-0.93, -0.13), 0.45
NOTCH_M, NOTCH_Y = 0.15, 0.65          # encoche du peigne avant au-dessus des résistances


def make_comb_full(rib_path=RIB_V3):
    """Peigne + nervure séparatrice (fusionnés, même résine blanche) : rib_v3 (avant) ou rib_v3_rear (arrière).
    Le peigne avant est encoché au-dessus de R7/R8/R9 (la nervure avant descend au ras de la carte à cet endroit)."""
    c = make_comb()
    if rib_path.exists():
        from build123d import import_step
        for rib in import_step(str(rib_path)).solids():   # 6 nervures, une par case
            c = c + rib
    if rib_path == RIB_V3:
        for x0, x1 in R0603_FRONT:
            c = c - box(x0 - NOTCH_M, x1 + NOTCH_M, -0.1, NOTCH_Y, R0603_Z[0] - NOTCH_M, R0603_Z[1] + NOTCH_M)
    return c


def import_lens(path):
    from build123d import import_step
    sol = import_step(str(path)).solids()
    return sol[0] if len(sol) == 1 else Compound(sol)


def lens_part():
    """Lentille v3 de l'étude optique si elle existe (hardware/boitier/lens_v3/lens_v3.step), sinon la lentille de secours."""
    if LENS_V3.exists():
        from build123d import import_step
        sol = import_step(str(LENS_V3)).solids()
        return (sol[0] if len(sol) == 1 else Compound(sol)), f"v3 ({LENS_V3.name})"
    return make_lens(), "secours (prisme affleurant, sans lentilles intégrées)"


def make_comb():
    c = stadium_prism(R_IN - COMB_CLR, COMB_X0, PCB_X1) & box(0, 70, PCB_YF, Y_COMB_TOP, -10, LEDGE_Z - COMB_CLR)
    starts = [3.15] + DIVIDERS
    ends = DIVIDERS + [60.0]
    for i, (a, b) in enumerate(zip(starts, ends)):
        la = a if i == 0 else a + DIV_LED / 2
        lb = b - DIV_LED / 2
        c = c - box(la, lb, -0.1, COMB_WIN_Y, -4.5, LEDGE_Z + 0.1)  # fenêtre des 3 LED de la case
        fa = a if i == 0 else a + DIV_FUN / 2
        fb = b - DIV_FUN / 2
        # entonnoir : au pied (Y = COMB_WIN_Y) les deux rangées (Z FUN_ZB .. FUN_ZT) -> à Y = 3,9 la bande (Z ±2,2)
        y0 = COMB_WIN_Y - 0.01
        trap = Polygon((y0, FUN_ZB), (y0, FUN_ZT), (Y_COMB_TOP, BAND_H), (Y_COMB_TOP + 0.3, BAND_H),
                       (Y_COMB_TOP + 0.3, -BAND_H), (Y_COMB_TOP, -BAND_H), align=None)
        # v2.2 : sens imposé (+X). Sans dir, l'enroulement du polygone extrudait vers -X (cases décalées, bug v2.1)
        c = c - extrude(Plane.YZ.offset(fa) * trap, amount=fb - fa, dir=(1, 0, 0))
    return c


def make_stem():
    return cyl_x(STEM_X0, STEM_X1, STEM_OD) - cyl_x(STEM_X0 - 1, STEM_X1 + 1, BORE_D)


def make_pad():
    return Compound([box(PCB_X0, PCB_X1, Y_SPLIT - PAD_T, Y_SPLIT, z0, z1)
                     for z0, z1 in ((RAIL_Z0, PCB_Z), (-PCB_Z, -RAIL_Z0))])


def make_gel():
    """Gel thermique faible ressuage entre les bords longs de la carte et les méplats du corps (jeu 0,1)."""
    return Compound([box(PCB_X0, PCB_X1, PCB_YF - PCB_T, PCB_YF, PCB_Z, R_IN),
                     box(PCB_X0, PCB_X1, PCB_YF - PCB_T, PCB_YF, -R_IN, -PCB_Z)])


def make_washer():
    return cyl_x(X_COLLAR - 1.5, X_COLLAR, 11.0) - cyl_x(X_COLLAR - 2, X_COLLAR + 1, 8.2)


def refs():
    board = box(PCB_X0, PCB_X1, PCB_YF - PCB_T, PCB_YF, -PCB_Z, PCB_Z)
    leds = [box(x - AMBER_W / 2, x + AMBER_W / 2, PCB_YF, PCB_YF + AMBER_H, z - AMBER_HZ / 2, z + AMBER_HZ / 2)
            for x, z in AMBER]
    leds += [box(x - POS_W / 2, x + POS_W / 2, PCB_YF, PCB_YF + POS_H, z - POS_HZ / 2, z + POS_HZ / 2) for x, z in POS]
    comps = box(*COMP_X, Y_COMP, PCB_YF - PCB_T, -COMP_Z, COMP_Z)
    # 3 fils : pastille arrière -> sous la carte -> remontée dans la chambre x 1,2..3 -> alésage Ø4 de la tige
    yw = PCB_YF - PCB_T - 0.05 - WIRE_D / 2
    xp = (WIRE_PADS[0] + WIRE_PADS[1]) / 2                      # bout du fil sur la pastille
    zc, zp, zm = 0.0, WIRE_PADS[2][2], WIRE_PADS[2][0]
    wires = [polyline_wire([(xp, yw, zu), (2.3, yw, zu), (1.4, yb, zb), (STEM_X0 - 2, yb, zb)], WIRE_D)
             for zu, yb, zb in ((zc, -1.3, 0.0), (zp, -0.1, 0.7), (zm, -0.1, -0.7))]
    # U4 HTSSOP-24 tourné : corps 7,8 (X) x 4,4 (Z) x 1,2, broches 6,4 en Z -> |Z| ≤ 3,2 (exemple à X 26..33,8)
    u4 = box(26.0, 33.8, PCB_YF - PCB_T - 1.2, PCB_YF - PCB_T, -3.2, 3.2)
    r0603 = Compound([box(x0, x1, PCB_YF, PCB_YF + R0603_H, *R0603_Z) for x0, x1 in R0603_FRONT])
    return dict(pcb=board, leds=Compound(leds), r0603_avant=r0603, comps_arriere=comps, u4=u4,
                fil_cligno=wires[0], fil_position=wires[1], fil_masse=wires[2])


# ================================================================ contrôles

def vol_inter(a, b):
    try:
        r = a & b
        return abs(r.volume) if r is not None else 0.0
    except Exception:  # noqa: BLE001
        return float("nan")


def ray_hit_y(shape, x, z, y0=-5.0, y1=20.0, w=0.004):
    hit = shape & box(x - w, x + w, y0, y1, z - w, z + w)
    if hit is None or hit.volume < 1e-9:
        return None
    bb = hit.bounding_box()
    return bb.min.Y, bb.max.Y


def side_faces(solid, x_end):
    """Faces extérieures sauf la face d'extrémité côté moto (traversée par le taraudage)."""
    return Compound([f for f in solid.faces() if not (abs(f.center().X - x_end) < 1e-6 and abs(f.normal_at().X) > 0.99)])


# ================================================================ rendus

def tri_mesh(shape, tol=0.04):
    v, t = shape.tessellate(tol, 0.2)
    return np.array([[p.X, p.Y, p.Z] for p in v]), np.array(t)


def split_long(tris, lmax=1.5):
    """Coupe les triangles longs (tri par profondeur du peintre plus juste)."""
    out = []
    while len(tris):
        e = np.stack([np.linalg.norm(tris[:, (i + 1) % 3] - tris[:, i], axis=1) for i in range(3)], 1)
        k = e.argmax(1); long = e.max(1) > lmax
        out.append(tris[~long])
        t = tris[long]; k = k[long]; idx = np.arange(len(t))
        a, b, c = t[idx, k], t[idx, (k + 1) % 3], t[idx, (k + 2) % 3]
        m = (a + b) / 2
        tris = np.concatenate([np.stack([a, m, c], 1), np.stack([m, b, c], 1)]) if len(t) else t
    return np.concatenate(out)


def render(scenes, path, elev, azim, title, zoom=1.0):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    e, a = np.radians(elev), np.radians(azim)
    cam = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
    key = np.array([0.3, 0.6, 1.0]); key /= np.linalg.norm(key)
    half = cam + key; half /= np.linalg.norm(half)
    all_tris, all_cols = [], []
    for shape, rgb, alpha, offset, gloss in scenes:
        v, t = tri_mesh(shape)
        tris = split_long((v + np.array(offset))[t])
        n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        vis = CULL * (n @ cam) > 0                      # maillage orienté vers l'extérieur : on retire les faces arrière
        tris, n = tris[vis], n[vis]
        diff = 0.35 + 0.65 * np.clip(n @ key, 0, 1)
        spec = gloss * np.clip(n @ half, 0, 1) ** (60 if gloss > 0.5 else 12)
        cols = np.clip(np.outer(diff, rgb) + spec[:, None] * 0.9 + 0.02, 0, 1)
        all_tris.append(tris)
        all_cols.append(np.hstack([cols, np.full((len(cols), 1), alpha)]))
    tris, cols = np.vstack(all_tris), np.vstack(all_cols)
    bg = "#15171c"
    fig = plt.figure(figsize=(14, 7), dpi=200, facecolor=bg)
    ax = fig.add_subplot(111, projection="3d", facecolor=bg)
    ax.add_collection3d(Poly3DCollection(tris, facecolors=cols, edgecolors="none", antialiased=False, zsort="average"))
    pts = tris.reshape(-1, 3)
    lo, hi = pts.min(0), pts.max(0)
    ax.set_xlim(lo[0], hi[0]); ax.set_ylim(lo[1], hi[1]); ax.set_zlim(lo[2], hi[2])
    ax.set_box_aspect(hi - lo, zoom=zoom)
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    fig.subplots_adjust(0, 0, 1, 1)
    import io
    buf = io.BytesIO(); fig.savefig(buf, facecolor=bg, format="png"); plt.close(fig)
    buf.seek(0); img = plt.imread(buf)[..., :3]
    ref = np.array(matplotlib.colors.to_rgb(bg))
    ys, xs = np.nonzero(np.abs(img - ref).max(2) > 0.015)
    m = 40
    img = img[max(ys.min() - m, 0):ys.max() + m, max(xs.min() - m, 0):xs.max() + m]
    if img.shape[1] < 1500:                    # place pour le titre
        padw = (1500 - img.shape[1]) // 2
        img = np.pad(img, ((0, 0), (padw, padw), (0, 0)), constant_values=0)
        img[:, :padw] = ref; img[:, -padw:] = ref
    h, w = img.shape[:2]
    fig = plt.figure(figsize=(w / 200, (h + 110) / 200), dpi=200, facecolor=bg)
    fig.figimage(img, 0, 0)
    fig.text(0.5, 1 - 55 / (h + 110), title, color="#e8e8e8", fontsize=12, ha="center", va="center")
    fig.savefig(path, facecolor=bg)
    plt.close(fig)


def run_checks(parts, rf, title):
    """Tous les contrôles d'un assemblage (avant ou arrière)."""
    print(f"\n################ ASSEMBLAGE {title} ################")
    dens = dict(body=2.70, cover=2.70, lens=1.19, comb=1.19, stem=7.93, pad=3.0, gel=2.6, washer=2.70)
    mat = dict(body="Al 6061", cover="Al 6061", lens="PMMA/résine", comb="résine", stem="inox A2-70",
               pad="pad thermique", gel="gel thermique", washer="rondelle rigide alu noir")
    print("== Pièces ==")
    for name, s in parts.items():
        bb = s.bounding_box()
        print(f"{name:7s} valide={str(s.is_valid):5s} {bb.size.X:6.2f} x {bb.size.Y:5.2f} x {bb.size.Z:5.2f} "
              f"x[{bb.min.X:6.2f},{bb.max.X:6.2f}] y[{bb.min.Y:5.2f},{bb.max.Y:5.2f}] "
              f"vol {s.volume:8.1f} mm3  {s.volume * dens[name] / 1000:5.2f} g ({mat[name]})")
    print(f"  (lentille en PMMA/résine 1,19 : {parts['lens'].volume * 1.19e-3:.2f} g ; "
          f"tige si alu : {parts['stem'].volume * 2.70e-3:.2f} g)")

    print("\n== Intersections entre pièces (mm3) ==")
    names = list(parts)
    worst = 0.0
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            v = vol_inter(parts[a], parts[b]); worst = max(worst, v)
            if v > 1e-6:
                print(f"  !! {a} ∩ {b} = {v:.5f}")
    print(f"  {len(names) * (len(names) - 1) // 2} paires, max = {worst:.5f}")

    print("\n== Carte / LED / composants / fils contre pièces (mm3) ==")
    worst_ref = 0.0
    for rn, r in rf.items():
        for pn, p in parts.items():  # noqa: B007
            v = vol_inter(r, p); worst_ref = max(worst_ref, v)
            if v > 1e-6:
                print(f"  !! {rn} ∩ {pn} = {v:.5f}")
    rn = list(rf)
    for i, a in enumerate(rn):
        for b in rn[i + 1:]:
            if {a, b} <= {"pcb", "leds"} or {a, b} <= {"pcb", "comps_arriere"} or {a, b} <= {"pcb", "r0603_avant"} or "u4" in (a, b):
                continue
            if "comps_arriere" in (a, b) and (a + b).count("fil"):   # un fil est soudé dans l'enveloppe : seulement au-dessus de sa pastille
                v = vol_inter(rf[a] & rf[b], box(WIRE_PADS[1], 70, -10, 10, -10, 10))
                print(f"  {a} ∩ {b} hors pastilles (X > {WIRE_PADS[1]}) = {v:.5f}")
                worst_ref = max(worst_ref, v)
                continue
            v = vol_inter(rf[a], rf[b]); worst_ref = max(worst_ref, v)
            if v > 1e-6:
                print(f"  !! {a} ∩ {b} = {v:.5f}")
    print(f"  max = {worst_ref:.5f}")
    for w in ("fil_cligno", "fil_position", "fil_masse"):
        print(f"  jeu {w:12s} -> carte {rf[w].distance_to(rf['pcb']):.2f}, tige {rf[w].distance_to(parts['stem']):.2f}, "
              f"corps {rf[w].distance_to(parts['body']):.2f}, capot {rf[w].distance_to(parts['cover']):.2f}")
    print(f"  R7/R8/R9 (0603 avant) -> peigne {rf['r0603_avant'].distance_to(parts['comb']):.3f}, -> lentille "
          f"{rf['r0603_avant'].distance_to(parts['lens']):.3f}")
    print(f"  jeu LED -> corps {rf['leds'].distance_to(parts['body']):.3f}, -> peigne+nervure {rf['leds'].distance_to(parts['comb']):.3f}, "
          f"-> lentille {rf['leds'].distance_to(parts['lens']):.3f}")
    print(f"  carte -> corps {rf['pcb'].distance_to(parts['body']):.3f} (contact sur l'épaulement |Z| {LEDGE_Z}..4,2) ; "
          f"carte -> capot {rf['pcb'].distance_to(parts['cover']):.3f} (le pad fait le contact) ; "
          f"composants -> capot {rf['comps_arriere'].distance_to(parts['cover']):.3f}")
    print(f"  U4 HTSSOP-24 tourné (|Z| ≤ 3,2 broches comprises) hors enveloppe composants : "
          f"{rf['u4'].volume - vol_inter(rf['u4'], rf['comps_arriere']):.5f} mm3 ; U4 -> capot {rf['u4'].distance_to(parts['cover']):.2f}, "
          f"-> pad {rf['u4'].distance_to(parts['pad']):.2f}")
    print(f"  gel : 2 bandes {R_IN - PCB_Z:.2f} entre bords de carte et méplats ; gel -> carte "
          f"{parts['gel'].distance_to(rf['pcb']):.3f}, -> corps {parts['gel'].distance_to(parts['body']):.3f}")
    jf = [f for f in parts["cover"].faces() if abs(f.center().Y - (Y_SPLIT - BOND)) < 1e-6 and f.normal_at().Y > 0.99]
    ef = [f for f in parts["cover"].faces() if abs(f.center().X - BOND) < 1e-6 and f.normal_at().X < -0.99]
    print(f"  joint époxy capot : {BOND} mm ; surface plane Y = -1 : {sum(f.area for f in jf):.0f} mm2, "
          f"face contre la bague : {sum(f.area for f in ef):.0f} mm2")
    keep = box(COMP_X[0], COMP_X[1], COVER_KEEP_Y, Y_SPLIT, -COMP_Z, COMP_Z)
    print(f"  capot ∩ zone interdite (X 3..54,5, Y -3,4..-1, |Z| ≤ 3,65) = {vol_inter(parts['cover'], keep):.5f} mm3")
    print(f"  pad : 2 bandes |Z| {RAIL_Z0}..{PCB_Z}, X {PCB_X0}..{PCB_X1}, {PAD_T} écrasé ; "
          f"pad -> carte {parts['pad'].distance_to(rf['pcb']):.3f}, pad -> rails {parts['pad'].distance_to(parts['cover']):.3f}, "
          f"pad -> composants {parts['pad'].distance_to(rf['comps_arriere']):.3f}")

    print("\n== Peigne : cloisons relevées sur la pièce (sondage en X à Y 3,0 Z 1,2 et Y 1,0 Z 1,5) ==")
    comb = parts["comb"]
    for yy, zz in ((3.0, 1.2), (1.0, 1.5)):   # Z hors des nervures (avant Z -1,35..-0,1 ; arrière Z 0..0,5)
        xs = np.arange(2.0, 55.0, 0.05)
        occ = np.array([vol_inter(comb, box(x - 0.005, x + 0.005, yy - 0.005, yy + 0.005, zz - 0.005, zz + 0.005)) > 1e-12
                        for x in xs])
        ed = xs[1:][np.diff(occ.astype(int)) != 0]
        walls = [(round(a - 0.025, 2), round(b - 0.025, 2)) for a, b in zip(ed[::2], ed[1::2])]
        print(f"  Y={yy} Z={zz} : matière en X {walls}")
    print(f"  attendu : cloisons centrées {[round(d, 2) for d in DIVIDERS]} ; case 6 ouverte de 45,85 au dôme")
    print("\n== Ligne de vue LED -> face intérieure de la lentille (rayon depuis le centre de la LED) ==")
    obst = dict(comb=comb, body=parts["body"], cover=parts["cover"])
    def los(p0, x, zt):
        h = ray_hit_y(parts["lens"], x, zt)
        if h is None:
            return None
        r = seg_cyl(p0, (x, h[0] - 0.01, zt), 0.02)
        return [n for n, s_ in obst.items() if vol_inter(r, s_) > 1e-9]
    n_ok = 0
    for kind, leds, yh in (("ambre", AMBER, AMBER_H), ("position", POS, LED_H)):
        for x, z in leds:
            hit = los((x, yh + 0.01, z), x, z)
            tag = "pas de lentille sur cet axe" if hit is None else ("dégagé" if not hit else f"bloqué par {hit}")
            extra = ""
            if hit is None or hit:   # rayon oblique vers le bord de bande le plus proche
                zt = max(-BAND_H + 0.4, min(BAND_H - 0.4, z))
                h2 = los((x, yh + 0.01, z), x, zt)
                extra = f" ; oblique vers Z={zt:+.1f} : {'dégagé' if h2 == [] else 'bloqué ' + str(h2)}"
            n_ok += hit == []
            print(f"  {kind:8s} x={x:5.2f} z={z:+.1f} : +Y {tag}{extra}")
    print(f"  {n_ok}/18 LED voient la lentille droit devant")

    print(f"\n== Optique : face LED (ambre Y = {AMBER_H}, position Y = {LED_H}) -> surface extérieure de la lentille ==")
    lens = parts["lens"]
    top = ray_hit_y(lens, 30.0, 0.0)[1]
    print(f"  axe de la bande (Z = 0) : depuis le plan ambre {top - AMBER_H:.2f} mm, depuis le plan position "
          f"{top - LED_H:.2f} mm (exigé ≥ 4,3)")
    da = [ray_hit_y(lens, x, z)[1] - AMBER_H for x, z in AMBER]
    print(f"  dans l'axe de chaque LED ambre (Z = +1,5) : min {min(da):.2f} / max {max(da):.2f} mm")
    dp = [ray_hit_y(lens, x, -BAND_H + LENS_GAP + 0.01)[1] - LED_H for x, _ in POS]
    print(f"  LED position (Z = -2,5, hors bande) -> bord bas de la bande : {min(dp):.2f} mm")
    th = [(lambda h: h[1] - h[0])(ray_hit_y(lens, x, z)) for x in (8, 20, 40, 52) for z in (0, 1.5, -1.9, 1.9)]
    print(f"  épaisseur lentille (partie droite) : {min(th):.2f} .. {max(th):.2f} mm ; "
          f"bouchon du dôme : {ray_hit_y(lens, 59.0, 0)[1] - ray_hit_y(lens, 59.0, 0)[0]:.2f} mm en Y")

    print("\n== Parois mini (distance peau extérieure -> vide intérieur) ==")
    skin = side_faces(ENV - GROOVE, X_COLLAR)
    walls = {
        "cavité principale (offset R 4,3)": skin.distance_to(CAV),
        "taraudage M8 (bague, fond de rainure)": skin.distance_to(cyl_x(X_COLLAR + 0.05, X_CAV, M8_HOLE)),
        "gorge tige dans le capot (Ø8,1)": side_faces(ENV - GROOVE, X_COLLAR).distance_to(
            cyl_x(0.0, X_CAV, COVER_STEM_CLR) & box(0, 2, -10, Y_SPLIT, -10, 10)),
        "dégagements LED position (×6)": min((skin.distance_to(r) for r in RELIEFS), default=WALL),
        "poche composants du capot (coins)": min(skin.distance_to(pk & box(0, 70, -10, Y_SPLIT, -10, 10))
                                                 for pk in COVER_POCKETS),
    }
    for k, v in walls.items():
        print(f"  {k:40s} {v:.3f} mm {'OK' if v >= 1.2 - 1e-3 else '< 1,2 !!'}")
    hb = ray_hit_y(parts["body"], 59.5, 0.0)
    print(f"  pont alu au bout du dôme (sous la lentille, Y {hb[0]:.2f}..{hb[1]:.2f}) : {hb[1] - hb[0]:.2f} mm")
    print(f"  peigne : cloisons {DIV_LED} (niveau LED) / {DIV_FUN} (entonnoir), paroi d'extrémité {3.15 - COMB_X0:.2f}")



# ================================================================ main

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    lens_shape, lens_src = lens_part()
    parts = dict(body=make_body(), cover=make_cover(), lens=lens_shape, comb=make_comb_full(RIB_V3), stem=make_stem(),
                 pad=make_pad(), gel=make_gel(), washer=make_washer())
    rf = refs()
    have_rear = LENS_V3_REAR.exists() and RIB_V3_REAR.exists()
    parts_r = dict(parts, lens=import_lens(LENS_V3_REAR), comb=make_comb_full(RIB_V3_REAR)) if have_rear else None
    for title, pp, lsrc, rib in (("AVANT", parts, lens_src, RIB_V3), ("ARRIÈRE", parts_r, LENS_V3_REAR.name, RIB_V3_REAR)):
        if pp is None:
            print(f"\n!! assemblage {title} impossible : {LENS_V3_REAR.name} ou {RIB_V3_REAR.name} manquant")
            continue
        print(f"\nLentille {title} : {lsrc} ; nervure : {rib.name if rib.exists() else 'aucune'}")
        print(f"  jeux lentille -> peigne+nervure {pp['lens'].distance_to(pp['comb']):.3f}, -> corps "
              f"{pp['lens'].distance_to(pp['body']):.3f}, -> capot {pp['lens'].distance_to(pp['cover']):.3f}")
        run_checks(pp, rf, title)

    # ---------------- exports
    for name, s in parts.items():
        export_step(s, str(OUT / f"{name}.step"))
        export_stl(s, str(OUT / f"{name}.stl"), tolerance=0.01, angular_tolerance=0.1)
    colors = dict(body=(0.08, 0.08, 0.09), cover=(0.08, 0.08, 0.09), lens=(0.16, 0.13, 0.11),
                  comb=(0.95, 0.95, 0.95), stem=(0.1, 0.1, 0.1), pad=(0.55, 0.3, 0.6), gel=(0.6, 0.6, 0.65),
                  washer=(0.06, 0.06, 0.07))
    kids = []
    for n, s in parts.items():
        s.label = n; s.color = Color(*colors[n]); kids.append(s)
    pcb_ref = Compound([rf["pcb"], rf["leds"], rf["comps_arriere"]]); pcb_ref.label = "PCB_reference"
    pcb_ref.color = Color(0.1, 0.45, 0.2)
    wires_ref = Compound([rf["fil_cligno"], rf["fil_position"], rf["fil_masse"]]); wires_ref.label = "fils_reference"
    wires_ref.color = Color(0.8, 0.2, 0.1)
    export_step(Compound(children=kids + [pcb_ref, wires_ref], label="capsule_fine"), str(OUT / "assembly.step"))
    if parts_r is not None:   # jeu complet arrière : seules la lentille et le peigne changent
        for n, fn in (("lens", "lens_arriere"), ("comb", "comb_arriere")):
            export_step(parts_r[n], str(OUT / f"{fn}.step"))
            export_stl(parts_r[n], str(OUT / f"{fn}.stl"), tolerance=0.01, angular_tolerance=0.1)
        kids_r = []
        for n, s_ in parts_r.items():
            s_.label = {"lens": "lens_arriere", "comb": "comb_arriere"}.get(n, n); s_.color = Color(*colors[n])
            kids_r.append(s_)
        export_step(Compound(children=kids_r + [pcb_ref, wires_ref], label="capsule_fine_arriere"),
                    str(OUT / "assembly_arriere.step"))

    # ---------------- rendus
    BLK, SMOKE, WHITE, PCBG, AMB = (0.075, 0.075, 0.085), (0.13, 0.11, 0.10), (0.9, 0.9, 0.88), (0.1, 0.45, 0.22), (1.0, 0.62, 0.12)
    o = (0, 0, 0)
    asm = [(parts["body"], BLK, 1.0, o, 0.25), (parts["cover"], BLK, 1.0, o, 0.25), (parts["stem"], BLK, 1.0, o, 0.3),
           (parts["washer"], (0.03, 0.03, 0.03), 1.0, o, 0.0), (parts["comb"], (0.5, 0.5, 0.49), 1.0, o, 0.0),
           (rf["leds"], (0.45, 0.33, 0.12), 1.0, o, 0.0), (parts["lens"], SMOKE, 0.82, o, 1.0)]
    render(asm, OUT / "assemble_avant.png", 18, 55, "Capsule Fine · assemblée, avant 3/4 (lentille fumée, bout enroulé)")
    render(asm, OUT / "assemble_arriere.png", 22, -130, "Capsule Fine · arrière : capot collé sur la ligne de tangence, tige M8")
    expl = [(parts["body"], BLK, 1.0, o, 0.25), (parts["lens"], SMOKE, 0.8, (0, 12, 0), 1.0),
            (parts["comb"], WHITE, 1.0, (0, -9, 0), 0.0),
            (rf["pcb"], PCBG, 1.0, (0, -16, 0), 0.0), (rf["leds"], AMB, 1.0, (0, -16, 0), 0.0),
            (rf["comps_arriere"], (0.2, 0.2, 0.2), 1.0, (0, -16, 0), 0.0),
            (parts["pad"], (0.55, 0.3, 0.6), 1.0, (0, -22, 0), 0.0),
            (parts["cover"], BLK, 1.0, (0, -28, 0), 0.25),
            (parts["stem"], BLK, 1.0, (-14, 0, 0), 0.3), (parts["washer"], (0.03, 0.03, 0.03), 1.0, (-7, 0, 0), 0.0)]
    render(expl, OUT / "eclate.png", 32, -62,
           "Éclaté · lentille / corps / peigne blanc / carte / pad / capot / tige M8 + rondelle")
    print("\nExports :", ", ".join(sorted(p.name for p in OUT.iterdir())))
