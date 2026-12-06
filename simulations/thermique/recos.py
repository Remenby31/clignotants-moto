"""Effet prédit des changements de conception (modèle A, rapide) + comparaison A / C en régime établi.

Lancer : .venv/bin/python simulations/thermique/recos.py   -> out/recos.json, out/recos_cas_b.png
"""
import json
from dataclasses import replace
from pathlib import Path
import numpy as np
import params as P
from reseau import Design, simulate, summarize

OUT = Path(__file__).parent / 'out'
base = Design()
E = P.Elec()
VARIANTS = {
    '0 · v2.1 actuel': base,
    '1 · carte : cuivre à 0,2 du bord, sans vernis sous le pad': replace(base, edge='R1 : cuivre à 0,2 du bord + pas de vernis sous le pad'),
    '2 · 1 + rails 0,6 + graisse épaulement + gel en tranche': replace(base, edge='R4 : R3 + gel thermique dans le jeu de tranche 0,1'),
    '2b · 1 + graisse épaulement + gel en tranche (rails inchangés)': replace(base, edge='R6 : R1 + graisse épaulement + gel en tranche (rails 0,35 gardés)'),
    '3 · 2 + tranche métallisée': replace(base, edge='R5 : R4 + tranche métallisée'),
    '4 · VLED 6,36 → 5,9 V (pilote −0,26 W)': replace(base, elec=replace(E, v_led=5.9)),
    '5 · pilote au milieu de la carte (X 28,7)': replace(base, drv_x=28.7e-3),
    '6 · firmware : baisse 85 → 105 °C, plancher 50 %': replace(base, derate_t0=85.0, derate_t1=105.0),
    '7 · courant LED 94 → 75 mA (−20 % de lumière)': replace(base, i_scale=75 / 94),
    'R · recommandé = 2b + 4 + 6': replace(base, edge='R6 : R1 + graisse épaulement + gel en tranche (rails 0,35 gardés)', elec=replace(E, v_led=5.9),
                                        derate_t0=85.0, derate_t1=105.0),
}
CASES = dict(P.CASES)
CASES['e'] = P.Case('e', 23.0, 0.0, 0.0, 'flash', 1800.0, pre_mode='off', label='(e) R148 30 min 23 °C')
CASES['b60'] = replace(P.CASES['b'], name='b60', duration=3600.0, label='(b) prolongé : warnings 1 h au soleil')


def sweep():
    rows = {}
    for name, d in VARIANTS.items():
        r = {}
        for key in ('b', 'b60', 'c', 'e'):
            c = CASES[key]
            s = summarize(simulate(c, d, dt=(1 / 30 if c.duration <= 1800 else 1 / 15)), c)
            s0 = summarize(simulate(c, replace(d, derate_t0=999.0), dt=(1 / 30 if c.duration <= 1800 else 1 / 15)), c)
            r[key] = dict(avec=s, sans=s0)
        rows[name] = r
        b, b0, e, c = r['b']['avec'], r['b']['sans'], r['e']['avec'], r['c']['avec']
        print(f"{name:58s} (b) sans baisse LED {b0['led_j']:.0f} pilote {b0['drv_j']:.0f} | avec : LED {b['led_j']:.0f} pilote {b['drv_j']:.0f} "
              f"ATtiny {b['chip']:.0f} boîtier {b['housing']:.0f} niveau {b['level_end']*100:.0f} % lumière {b['light_end']*100:.0f} % | "
              f"(b 1 h) LED {r['b60']['avec']['led_j']:.0f} | (c) LED pos {c['led_j']:.0f} pilote {c['drv_j']:.0f} | (e) niveau {e['level_end']*100:.0f} % lumière {e['light_end']*100:.0f} %")
    return rows


