"""Routage : plans internes (masse, 6 V LED) → export DSN → Freerouting sans interface → import SES →
plans externes → remplissage. Lancer avec le Python de KiCad, après gen_pcb.py."""
import subprocess, sys
from pathlib import Path
import pcbnew as P
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from variant import PCB, KDIR
DSN, SES = KDIR / "route.dsn", KDIR / "route.ses"
mm = P.FromMM
JAVA = "/opt/homebrew/opt/openjdk/bin/java"   # Freerouting 2.6 demande Java ≥ 25

b = P.LoadBoard(str(PCB))

def zone(layer, netname):
    z = P.ZONE(b); z.SetLayer(layer); z.SetNet(b.FindNet(netname))
    z.SetLocalClearance(mm(0.2)); z.SetMinThickness(mm(0.2))
    z.SetPadConnection(P.ZONE_CONNECTION_FULL); z.SetIslandRemovalMode(P.ISLAND_REMOVAL_MODE_ALWAYS)
    o = z.Outline(); o.NewOutline()
    for x, y in [(0.2, 0.2), (51.3, 0.2), (51.3, 8.2), (0.2, 8.2)]:
        o.Append(mm(100 + x), mm(100 + y))
    b.Add(z)

zone(P.In1_Cu, "GND")    # couche interne 1 : masse pleine
zone(P.In2_Cu, "VLED")   # couche interne 2 : 6 V des LED (les anodes y descendent par via)
P.ZONE_FILLER(b).Fill(b.Zones())
assert P.ExportSpecctraDSN(b, str(DSN)), "export DSN"
SES.unlink(missing_ok=True)
r = subprocess.run([JAVA, "-jar", str(HERE / "tools" / "freerouting-2.6.jar"), "-de", str(DSN), "-do", str(SES),
                    "-mp", "100", "--gui.enabled=false"], capture_output=True, text=True, timeout=2400)
(KDIR / "freerouting.log").write_text(r.stdout + r.stderr)
assert SES.exists(), "pas de SES"
assert P.ImportSpecctraSES(b, str(SES)), "import SES"
# vias : perçage selon le diamètre (0,45 → 0,2 ; 0,6 → 0,3), anneau ≥ 0,1 mm (règle JLC)
for t in b.GetTracks():
    if t.GetClass() == "PCB_VIA":
        w = P.ToMM(t.GetWidth(P.F_Cu)); t.SetDrill(mm(0.2 if w < 0.55 else 0.3))  # 0,4/0,2 → anneau 0,1
zone(P.B_Cu, "GND")      # face arrière : masse, chemin thermique vers le capot alu
zone(P.F_Cu, "VLED")     # face avant : anodes LED, étale la chaleur
# cuivre sous les anodes des LED impaires (réseau SEGk_MID) : dissipation, priorité sur le plan VLED
for k in range(6):
    fp = b.FindFootprintByReference(f"D{11 + 2 * k}"); c = fp.GetPosition()
    z = P.ZONE(b); z.SetLayer(P.F_Cu); z.SetNet(b.FindNet(f"SEG{k}_MID")); z.SetAssignedPriority(1)
    z.SetLocalClearance(mm(0.2)); z.SetMinThickness(mm(0.2)); z.SetPadConnection(P.ZONE_CONNECTION_FULL)
    o = z.Outline(); o.NewOutline()
    for dx, dy in [(-2.0, -1.9), (2.0, -1.9), (2.0, 2.3), (-2.0, 2.3)]:
        o.Append(c.x + mm(dx), c.y + mm(dy))
    b.Add(z)
# le cadre interdit ne sert qu'à guider le routeur loin des bords ; la règle « cuivre à 0,2 mm du bord » reste vérifiée par le DRC
for z in list(b.Zones()):
    if z.GetIsRuleArea() and z.GetZoneName() == "cadre": b.Remove(z)
P.ZONE_FILLER(b).Fill(b.Zones())
P.SaveBoard(str(PCB), b)
print("routé, plans remplis")
