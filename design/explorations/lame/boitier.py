"""Boîtier fabricable du clignotant « Lame » (concept A) — build123d.

Repère (identique à design/explorations/lame/concept.py et hardware/interface-carte-boitier.md) : X le long de la lame
(0 = côté moto, +X vers l'extérieur), Y vers l'avant (face éclairée), Z haut. mm.

Pièces :
  body   : corps alu 6061 usiné 3 axes (JLCCNC), ouvert à l'arrière
  cover  : couvercle arrière alu (JLCCNC), collé + joint formé en place
  lens   : diffuseur PMMA opale / résine translucide, affleurant, enroule le bout
  comb   : peigne réflecteur blanc (JLC3DP résine blanche), 5 cellules
  stem   : tige M8x1,25 creuse Ø4 (tige filetée inox percée), vissée dans le corps
  washer : rondelle EPDM Ø14 / Ø8,2 x 1,5

Lancer : .venv/bin/python design/explorations/lame/boitier.py  → cad/boitier_out/
"""
from pathlib import Path
import numpy as np
from build123d import (Box, Cylinder, Pos, Rot, Align, Axis, Plane, Polygon,
                       Compound, Color, fillet, extrude, export_step, export_stl)

OUT = Path(__file__).parent / "boitier_out"
MIN3 = (Align.MIN,) * 3

# ---------------- Enveloppe (look concept A, inchangé) ----------------
L, D, H = 52.0, 14.0, 11.0
R_EDGE = 2.5
Y_FRONT, Y_BACK = D / 2, -D / 2

# ---------------- Contrat PCB (hardware/interface-carte-boitier.md) ----------------
PCB_X0, PCB_X1 = 3.0, 50.0
PCB_Z = 4.0                     # PCB de z -4 à +4
PCB_T = 1.0
Y_PCB = -0.5                    # face avant du PCB (choix boîtier)
LED_H = 2.1
LED_W_X, LED_W_Z = 3.5, 3.6
LED_X = [5.7 + 4.4 * i for i in range(10)]
BACK_COMP_H = 2.2
Y_LED_TOP = Y_PCB + LED_H                       # 1.6
Y_PCB_BACK = Y_PCB - PCB_T                      # -1.5
Y_COMP_BACK = Y_PCB_BACK - BACK_COMP_H          # -3.7

# ---------------- Choix boîtier ----------------
CLR = 0.1          # jeu PCB / poche
R_TOOL = 1.0       # rayon d'angle intérieur (fraise Ø2)
Y_SPLIT = -4.5     # plan de joint corps / couvercle
X_TOOTH = 2.9      # épaisseur du talon côté moto (porte le taraudage M8)
Z_CAV = 3.1        # demi-hauteur de la cavité avant (épaulements PCB de 3,1 à 4,1)
Y_FW = 3.5         # face intérieure de la paroi avant
Y_STEP = 5.0       # gradin d'appui de la lentille (épaisseur lentille 2 mm au centre)
WIN_X0, WIN_Z = 4.0, 2.0      # fenêtre visible : x 4 → bout, z ±2 (hardware/interface-carte-boitier.md)
SLOT_Z, SLOT_X0 = 1.4, 4.6    # lumière à travers la paroi avant (gradin 0,6 mm)
Y_TIP_STEP = 1.0              # gradin de la partie « bout » de la lentille
GLUE = 0.05                   # joint de colle lentille
STEM_Y, STEM_Z = -1.5, 0.0    # axe tige M8 (décalé de 1,5 mm vers l'arrière, voir NOTES)
M8_D, BORE_D = 8.0, 4.0
DIVIDERS = [5.7 + 4.4 * (2 * k + 1.5) for k in range(4)]   # 12.3 21.1 29.9 38.7


def box(x0, x1, y0, y1, z0, z1, r=0.0):
    """Boîte alignée ; r>0 arrondit les arêtes parallèles à Y (rayon d'outil)."""
    b = Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=MIN3)
    return fillet(b.edges().filter_by(Axis.Y), r) if r > 0 else b


def cyl_x(x0, x1, y, z, d):
    return Pos(x0, y, z) * Rot(0, 90, 0) * Cylinder(d / 2, x1 - x0, align=(Align.CENTER, Align.CENTER, Align.MIN))


def cyl_y(x, z, y0, y1, d):
    return Pos(x, y0, z) * Rot(-90, 0, 0) * Cylinder(d / 2, y1 - y0, align=(Align.CENTER, Align.CENTER, Align.MIN))


