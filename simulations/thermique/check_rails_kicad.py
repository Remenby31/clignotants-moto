"""Lit la carte KiCad (lecture seule) : composants face arrière qui empiètent sur les bandes de pad thermique
(|Z| 3,3..4,2 = y carte 0..0,9 et 7,5..8,4) et cuivre disponible sous ces bandes.
Lancer avec le Python de KiCad :
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 simulations/thermique/check_rails_kicad.py"""
from pathlib import Path
import pcbnew as P
PCB = Path(__file__).resolve().parents[2] / "electronique" / "kicad" / "clignotant_avant.kicad_pcb"
b = P.LoadBoard(str(PCB))
mm = lambda v: P.ToMM(v)
X0, Y0 = 100.0, 100.0
print("carte", PCB.name, "couches cuivre", b.GetCopperLayerCount(), "épaisseur", mm(b.GetDesignSettings().GetBoardThickness()))
for fp in b.GetFootprints():
    if fp.GetLayer() != P.B_Cu:
        continue
    bb = fp.GetBoundingBox(False)   # sans textes
    y0, y1 = mm(bb.GetTop()) - Y0, mm(bb.GetBottom()) - Y0
    x0, x1 = mm(bb.GetLeft()) - X0, mm(bb.GetRight()) - X0
    pads = [p for p in fp.Pads()]
    py0 = min(mm(p.GetBoundingBox().GetTop()) for p in pads) - Y0 if pads else y0
    py1 = max(mm(p.GetBoundingBox().GetBottom()) for p in pads) - Y0 if pads else y1
    hit = (y0 < 0.9) or (y1 > 7.5)
    print(f"{fp.GetReference():5s} x {x0:5.2f}..{x1:5.2f}  y {y0:4.2f}..{y1:4.2f} (pastilles {py0:4.2f}..{py1:4.2f}) {'<-- dans une bande de pad' if hit else ''}")
for z in b.Zones():
    if z.GetIsRuleArea():
        continue
    print("zone", z.GetLayerName(), z.GetNetname(), "surface remplie %.1f mm2" % (z.GetFilledArea() / 1e12 if hasattr(z, 'GetFilledArea') else -1))
nv = sum(1 for t in b.GetTracks() if t.GetClass() == "PCB_VIA")
print("vias", nv, "pistes", sum(1 for t in b.GetTracks() if t.GetClass() == "PCB_TRACK"))
