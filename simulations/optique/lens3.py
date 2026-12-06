"""Lentille v3 (option A) : modèle optique paramétrique pour l'optimisation + scène v3 (CAO 22:10, P2720).

Lentille = base affleurante (bande |Z| ≤ 1,95, face intérieure Y = 4,0) ∪ 12 lentilles « coussin » ellipsoïdales (une par
LED ambre, convexes vers la LED) ∪ bande basse « position » (prisme sous la bande, face dépolie).
Peigne v3 (hardware/boitier/out/comb.stl) ∪ nervure séparatrice blanche entre la rangée ambre et la rangée position (proposée).
"""
from pathlib import Path

import numpy as np
import trimesh
from shapely.geometry import Point, Polygon as SPoly, box as sbox

from geom import LENS, COMB, BLACK, PCB, LEDPKG, _box, capsule_dist
from tracer import lambert, EPS

HERE = Path(__file__).parent
CADV3 = HERE / "cad_v3"
XA = 5.0 + 4.3 * np.arange(12)
XP = 5.0 + (2 * np.arange(6) + 0.5) * 4.3
DIV = 5.0 + (2 * np.arange(1, 6) - 0.5) * 4.3
ZA, ZP = 1.5, -2.5
HB = 1.95                    # demi-hauteur de la lentille (fente 2,2 − joint 0,25)
Y_IN = 4.0
ROT = np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])   # extrusion (Y, Z) → long de X

DEFAULT = dict(
    yv=2.2,        # sommet des coussins ambre (Y)
    rx=2.6,        # rayon de courbure au sommet, en X (mm)
    rz=2.6,        # rayon de courbure au sommet, en Z
    ay=6.0,        # demi-axe Y de l'ellipsoïde (forme loin du sommet : grand = presque sphérique localement)
    zc=1.3,        # Z du sommet (axe optique du coussin)
    zsep=-0.9,     # limite basse des coussins ambre / haute de la bande position
    ps_y=3.2,      # face intérieure de la bande position (Y)
    ps_tilt=0.0,   # pente de cette face (dY/dZ)
    ps_sigma=20.0, # dépoli de la face intérieure de la bande position (°)
    rib=True,      # nervure séparatrice du peigne
    rib_t=0.6,
)


def extrude_yz(poly, x0, x1):
    m = trimesh.creation.extrude_polygon(poly, x1 - x0)
    T = ROT.copy()
    T[0, 3] = x0
    m.apply_transform(T)
    return m