def envelope():
    b = Box(L, D, H, align=(Align.MIN, Align.CENTER, Align.CENTER))
    return fillet(b.edges(), R_EDGE)


ENV = envelope()


def make_body():
    b = ENV - box(X_TOOTH, 60, -10, Y_SPLIT, -10, 10)                 # zone couvercle
    # poche arrière PCB (usinée depuis l'arrière) + dégagements d'angle Ø1,2
    b -= box(X_TOOTH, PCB_X1 + CLR, Y_SPLIT - 1, Y_PCB, -PCB_Z - CLR, PCB_Z + CLR, R_TOOL)
    for x in (PCB_X0 + 0.25, PCB_X1 - 0.25):
        for s in (1, -1):
            b -= cyl_y(x, s * (PCB_Z - 0.35), Y_SPLIT - 1, Y_PCB, 1.2)
    # cavité avant (LED + peigne), plus étroite → épaulements d'appui du PCB z 3,1..4,1
    b -= box(3.4, PCB_X1 + CLR, Y_PCB - 0.1, Y_FW, -Z_CAV, Z_CAV, R_TOOL)
    # usinages depuis l'avant : fenêtre + gradin, lumière, logement du bout
    b -= box(WIN_X0, 60, Y_STEP, 10, -WIN_Z, WIN_Z, R_TOOL)
    b -= box(SLOT_X0, PCB_X1 + CLR + 1, Y_FW - 0.1, Y_STEP + 0.1, -SLOT_Z, SLOT_Z, R_TOOL)
    b -= box(PCB_X1 + CLR, 60, Y_TIP_STEP, 10, -WIN_Z, WIN_Z, R_TOOL)
    # taraudage M8x1,25 (fraisé) dans le talon, débouchant dans la poche
    b -= cyl_x(-1, X_TOOTH + 0.01, STEM_Y, STEM_Z, M8_D)
    return b


def make_cover():
    c = ENV & box(X_TOOTH + GLUE, 60, -10, Y_SPLIT, -10, 10)
    # lèvre de centrage (0,6 mm) qui entre dans la poche, jeu 0,1 = joint de colle
    lip = box(3.0, 50.0, Y_SPLIT, Y_SPLIT + 1.0, -4.0, 4.0, 1.2) \
        - box(3.6, 49.4, Y_SPLIT - 1, Y_SPLIT + 2, -3.4, 3.4, 0.6)
    # rails : pincent le bord libre du PCB (z 3,2..4,0) via pad thermique 0,2 mm
    rails = [box(4.0, 49.0, Y_SPLIT, Y_PCB_BACK - 0.2, z0, z1) for z0, z1 in ((3.2, 4.0), (-4.0, -3.2))]
    return c + lip + rails[0] + rails[1]


def make_lens():
    slab = ENV & box(WIN_X0 + GLUE, 60, Y_STEP + GLUE, 10, -WIN_Z + GLUE, WIN_Z - GLUE, R_TOOL - GLUE)
    tip = ENV & box(PCB_X1 + CLR + GLUE, 60, Y_TIP_STEP + GLUE, Y_STEP + GLUE + 0.01,
                    -WIN_Z + GLUE, WIN_Z - GLUE, R_TOOL - GLUE)
    return slab + tip


def make_comb():
    y0, y1 = Y_LED_TOP + 0.2, Y_FW - 0.05          # 1.8 .. 3.45
    c = box(3.5, 50.0, y0, y1, -3.0, 3.0, 1.1)
    # cellules en entonnoir (z ±2,2 côté LED → ±1,4 côté lentille)
    k = (2.2 - 1.4) / (y1 - y0)
    ya, yb = y0 - 0.1, y1 + 0.1
    za, zb = 2.2 + 0.1 * k, 1.4 - 0.1 * k
    trap = Polygon((ya, -za), (ya, za), (yb, zb), (yb, -zb), align=None)
    edges = [4.3] + [v for d in DIVIDERS for v in (d - 0.5, d + 0.5)] + [51.0]
    for xa, xb in zip(edges[::2], edges[1::2]):
        c -= extrude(Plane.YZ.offset(xa) * trap, amount=xb - xa)
    # ailettes dans la lumière de la paroi avant, jusqu'à 0,1 mm de la lentille
    for d in DIVIDERS:
        c += box(d - 0.4, d + 0.4, y1 - 0.01, Y_STEP - 0.05, -SLOT_Z + 0.1, SLOT_Z - 0.1)
    return c


