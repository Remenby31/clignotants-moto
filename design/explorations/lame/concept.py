"""Concepts de clignotant MT-07 — CAO en code (build123d).

Repère : X le long du clignotant (0 = côté moto, +X = vers l'extérieur),
Y vers l'avant (face éclairée), Z vers le haut. Unités : mm.
Lancer : .venv/bin/python design/explorations/lame/concept.py  → STL dans cad/out/
"""
from pathlib import Path
from build123d import *

OUT = Path(__file__).parent / "out"

# ---------- Concept A « Lame » : barre fine, balayage séquentiel ----------
L, D, H = 52.0, 14.0, 11.0          # longueur, profondeur, hauteur
R_EDGE = 2.5                        # congé des arêtes
WIN_Z = 4.0                         # hauteur de la fenêtre lumineuse
WIN_X0 = 4.0                        # la fenêtre commence à 4 mm de la moto
LENS_Y0 = 1.0                       # face arrière de la lentille (épaisseur 6 mm)
N_LED, PITCH = 12, 3.8


def envelope():
    b = Box(L, D, H, align=(Align.MIN, Align.CENTER, Align.CENTER))
    return fillet(b.edges(), R_EDGE)


def lame():
    env = envelope()
    win = Pos(WIN_X0, LENS_Y0, -WIN_Z / 2) * Box(
        L, D, WIN_Z, align=(Align.MIN, Align.MIN, Align.MIN))
    lens = env & win
    cavity = Pos(3, -5.2, -4.2) * Box(L - 5, 6.4, 8.4, align=(Align.MIN,) * 3)
    body = env - win - cavity
    # tige filetée M8 creuse (passage des fils) + rondelle caoutchouc
    stem = Pos(0, 0, 0) * Rot(0, -90, 0) * (
        Cylinder(4, 16, align=(Align.CENTER, Align.CENTER, Align.MIN))
        - Cylinder(2, 16, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    washer = Rot(0, -90, 0) * (
        Cylinder(7, 1.5, align=(Align.CENTER, Align.CENTER, Align.MIN))
        - Cylinder(4.1, 1.5, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    pcb = Pos(WIN_X0, -4.6, -4) * Box(L - WIN_X0 - 3, 0.8, 8, align=(Align.MIN,) * 3)
    x0 = WIN_X0 + (L - WIN_X0 - 3 - (N_LED - 1) * PITCH) / 2
    leds = [Pos(x0 + i * PITCH, -3.8 + 0.95, 0) * Box(3.5, 1.9, 2.8) for i in range(N_LED)]
    return dict(body=body, lens=lens, stem=stem, washer=washer, pcb=pcb,
                leds=Compound(leds))


# ---------- Concept B « Pin » : petit cylindre, fondu doux ----------
def pin():
    R, LP, LENS = 7.0, 34.0, 7.0
    env = Rot(0, 90, 0) * Cylinder(R, LP, align=(Align.CENTER, Align.CENTER, Align.MIN))
    env = fillet(env.edges().sort_by(Axis.X)[-1:], 2.0)
    cut = Pos(LP - LENS, 0, 0) * Box(LENS + 1, 2 * R + 2, 2 * R + 2,
                                     align=(Align.MIN, Align.CENTER, Align.CENTER))
    lens = env & cut
    body = env - cut
    stem = Rot(0, -90, 0) * (
        Cylinder(4, 16, align=(Align.CENTER, Align.CENTER, Align.MIN))
        - Cylinder(2, 16, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    return dict(body=body, lens=lens, stem=stem)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, parts in (("lame", lame()), ("pin", pin())):
        for part, shape in parts.items():
            export_stl(shape, str(OUT / f"{name}_{part}.stl"), tolerance=0.02, angular_tolerance=0.1)
            bb = shape.bounding_box()
            print(f"{name}_{part}: {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm")
