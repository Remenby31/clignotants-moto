"""Construit la carte (avant/clignotant_avant.kicad_pcb) depuis parts.py : contour, placement, réseaux, règles.
Le routage est fait ensuite par Freerouting (route.sh). Lancer avec le Python de KiCad :
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 hardware/pcb/gen_pcb.py
"""
import sys, json
from pathlib import Path
import pcbnew as P

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from parts import PARTS
from variant import KDIR, PCB as OUT, VARIANT

FPDIR = Path("/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints")
W, H = 51.5, 8.4          # contrat hardware/interface-carte-boitier.md v2
X0, Y0 = 100.0, 100.0     # origine de la carte dans la feuille
mm = P.FromMM

# Placement (x, y depuis le coin haut-gauche de la carte, rotation, face). Face arrière = 'B'.
# x = 0 : côté moto (sortie des fils) ; y = 0 : haut de la lame.
PLACE = {
    # colonne 1 : 3 fils (clignotant, position, masse)
    "J1": (1.4, 1.35, 0, "B"), "J3": (1.4, 4.2, 0, "B"), "J2": (1.4, 7.05, 0, "B"),
    # colonnes 2-3 : écrêteurs, diodes, condensateurs d'entrée
    "D2": (5.4, 1.3, 0, "B"), "D5": (5.4, 3.75, 0, "B"), "C1": (5.4, 6.6, 0, "B"),
    "D1": (10.0, 1.3, 0, "B"), "D4": (10.0, 3.75, 0, "B"), "C2": (9.9, 6.6, 0, "B"), "R6": (12.2, 6.6, 90, "B"),
    # abaisseur
    "U1": (15.4, 1.9, 0, "B"), "C3": (15.4, 4.3, 0, "B"), "D3": (15.4, 6.5, 0, "B"),
    "L1": (21.0, 4.2, 0, "B"),
    "R1": (25.6, 1.2, 0, "B"), "R2": (25.6, 2.4, 0, "B"), "C4": (26.0, 4.3, 0, "B"), "C5": (26.0, 6.5, 0, "B"),
    # 3,3 V + mesure de l'entrée clignotant
    "U2": (30.1, 1.9, 0, "B"), "C7": (30.1, 4.6, 0, "B"), "R4": (29.3, 6.4, 0, "B"), "R5": (31.3, 6.4, 0, "B"),
    # micro-contrôleur + pastilles de programmation
    "U3": (35.3, 4.2, 90, "B"), "C8": (39.2, 0.95, 0, "B"),
    "TP1": (39.2, 2.6, 0, "B"), "TP2": (39.2, 4.6, 0, "B"), "TP3": (39.2, 6.6, 0, "B"),
    # pilote 16 voies
    "U4": (45.0, 4.2, 90, "B"), "R3": (50.65, 1.6, 90, "B"), "C9": (50.65, 6.8, 90, "B"),
}
for i in range(12):   # LED ambre : X = 5,0 + 4,3 i, Z = +1,5 → carte x = 2,0 + 4,3 i, y = 5,7
    PLACE[f"D{10+i}"] = (2.0 + 4.3 * i, 5.7, 0, "F")
for k, x in enumerate((4.15, 21.35, 38.55)):   # résistances de paire, face avant, entre les rangées, au milieu d'une case (pas sous une cloison du peigne)
    PLACE[f"R{7+k}"] = (x, 3.67, 0, "F")
for k in range(6):    # LED position P2720 : X = 5,0 + (2k + 0,5)·4,3, Z = −2,5 → carte x = 4,15 + 8,6 k, y = 1,7
    PLACE[f"D{30+k}"] = (4.15 + 8.6 * k, 1.7, 0, "F")

def load_fp(fpid):
    lib, name = fpid.split(":")
    path = (HERE / "lib" / "clignotant.pretty") if lib == "clignotant" else (FPDIR / f"{lib}.pretty")   # bibliothèque commune aux deux variantes
    fp = P.FootprintLoad(str(path), name)
    if fp is None: raise SystemExit(f"empreinte introuvable {fpid}")
    fp.SetFPID(P.LIB_ID(lib, name))
    return fp

def project_rules():
    """Les règles et classes de pistes vivent dans le .kicad_pro (il prime sur la carte)."""
    pro = OUT.with_suffix(".kicad_pro")
    d = json.loads(pro.read_text())
    r = d["board"]["design_settings"]["rules"]
    # règles alignées sur les capacités JLCPCB 4 couches standard (piste/écart 0,09 mm mini, via 0,2/0,45)
    r.update(min_copper_edge_clearance=0.2, min_clearance=0.1, min_track_width=0.1, min_via_diameter=0.4,
             min_through_hole_diameter=0.2, min_hole_clearance=0.2, min_via_annular_width=0.1)
    base = d["net_settings"]["classes"][0]
    base.update(clearance=0.1, track_width=0.127, via_diameter=0.4, via_drill=0.2)   # JLC 4 couches : 0,09/0,09 mini
    pw = dict(base, name="Puissance", clearance=0.15, track_width=0.35, via_diameter=0.6, via_drill=0.3, priority=0)
    d["net_settings"]["classes"] = [base, pw]
    d["net_settings"]["netclass_patterns"] = [{"netclass": "Puissance", "pattern": n} for n in ["TURN_RAW", "POS_RAW", "VIN", "SW", "VLED", "GND"]]
    # les résistances de paire (0603) sont entre les rangées de LED : pastilles et corps à ≥ 0,24 mm des LED (vérifié),
    # seules les zones d'encombrement conventionnelles se touchent → avertissement, pas erreur
    rs = d["board"]["design_settings"].setdefault("rule_severities", {})
    rs["courtyards_overlap"] = "warning"
    rs["npth_inside_courtyard"] = "warning"   # perçages des attaches du panneau près des pastilles de fils (zones d'encombrement larges)
    pro.write_text(json.dumps(d, indent=2))

