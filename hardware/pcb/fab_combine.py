"""Commande JLCPCB unique pour les deux variantes : un panneau, une nomenclature, un fichier de positions.

Les cartes AVANT (en haut) et ARRIERE (en bas) sont empilées dans le même panneau, avec exactement le style
de fab.sh (attaches 3 mm sur les petits côtés seulement, mordants 0,5/0,8, cadre 5 mm, 3 trous d'outillage,
3 mires, fraise 1 mm). Les repères deviennent uniques par un préfixe (AV_C1, AR_C1). La nomenclature et
les positions sont calculées par les fonctions mêmes de `kikit fab jlcpcb --assembly` (collectBom sur le
schéma de chaque variante, collectPosData sur le panneau, rotations JLC MirrorBottom), les Gerbers par
son export sans assemblage.

Usage (depuis la racine du dépôt) :
  PYTHONPATH=hardware/pcb/tools/pylib $KP hardware/pcb/fab_combine.py
Sortie : hardware/pcb/fab/combine/{panneau.kicad_pcb, panneau.kicad_pro, clignotant-combine-{gerbers.zip,bom.csv,pos.csv}}
"""
import copy
import csv
import json
import shutil
from collections import OrderedDict
from pathlib import Path

import pcbnew
from pcbnew import VECTOR2I, LoadBoard

from kikit import panelize_ui_impl as ki
from kikit.common import fakeKiCADGui
from kikit.fab import jlcpcb
from kikit.fab.common import (FootprintOrientationHandling, collectPosData, extractComponents,
                              getField, getReference, naturalComponentKey, noFilter, posDataToFile)
from kikit.panelize import NonFatalErrors, Origin, Panel
from kikit.panelize_ui import Section
from kikit.units import mm

PCB = Path(__file__).resolve().parent
OUT = PCB / "fab" / "combine"
NAME = "clignotant-combine-{}"
# (dossier/variante, préfixe des repères, texte sur le cadre), de haut en bas dans le panneau
VARIANTS = [("avant", "AV", "AVANT"), ("arriere", "AR", "ARRIERE")]

LCSC_FIELDS = ["LCSC"]
CORRECTION_FIELDS = ["JLCPCB_CORRECTION"]  # défaut de `kikit fab jlcpcb --corrections`

# Mêmes sections que fab.sh ; seule la disposition change (deux cartes différentes empilées).
SECTIONS = {
    "layout": "grid; rows: 2; cols: 1; space: 2mm",
    "tabs": "fixed; width: 3mm; vcount: 0; hcount: 1",
    "cuts": "mousebites; drill: 0.5mm; spacing: 0.8mm; offset: 0mm",
    "framing": "frame; width: 5mm; space: 2mm; cuts: both",
    "tooling": "3hole; hoffset: 2.5mm; voffset: 2.5mm; size: 1.152mm",
    "fiducials": "3fid; hoffset: 5mm; voffset: 2.5mm; coppersize: 1mm; opening: 2mm",
    "text": "simple; text: Clignotant moto v3 AVANT + ARRIERE; anchor: mt; voffset: 2.5mm; "
            "hjustify: center; vjustify: center",
    "post": "millradius: 1mm; refillzones: true",
}


def board_paths(variant):
    d = PCB / variant
    return str(d / f"clignotant_{variant}.kicad_pcb"), str(d / f"clignotant_{variant}.kicad_sch")


