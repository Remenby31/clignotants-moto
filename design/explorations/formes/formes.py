"""3 pistes de forme (extérieur + lentille), pour comparer. Repère : X le long (0 = côté moto), Y avant, Z haut. mm.
Pistes et références : docs/recherche/inspirations.md. Lancer : .venv/bin/python design/explorations/formes/formes.py"""
from pathlib import Path
from build123d import *

OUT = Path(__file__).parent / "formes_out"

def stem_and_ferrule(d_ferrule=14.0, l_ferrule=5.0):
    stem = Rot(0, -90, 0) * (Cylinder(4, 16, align=(Align.CENTER, Align.CENTER, Align.MIN))
                             - Cylinder(2, 16, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    ferrule = Rot(0, -90, 0) * (Cylinder(d_ferrule / 2, l_ferrule, align=(Align.CENTER, Align.CENTER, Align.MIN))
                                - Cylinder(4.1, l_ferrule, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    return Pos(-l_ferrule, 0, 0) * stem, ferrule

def section_prism(pts_yz, length):
    """Extrude un profil (y, z) le long de X sur [0, length]."""
    face = Plane.YZ * make_face(Polyline(*pts_yz, close=True))
    return extrude(face, amount=length)

def plan_prism(pts_xy, h=40):
    return Pos(0, 0, -h / 2) * extrude(make_face(Polyline(*pts_xy, close=True)), amount=h)

def side_prism(pts_xz, w=40):
    face = Plane.XZ * make_face(Polyline(*pts_xz, close=True))
    return Pos(0, w / 2, 0) * extrude(face, amount=w)

# --- A · Prisme Sombre (réf. Yamaha LED Flashers Plus, GK Design) -----------------------------
def prisme():
    L = 56
    sec = [(7.5, -3.5), (7.5, 3.5), (4.5, 6.5), (-5.5, 6.5), (-7.5, 4.5), (-7.5, -4.5), (-5.5, -6.5), (4.5, -6.5)]
    body = section_prism(sec, L) & plan_prism([(0, -9), (45, -9), (56, -2), (56, 2), (45, 9), (0, 9)])
    win = Pos(6, 3.5, -2.5) * Box(52, 6, 5, align=(Align.MIN,) * 3)
    lens = body & win
    return body - win, lens

# --- B · Fuseau Effilé (réf. Ducati Performance 96680971BA) -----------------------------------
def fuseau():
    L = 58
    ell = Plane.YZ * Ellipse(7.5, 6.5)
    body = extrude(ell, amount=L)
    body &= side_prism([(0, -6.5), (47, -6.0), (58, -2.0), (58, 2.5), (47, 6.5), (0, 6.5)])
    body &= plan_prism([(0, -8), (47, -8), (58, -2.5), (58, 2.5), (47, 8), (0, 8)])
    groove = Pos(4, 4.6, -4.2) * Box(46, 5, 4.7, align=(Align.MIN,) * 3)       # bande dans la moitié basse, sous la lèvre
    lens = Pos(0, -1.0, 0) * (body & groove)                                    # en retrait de 1 mm : l'ombre de la lèvre
    return body - groove, lens

# --- C · Capsule Pure (réf. Knog Mid Cobber) ----------------------------------------------------
def capsule():
    L, R, H = 54, 6.5, 13          # section en gélule 15 × 13 : 2 mm de méplat + 2 demi-cercles R 6,5
    xs = L - R
    alongX = lambda y: Pos(0, y, 0) * (Rot(0, 90, 0) * Cylinder(R, xs, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    body = Box(xs, 2, H, align=(Align.MIN, Align.CENTER, Align.CENTER)) + alongX(1) + alongX(-1)
    end = Pos(xs, 1, 0) * Sphere(R) + Pos(xs, -1, 0) * Sphere(R) + Pos(xs, 0, 0) * (Rot(90, 0, 0) * Cylinder(R, 2))
    body = body + (end & Pos(xs, 0, 0) * Box(R + 1, 16, 14, align=(Align.MIN, Align.CENTER, Align.CENTER)))
    win = Pos(4, 0.6, -8) * Box(L, 9, 16, align=(Align.MIN,) * 3)              # toute la moitié avant
    lens = body & win
    return body - win, lens

# --- D · Néon Tron (réf. Light Cycle de Tron: Legacy, design Daniel Simon) ----------------------
# Coque prisme noire ; deux fins traits de lumière (Ø 2,2) posés sur les arêtes avant haut et bas,
# qui filent jusqu'à la pointe et s'y rejoignent en V. Balayage : les deux traits avancent ensemble vers la pointe.
def tron():
    body, _ = prisme()
    def line(sign):
        pts = [(4.5, 7.05, sign * 3.95), (46.5, 7.05, sign * 3.95), (55.4, 1.7, 0.0)]
        prof = Plane(origin=pts[0], z_dir=(1, 0, 0)) * Circle(0.95)
        return sweep(prof, path=Polyline(*pts), transition=Transition.ROUND)
    lines = line(+1) + line(-1)
    return body - lines, lines

# --- Dérivés de la Capsule (même référence : Knog Cobber) --------------------------------------
# Règle commune : la lentille reste sur la moitié avant (y > 0) : le blanc avant ne doit pas se voir de derrière (R48/R53).
def capsule_body(L, W, H):
    R, half = H / 2, (W - H) / 2
    xs = L - R
    alongX = lambda y: Pos(0, y, 0) * (Rot(0, 90, 0) * Cylinder(R, xs, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    body = Box(xs, 2 * half, H, align=(Align.MIN, Align.CENTER, Align.CENTER)) + alongX(half) + alongX(-half)
    end = Pos(xs, half, 0) * Sphere(R) + Pos(xs, -half, 0) * Sphere(R) + Pos(xs, 0, 0) * (Rot(90, 0, 0) * Cylinder(R, 2 * half))
    return body + (end & Pos(xs, 0, 0) * Box(R + 1, W + 2, H + 2, align=(Align.MIN, Align.CENTER, Align.CENTER)))

def cap_pure():
    return capsule()

def cap_fine():                     # plus fine, plus longue, bande de 4,4 mm qui s'enroule sur le bout
    L, W, H = 60, 13, 11
    body = capsule_body(L, W, H)
    win = Pos(4, 0.3, -2.2) * Box(L, 8, 4.4, align=(Align.MIN,) * 3)
    lens = body & win
    return body - win, lens

def cap_biseau():                   # bout coupé en biais (plus long devant) ; la coupe est une lentille
    L, W, H = 56, 15, 13
    body = capsule_body(L + 4, W, H)
    cut_plane = Plane(origin=(L - 3, 0, 0), z_dir=(1, -0.55, 0))
    keep = cut_plane.reverse() * Box(200, 200, 200, align=(Align.CENTER, Align.CENTER, Align.MIN))
    body = body & keep
    slab = cut_plane.reverse() * Pos(0, 0, 0) * Box(200, 200, 2.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    face_lens = body & (cut_plane * Box(200, 200, 0.01)) if False else body - (cut_plane.reverse() * Pos(0, 0, 2.0) * Box(200, 200, 200, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    front = body & (Pos(4, 0.6, -8) * Box(L + 10, 9, 16, align=(Align.MIN,) * 3))
    lens = front + (face_lens & Pos(0, -1.5, -8) * Box(L + 10, 20, 16, align=(Align.MIN,) * 3))
    return body - lens, lens

def cap_tron():                     # coque noire brillante ; deux traits qui suivent la courbe et se rejoignent au bout
    L, W, H = 54, 15, 13
    body = capsule_body(L, W, H)
    xs, R = L - H / 2, H / 2
    def line(sign):
        pts = [(4.5, 6.35, sign * 3.4), (xs, 6.35, sign * 3.4), (xs + 4.2, 5.0, sign * 2.0), (L - 0.4, 2.6, 0.0)]
        prof = Plane(origin=pts[0], z_dir=(1, 0, 0)) * Circle(0.85)
        return sweep(prof, path=Polyline(*pts), transition=Transition.ROUND)
    lines = line(+1) + line(-1)
    return body - lines, lines

def cap_fumee():                    # lentille fumée sur toute la moitié avant + méplats ; corps noir : disparaît éteint
    L, W, H = 54, 15, 13
    body = capsule_body(L, W, H)
    win = Pos(3, -0.2, -8) * Box(L, 9, 16, align=(Align.MIN,) * 3)
    lens = body & win
    return body - win, lens

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    stem, ferrule = stem_and_ferrule()
    export_stl(stem, str(OUT / "stem.stl"), tolerance=0.005, angular_tolerance=0.05)
    export_stl(ferrule, str(OUT / "ferrule.stl"), tolerance=0.005, angular_tolerance=0.05)
    for name, fn in (("prisme", prisme), ("fuseau", fuseau), ("capsule", capsule), ("tron", tron), ("cap_pure", cap_pure), ("cap_fine", cap_fine), ("cap_biseau", cap_biseau), ("cap_tron", cap_tron), ("cap_fumee", cap_fumee)):
        body, lens = fn()
        for part, shp in (("body", body), ("lens", lens)):
            export_stl(shp, str(OUT / f"{name}_{part}.stl"), tolerance=0.005, angular_tolerance=0.05)
            bb = shp.bounding_box()
            print(f"{name}_{part}: {bb.size.X:.1f} × {bb.size.Y:.1f} × {bb.size.Z:.1f}  x {bb.min.X:.1f}..{bb.max.X:.1f}  valide={shp.is_valid}")
