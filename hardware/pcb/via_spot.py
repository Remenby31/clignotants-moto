"""Cherche un emplacement de via libre sur TOUTES les couches près d'un point (Python KiCad).
Usage : via_spot.py NET x y [rayon_recherche]  → affiche les 5 meilleurs emplacements (coordonnées carte, mm)."""
import math, sys
import pcbnew as P
import os
b = P.LoadBoard("hardware/pcb/arriere/clignotant_arriere.kicad_pcb" if os.environ.get("VARIANT") == "arriere" else "hardware/pcb/avant/clignotant_avant.kicad_pcb")
net = sys.argv[1]; x0, y0 = float(sys.argv[2]), float(sys.argv[3]); R = float(sys.argv[4]) if len(sys.argv) > 4 else 2.5
VR, CL = 0.2, 0.13
C = lambda v: P.ToMM(v) - 100
segs, circles, rects = [], [], []
for t in b.GetTracks():
    if t.GetNetname() == net: continue
    if t.GetClass() == "PCB_VIA": circles.append((C(t.GetPosition().x), C(t.GetPosition().y), P.ToMM(t.GetWidth(P.F_Cu)) / 2))
    else: segs.append((C(t.GetStart().x), C(t.GetStart().y), C(t.GetEnd().x), C(t.GetEnd().y), P.ToMM(t.GetWidth()) / 2))
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.GetNetname() == net and p.GetNetname(): continue
        bb = p.GetBoundingBox(); rects.append((C(bb.GetX()), C(bb.GetY()), C(bb.GetRight()), C(bb.GetBottom())))
def dseg(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy or 1e-9
    t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L2)); return math.hypot(px - ax - t * dx, py - ay - t * dy)
def ok(x, y):
    if not (0.4 <= x <= 51.1 and 0.4 <= y <= 8.0): return False
    if any(math.hypot(x - cx, y - cy) < VR + r + CL for cx, cy, r in circles): return False
    if any(dseg(x, y, *s[:4]) < VR + s[4] + CL for s in segs): return False
    for xa, ya, xb, yb in rects:
        dx = max(xa - x, 0, x - xb); dy = max(ya - y, 0, y - yb)
        if math.hypot(dx, dy) < VR + CL: return False
    return True
cands = []
for i in range(-int(R / 0.05), int(R / 0.05) + 1):
    for j in range(-int(R / 0.05), int(R / 0.05) + 1):
        x, y = x0 + i * 0.05, y0 + j * 0.05
        if ok(x, y): cands.append((math.hypot(x - x0, y - y0), round(x, 2), round(y, 2)))
cands.sort(); print(cands[:5] if cands else "aucun")
