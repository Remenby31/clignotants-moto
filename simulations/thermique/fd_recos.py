"""Contre-vérification au modèle C (différences finies) de quelques changements, en régime établi du cas (b)
sans baisse (moyenne des éclats) — ce qui isole l'effet du changement sans l'effet de régulation du firmware.
Lancer : .venv/bin/python simulations/thermique/fd_recos.py -> out/fd_recos.json
"""
import json
from dataclasses import replace
from pathlib import Path
import params as P
from fd25d import Model
from recos import VARIANTS

OUT = Path(__file__).parent / 'out'
keys = ['0 · v2.1 actuel', '1 · carte : cuivre à 0,2 du bord, sans vernis sous le pad',
        '2 · 1 + rails 0,6 + graisse épaulement + gel en tranche', '2b · 1 + graisse épaulement + gel en tranche (rails inchangés)', '4 · VLED 6,36 → 5,9 V (pilote −0,26 W)',
        '5 · pilote au milieu de la carte (X 28,7)', 'R · recommandé = 2b + 4 + 6']
res = {}
for k in keys:
    m = Model(VARIANTS[k])
    for case in ('b', 'c'):
        c = P.CASES[case]
        T = m.steady(c, 'flash_avg' if case == 'b' else 'position')
        pr = m.probes(T)
        res[f'{k} | {case}'] = pr
        print(f"{k:58s} ({case}) établi sans baisse : LED max {pr['led_amb_max'] if case=='b' else pr['led_pos_max']:.0f} "
              f"(moy {pr['led_amb_mean']:.0f}, n° {pr['led_amb_hot']})  pilote {pr['drv']:.0f}  abaisseur {pr['buck']:.0f}  "
              f"ATtiny {pr['chip']:.0f}  boîtier {pr['shell_max']:.0f}  lentille {pr['lens_max']:.0f}", flush=True)
json.dump(res, open(OUT / 'fd_recos.json', 'w'), indent=1)
# transitoire (b) avec baisse, conception recommandée
m = Model(VARIANTS['R · recommandé = 2b + 4 + 6'])
T, rec, mx, lvl = m.transient(P.CASES['b'], dt=1 / 30, derating=True)
print(f"R recommandé, (b) 10 min AVEC baisse : LED max {mx['led_amb_max']:.0f}  pilote {mx['drv']:.0f}  abaisseur {mx['buck']:.0f}  "
      f"ATtiny {mx['chip']:.0f}  boîtier {mx['shell_max']:.0f}  lentille {mx['lens_max']:.0f}  niveau fin {lvl*100:.0f} %", flush=True)
res['R | b transitoire avec baisse'] = dict(max=mx, level_end=lvl)
json.dump(res, open(OUT / 'fd_recos.json', 'w'), indent=1)
