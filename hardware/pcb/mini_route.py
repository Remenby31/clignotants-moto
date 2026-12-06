"""Petit routeur A* (grille 0,05 mm) pour finir à la main les 1-2 liaisons que Freerouting laisse.
Usage (Python KiCad) : mini_route.py NET COUCHE x1 y1 x2 y2 [via_depart] [via_arrivee]   (coordonnées carte, mm)"""
import heapq, math, sys
import pcbnew as P
import os
PCB = "hardware/pcb/arriere/clignotant_arriere.kicad_pcb" if os.environ.get("VARIANT") == "arriere" else "hardware/pcb/avant/clignotant_avant.kicad_pcb"
G, W, CL, EDGE = 0.05, 0.127, 0.16, 0.35      # pas de grille, largeur, isolement (marge), distance au bord
mm = P.FromMM
b = P.LoadBoard(PCB)
net, layername = sys.argv[1], sys.argv[2]
x1, y1, x2, y2 = map(float, sys.argv[3:7])
via1 = len(sys.argv) > 7 and sys.argv[7] == "1"; via2 = len(sys.argv) > 8 and sys.argv[8] == "1"
L = getattr(P, layername)
BW, BH = 51.5, 8.4
nx, ny = int(BW / G) + 1, int(BH / G) + 1
blocked = bytearray(nx * ny)
def block_circle(cx, cy, r):
    r += CL + W / 2
    for i in range(max(0, int((cx - r) / G)), min(nx, int((cx + r) / G) + 2)):
        for j in range(max(0, int((cy - r) / G)), min(ny, int((cy + r) / G) + 2)):
            if (i * G - cx) ** 2 + (j * G - cy) ** 2 <= r * r: blocked[j * nx + i] = 1
def block_rect(xa, ya, xb, yb):
    m = CL + W / 2
    for i in range(max(0, int((xa - m) / G)), min(nx, int((xb + m) / G) + 2)):
        for j in range(max(0, int((ya - m) / G)), min(ny, int((yb + m) / G) + 2)): blocked[j * nx + i] = 1
def block_seg(xa, ya, xb, yb, w):
    n = max(2, int(math.hypot(xb - xa, yb - ya) / (G / 2)))
    for k in range(n + 1):
        block_circle(xa + (xb - xa) * k / n, ya + (yb - ya) * k / n, w / 2)
C = lambda v: P.ToMM(v) - 100
for t in b.GetTracks():
    if t.GetNetname() == net: continue
    if t.GetClass() == "PCB_VIA": block_circle(C(t.GetPosition().x), C(t.GetPosition().y), P.ToMM(t.GetWidth(L)) / 2)
    elif t.GetLayer() == L: block_seg(C(t.GetStart().x), C(t.GetStart().y), C(t.GetEnd().x), C(t.GetEnd().y), P.ToMM(t.GetWidth()))
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.GetNetname() == net or not p.IsOnLayer(L): continue
        bb = p.GetBoundingBox(); block_rect(C(bb.GetX()), C(bb.GetY()), C(bb.GetRight()), C(bb.GetBottom()))
e = int(EDGE / G)
for i in range(nx):
    for j in range(ny):
        if i < e or j < e or i > nx - 1 - e or j > ny - 1 - e: blocked[j * nx + i] = 1
s, g = (round(x1 / G), round(y1 / G)), (round(x2 / G), round(y2 / G))
for (i, j) in (s, g):
    for di in range(-3, 4):
        for dj in range(-3, 4): blocked[(j + dj) * nx + i + di] = 0
moves = [(1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)]
openl = [(0, 0, s, None, None)]; came = {}; cost = {s: 0}
while openl:
    f, c, cur, prev, d = heapq.heappop(openl)
    if cur in came: continue
    came[cur] = (prev, d)
    if cur == g: break
    for dx, dy, w in moves:
        n = (cur[0] + dx, cur[1] + dy)
        if not (0 <= n[0] < nx and 0 <= n[1] < ny) or blocked[n[1] * nx + n[0]] or n in came: continue
        nc = c + w + (0.6 if d and d != (dx, dy) else 0)          # pénalité de virage : pistes plus droites
        if nc < cost.get(n, 1e9):
            cost[n] = nc; heapq.heappush(openl, (nc + math.hypot(g[0] - n[0], g[1] - n[1]), nc, n, cur, (dx, dy)))
if g not in came: sys.exit("pas de chemin")
path = [g]
while came[path[-1]][0] is not None: path.append(came[path[-1]][0])
path.reverse()
pts = [path[0]]                                                     # ne garde que les coins
for k in range(1, len(path) - 1):
    a, m, z = path[k - 1], path[k], path[k + 1]
    if (m[0] - a[0], m[1] - a[1]) != (z[0] - m[0], z[1] - m[1]): pts.append(m)
pts.append(path[-1])
nt = b.FindNet(net)
for a, z in zip(pts, pts[1:]):
    tr = P.PCB_TRACK(b); tr.SetLayer(L); tr.SetWidth(mm(W)); tr.SetNet(nt)
    tr.SetStart(P.VECTOR2I(mm(100 + a[0] * G), mm(100 + a[1] * G))); tr.SetEnd(P.VECTOR2I(mm(100 + z[0] * G), mm(100 + z[1] * G))); b.Add(tr)
for flag, (x, y) in ((via1, (x1, y1)), (via2, (x2, y2))):
    if flag:
        v = P.PCB_VIA(b); v.SetPosition(P.VECTOR2I(mm(100 + x), mm(100 + y))); v.SetWidth(mm(0.4)); v.SetDrill(mm(0.2)); v.SetNet(nt); b.Add(v)
P.ZONE_FILLER(b).Fill(b.Zones())
P.SaveBoard(PCB, b)
print(f"{net} routé sur {layername} : {len(pts) - 1} segments, {sum(math.hypot((z[0]-a[0])*G,(z[1]-a[1])*G) for a, z in zip(pts, pts[1:])):.1f} mm")
