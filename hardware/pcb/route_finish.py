"""Termine le routage d'une carte déjà routée à ~99 % : retire les plans extérieurs, relance Freerouting sur l'existant
(les pistes déjà posées sont reprises), réimporte, remet les plans. Lancer avec le Python de KiCad."""
import subprocess, sys
from pathlib import Path
import pcbnew as P
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE))
from variant import PCB, KDIR
DSN, SES = KDIR / "route_fin.dsn", KDIR / "route_fin.ses"
mm = P.FromMM
JAVA = "/opt/homebrew/opt/openjdk/bin/java"
b = P.LoadBoard(str(PCB))
keep = []
for z in list(b.Zones()):            # garde les plans internes (GND In1, VLED In2) ; retire les zones de surface
    if z.GetLayer() in (P.F_Cu, P.B_Cu): b.Remove(z)
P.ZONE_FILLER(b).Fill(b.Zones())
assert P.ExportSpecctraDSN(b, str(DSN))
SES.unlink(missing_ok=True)
r = subprocess.run([JAVA, "-jar", str(HERE / "tools" / "freerouting-2.6.jar"), "-de", str(DSN), "-do", str(SES), "-mp", "200",
                    "--gui.enabled=false"], capture_output=True, text=True, timeout=2400)
(KDIR / "freerouting_fin.log").write_text(r.stdout + r.stderr)
assert SES.exists(), "pas de SES"
for t in list(b.GetTracks()): b.Remove(t)          # la session contient tout le routage
assert P.ImportSpecctraSES(b, str(SES))
for t in b.GetTracks():
    if t.GetClass() == "PCB_VIA":
        w = P.ToMM(t.GetWidth(P.F_Cu)); t.SetDrill(mm(0.2 if w < 0.55 else 0.3))
def zone(layer, netname, prio=0, outline=None):
    z = P.ZONE(b); z.SetLayer(layer); z.SetNet(b.FindNet(netname)); z.SetAssignedPriority(prio)
    z.SetLocalClearance(mm(0.2)); z.SetMinThickness(mm(0.2)); z.SetPadConnection(P.ZONE_CONNECTION_FULL)
    z.SetIslandRemovalMode(P.ISLAND_REMOVAL_MODE_ALWAYS)
    o = z.Outline(); o.NewOutline()
    for x, y in (outline or [(0.2, 0.2), (51.3, 0.2), (51.3, 8.2), (0.2, 8.2)]): o.Append(mm(100 + x), mm(100 + y))
    b.Add(z)
zone(P.B_Cu, "GND"); zone(P.F_Cu, "VLED")
for k in range(6):
    c = b.FindFootprintByReference(f"D{11 + 2 * k}").GetPosition(); cx, cy = P.ToMM(c.x) - 100, P.ToMM(c.y) - 100
    zone(P.F_Cu, f"SEG{k}_MID", 1, [(cx - 2.0, cy - 1.9), (cx + 2.0, cy - 1.9), (cx + 2.0, cy + 2.3), (cx - 2.0, cy + 2.3)])
P.ZONE_FILLER(b).Fill(b.Zones())
P.SaveBoard(str(PCB), b)
print("fini")