def build_panel(out_pcb):
    """Réplique de kikit.panelize_ui.doPanelization, avec une disposition à deux cartes différentes."""
    preset = ki.obtainPreset([], **{k: Section().convert(v, None, None) for k, v in SECTIONS.items()})
    boards = [LoadBoard(board_paths(v)[0]) for v, _, _ in VARIANTS]
    panel = Panel(str(out_pcb))
    panel.inheritDesignSettings(boards[0])
    panel.inheritProperties(boards[0])
    panel.inheritTitleBlock(boards[0])
    panel.inheritLayerNames(boards[0])

    # KiKit ne sait pas fusionner les règles de plusieurs projets : on prend celles de la première carte,
    # après avoir vérifié qu'elles sont identiques à celles de l'autre.
    settings = [json.loads(Path(board_paths(v)[0]).with_suffix(".kicad_pro").read_text())
                for v, _, _ in VARIANTS]
    for key in ["board", "net_settings", "text_variables"]:
        if any(s.get(key) != settings[0].get(key) for s in settings):
            raise SystemExit(f"réglages « {key} » différents entre les .kicad_pro des variantes")

    # Même calcul que la grille KiKit (BasicGridPosition) : centre de la ligne i = i × (hauteur + espace).
    layout = preset["layout"]
    size = None
    for i, ((variant, suffix, _), board) in enumerate(zip(VARIANTS, boards)):
        y = 0 if size is None else i * (size.GetHeight() + layout["vspace"])
        bbox = panel.appendBoard(board_paths(variant)[0], VECTOR2I(0, y),
                                 sourceArea=ki.readSourceArea(preset["source"], board),
                                 origin=Origin.Center, inheritDrc=(i == 0),
                                 netRenamer=lambda n, x: layout["renamenet"].format(n=n, orig=x),
                                 refRenamer=lambda n, x, s=suffix: f"{s}_{x}",
                                 bakeText=layout["baketext"], bakeRef=False)
        if size is not None and (bbox.GetWidth(), bbox.GetHeight()) != (size.GetWidth(), size.GetHeight()):
            raise SystemExit("les deux cartes n'ont pas le même contour")
        size = size or bbox
    substrates = panel.substrates
    framing = ki.dummyFramingSubstrate(substrates, preset)
    panel.buildPartitionLineFromBB(framing)
    backboneCuts = ki.buildBackBone(layout, panel, substrates, preset["framing"])

    tabCuts = ki.buildTabs(preset, panel, substrates, framing)
    preFrame = panel.boardSubstrate.substrates
    frameCuts = ki.buildFraming(preset, panel)
    ki.buildTabFillets(preset, panel, preFrame)
    ki.buildTooling(preset, panel)
    ki.buildFiducials(preset, panel)
    for section in ["text", "text2", "text3", "text4"]:
        ki.buildText(preset[section], panel)
    # Nom de la variante sur les montants gauche et droit du cadre, en face de chaque carte.
    frame = panel.boardSubstrate.boundingBox()
    strip = preset["framing"]["width"]
    for (_, _, label), s in zip(VARIANTS, substrates):
        cy = (s.bounds()[1] + s.bounds()[3]) // 2
        for x, angle in [(frame.GetLeft() + strip // 2, 90), (frame.GetRight() - strip // 2, -90)]:
            panel.addText(label, VECTOR2I(x, int(cy)), orientation=pcbnew.EDA_ANGLE(angle, pcbnew.DEGREES_T),
                          width=int(1.2 * mm), height=int(1.2 * mm), thickness=int(0.2 * mm))
    ki.buildPostprocessing(preset["post"], panel)
    ki.makeTabCuts(preset, panel, tabCuts)
    ki.makeOtherCuts(preset, panel, list(backboneCuts) + list(frameCuts))
    ki.buildCopperfill(preset["copperfill"], panel)
    ki.setStackup(preset["source"], panel)
    ki.setPageSize(preset["page"], panel, boards[0])
    ki.positionPanel(preset["page"], panel)
    ki.runUserScript(preset["post"], panel)
    panel.save(reconstructArcs=preset["post"]["reconstructarcs"],
               refillAllZones=preset["post"]["refillzones"], edgeWidth=preset["post"]["edgewidth"])
    if panel.hasErrors():
        raise NonFatalErrors(panel.errors)


def assembly(out_pcb):
    """BOM + CPL au format JLC, avec le code de `kikit fab jlcpcb --assembly` appliqué à chaque variante."""
    board = LoadBoard(str(out_pcb))
    rows = OrderedDict()  # LCSC -> (commentaires, empreinte, repères)
    components = []
    for variant, suffix, _ in VARIANTS:
        comps = extractComponents(board_paths(variant)[1])
        bom = jlcpcb.collectBom(comps, LCSC_FIELDS, [])
        refs = {r for v in bom.values() for r in v}
        for c in comps:
            if getReference(c) in refs:
                c = copy.deepcopy(c)
                c.properties["Reference"] = f"{suffix}_{getReference(c)}"
                components.append(c)
        for (value, footprint, lcsc), vrefs in bom.items():
            if not lcsc:
                raise SystemExit(f"{variant}: {vrefs} sans code LCSC")
            comments, fp, allrefs = rows.setdefault(lcsc, ([], footprint, []))
            if fp != footprint:
                raise SystemExit(f"{lcsc}: empreintes différentes {fp} / {footprint}")
            if value not in comments:
                comments.append(value)
            allrefs += [f"{suffix}_{r}" for r in vrefs]

    pos = collectPosData(board, CORRECTION_FIELDS, bom=components, posFilter=noFilter,
                         orientationHandling=FootprintOrientationHandling.MirrorBottom)
    placed = {p[0] for p in pos}
    expected = {getReference(c) for c in components}
    if placed != expected:
        raise SystemExit(f"repères BOM absents du panneau : {sorted(expected - placed)}")
    posDataToFile(pos, str(OUT / (NAME.format("pos") + ".csv")))
    with open(OUT / (NAME.format("bom") + ".csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Comment", "Designator", "Footprint", "LCSC"])
        for lcsc, (comments, fp, refs) in rows.items():
            w.writerow([" / ".join(comments), ",".join(sorted(refs, key=naturalComponentKey)), fp, lcsc])


def main():
    app = fakeKiCADGui()  # noqa: F841 (KiKit en a besoin pour le remplissage des zones)
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir(parents=True)
    out_pcb = OUT / "panneau.kicad_pcb"
    build_panel(out_pcb)
    # Gerbers + perçages : export de `kikit fab jlcpcb` sans assemblage, DRC KiKit compris (comme fab.sh).
    jlcpcb.exportJlcpcb(str(out_pcb), str(OUT), assembly=False, schematic=None, ignore="", field="LCSC",
                        corrections=",".join(CORRECTION_FIELDS), correctionpatterns=None, missingerror=True,
                        nametemplate=NAME, drc=True, autoname=False)
    shutil.rmtree(OUT / "gerber")
    assembly(out_pcb)
    for junk in [*OUT.glob("*.lck"), OUT / "panneau.kicad_prl"]:  # verrou et préférences d'affichage de KiCad
        junk.unlink(missing_ok=True)
    for p in sorted(OUT.iterdir()):
        print(f"{p.stat().st_size:>9}  {p.relative_to(PCB.parent.parent)}")


if __name__ == "__main__":
    main()