def make_stem():
    return cyl_x(-16.0, 2.6, STEM_Y, STEM_Z, 7.95) - cyl_x(-17, 3, STEM_Y, STEM_Z, BORE_D)


def make_washer():
    return cyl_x(-1.5, 0.0, STEM_Y, STEM_Z, 14.0) - cyl_x(-2, 1, STEM_Y, STEM_Z, 8.2)


def pcb_refs():
    board = box(PCB_X0, PCB_X1, Y_PCB_BACK, Y_PCB, -PCB_Z, PCB_Z)
    leds = [box(x - LED_W_X / 2, x + LED_W_X / 2, Y_PCB, Y_LED_TOP, -LED_W_Z / 2, LED_W_Z / 2) for x in LED_X]
    comps = box(PCB_X0 + 1, PCB_X1 - 1, Y_COMP_BACK, Y_PCB_BACK, -PCB_Z + 1, PCB_Z - 1)
    wires = [cyl_x(-16, 7, -2.2, z, 1.3) for z in (0.65, -0.65)]
    return dict(pcb_board=board, pcb_leds=Compound(leds), pcb_back_comps=comps, wires=Compound(wires))


# ---------------------------------------------------------------- checks

def vol_inter(a, b):
    try:
        r = a & b
        return abs(r.volume) if r is not None else 0.0
    except Exception as e:  # noqa: BLE001
        return float("nan")


def led_to_lens(lens):
    """Distance face avant LED → face extérieure du diffuseur, rayon +Y depuis chaque LED."""
    out = []
    for x in LED_X:
        for z in (-1.5, 0.0, 1.5):
            ray = box(x - 0.005, x + 0.005, Y_LED_TOP, 20, z - 0.005, z + 0.005)
            hit = ray & lens
            out.append(hit.bounding_box().max.Y - Y_LED_TOP)
    return min(out)


# ---------------------------------------------------------------- rendus

def tri_mesh(shape, tol=0.05):
    v, t = shape.tessellate(tol, 0.2)
    return np.array([[p.X, p.Y, p.Z] for p in v]), np.array(t)