def keepout_frame(b, w=0.5):
    """Cadre interdit aux pistes et vias le long du bord (le routeur ignore la marge au contour)."""
    for x0, y0, x1, y1 in [(0, 0, W, w), (0, H - w, W, H), (0, 0, w, H), (W - w, 0, W, H)]:
        z = P.ZONE(b); z.SetIsRuleArea(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowTracks(True)
        z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False); z.SetDoNotAllowZoneFills(False)
        z.SetZoneName("cadre")
        ls = P.LSET(); [ls.AddLayer(l) for l in (P.F_Cu, P.In1_Cu, P.In2_Cu, P.B_Cu)]; z.SetLayerSet(ls)
        o = z.Outline(); o.NewOutline()
        for x, y in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]: o.Append(mm(X0 + x), mm(Y0 + y))
        b.Add(z)

def main():
    b = P.BOARD()
    ds = b.GetDesignSettings()
    ds.SetCopperLayerCount(4)
    ds.m_TrackMinWidth = mm(0.15); ds.m_MinClearance = mm(0.15)
    ds.m_ViasMinSize = mm(0.5); ds.m_MinThroughDrill = mm(0.25)
    ds.SetBoardThickness(mm(1.0)); ds.m_CopperEdgeClearance = mm(0.25)
    nc = ds.m_NetSettings.GetDefaultNetclass()
    nc.SetClearance(mm(0.15)); nc.SetTrackWidth(mm(0.25)); nc.SetViaDiameter(mm(0.6)); nc.SetViaDrill(mm(0.3))

    # contour
    pts = [(0, 0), (W, 0), (W, H), (0, H)]
    for (xa, ya), (xb, yb) in zip(pts, pts[1:] + pts[:1]):
        s = P.PCB_SHAPE(b); s.SetShape(P.SHAPE_T_SEGMENT); s.SetLayer(P.Edge_Cuts); s.SetWidth(mm(0.05))
        s.SetStart(P.VECTOR2I(mm(X0 + xa), mm(Y0 + ya))); s.SetEnd(P.VECTOR2I(mm(X0 + xb), mm(Y0 + yb))); b.Add(s)

    nets = {}
    def net(name):
        if name not in nets:
            n = P.NETINFO_ITEM(b, name); b.Add(n); nets[name] = n
        return nets[name]

    for ref, lib_id, value, fpid, lcsc, pinmap, _ in PARTS:
        fp = load_fp(fpid)
        fp.SetReference(ref); fp.SetValue(value.split(" (")[0])
        if lcsc:
            fp.SetField("LCSC", lcsc)
            for f in fp.GetFields():
                if f.GetName() == "LCSC": f.SetVisible(False)
        fp.Value().SetVisible(False)
        x, y, rot, side = PLACE[ref]
        b.Add(fp)
        fp.SetPosition(P.VECTOR2I(mm(X0 + x), mm(Y0 + y)))
        fp.SetOrientationDegrees(rot)
        if side == "B": fp.Flip(fp.GetPosition(), P.FLIP_DIRECTION_LEFT_RIGHT)
        for pad in fp.Pads():
            n = pinmap.get(pad.GetNumber())
            if n: pad.SetNet(net(n))
        fp.Reference().SetTextSize(P.VECTOR2I(mm(0.5), mm(0.5))); fp.Reference().SetTextThickness(mm(0.08))
        fp.Reference().SetLayer(P.B_Fab if side == "B" else P.F_Fab)   # pas de repères sérigraphiés : carte trop petite
    # classes de pistes : puissance plus large
    pw = P.NETCLASS("Puissance"); pw.SetTrackWidth(mm(0.4)); pw.SetClearance(mm(0.2)); pw.SetViaDiameter(mm(0.8)); pw.SetViaDrill(mm(0.4))
    ds.m_NetSettings.SetNetclass("Puissance", pw)
    for n in ["TURN_RAW", "POS_RAW", "VIN", "SW", "VLED", "GND"]:
        ds.m_NetSettings.SetNetclassPatternAssignment(n, "Puissance")
    # vias thermiques sous la semelle du pilote LED (U4) vers les plans de masse
    u4 = b.FindFootprintByReference("U4"); c = u4.GetPosition()
    # dans la bande libre de la face avant entre les deux rangées de LED (y carte 3,4)
    for dx in (-1.5, -0.5, 0.5, 1.5):
        for dy in (-0.5,):
            v = P.PCB_VIA(b); v.SetPosition(P.VECTOR2I(c.x + mm(dx), c.y + mm(dy)))
            v.SetWidth(mm(0.45)); v.SetDrill(mm(0.2)); v.SetNet(b.FindNet("GND")); b.Add(v)
    keepout_frame(b)
    # thermique : bandes de cuivre de masse à nu, au dos, le long des grands bords, sous les rails du capot (pad thermique)
    for i, yc in enumerate((0.31, H - 0.31)):
        ts = load_fp("clignotant:ThermalStrip_B"); ts.SetReference(f"TS{i+1}"); b.Add(ts)
        ts.SetPosition(P.VECTOR2I(mm(X0 + 20.5), mm(Y0 + yc)))   # s'arrête avant le pilote U4 (pattes près du bord)
        ts.Flip(ts.GetPosition(), P.FLIP_DIRECTION_LEFT_RIGHT)
        for pad in ts.Pads(): pad.SetNet(net("GND"))
    P.SaveBoard(str(OUT), b)
    project_rules()
    print("carte écrite :", OUT, "composants :", len(list(b.GetFootprints())), "réseaux :", len(nets))

if __name__ == "__main__":
    main()
