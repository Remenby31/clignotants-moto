"""Génère les logos SVG du kit de marque (texte vectorisé : aucun besoin de police chez le lecteur).

Usage : uv run --with fonttools --with brotli python docs/brand/make_logo.py
Sorties : docs/brand/logo/{mark,favicon,logo-clair,logo-sombre,wordmark-clair,wordmark-sombre}.svg
"""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen

HERE = Path(__file__).resolve().parent
OUT = HERE / "logo"
INK, AMBER, PAPER, STEEL = "#121418", "#FF9A1F", "#F4F6F8", "#3A3F48"


def text_path(text, wdth, wght, size, tracking=0.0):
    """Chemin SVG du texte (y vers le bas, ligne de base à 0) et sa largeur."""
    f = instantiateVariableFont(TTFont(HERE / "fonts" / "Archivo.woff2"), {"wdth": wdth, "wght": wght})
    gs, cmap, hmtx = f.getGlyphSet(), f.getBestCmap(), f["hmtx"]
    upm = f["head"].unitsPerEm
    k = size / upm
    x, parts = 0.0, []
    for ch in text:
        g = cmap[ord(ch)]
        pen = SVGPathPen(gs)
        gs[g].draw(pen)
        d = pen.getCommands()
        if d:
            parts.append(f'<path transform="translate({x:.2f} 0) scale({k:.5f} {-k:.5f})" d="{d}"/>')
        x += hmtx[g][0] * k + tracking * size
    return "".join(parts), x - tracking * size


def mark(light_line=AMBER, body=INK, stem=INK):
    """Pictogramme : la lampe vue de face, bague + tige, et la ligne de lumière qui balaie en 6 segments."""
    segs = []
    x0, x1, n, gap = 34.0, 106.0, 6, 2.2
    w = (x1 - x0 - gap * (n - 1)) / n
    for i in range(n):
        op = 0.38 + 0.62 * i / (n - 1)
        segs.append(f'<rect x="{x0 + i * (w + gap):.2f}" y="28.5" width="{w:.2f}" height="4.2" rx="2.1" fill="{light_line}" opacity="{op:.2f}"/>')
    return (f'<rect x="2" y="19.5" width="17" height="9" rx="2" fill="{stem}"/>'
            f'<rect x="20.5" y="12" width="5.5" height="24" rx="1.6" fill="{body}"/>'
            f'<path d="M30 10 H102 A14 14 0 0 1 102 38 H30 A2.5 2.5 0 0 1 27.5 35.5 V12.5 A2.5 2.5 0 0 1 30 10 Z" fill="{body}"/>'
            + "".join(segs))


def write(name, w, h, body):
    (OUT / name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" width="{w:.0f}" height="{h:.0f}">{body}</svg>\n')


OUT.mkdir(exist_ok=True)
write("mark.svg", 120, 48, mark())
write("mark-sombre.svg", 120, 48, mark(body=STEEL, stem=STEEL))
write("favicon.svg", 64, 64, f'<rect width="64" height="64" rx="14" fill="{INK}"/><g transform="translate(3 8) scale(.48)">{mark(body=STEEL, stem=STEEL)}</g>')

word, ww = text_path("CAPSULE FINE", 125, 800, 40, tracking=0.02)
sub, sw = text_path("CLIGNOTANTS MOTO · OPEN SOURCE", 112, 500, 13.5, tracking=0.12)
for suffix, fg, sub_fg, body in (("clair", INK, "#5B6470", INK), ("sombre", PAPER, "#9FB0C2", STEEL)):
    W = 144 + max(ww, sw) + 10
    write(f"logo-{suffix}.svg", W, 66,
          f'<g transform="translate(0 6) scale(1.12)">{mark(body=body, stem=body)}</g>'
          f'<g fill="{fg}" transform="translate(144 38)">{word}</g>'
          f'<g fill="{sub_fg}" transform="translate(145 60)">{sub}</g>')
    write(f"wordmark-{suffix}.svg", ww + 4, 44, f'<g fill="{fg}" transform="translate(2 36)">{word}</g>')
print("logos :", sorted(p.name for p in OUT.glob("*.svg")))