def render(scenes, path, elev, azim, title):
    """Rendu sans GUI : tous les triangles dans une seule collection (tri par profondeur)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    e, a = np.radians(elev), np.radians(azim)
    cam = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
    light = cam + np.array([0.0, 0.0, 0.6]); light /= np.linalg.norm(light)
    all_tris, all_cols = [], []
    for shape, rgb, alpha, offset in scenes:
        v, t = tri_mesh(shape)
        tris = (v + np.array(offset))[t]
        n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        shade = 0.25 + 0.75 * np.abs(n @ light) ** 1.5
        cols = np.clip(np.outer(shade, rgb) + 0.05, 0, 1)
        all_tris.append(tris)
        all_cols.append(np.hstack([cols, np.full((len(cols), 1), alpha)]))
    tris, cols = np.vstack(all_tris), np.vstack(all_cols)

    fig = plt.figure(figsize=(12, 6), dpi=160, facecolor="#111317")
    ax = fig.add_subplot(111, projection="3d", facecolor="#111317")
    ax.add_collection3d(Poly3DCollection(tris, facecolors=cols, edgecolors="none", zsort="average"))
    pts = tris.reshape(-1, 3)
    lo, hi = pts.min(0), pts.max(0)
    ax.set_xlim(lo[0], hi[0]); ax.set_ylim(lo[1], hi[1]); ax.set_zlim(lo[2], hi[2])
    ax.set_box_aspect(hi - lo, zoom=0.92)
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    fig.text(0.5, 0.94, title, color="#e8e8e8", fontsize=13, ha="center")
    fig.subplots_adjust(0, 0, 1, 1)
    fig.savefig(path, facecolor=fig.get_facecolor())
    plt.close(fig)


# ---------------------------------------------------------------- main

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    parts = dict(body=make_body(), cover=make_cover(), lens=make_lens(), comb=make_comb(),
                 stem=make_stem(), washer=make_washer())
    refs = pcb_refs()

    print("== Pièces ==")
    print(f"{'pièce':8s} {'valide':6s} {'bbox X x Y x Z (mm)':>24s} {'vol mm3':>9s} {'g Al6061':>9s} {'g PMMA':>7s}")
    for name, s in parts.items():
        bb = s.bounding_box()
        v = s.volume
        print(f"{name:8s} {str(s.is_valid):6s} {bb.size.X:7.2f} x {bb.size.Y:5.2f} x {bb.size.Z:5.2f} "
              f"{v:9.1f} {v * 2.70e-3:9.2f} {v * 1.19e-3:7.2f}")
        export_step(s, str(OUT / f"{name}.step"))
        export_stl(s, str(OUT / f"{name}.stl"), tolerance=0.01, angular_tolerance=0.1)

    print("\n== Intersections entre pièces (mm3) ==")
    names = list(parts)
    worst = 0.0
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            v = vol_inter(parts[a], parts[b]); worst = max(worst, v)
            print(f"  {a:6s} ∩ {b:6s} = {v:.4f}")
    print(f"  max = {worst:.4f}")

    print("\n== Volumes PCB / fils (hardware/interface-carte-boitier.md) contre pièces (mm3) ==")
    worst_ref = 0.0
    for rn, r in refs.items():
        for pn, p in parts.items():
            v = vol_inter(r, p); worst_ref = max(worst_ref, v)
            if v > 1e-4:
                print(f"  !! {rn} ∩ {pn} = {v:.4f}")
    print(f"  max = {worst_ref:.4f} (PCB, LED, composants arrière 2,2 mm, 2 fils Ø1,3 jusqu'à la tige)")

    d = led_to_lens(parts["lens"])
    print(f"\n== Optique ==\n  face avant LED → face ext. diffuseur (min sur 10 LED) = {d:.2f} mm (exigé ≥ 4,4)")
    print(f"  face avant PCB Y_PCB = {Y_PCB} ; face LED y = {Y_LED_TOP} ; lentille ext. y = {Y_FRONT}")

    # assemblage
    colors = dict(body=(0.18, 0.18, 0.2), cover=(0.25, 0.25, 0.27), lens=(1.0, 0.62, 0.1),
                  comb=(0.95, 0.95, 0.95), stem=(0.7, 0.7, 0.72), washer=(0.05, 0.05, 0.05))
    kids = []
    for n, s in parts.items():
        s.label = n; s.color = Color(*colors[n]); kids.append(s)
    pcb_ref = Compound([refs["pcb_board"], refs["pcb_leds"], refs["pcb_back_comps"]])
    pcb_ref.label = "PCB_reference"; pcb_ref.color = Color(0.1, 0.45, 0.2)
    asm = Compound(children=kids + [pcb_ref], label="clignotant_lame")
    export_step(asm, str(OUT / "assembly.step"))

    DG, LG = (0.22, 0.22, 0.24), (0.3, 0.3, 0.32)
    AMBER, WHITE, PCBG, STEEL = (1.0, 0.6, 0.1), (0.92, 0.92, 0.9), (0.1, 0.5, 0.25), (0.7, 0.7, 0.72)
    base = [(parts["body"], DG, 1.0, (0, 0, 0)), (parts["cover"], LG, 1.0, (0, 0, 0)),
            (parts["lens"], AMBER, 0.75, (0, 0, 0)), (parts["stem"], STEEL, 1.0, (0, 0, 0)),
            (parts["washer"], (0.08, 0.08, 0.08), 1.0, (0, 0, 0))]
    render(base, OUT / "assemble_avant.png", 15, 50, "Assemblé — face éclairée et bout extérieur")
    render(base, OUT / "assemble_arriere.png", 20, -125, "Assemblé — arrière (couvercle collé) et tige M8")
    expl = [(parts["body"], DG, 1.0, (0, 0, 0)),
            (parts["lens"], AMBER, 0.85, (0, 12, 6)),
            (parts["comb"], WHITE, 1.0, (0, -10, 0)),
            (refs["pcb_board"], PCBG, 1.0, (0, -18, 0)),
            (refs["pcb_leds"], (1.0, 0.85, 0.3), 1.0, (0, -18, 0)),
            (refs["pcb_back_comps"], (0.15, 0.15, 0.15), 1.0, (0, -18, 0)),
            (parts["cover"], LG, 1.0, (0, -28, 0)),
            (parts["stem"], STEEL, 1.0, (-12, 0, 0)),
            (parts["washer"], (0.08, 0.08, 0.08), 1.0, (-6, 0, 0))]
    render(expl, OUT / "eclate.png", 38, -70,
           "Éclaté — couvercle / PCB / peigne blanc / corps / diffuseur (avant) / tige M8")
    print("\nExports :", ", ".join(sorted(p.name for p in OUT.iterdir())))
