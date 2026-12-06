"""Planche de croquis 2D (vues de face + coupe) des variantes de Capsule. Génère design/planche.html.
Paramétrique : modifier VARIANTS puis relancer `python3 design/planche.py`."""
from pathlib import Path
import math

S = 6.0   # px par mm
VARIANTS = [
    dict(id="P", name="Pure", L=54, H=13, W=15, Ht=13, tip="dome", band=None, ring=0,
         rules=["1 · une idée : la gélule entière s'allume", "8 · éteinte : un galet noir"],
         note="L'originale. Rapport L/H ≈ 4. Toute la face avant est lumineuse."),
    dict(id="F", name="Fine", L=60, H=11, W=13, Ht=11, tip="dome", band=(0, 4.4), ring=0,
         rules=["3 · L/H ≈ 5,5 · bande H/2,5", "6 · la bande suit l'axe et s'enroule au bout"],
         note="Plus élancée. Un trait de 4,4 mm au milieu qui file et tourne autour du bout."),
    dict(id="E", name="Effilée", L=58, H=13, W=15, Ht=9, tip="dome", band=(0, 4.0), ring=0,
         rules=["4 · poids près de la fixation : 13 → 9 mm", "5 · un seul rayon de bout R 4,5"],
         note="La gélule s'affine vers l'extérieur : elle a l'air de bouger même à l'arrêt."),
    dict(id="B", name="Biseau", L=56, H=12, W=14, Ht=12, tip="bevel", bevel=22, band=(0, 4.4), ring=0,
         rules=["Angle de coupe = angle du cache de radiateur MT (≈ 22°)", "6 · la coupe s'allume aussi"],
         note="Bout coupé en biais, plus long en haut : reprend la ligne de la moto."),
    dict(id="Lb", name="Ligne basse", L=56, H=12, W=14, Ht=12, tip="dome", band=(-2.2, 3.0), ring=0,
         rules=["7 · joint sur une ligne : la bande est sous une « paupière »", "2 · silhouette pure, lumière en retrait"],
         note="Trait fin dans le tiers bas, comme un regard. Très sobre, look premium."),
    dict(id="Ba", name="Bague", L=56, H=12, W=14, Ht=12, tip="dome", band=(0, 5.0), ring=5,
         rules=["Contraste de matière : bague alu brut + corps noir", "7 · la bague marque la fixation"],
         note="Une bague alu brossé de 5 mm côté moto, puis la gélule noire et sa bande."),
]

# Gamme « entre Pure et Fine » (demande de l’auteur) : on interpole longueur, section et hauteur de bande.
VARIANTS_PF = [
    dict(VARIANTS[0], id="P", note="Rappel : l'originale, 54 × 13, toute la face s'allume."),
    dict(id="PF1", name="Pure affinée", L=56, H=12, W=14, Ht=12, tip="dome", band=(0, 8.0), ring=0, band_round=True,
         rules=["3 · bande = 2/3 de la hauteur", "5 · bande aux bouts arrondis R 4 = même famille que le bout"],
         note="Presque la Pure, 1 mm plus fine ; la lumière garde une fine bordure noire tout autour."),
    dict(id="PF2", name="Galet long", L=58, H=12, W=14, Ht=12, tip="dome", band=None, ring=0,
         rules=["1 · une idée : toute la face s'allume", "3 · L/H ≈ 4,8 : plus élancée que la Pure"],
         note="L'esprit de la Pure (tout s'allume) avec les proportions plus longues de la Fine."),
    dict(id="PF3", name="Bande large", L=58, H=12, W=14, Ht=12, tip="dome", band=(0, 6.0), ring=0, band_round=True,
         rules=["3 · bande = la moitié de la hauteur", "5 · bout de bande concentrique au dôme : bordure noire régulière"],
         note="Le juste milieu : une bande de 6 mm (moitié de la hauteur), bouts arrondis, cadre noir de 3 mm tout autour."),
    dict(id="PF4", name="Fine équilibrée", L=60, H=11.5, W=13.5, Ht=11.5, tip="dome", band=(0, 5.0), ring=0, band_round=True,
         rules=["3 · L/H ≈ 5,2", "5 · bande R 2,5 = même famille que les arrondis"],
         note="Presque la Fine, avec une bande un peu plus généreuse (5 mm) : plus de lumière."),
    dict(VARIANTS[1], id="F", note="Rappel : la Fine, 60 × 11, trait de 4,4 mm."),
]