def cell_ranges():
    """Plage X de chaque coussin ambre : du milieu entre LED (dans une case) jusqu'à 0,55 de la cloison."""
    out = []
    for i, x in enumerate(XA):
        lo = 4.6 if i == 0 else (x - 2.15 if i % 2 == 1 else DIV[i // 2 - 1] + 0.55)
        hi = 54.4 if i == 11 else (x + 2.15 if i % 2 == 0 else DIV[i // 2] - 0.55)
        out.append((lo, hi))
    return out


def lens_mesh(p):
    sec = Point(1.0, 0.0).buffer(5.5, quad_segs=96).intersection(sbox(Y_IN, -HB, 7.0, HB))
    parts = [extrude_yz(sec, 4.3, 54.6)]
    for (lo, hi), x in zip(cell_ranges(), XA):
        ax = np.sqrt(p["rx"] * p["ay"])
        az = np.sqrt(p["rz"] * p["ay"])
        s = trimesh.creation.icosphere(subdivisions=5)
        s.apply_scale([ax, p["ay"], az])
        s.apply_translation([x, p["yv"] + p["ay"], p["zc"]])
        cap = trimesh.boolean.intersection([s, _box(lo, hi, p["yv"] - 0.05, Y_IN + 0.05, p["zsep"], HB)], engine="manifold")
        parts.append(cap)
    # bande position : prisme sous la bande, face intérieure Y = ps_y + tilt·(Z − zmid), entre les cloisons
    z0, z1 = -HB, p["zsep"] - (p["rib_t"] + 0.1 if p["rib"] else 0.0)
    if z1 - z0 > 0.3:
        zm = 0.5 * (z0 + z1)
        ya, yb = p["ps_y"] + p["ps_tilt"] * (z0 - zm), p["ps_y"] + p["ps_tilt"] * (z1 - zm)
        poly = SPoly([(ya, z0), (Y_IN + 0.05, z0), (Y_IN + 0.05, z1), (yb, z1)])
        edges = np.r_[4.6, np.ravel(np.c_[DIV - 0.55, DIV + 0.55]), 54.4].reshape(-1, 2)
        for a, b in edges:
            parts.append(extrude_yz(poly, a, b))
    lens = trimesh.boolean.union(parts, engine="manifold")
    if p["rib"]:
        z0, z1 = groove_z(p)
        lens = trimesh.boolean.difference([lens, _box(4.0, 55.0, 2.0, groove_top(p), z0, z1)], engine="manifold")
    return lens


def groove_z(p):
    """Rainure dans la lentille qui reçoit la nervure : 0,1 de jeu de chaque côté."""
    return p["zsep"] - 0.15 - p["rib_t"], p["zsep"] + 0.05


def groove_top(p):
    """Fond de rainure : 1,2 mm sous la peau extérieure (épaisseur mini du pont de lentille)."""
    z0, z1 = groove_z(p)
    zz = max(abs(z0), abs(z1))
    return 1.0 + np.sqrt(5.5 ** 2 - zz ** 2) - 1.2 if p.get("groove", True) else Y_IN


def rib_mesh(p):
    """Nervure séparatrice (ajout au peigne) : de la carte à 0,1 sous la lentille, entre les cloisons de chaque case."""
    t = p["rib_t"]
    ztop = p["zsep"] - 0.1                        # face haute de la nervure côté ambre
    yt = groove_top(p) - 0.1
    poly = SPoly([(0.0, -0.05 - t), (0.0, -0.05), (2.15, -0.05), (Y_IN - 0.3, ztop), (yt, ztop), (yt, ztop - t), (Y_IN - 0.3, ztop - t), (2.15, -0.05 - t)])
    poly = poly.convex_hull
    starts, ends = np.r_[3.15, DIV + 0.45], np.r_[DIV - 0.45, 54.5]
    return trimesh.util.concatenate([extrude_yz(poly, a, b) for a, b in zip(starts, ends)])


def scene(p, lens=None):
    parts, mats = [], []

    def add(m, k):
        parts.append(m)
        mats.append(np.full(len(m.faces), k, np.int8))

    add(lens if lens is not None else (lens_mesh_v3(p) if p.get("v3") else lens_mesh(p)), LENS)
    add(trimesh.load(CADV3 / "comb.stl"), COMB)
    if p["rib"]:
        add(rib_mesh_v3(p) if p.get("v3") else rib_mesh(p), COMB)
    add(trimesh.load(CADV3 / "body.stl"), BLACK)
    add(trimesh.load(CADV3 / "cover.stl"), BLACK)
    add(_box(3.0, 54.5, -1.0, 0.0, -4.2, 4.2), PCB)
    for x in XA:
        add(_box(x - 1.0, x + 1.0, 0.0, 0.6, ZA - 1.375, ZA + 1.375), LEDPKG)
    for x in XP:
        add(_box(x - 1.6, x + 1.6, 0.0, 2.1, ZP - 1.75, ZP + 1.75), LEDPKG)
    sc = trimesh.util.concatenate(parts)
    mat = np.concatenate(mats)
    outer = (mat == LENS) & (np.abs(capsule_dist(sc.triangles_center) - 5.5) < 0.12) & (sc.face_normals[:, 1] > -0.2)
    return sc, mat, outer


def emit_amber(n, rng):
    """P2720 : fenêtre phosphore ~1,6 (X) × 2,4 (Z) à Y = 0,6, lambertienne."""
    src = np.repeat(np.arange(12), n)
    pos = np.c_[XA[src] + rng.uniform(-0.8, 0.8, len(src)), np.full(len(src), 0.6 + EPS), ZA + rng.uniform(-1.2, 1.2, len(src))]
    return pos, lambert(np.tile([0.0, 1.0, 0.0], (len(src), 1)), rng), src


def emit_pos(n, rng):
    src = np.repeat(np.arange(6), n)
    r = 1.2 * np.sqrt(rng.random(len(src)))
    a = 2 * np.pi * rng.random(len(src))
    pos = np.c_[XP[src] + r * np.cos(a), np.full(len(src), 2.1 + EPS), ZP + r * np.sin(a)]
    return pos, lambert(np.tile([0.0, 1.0, 0.0], (len(src), 1)), rng), src


# ---------------------------------------------------------------- coussins asphériques (surface biconique en champ de hauteurs)

def biconic_sag(dx, dz, rx, rz, kx, kz):
    """Flèche d'une surface biconique (sommet 0, convexe vers −Y) ; NaN au-delà du domaine défini."""
    cx, cz = 1.0 / rx, 1.0 / rz
    num = cx * dx ** 2 + cz * dz ** 2
    disc = 1 - (1 + kx) * cx ** 2 * dx ** 2 - (1 + kz) * cz ** 2 * dz ** 2
    with np.errstate(invalid="ignore"):
        return num / (1 + np.sqrt(disc))


def heightfield_solid(xs, zs, F, ytop):
    """Solide fermé entre la surface Y = F(x, z) (bas) et le plan Y = ytop (haut) ; F ≤ ytop − 0,02 imposé."""
    F = np.minimum(np.nan_to_num(F, nan=ytop - 0.02), ytop - 0.02)
    nx, nz = len(xs), len(zs)
    X, Z = np.meshgrid(xs, zs, indexing="ij")
    bot = np.c_[X.ravel(), F.ravel(), Z.ravel()]
    top = np.c_[X.ravel(), np.full(X.size, ytop), Z.ravel()]
    V = np.r_[bot, top]
    idx = np.arange(nx * nz).reshape(nx, nz)
    faces = []
    a, b, c, d = idx[:-1, :-1].ravel(), idx[1:, :-1].ravel(), idx[1:, 1:].ravel(), idx[:-1, 1:].ravel()
    faces += [np.c_[a, b, c], np.c_[a, c, d]]                                  # bas (normale −Y)
    o = nx * nz
    faces += [np.c_[a + o, c + o, b + o], np.c_[a + o, d + o, c + o]]          # haut
    ring = np.r_[idx[:, 0], idx[-1, 1:], idx[-2::-1, -1], idx[0, -2:0:-1]]     # bord, dans l'ordre
    r2 = np.roll(ring, -1)
    faces += [np.c_[ring, ring + o, r2], np.c_[r2, ring + o, r2 + o]]
    m = trimesh.Trimesh(V, np.vstack(faces), process=True)
    if m.volume < 0:
        m.invert()
    return m


def lens_mesh_asph(p, res=0.08):
    """Variante : coussins biconiques (rx, rz, kx, kz, zc, pente pz) au lieu des ellipsoïdes."""
    sec = Point(1.0, 0.0).buffer(5.5, quad_segs=96).intersection(sbox(Y_IN, -HB, 7.0, HB))
    parts = [extrude_yz(sec, 4.3, 54.6)]
    for (lo, hi), x in zip(cell_ranges(), XA):
        xs = np.linspace(lo, hi, max(int((hi - lo) / res), 8))
        zs = np.linspace(p["zsep"], HB, max(int((HB - p["zsep"]) / res), 8))
        X, Z = np.meshgrid(xs, zs, indexing="ij")
        F = p["yv"] + biconic_sag(X - x, Z - p["zc"], p["rx"], p["rz"], p["kx"], p["kz"]) + p.get("pz", 0.0) * (Z - p["zc"])
        parts.append(heightfield_solid(xs, zs, F, Y_IN + 0.08))
    z0, z1 = -HB, p["zsep"] - (p["rib_t"] + 0.1 if p["rib"] else 0.0)
    if z1 - z0 > 0.3:
        zm = 0.5 * (z0 + z1)
        ya, yb = p["ps_y"] + p["ps_tilt"] * (z0 - zm), p["ps_y"] + p["ps_tilt"] * (z1 - zm)
        poly = SPoly([(ya, z0), (Y_IN + 0.05, z0), (Y_IN + 0.05, z1), (yb, z1)])
        edges = np.r_[4.6, np.ravel(np.c_[DIV - 0.55, DIV + 0.55]), 54.4].reshape(-1, 2)
        for a, b in edges:
            parts.append(extrude_yz(poly, a, b))
    lens = trimesh.boolean.union(parts, engine="manifold")
    if p["rib"]:
        z0, z1 = groove_z(p)
        lens = trimesh.boolean.difference([lens, _box(4.0, 55.0, 2.0, groove_top(p), z0, z1)], engine="manifold")
    return lens


# ---------------------------------------------------------------- v3 retenue : coussins asphériques + bande position imageante + nervure

def lens_mesh_v3(p, res=0.08):
    """Coussins ambre biconiques (Z ≥ zsep) + bande position (Z ≤ zsep − gap) : surface cylindrique asphérique en Z
    (sommet ps_y, rayon ps_r, conique ps_k, axe Z = ps_zc), dépolie ps_sigma, entre les cloisons. Pas de rainure."""
    sec = Point(1.0, 0.0).buffer(5.5, quad_segs=96).intersection(sbox(Y_IN, -HB, 7.0, HB))
    parts = [extrude_yz(sec, 4.3, 54.6)]
    for (lo, hi), x in zip(cell_ranges(), XA):
        xs = np.linspace(lo, hi, max(int((hi - lo) / res), 8))
        zs = np.linspace(p["zsep"], HB, max(int((HB - p["zsep"]) / res), 8))
        X, Z = np.meshgrid(xs, zs, indexing="ij")
        F = p["yv"] + biconic_sag(X - x, Z - p["zc"], p["rx"], p["rz"], p["kx"], p["kz"]) + p.get("pz", 0.0) * (Z - p["zc"])
        parts.append(heightfield_solid(xs, zs, F, Y_IN + 0.08))
    z1 = p["zsep"] - p["gap"]
    if z1 + HB > 0.25:
        zs = np.linspace(-HB, z1, max(int((z1 + HB) / 0.04), 6))
        edges = np.r_[4.6, np.ravel(np.c_[DIV - 0.55, DIV + 0.55]), 54.4].reshape(-1, 2)
        for a, b in edges:
            xs = np.linspace(a, b, 6)
            X, Z = np.meshgrid(xs, zs, indexing="ij")
            F = p["ps_y"] + biconic_sag(0 * X, Z - p["ps_zc"], 1e6, p["ps_r"], 0.0, p["ps_k"]) + p.get("ps_t", 0.0) * (Z - p["ps_zc"])
            parts.append(heightfield_solid(xs, zs, F, Y_IN + 0.08))
    return trimesh.boolean.union(parts, engine="manifold")


def rib_mesh_v3(p):
    """Nervure séparatrice (ajout au peigne), 0,1 sous la lentille : de la carte (Z −0,7..−0,1, entre les boîtiers)
    jusqu'à la lentille (Z zsep − gap + 0,05 .. zsep − 0,05)."""
    zt0, zt1 = p["zsep"] - p["gap"] + 0.05, p["zsep"] - 0.05
    yt = p["rib_y"]
    poly = SPoly([(0.0, -0.7), (0.0, -0.1), (2.15, -0.1), (yt, zt1), (yt, zt0), (2.15, -0.7)]).convex_hull
    starts, ends = np.r_[3.15, DIV + 0.45], np.r_[DIV - 0.45, 54.5]
    return trimesh.util.concatenate([extrude_yz(poly, a, b) for a, b in zip(starts, ends)])


# ---------------------------------------------------------------- v3b : LED position au format P2720 (tournée 2,75 X × 2,0 Z) + « pied » collecteur

POS_P2720 = dict(bx=2.75, bz=2.0, h=0.6, ex=1.2, ez=0.8)   # boîtier et demi-fenêtre émettrice


def foot_top(z):
    """Dessus du pied : parallèle à la paroi basse de l'entonnoir du peigne (0,1 de jeu), plafonné à Y 4,05."""
    return np.minimum(Y_IN + 0.05, 2.19 + (z + 3.9) * (1.71 / 1.7) - 0.1)


def foot_poly(p):
    z1 = p["zsep"] - p["gap"]
    zs = np.linspace(p["zb"], z1, 40)
    F = p["ps_y"] + biconic_sag(0 * zs, zs - p["ps_zc"], 1e6, p["ps_r"], 0.0, p["ps_k"])
    top = foot_top(zs)
    F = np.clip(np.nan_to_num(F, nan=9.0), 0.9, top - 0.3)
    pts = [(y, z) for y, z in zip(F, zs)] + [(t, z) for t, z in zip(top[::-1], zs[::-1])]
    return SPoly(pts).buffer(0)


def lens_mesh_v3b(p, res=0.08):
    q = dict(p, gap=99.0)                       # coussins ambre seuls (pas de bande position v3)
    lens = lens_mesh_v3(q, res)
    poly = foot_poly(p)
    edges = np.r_[4.6, np.ravel(np.c_[DIV - 0.55, DIV + 0.55]), 54.4].reshape(-1, 2)
    parts = [lens] + [extrude_yz(poly, a, b) for a, b in edges]
    return trimesh.boolean.union(parts, engine="manifold")


def scene_v3b(p, lens=None, rib=None):
    parts, mats = [], []

    def add(m, k):
        parts.append(m)
        mats.append(np.full(len(m.faces), k, np.int8))

    add(lens if lens is not None else lens_mesh_v3b(p), LENS)
    add(trimesh.load(CADV3 / "comb.stl"), COMB)
    add(rib if rib is not None else rib_mesh_v3(p), COMB)
    add(trimesh.load(CADV3 / "body.stl"), BLACK)
    add(trimesh.load(CADV3 / "cover.stl"), BLACK)
    add(_box(3.0, 54.5, -1.0, 0.0, -4.2, 4.2), PCB)
    for x in XA:
        add(_box(x - 1.0, x + 1.0, 0.0, 0.6, ZA - 1.375, ZA + 1.375), LEDPKG)
    b = POS_P2720
    for x in XP:
        add(_box(x - b["bx"] / 2, x + b["bx"] / 2, 0.0, b["h"], ZP - b["bz"] / 2, ZP + b["bz"] / 2), LEDPKG)
    sc = trimesh.util.concatenate(parts)
    mat = np.concatenate(mats)
    outer = (mat == LENS) & (np.abs(capsule_dist(sc.triangles_center) - 5.5) < 0.12) & (sc.face_normals[:, 1] > -0.2)
    return sc, mat, outer


def emit_pos_p2720(n, rng):
    b = POS_P2720
    src = np.repeat(np.arange(6), n)
    pos = np.c_[XP[src] + rng.uniform(-b["ex"], b["ex"], len(src)), np.full(len(src), b["h"] + EPS),
                ZP + rng.uniform(-b["ez"], b["ez"], len(src))]
    return pos, lambert(np.tile([0.0, 1.0, 0.0], (len(src), 1)), rng), src


def rib_mesh_rear(p):
    """Nervure arrière : paroi droite Z −0,6..−0,1 de la carte (Y 0) à Y 3,9, entre les cloisons."""
    poly = SPoly([(0.0, -0.6), (0.0, -0.1), (3.9, -0.1), (3.9, -0.6)])
    starts, ends = np.r_[3.15, DIV + 0.45], np.r_[DIV - 0.45, 54.5]
    return trimesh.util.concatenate([extrude_yz(poly, a, b) for a, b in zip(starts, ends)])


GROOVE_REAR = (-0.65, -0.05)


def rear_groove_top(bridge=1.2):
    return 1.0 + np.sqrt(5.5 ** 2 - max(abs(GROOVE_REAR[0]), abs(GROOVE_REAR[1])) ** 2) - bridge


def lens_mesh_rear(p):
    lens = lens_mesh_v3(p)
    if p.get("groove", True):
        g = _box(4.0, 55.0, 2.0, rear_groove_top(p.get("bridge", 1.2)), *GROOVE_REAR)
        lens = trimesh.boolean.difference([lens, g], engine="manifold")
    return lens


def rib_mesh_rear2(p):
    """Nervure arrière qui entre dans la rainure de la lentille (jusqu'à 0,1 sous le fond de rainure)."""
    yt = rear_groove_top(p.get("bridge", 1.2)) - 0.1 if p.get("groove", True) else 3.9
    poly = SPoly([(0.0, -0.6), (0.0, -0.1), (yt, -0.1), (yt, -0.6)])
    starts, ends = np.r_[3.15, DIV + 0.45], np.r_[DIV - 0.45, 54.5]
    return trimesh.util.concatenate([extrude_yz(poly, a, b) for a, b in zip(starts, ends)])


def rear_groove(p):
    """Rainure (lentille) + nervure (peigne) entre coussins ambre (Z ≥ zsep) et bande rouge (Z ≤ zsep − gap)."""
    return p["zsep"] - 0.65, p["zsep"] - 0.05


def lens_mesh_rear3(p):
    lens = lens_mesh_v3(p)
    z0, z1 = rear_groove(p)
    yt = 1.0 + np.sqrt(5.5 ** 2 - max(abs(z0), abs(z1)) ** 2) - p.get("bridge", 1.2)
    return trimesh.boolean.difference([lens, _box(4.0, 55.0, 2.0, yt, z0, z1)], engine="manifold")


def rib_mesh_rear3(p):
    z0, z1 = rear_groove(p)
    yt = 1.0 + np.sqrt(5.5 ** 2 - max(abs(z0), abs(z1)) ** 2) - p.get("bridge", 1.2) - 0.1
    y0 = 0.0 if z1 - 0.05 < 0.075 else 0.7          # au-dessus du boîtier ambre (Y ≤ 0,6) si la nervure le surplombe
    poly = SPoly([(y0, z0 + 0.05), (y0, z1 - 0.05), (yt, z1 - 0.05), (yt, z0 + 0.05)])
    starts, ends = np.r_[3.15, DIV + 0.45], np.r_[DIV - 0.45, 54.5]
    return trimesh.util.concatenate([extrude_yz(poly, a, b) for a, b in zip(starts, ends)])
