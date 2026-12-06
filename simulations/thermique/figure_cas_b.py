"""Figure finale du cas (b) : modèles A (réseau) et C (différences finies), avec et sans baisse du firmware.
Lit out/fd25d_b.json (fd25d.py b) ; relance le modèle A.
Lancer : .venv/bin/python simulations/thermique/figure_cas_b.py -> out/cas_b_transitoire.png
"""
import json
from dataclasses import replace
from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import params as P
from reseau import Design, simulate

OUT = Path(__file__).parent / 'out'
fd = json.load(open(OUT / 'fd25d_b.json'))
c = P.CASES['b']
fig, axs = plt.subplots(2, 2, figsize=(12, 7.5), sharex=True, sharey='row', constrained_layout=True,
                        gridspec_kw=dict(height_ratios=[3, 1]))
series = [('led_amb_max', 'j_amb', '#d95f02', 'LED ambre la plus chaude (C) / moyenne (A)'),
          ('drv', 'j_drv', '#7570b3', 'jonction pilote STP16CP05'),
          ('buck', 'j_buck', '#1b9e77', 'jonction abaisseur LMR16006'),
          ('chip', 'chip', '#e7298a', 'ATtiny402 (capteur de la baisse)'),
          ('shell_max', 'body', '#333333', 'boîtier alu (max) = colle')]
for col, der in enumerate((True, False)):
    ax, axl = axs[0, col], axs[1, col]
    curve = fd[f"b_{'avec' if der else 'sans'}"]['curve']
    tC = np.array([r['t'] for r in curve]) / 60
    recA = simulate(c, Design() if der else replace(Design(), derate_t0=999.0))['rec']
    for kC, kA, colr, lab in series:
        ax.plot(tC, [r[kC] for r in curve], '-', color=colr, lw=1.6, label=lab)
        ax.plot(recA['t'] / 60, recA[kA], ':', color=colr, lw=1.3)
    ax.plot(tC, [r['lens_max'] for r in curve], '-', color='#a6761d', lw=1.0, label='lentille (PMMA : HDT ≈ 90-100 °C)')
    for y, t in ((150, 'limite pilote 150 °C'), (125, 'limite LED / ATtiny / abaisseur 125 °C'), (95, 'début de baisse (lecture ATtiny) 95 °C')):
        ax.axhline(y, color='grey', lw=0.6, ls='--'); ax.text(0.15, y + 0.8, t, fontsize=7, color='grey')
    ax.set_title(f"{'AVEC' if der else 'SANS'} la baisse du firmware", fontsize=10)
    axl.plot(tC, [100 * r['level'] for r in curve], 'k-', lw=1.3, label='intensité commandée (PWM)')
    tj = np.array([r['led_amb_mean'] for r in curve])
    axl.plot(tC, [100 * r['level'] * (1 - 0.005 * (t - 25)) for r, t in zip(curve, tj)], '-', color='#d95f02', lw=1.3,
             label='lumière ambre émise (PWM × −0,5 %/K)')
    axl.set_xlabel('minutes'); axl.set_ylim(0, 105); axl.grid(alpha=0.3)
axs[0, 0].set_ylabel('°C (crêtes d\'éclat)'); axs[1, 0].set_ylabel('% du nominal à 25 °C')
axs[0, 1].legend(fontsize=7.5, loc='lower right'); axs[1, 1].legend(fontsize=7.5, loc='lower left')
fig.suptitle("Cas (b) : warnings 10 min à l'arrêt, 35 °C, plein soleil 1000 W/m², air calme — lampe avant v2.1\n"
             "trait plein : modèle C (différences finies) ; pointillés : modèle A (réseau)", fontsize=10)
fig.savefig(OUT / 'cas_b_transitoire.png', dpi=140)
print('->', OUT / 'cas_b_transitoire.png')