def body_path(v):
    """Silhouette vue de face (x vers l'extérieur, z vers le haut) en mm ; renvoie un path SVG (y écran = -z)."""
    L, H, Ht = v["L"], v["H"], v["Ht"]
    if v["tip"] == "dome":
        r = Ht / 2
        xe = L - r
        # bord haut : de (0, H/2) à (xe, Ht/2), arc de rayon r jusqu'à (xe, -Ht/2), retour
        return f"M0,{-H/2} L{xe},{-Ht/2} A{r},{r} 0 0 1 {xe},{Ht/2} L0,{H/2} Z"
    a = math.radians(v["bevel"])
    dx = H * math.tan(a)
    return f"M0,{-H/2} L{L},{-H/2} L{L - dx},{H/2} L0,{H/2} Z"

def section_path(v):
    W, H = v["W"], v["H"]
    r = H / 2; f = (W - H) / 2
    return f"M{-f},{-r} L{f},{-r} A{r},{r} 0 0 1 {f},{r} L{-f},{r} A{r},{r} 0 0 1 {-f},{-r} Z"

def svg_front(v):
    L, H = v["L"], v["H"]
    x0, x1 = -18, L + 4
    w, h = (x1 - x0) * S, (H + 8) * S
    band = v["band"]
    bz, bh = (0, H) if band is None else band
    lens_x0 = 4 + v["ring"]
    clip = f"c{v['id']}"
    # bande aux bouts arrondis : son bout extérieur est concentrique au dôme → bordure noire d'épaisseur constante (règle 5)
    bw = (L - v["Ht"] / 2 + bh / 2 - lens_x0) if v.get("band_round") and band is not None else L
    ruler = "".join(f'<line x1="{x}" y1="{H/2+2.5}" x2="{x}" y2="{H/2+3.2 if x % 10 else H/2+3.8}" class="tick"/>' for x in range(0, L + 1, 5))
    return f'''<svg viewBox="{x0} {-(H/2+4)} {x1-x0} {H+8}" width="{w}" height="{h}">
  <defs><clipPath id="{clip}"><path d="{body_path(v)}"/></clipPath>
  <linearGradient id="g{v['id']}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a3b42"/><stop offset=".45" stop-color="#17181c"/><stop offset="1" stop-color="#0c0c0e"/></linearGradient></defs>
  <rect x="-16" y="-4" width="11" height="8" class="stem"/>
  <rect x="-5" y="-7" width="5" height="14" rx=".6" class="ferrule"/>
  <path d="{body_path(v)}" fill="url(#g{v['id']})" class="body"/>
  {f'<rect x="0" y="{-H/2}" width="{v["ring"]}" height="{H}" class="ring" clip-path="url(#{clip})"/>' if v["ring"] else ''}
  <g clip-path="url(#{clip})"><rect x="{lens_x0}" y="{-bz - bh/2}" width="{bw}" height="{bh}" rx="{bh/2 if v.get('band_round') else 0}" class="lens"/>
    <rect x="{lens_x0}" y="{-bz - bh/2}" width="{bw}" height="{bh}" rx="{bh/2 if v.get('band_round') else 0}" class="sweep"/></g>
  <path d="{body_path(v)}" class="outline"/>
  {ruler}<text x="{L/2}" y="{H/2+3.4}" class="dim">{L} mm</text>
</svg>'''

def svg_section(v):
    W, H = v["W"], v["H"]
    band = v["band"]
    bz, bh = (0, H) if band is None else band
    return f'''<svg viewBox="{-W/2-2} {-H/2-2} {W+4} {H+4}" width="{(W+4)*S*0.9}" height="{(H+4)*S*0.9}">
  <defs><clipPath id="s{v['id']}"><path d="{section_path(v)}"/></clipPath></defs>
  <path d="{section_path(v)}" class="body" fill="#17181c"/>
  <g clip-path="url(#s{v['id']})"><rect x="0.3" y="{-bz-bh/2}" width="{W}" height="{bh}" class="lens"/></g>
  <path d="{section_path(v)}" class="outline"/>
  <text x="0" y="{H/2+1.7}" class="dim">{W} × {H}</text>
</svg>'''

import sys
SET = VARIANTS_PF if "pf" in sys.argv else VARIANTS
OUTNAME = "planche-pure-fine.html" if "pf" in sys.argv else "planche.html"
cards = []
for v in SET:
    bh = v["H"] if v["band"] is None else v["band"][1]
    cards.append(f'''<div class="card">
  <div class="head"><b>{v["id"]} · {v["name"]}</b><span>{v["L"]} × {v["H"]} × {v["W"]} mm · L/H = {v["L"]/v["H"]:.1f} · bande {v["L"]-4-v["ring"]} × {bh} mm</span></div>
  <div class="views"><div><small>vue de face (ce que voient les autres)</small>{svg_front(v)}</div><div><small>coupe</small>{svg_section(v)}</div></div>
  <p>{v["note"]}</p><ul>{"".join(f"<li>{r}</li>" for r in v["rules"])}</ul></div>''')

