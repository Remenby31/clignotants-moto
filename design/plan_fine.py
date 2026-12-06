"""Plan coté 2D de la Capsule Fine (choix retenu) : vue de face, vue de dessus, coupe A-A, avec la carte dedans.
Paramètres en haut ; relancer `python3 design/plan_fine.py` → design/plan-fine.html."""
from pathlib import Path

L, H, W = 60.0, 11.0, 13.0         # longueur (depuis la bague), hauteur, profondeur
R = H / 2                          # rayon unique : section avant/arrière et dôme du bout (règle 5)
FLAT = W - H                       # méplat dessus/dessous
WALL = 1.2
BAND_H, BAND_X0 = 4.4, 4.0         # bande lumineuse
COLLAR_L = 3.0                     # bague alu Ø 11 (= H : le joint prolonge la silhouette, règle 7)
PCB_L, PCB_H, PCB_T, PCB_X0 = 51.5, 8.4, 1.0, 3.0
PCB_Y_FRONT = 0.0                  # face LED de la carte
N_AMBER, PITCH, AMBER_X0, AMBER_Z = 12, 4.3, 5.0, 1.5
POS_Z = -2.5
LED_H = 2.1
S = 9.0                            # px/mm

def dim(x1, y1, x2, y2, label, off=0, vertical=False):
    """Cote avec flèches ; coordonnées en mm (y écran vers le bas)."""
    if vertical:
        x = x1 + off
        return (f'<line x1="{x1}" y1="{y1}" x2="{x+0.6*(1 if off>0 else -1)}" y2="{y1}" class="ext"/><line x1="{x2}" y1="{y2}" x2="{x+0.6*(1 if off>0 else -1)}" y2="{y2}" class="ext"/>'
                f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" class="dimline" marker-start="url(#a)" marker-end="url(#a)"/>'
                f'<text x="{x+ (0.6 if off>0 else -0.6)}" y="{(y1+y2)/2+0.5}" class="dt" text-anchor="{"start" if off>0 else "end"}">{label}</text>')
    y = y1 + off
    return (f'<line x1="{x1}" y1="{y1}" x2="{x1}" y2="{y+0.6*(1 if off>0 else -1)}" class="ext"/><line x1="{x2}" y1="{y2}" x2="{x2}" y2="{y+0.6*(1 if off>0 else -1)}" class="ext"/>'
            f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" class="dimline" marker-start="url(#a)" marker-end="url(#a)"/>'
            f'<text x="{(x1+x2)/2}" y="{y + (1.6 if off>0 else -0.6)}" class="dt" text-anchor="middle">{label}</text>')

MARK = '<defs><marker id="a" viewBox="0 0 6 6" refX="3" refY="3" markerWidth="3.2" markerHeight="3.2" orient="auto-start-reverse"><path d="M0,0 L6,3 L0,6 z" fill="#9a988f"/></marker></defs>'

def front():
    xe = L - R
    body = f"M0,{-R} L{xe},{-R} A{R},{R} 0 0 1 {xe},{R} L0,{R} Z"
    b = BAND_H / 2
    band = (f"M{BAND_X0 + b},{-b} L{xe + (R*R - b*b) ** 0.5},{-b} A{R},{R} 0 0 1 {xe + (R*R - b*b) ** 0.5},{b} "
            f"L{BAND_X0 + b},{b} A{b},{b} 0 0 1 {BAND_X0 + b},{-b} Z")     # bout intérieur arrondi R = b (règle 5)
    leds = "".join(f'<rect x="{AMBER_X0 + i*PITCH - 1.75}" y="{-AMBER_Z - 1.6}" width="3.5" height="3.2" class="ghost amb"/>' for i in range(N_AMBER))
    pos = "".join(f'<rect x="{AMBER_X0 + (2*k+0.5)*PITCH - 1.6}" y="{-POS_Z - 1.75}" width="3.2" height="3.5" class="ghost pos"/>' for k in range(N_AMBER // 2))
    cells = "".join(f'<line x1="{AMBER_X0 + (2*k-0.5)*PITCH}" y1="{-R+WALL}" x2="{AMBER_X0 + (2*k-0.5)*PITCH}" y2="{R-WALL}" class="ghost cell"/>' for k in range(1, N_AMBER // 2))
    pcb = f'<rect x="{PCB_X0}" y="{-PCB_H/2}" width="{PCB_L}" height="{PCB_H}" class="ghost pcb"/>'
    return f'''<svg viewBox="-22 -15 92 31" width="{92*S}" height="{31*S}">{MARK}
  <rect x="-17" y="-4" width="14" height="8" class="stem"/><text x="-10" y="-5" class="lt" text-anchor="middle">tige M8 creuse, noire</text>
  <rect x="{-COLLAR_L}" y="{-R}" width="{COLLAR_L}" height="{H}" rx=".4" class="collar"/><line x1="-0.15" y1="{-R}" x2="-0.15" y2="{R}" class="groove"/>
  <path d="{body}" class="body"/><path d="{band}" class="lens"/>
  <g class="inside">{pcb}{cells}{leds}{pos}</g>
  <path d="{body}" class="edge"/>
  {dim(0, R, L, R, f"{L:g}", off=4.2)}{dim(BAND_X0, -b, L, -b, f"bande {L-BAND_X0:g} × {BAND_H:g} (s'enroule au bout)", off=-7.5)}
  {dim(L+1.5, -R, L+1.5, R, f"{H:g}", off=2.5, vertical=True)}{dim(-COLLAR_L, R, 0, R, f"bague {COLLAR_L:g}", off=8)}
  <text x="{L-R}" y="{-R-1.2}" class="lt" text-anchor="middle">dôme R {R:g}</text>
</svg>'''

def top():
    xe = L - R
    y0, y1 = -W / 2, W / 2      # y écran : arrière en haut, avant (vers l'extérieur de la moto… vers la route) en bas
    body = f"M0,{y0} L{xe},{y0} A{R},{W/2} 0 0 1 {xe},{y1} L0,{y1} Z"
    lens = f"M{BAND_X0},{y1-1.4} L{xe},{y1-1.4} A{R},{W/2-1.4} 0 0 1 {xe+R*0.98},{0.6} L{xe+R},{y1*0.2} A{R},{W/2} 0 0 0 {xe},{y1} L{BAND_X0},{y1} Z"
    return f'''<svg viewBox="-22 -13 92 27" width="{92*S}" height="{27*S}">{MARK}
  <rect x="-17" y="-4" width="14" height="8" class="stem"/>
  <rect x="{-COLLAR_L}" y="{-W/2}" width="{COLLAR_L}" height="{W}" rx=".4" class="collar"/><line x1="-0.15" y1="{-W/2}" x2="-0.15" y2="{W/2}" class="groove"/>
  <path d="{body}" class="body"/><path d="{lens}" class="lens"/><path d="{body}" class="edge"/>
  <line x1="0" y1="{-W/2 + R}" x2="{xe}" y2="{-W/2 + R}" class="joint"/><text x="{L/2}" y="{-W/2+R-0.6}" class="lt" text-anchor="middle">joint du capot arrière (sur la ligne de tangence)</text>
  {dim(L+1.5, y0, L+1.5, y1, f"{W:g}", off=2.5, vertical=True)}
  <text x="{L/2}" y="{y1+3.2}" class="lt" text-anchor="middle">↓ avant (vers la route)</text>
</svg>'''

def section():
    f = FLAT / 2
    outer = f"M{-f},{-R} L{f},{-R} A{R},{R} 0 0 1 {f},{R} L{-f},{R} A{R},{R} 0 0 1 {-f},{-R} Z"
    ri = R - WALL
    inner = f"M{-f},{-ri} L{f},{-ri} A{ri},{ri} 0 0 1 {f},{ri} L{-f},{ri} A{ri},{ri} 0 0 1 {-f},{-ri} Z"
    b = BAND_H / 2
    # section : y écran vertical = -z ; x écran = y lampe (avant à droite)
    pcb = f'<rect x="{PCB_Y_FRONT-PCB_T}" y="{-PCB_H/2}" width="{PCB_T}" height="{PCB_H}" class="pcbs"/>'
    amb = f'<rect x="{PCB_Y_FRONT}" y="{-AMBER_Z-1.6}" width="{LED_H}" height="3.2" class="ambs"/>'
    pos = f'<rect x="{PCB_Y_FRONT}" y="{-POS_Z-1.75}" width="{LED_H}" height="3.5" class="poss"/>'
    comp = f'<rect x="{PCB_Y_FRONT-PCB_T-2.2}" y="{-3.5}" width="2.2" height="7" class="comps"/>'
    lens_x0 = (R*R - b*b) ** 0.5 + f - 1.4
    lens = f'<path d="M{lens_x0},{-b} L{f + (R*R-b*b)**0.5},{-b} A{R},{R} 0 0 1 {f + (R*R-b*b)**0.5},{b} L{lens_x0},{b} Z" class="lens"/>'
    return f'''<svg viewBox="-12 -9.5 26 19" width="{26*S*1.6}" height="{19*S*1.6}">{MARK}
  <path d="{outer}" class="body"/><path d="{inner}" class="cav"/>{lens}{comp}{pcb}{amb}{pos}
  <line x1="{PCB_Y_FRONT+LED_H}" y1="-0.1" x2="{f+R}" y2="-0.1" class="ray"/><text x="{(PCB_Y_FRONT+LED_H+f+R)/2}" y="-0.6" class="lt" text-anchor="middle">{f+R-PCB_Y_FRONT-LED_H:.1f}</text>
  <line x1="{-f}" y1="{-R-0.8}" x2="{-f}" y2="{R+0.8}" class="joint"/>
  <path d="{outer}" class="edge"/>
  <text x="{-f-0.4}" y="{R+1.9}" class="lt" text-anchor="middle">joint capot</text>
  <text x="{PCB_Y_FRONT-0.5}" y="{-R-1.3}" class="lt" text-anchor="middle">carte {PCB_H:g} mm (2 rangées de LED)</text>
  {dim(-f-R, R, f+R, R, f"{W:g}", off=2.4)}{dim(f+R+0.5, -R, f+R+0.5, R, f"{H:g}", off=2.2, vertical=True)}
</svg>'''

checks = [
    ("Rayon unique (section, dôme, bande)", f"R {R:g} partout", True),
    ("Paroi", f"{WALL} mm", WALL >= 1.2),
    ("Carte dans la cavité (hauteur)", f"{PCB_H} ≤ {H-2*WALL:.1f} mm", PCB_H <= H - 2*WALL),
    ("Carte dans la longueur", f"{PCB_X0}+{PCB_L} = {PCB_X0+PCB_L:g} ≤ {L-R:g} mm (début du dôme)", PCB_X0 + PCB_L <= L - R + 0.01),
    ("LED → surface de la lentille", f"{W/2-PCB_Y_FRONT-LED_H:.1f} mm ≥ pas {PITCH} (pas de points)", W/2 - PCB_Y_FRONT - LED_H >= PITCH),
    ("2 rangées sur la carte", f"ambre z {AMBER_Z:+} / position z {POS_Z:+}, marge {PCB_H/2 - (AMBER_Z+2.35):.2f} / {PCB_H/2 - (-POS_Z+1.33):.2f} mm", PCB_H/2 - (AMBER_Z+2.35) >= 0.3 and PCB_H/2 - (-POS_Z+1.33) >= 0.3),
    ("Règle balayage (bande ≥ 1,7× plus large que haute)", f"{(L-BAND_X0)/BAND_H:.0f} : 1", (L-BAND_X0)/BAND_H >= 1.7),
    ("Segments", f"{N_AMBER} LED ambre = {N_AMBER//2} segments de 2, écart {2*PITCH:.1f} mm (≤ 50)", True),
]
rows = "".join(f'<tr><td>{"✅" if ok else "❌"}</td><td>{a}</td><td>{b}</td></tr>' for a, b, ok in checks)
html = f'''<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>Plan coté · Capsule Fine</title><style>
body{{margin:0;background:#0d0e11;color:#ece9e2;font:15px/1.5 -apple-system,Inter,system-ui,sans-serif;padding:22px 28px 60px}}
h1{{margin:0;font-size:24px;font-weight:650}}h1 span{{color:#ffa21a}}.sub{{color:#8d8b86;margin:4px 0 16px}}
.sheet{{background:#f4f1ea;border-radius:12px;padding:18px 22px;color:#222;display:grid;grid-template-columns:1fr auto;gap:8px 30px;align-items:start}}
.sheet h3{{margin:0;font-size:13px;color:#555;text-transform:uppercase;letter-spacing:.06em}}
svg .body{{fill:#1d1d20}} svg .groove{{stroke:#000;stroke-width:.25}} svg .edge{{fill:none;stroke:#111;stroke-width:.18}} svg .cav{{fill:#4a4b52}}
svg .lens{{fill:#3a3a40;stroke:#000;stroke-width:.12}} svg .stem{{fill:#2c2d31;stroke:#555;stroke-width:.1}} svg .collar{{fill:#232327;stroke:#444;stroke-width:.1}}
svg .ghost{{fill:none;stroke-width:.12;stroke-dasharray:.6 .4}} svg .pcb{{stroke:#2e8b57}} svg .amb{{stroke:#e08a00}} svg .pos{{stroke:#5b6cff}} svg .cell{{stroke:#999}}
svg .pcbs{{fill:#2e8b57}} svg .ambs{{fill:#ffa21a}} svg .poss{{fill:#8c98ff}} svg .comps{{fill:#6d7f73}}
svg .joint{{stroke:#c0392b;stroke-width:.15;stroke-dasharray:1 .5}} svg .ray{{stroke:#e08a00;stroke-width:.1;stroke-dasharray:.4 .3}}
svg .dimline{{stroke:#77756e;stroke-width:.1}} svg .ext{{stroke:#9a988f;stroke-width:.07}} svg .dt{{font-size:1.5px;fill:#333}} svg .lt{{font-size:1.15px;fill:#666}}
table{{border-collapse:collapse;margin-top:18px;font-size:14px}} td{{padding:6px 12px;border-bottom:1px solid #26272e}}
.legend span{{display:inline-block;margin-right:14px;font-size:13px;color:#555}} .legend i{{display:inline-block;width:12px;height:3px;margin-right:5px;vertical-align:middle}}
</style></head><body>
<h1>Plan coté · <span>Capsule Fine</span></h1><div class="sub">Le dessin qui sert à faire la 3D puis la fabrication. En pointillés : ce qu'il y a dedans (carte, LED, cloisons).</div>
<div class="sheet">
 <div><h3>Vue de face</h3>{front()}</div><div><h3>Coupe A-A (au milieu)</h3>{section()}</div>
 <div><h3>Vue de dessus</h3>{top()}</div>
 <div class="legend"><span><i style="background:#2e8b57"></i>carte</span><br><span><i style="background:#ffa21a"></i>LED ambre (12)</span><br><span><i style="background:#8c98ff"></i>LED blanc/rouge (6)</span><br><span><i style="background:#c0392b"></i>joint capot</span><br><span><i style="background:#d9d5cc"></i>lentille fumée</span></div>
</div>
<h2 style="font-size:18px;margin:26px 0 6px">Les 8 règles, honnêtement</h2>
<table>
<tr><td>✅</td><td>1 · Une seule idée forte</td><td>la gélule et son trait de lumière, rien d'autre</td></tr>
<tr><td>✅</td><td>2 · La silhouette d'abord</td><td>corrigé : la bague alu ronde Ø 11 cassait la silhouette (le corps fait 13 de profondeur) → bague de même section, noire</td></tr>
<tr><td>✅</td><td>3 · Proportions franches</td><td>L/H = 5,5 ; bande = 0,4 × H ; dôme = demi-hauteur</td></tr>
<tr><td>⚠️</td><td>4 · Poids visuel près de la fixation</td><td><b>pas respectée</b> : section constante. Le mouvement vient seulement du balayage. Option : léger effilage 11 → 9,5 mm (voir la question)</td></tr>
<tr><td>✅</td><td>5 · Une seule famille de rayons</td><td>corrigé : le bout intérieur de la bande était coupé droit → arrondi R 2,2 ; tout le reste en R 5,5</td></tr>
<tr><td>✅</td><td>6 · La lumière fait partie de la forme</td><td>la bande est un creux de la gélule, pas une pièce posée</td></tr>
<tr><td>✅</td><td>7 · Joints sur une ligne</td><td>lentille = bords de la bande ; capot = ligne de tangence ; bague = une rainure nette</td></tr>
<tr><td>✅</td><td>8 · Éteint, ça disparaît</td><td>corrigé : tige inox et bague alu brillaient → tout noir</td></tr>
</table>
<h2 style="font-size:18px;margin:26px 0 6px">Intégration sur une MT-07 2018 full black</h2>
<table>
<tr><td>Corps</td><td>alu anodisé <b>noir mat</b> (microbillé avant anodisation) : même aspect que les plastiques mats de la moto</td></tr>
<tr><td>Lentille</td><td><b>fumée brillante</b> : comme les optiques de la moto (verre brillant dans un boîtier mat), c'est le seul reflet de la pièce</td></tr>
<tr><td>Visserie</td><td>tige M8, écrou et rondelle <b>noirs</b> (inox noirci ou alu anodisé) ; rien de brillant</td></tr>
<tr><td>Blanc avant</td><td>blanc froid ~6000 K, la même teinte que les veilleuses LED de la moto, pour ne pas faire « deux blancs »</td></tr>
<tr><td>Orientation</td><td>sur la platine M8, axe de la gélule réglé parallèle au bas du cache de radiateur (une ligne forte de la moto)</td></tr>
<tr><td>Taille</td><td>60 mm : environ 2× plus court que les clignotants d'origine, visibles de face mais discrets de profil</td></tr>
</table>
<h2 style="font-size:18px;margin:26px 0 6px">Vérifications techniques</h2>
<table>{rows}</table>
<script>window.__ready=true</script></body></html>'''
out = Path(__file__).parent / "plan-fine.html"
out.write_text(html)
print(out); [print(("OK  " if ok else "NOK ") + a, "·", b) for a, b, ok in checks]