def sensor_error():
    """Erreur du capteur interne de l'ATtiny (lecture − réel) : effet sur le cas (b)."""
    out = {}
    for off in (-10.0, -5.0, 0.0, 5.0, 10.0):
        s = summarize(simulate(CASES['b'], replace(base, sensor_offset=off)), CASES['b'])
        out[off] = s
        print(f"capteur {off:+.0f} K : (b) LED {s['led_j']:.0f}  pilote {s['drv_j']:.0f}  niveau fin {s['level_end']*100:.0f} %")
    return out


def sensitivities():
    """Sensibilité du cas (b) sans baisse aux hypothèses estimées."""
    c = CASES['b']; nod = replace(base, derate_t0=999.0)
    ref = summarize(simulate(c, nod), c)
    tests = {
        'rendement abaisseur 80 % (au lieu de 85)': replace(nod, elec=replace(E, eta_buck=0.80)),
        'VF ambre 2,10 V (bas de classe)': replace(nod, elec=replace(E, vf_amber=2.10)),
        'contact sec épaulement h = 500 (au lieu de 1500)': None,
        'cordon de colle capot 0,3 mm (au lieu de 0,1)': replace(nod, t_glue=0.3e-3),
        'chemins parallèles (air, peigne) ×0 ': replace(nod, g_parallel=0.0),
        'RthJS 50 → 40 K/W': replace(nod, rth_js=40.0),
        'Rjc pilote 4 → 8 K/W': replace(nod, rjc_drv=8.0),
        'soleil 800 W/m²': 'sun800',
        'ambiance 40 °C': 'amb40',
    }
    out = {}
    print(f"référence (b) sans baisse : LED {ref['led_j']:.1f} pilote {ref['drv_j']:.1f} boîtier {ref['housing']:.1f}")
    for k, d in tests.items():
        cc = c
        if d is None:
            continue
        if d == 'sun800':
            cc, d = replace(c, solar=800.0), nod
        elif d == 'amb40':
            cc, d = replace(c, t_amb=40.0), nod
        s = summarize(simulate(cc, d), cc)
        out[k] = dict(led=s['led_j'] - ref['led_j'], drv=s['drv_j'] - ref['drv_j'], housing=s['housing'] - ref['housing'])
        print(f"  {k:52s} ΔLED {out[k]['led']:+.1f}  Δpilote {out[k]['drv']:+.1f}  Δboîtier {out[k]['housing']:+.1f} K")
    return out


if __name__ == '__main__':
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    res = dict(variants=sweep(), sensor=sensor_error(), sens=sensitivities())
    json.dump(res, open(OUT / 'recos.json', 'w'), indent=1, default=float)
    # figure : cas (b) actuel vs recommandé
    fig, ax = plt.subplots(figsize=(9, 5), constrained_layout=True)
    for name, ls in (('0 · v2.1 actuel', '-'), ('R · recommandé = 2b + 4 + 6', '--')):
        r = simulate(CASES['b'], VARIANTS[name]); rec = r['rec']
        for k, col, lab in (('j_amb', '#d95f02', 'LED ambre (moy.)'), ('j_drv', '#7570b3', 'pilote'), ('body', '#333333', 'boîtier')):
            ax.plot(rec['t'] / 60, rec[k], ls, color=col, label=f"{lab} · {name.split('·')[0].strip()}")
    for y, t in ((125, 'limite LED 125 °C'), (150, 'limite pilote 150 °C')):
        ax.axhline(y, color='grey', ls=':', lw=0.7); ax.text(0.1, y + 0.8, t, fontsize=7, color='grey')
    ax.set_xlabel('minutes'); ax.set_ylabel('°C (crêtes d\'éclat)'); ax.legend(fontsize=8, ncol=2)
    ax.set_title("Cas (b) avec baisse firmware : conception actuelle (trait plein) vs recommandée (tirets) — modèle A", fontsize=10)
    fig.savefig(OUT / 'recos_cas_b.png', dpi=140)
    print('->', OUT / 'recos_cas_b.png')
