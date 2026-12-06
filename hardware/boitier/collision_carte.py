from build123d import *
from pathlib import Path
pcb = import_step("hardware/pcb/avant/clignotant_avant.step")   # kicad-cli pcb export step --subst-models -o hardware/pcb/avant/clignotant_avant.step
import os
DY = float(os.environ.get("DY", "0"))
pcb = Pos(-97, -1.0 + DY, -104.2) * (Rot(-90, 0, 0) * pcb)
bb = pcb.bounding_box(); print("carte (repère lampe)", [round(v,2) for v in (bb.min.X,bb.max.X,bb.min.Y,bb.max.Y,bb.min.Z,bb.max.Z)])
solids = pcb.solids(); print("solides carte+composants :", len(solids))
for f in sorted(Path("hardware/boitier/out").glob("*.step")):
    if f.stem in ("assembly", "assembly_arriere"): continue
    part = import_step(str(f))
    vol = 0.0; worst = None
    for s in solids:
        try:
            inter = s & part
            v = inter.volume if inter else 0.0
        except Exception as e:
            v = -1
        if v > vol: vol, worst = v, s.bounding_box()
    print(f"{f.stem:10s} intersection {vol:.5f} mm³" + (f"  (près de X {worst.center().X:.1f}, Y {worst.center().Y:.1f}, Z {worst.center().Z:.1f})" if worst else ""))