html = f'''<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>Croquis 2D · Capsule</title>
<style>
:root{{--a:#ffa21a;--bg:#0d0e11;--c:#15161b;--l:#26272e;--f:#ece9e2;--m:#8d8b86}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--f);font:15px/1.5 -apple-system,Inter,system-ui,sans-serif;padding:22px 28px 60px}}
h1{{margin:0;font-size:24px;font-weight:650}}h1 span{{color:var(--a)}}.sub{{color:var(--m);margin:4px 0 14px}}
.bar{{display:flex;gap:8px;margin-bottom:16px;flex-wrap:wrap}}
button{{background:#1a1b21;color:var(--f);border:1px solid #2e2f37;border-radius:8px;padding:7px 12px;font:inherit;font-size:14px;cursor:pointer}}
button.on{{border-color:var(--a);color:var(--a)}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:16px}}
.card{{background:var(--c);border:1px solid var(--l);border-radius:12px;padding:14px 18px}}
.head{{display:flex;justify-content:space-between;align-items:baseline;gap:10px;flex-wrap:wrap}}.head b{{font-size:18px}}.head span{{color:var(--m);font-size:13px}}
.views{{display:flex;gap:18px;align-items:flex-end;margin:8px 0}}.views small{{display:block;color:var(--m);font-size:11px;margin-bottom:2px}}
p{{margin:6px 0 2px;color:#cfccc5}}ul{{margin:4px 0 0;padding-left:18px;color:var(--m);font-size:13px}}
svg .stem{{fill:#8f9196}} svg .ferrule{{fill:#26272d}} svg .ring{{fill:#9da0a6}}
svg .outline{{fill:none;stroke:#5a5b63;stroke-width:.18}}
svg .tick{{stroke:#55565d;stroke-width:.15}} svg .dim{{fill:#77767a;font-size:1.6px;text-anchor:middle}}
svg .lens{{fill:#1c1c21;transition:fill .15s}} svg .sweep{{fill:transparent}}
body.w svg .lens{{fill:#fffaf2;filter:drop-shadow(0 0 1.2px #fff8)}}
body.r svg .lens{{fill:#ff1e12;filter:drop-shadow(0 0 1.2px #f008)}}
body.t svg .lens{{fill:#1c1c21}}
body.t svg .sweep{{fill:#ffa21a;filter:drop-shadow(0 0 1.2px #ffa21a99);transform-box:fill-box;transform-origin:left;animation:sw .667s steps(1) infinite}}
@keyframes sw{{0%{{transform:scaleX(.2)}}4.5%{{transform:scaleX(.4)}}9%{{transform:scaleX(.6)}}13.5%{{transform:scaleX(.8)}}18%{{transform:scaleX(1)}}50%{{transform:scaleX(0)}}100%{{transform:scaleX(0)}}}}
.rules{{background:var(--c);border:1px solid var(--l);border-radius:12px;padding:12px 18px;margin-bottom:16px;font-size:14px;color:#cfccc5}}
.rules b{{color:var(--a)}}
</style></head><body class="o">
<h1>Croquis 2D · <span>{"de la Pure à la Fine" if SET is VARIANTS_PF else "la Capsule et 6 silhouettes"}</span></h1>
<div class="sub">À l'échelle (même échelle pour toutes). Lentille fumée partout. Compare d'abord les silhouettes de face, c'est ce que les gens voient.</div>
<div class="rules"><b>Règles :</b> 1 une seule idée forte · 2 la silhouette d'abord · 3 proportions franches · 4 poids visuel près de la fixation ·
5 une seule famille de rayons · 6 la lumière fait partie de la forme · 7 joints sur une ligne · 8 éteint, ça disparaît</div>
<div class="bar"><button data-s="o" class="on">Éteint (fumé)</button><button data-s="w">Avant · position blanche</button><button data-s="r">Arrière · position rouge</button><button data-s="t">Clignotant</button></div>
<div class="grid">{"".join(cards)}</div>
<script>document.querySelectorAll('.bar button').forEach(b=>b.onclick=()=>{{document.body.className=b.dataset.s;document.querySelectorAll('.bar button').forEach(x=>x.classList.toggle('on',x===b));}});window.__ready=true;</script>
</body></html>'''
out = Path(__file__).parent / OUTNAME
out.write_text(html)
print(out)
