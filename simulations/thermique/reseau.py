"""Modèle A : réseau de résistances thermiques à nœuds (lampe avant), transitoire, avec la baisse du firmware.

Nœuds : jonction LED ambre (moyenne des 12), jonction LED position (moyenne des 6), carte (ligne des LED),
jonction pilote STP16, jonction abaisseur LMR16006, diodes (roue libre + entrée), capot, corps (+ bague + tige), lentille.
Résistances : formules à la main (sources et hypothèses en commentaire) ; carte -> alu tiré de la coupe 2D (coupe2d.py).

Lancer : .venv/bin/python simulations/thermique/reseau.py   -> out/reseau_*.png + out/reseau_resultats.json
"""
import json, math
from dataclasses import dataclass, replace, asdict
from pathlib import Path
import numpy as np
import params as P
import coupe2d

OUT = Path(__file__).parent / 'out'
OUT.mkdir(exist_ok=True)


@dataclass
class Design:
    name: str = 'v2.1 (actuel)'
    edge: str = 'v2.1 (actuel)'           # variante de coupe2d.VARIANTS
    rth_js: float = 50.0                  # LED jonction -> point de soudure [donné]
    rjc_drv: float = 4.0                  # STP16CP05 jonction -> semelle HTSSOP [E, boîtiers à semelle 2-5 K/W]
    rjb_buck: float = 25.0                # LMR16006 SOT-23-6 jonction -> carte [E, ordre ψJB des SOT-23-6 TI]
    rjb_diode: float = 60.0               # SOD-123F jonction -> carte [E]
    t_glue: float = 0.1e-3                # épaisseur des cordons 7091 capot/corps [E]
    g_parallel: float = 0.012             # air, peigne, rayonnement interne carte -> boîtier, W/K [E]
    i_scale: float = 1.0                  # courant LED relatif (recommandations)
    elec: P.Elec = None
    derate_t0: float = 95.0               # firmware : début de baisse
    derate_t1: float = 115.0              # firmware : 50 % atteints
    derate_min: float = 0.5
    sensor_offset: float = 0.0            # erreur du capteur interne (lecture - réel)
    drv_x: float = None                   # position X du pilote (None = carte actuelle, X 48)


def edge_conductances(edge_name):
    v = next(v for v in coupe2d.VARIANTS if v.name == edge_name)
    t, b = coupe2d.solve(v, True), coupe2d.solve(v, False)
    L = P.L_CONTACT
    to_cover = (t['sinks']['rail'] + b['sinks']['rail']) * L
    to_body = (t['sinks']['épaulement'] + t['sinks']['tranche'] + b['sinks']['tranche'] + b['sinks']['épaulement']) * L
    return to_cover, to_body, (t['Gp'] + b['Gp'])


_EDGE_CACHE = {}


def build(d: Design):
    """Valeurs du réseau (W/K) et capacités (J/K)."""
    if d.edge not in _EDGE_CACHE:
        _EDGE_CACHE[d.edge] = edge_conductances(d.edge)
    g_cov, g_bod, gp_tot = _EDGE_CACHE[d.edge]
    # carte : feuilles de cuivre (k·t) [C] ; remplissage estimé : F.Cu 60 %, In1 90 %, In2 90 %, B.Cu 45 %
    sig = P.K_CU * (35e-6 * 0.60 + 17.5e-6 * 0.90 * 2 + 35e-6 * 0.45) + P.K_FR4_XY * 1e-3     # ≈ 0,027 W/K
    sig_top = P.K_CU * (35e-6 * 0.60 + 17.5e-6 * 0.90)
    w_cu = 7.8e-3
    # LED -> ligne des LED : étalement autour de chaque LED dans F.Cu + In1 (source disque r1 1,2 mm -> demi-pas 2,15 mm)
    r_sp_led = math.log(2.15 / 1.2) / (2 * math.pi * sig_top)
    # ligne des LED (Z +1,5) -> bords (cuivre jusqu'à ±3,9) : deux bandes en parallèle
    r_line = (2.4e-3 * 5.4e-3 / 7.8e-3) / (sig * P.PCB_L)
    # pilote / abaisseur : ailette (carte le long de X) -> excès local au-dessus de la moyenne de carte
    kA = sig * w_cu
    lam = math.sqrt(kA / gp_tot)
    def r_hotspot(x):
        d_end = min(x - P.PCB_X0, P.PCB_X0 + P.PCB_L - x)
        r_point = 1.0 / (math.sqrt(kA * gp_tot) * (1 + math.tanh(d_end / lam)))
        return max(r_point - 1.0 / (gp_tot * P.PCB_L), 0.0)
    r_ex_drv, r_ex_buck = r_hotspot(d.drv_x or P.U4_XZ[0]), r_hotspot(P.U1_XZ[0])
    # capot <-> corps : 2 cordons 7091 de 1,2 mm de large sur 57 mm
    g_glue = 2 * 57e-3 * P.K_GLUE * 1.2e-3 / d.t_glue
    # lentille <-> corps : 2 flancs collés 1,3 mm x 56 mm, colle 0,05 mm
    g_lens = 2 * 56e-3 * P.K_GLUE * 1.3e-3 / 0.05e-3
    # surfaces extérieures (m²) et part de soleil (projection vue de dessus) [C]
    a_lens = 4.53e-3 * 56e-3
    a_cover = 17.28e-3 * 60e-3
    a_body = P.PERIM * 63e-3 - a_lens - a_cover
    f_sun = dict(body=7.04 / 13 * 63 / 63, cover=5.5 / 13, lens=0.46 / 13)
    caps = dict(j_amb=12 * 0.003, j_pos=6 * 0.003, board=P.C_BOARD, j_drv=0.03, j_buck=0.005, diodes=0.01,
                cover=P.M_COVER * P.CP_AL, body=P.M_BODY * P.CP_AL + P.M_STEM * P.CP_STEM, lens=P.C_LENS)
    return dict(sig=sig, r_sp_led=r_sp_led, r_line=r_line, lam=lam, r_ex_drv=r_ex_drv, r_ex_buck=r_ex_buck,
                g_cov=g_cov + 0.7 * d.g_parallel, g_bod=g_bod + 0.3 * d.g_parallel, g_glue=g_glue, g_lens=g_lens,
                areas=dict(body=a_body, cover=a_cover, lens=a_lens), f_sun=f_sun, caps=caps)


NODES = ['j_amb', 'j_pos', 'board', 'j_drv', 'j_buck', 'diodes', 'cover', 'body', 'lens']
IX = {n: i for i, n in enumerate(NODES)}


def level_from_temp(t_chip, d: Design):
    t = t_chip + d.sensor_offset
    if t <= d.derate_t0:
        return 1.0
    cut = min((t - d.derate_t0) / (d.derate_t1 - d.derate_t0), 1.0) * (1 - d.derate_min)
    return 1.0 - cut


def simulate(case: P.Case, d: Design = Design(), dt=1 / 30, record_every=2.0, steady_only=None):
    """steady_only = 'flash_avg' | 'position' | 'off' : renvoie seulement le régime établi (sans baisse)."""
    """Transitoire implicite (Euler arrière) ; conditions initiales = régime établi du mode précédent."""
    e = d.elec or P.Elec()
    if d.i_scale != 1.0:
        e = replace(e, i_led=e.i_led * d.i_scale)
    net = build(d)
    caps = np.array([net['caps'][n] for n in NODES])
    n = len(NODES)

    def assemble(T, mode, level):
        """Matrice de conductance G (avec h(T) linéarisé) et vecteur de sources q."""
        G = np.zeros((n, n)); q = np.zeros(n)
        def link(a, b, g):
            i, j = IX[a], IX[b]; G[i, i] += g; G[j, j] += g; G[i, j] -= g; G[j, i] -= g
        r_led_amb = (d.rth_js + net['r_sp_led']) / 12 + net['r_line']
        r_led_pos = (d.rth_js + net['r_sp_led']) / 6 + (1.4e-3 * 6.4e-3 / 7.8e-3) / (net['sig'] * P.PCB_L)   # rangée Z -2,5
        link('j_amb', 'board', 1 / r_led_amb)
        link('j_pos', 'board', 1 / r_led_pos)
        link('j_drv', 'board', 1 / (d.rjc_drv + net['r_ex_drv']))
        link('j_buck', 'board', 1 / (d.rjb_buck + net['r_ex_buck']))
        link('diodes', 'board', 1 / (d.rjb_diode / 2 + net['r_ex_buck']))
        link('board', 'cover', net['g_cov'])
        link('board', 'body', net['g_bod'])
        link('cover', 'body', net['g_glue'])
        link('lens', 'body', net['g_lens'])
        for s in ('body', 'cover', 'lens'):
            Ts = T[IX[s]]
            eps = P.EPS_LENS if s == 'lens' else P.EPS_BODY
            h = P.h_conv(Ts, case.t_amb, case.v_air) + P.h_rad(Ts, case.t_amb, eps)
            G[IX[s], IX[s]] += h * net['areas'][s]
            q[IX[s]] += h * net['areas'][s] * case.t_amb
            q[IX[s]] += case.solar * P.ALPHA_SUN * P.A_PROJ_TOP * net['f_sun'][s]
        tj = T[IX['j_amb']] if mode == 'flash_on' else T[IX['j_pos']]
        p = P.power(mode, level, tj, e)
        key = 'j_amb' if mode == 'flash_on' else 'j_pos'
        q[IX[key]] += p['led']
        q[IX['lens']] += p['lens']
        q[IX['j_drv']] += p['drv']
        q[IX['j_buck']] += p['buck_ic']
        q[IX['diodes']] += p['d_catch'] + p['d_in']
        q[IX['board']] += p['l1'] + p['ldo'] + p['logic']
        return G, q, p

    def t_chip(T):
        """ATtiny (X 37,9) : carte + queue de l'échauffement local du pilote (10 mm) et de l'abaisseur (20 mm)."""
        lam = net['lam']
        dx_drv = abs((d.drv_x or P.U4_XZ[0]) - P.U3_XZ[0]); dx_buck = abs(P.U3_XZ[0] - P.U1_XZ[0])
        tb = T[IX['board']]
        exd = (T[IX['j_drv']] - tb) * net['r_ex_drv'] / (d.rjc_drv + net['r_ex_drv']) * math.exp(-dx_drv / lam)
        exb = (T[IX['j_buck']] - tb) * net['r_ex_buck'] / (d.rjb_buck + net['r_ex_buck']) * math.exp(-dx_buck / lam)
        return tb + exd + exb

    def steady(mode, level=1.0, avg_flash=False):
        T = np.full(n, case.t_amb + 20.0)
        for _ in range(60):
            if avg_flash:
                G1, q1, _ = assemble(T, 'flash_on', level); G0, q0, _ = assemble(T, 'flash_off', level)
                G, q = 0.5 * (G1 + G0), 0.5 * (q1 + q0)
            else:
                G, q, _ = assemble(T, mode, level)
            T = np.linalg.solve(G, q)
        return T

    if steady_only:
        T = steady('flash_on', avg_flash=True) if steady_only == 'flash_avg' else steady(steady_only)
        out = dict(zip(NODES, T)); out['chip'] = t_chip(T); return out
    T = steady(case.pre_mode) if case.pre_mode != 'off' else steady('off')
    t, period = 0.0, 60.0 / 90.0
    level = 1.0
    rec = dict(t=[], level=[], chip=[], **{k: [] for k in NODES}, p_heat=[])
    next_rec, next_upd = 0.0, 0.0
    on_prev = False
    steps = int(round(case.duration / dt))
    maxes = {k: -1e9 for k in NODES + ['chip']}
    win = {}
    for k in range(steps + 1):
        if case.mode == 'flash':
            on = (t % period) < period / 2
            mode = 'flash_on' if on else 'flash_off'
            if on and not on_prev and d.derate_t0 < 900:
                level = level_from_temp(t_chip(T), d)       # sweep() lit la température au début de chaque éclat
            on_prev = on
        else:
            mode = 'position'
            if t >= next_upd and d.derate_t0 < 900:
                level = level_from_temp(t_chip(T), d); next_upd = t + 2.0
        G, q, p = assemble(T, mode, level)
        if k > 0:
            A = G + np.diag(caps / dt)
            T = np.linalg.solve(A, q + caps / dt * T)
        tc = t_chip(T)
        for nm in NODES:
            maxes[nm] = max(maxes[nm], T[IX[nm]])
            win[nm] = max(win.get(nm, -1e9), T[IX[nm]])
        maxes['chip'] = max(maxes['chip'], tc)
        win['chip'] = max(win.get('chip', -1e9), tc)
        if t >= next_rec - 1e-9:      # on enregistre le maximum de la fenêtre (enveloppe des crêtes d'éclat)
            rec['t'].append(t); rec['level'].append(level); rec['p_heat'].append(p['heat'])
            for nm in NODES + ['chip']:
                rec[nm].append(win[nm])
            win = {}
            next_rec += record_every
        t += dt
    return dict(rec={k: np.array(v) for k, v in rec.items()}, max=maxes, final=dict(zip(NODES, T)), net=net)


def summarize(res, case):
    m = res['max']
    lev = res['rec']['level']
    tj_key = 'j_amb' if case.mode == 'flash' else 'j_pos'
    tj_end = res['rec'][tj_key][-1]
    lvl_end = lev[-1]
    droop = max(0.0, 1 - 0.005 * (tj_end - 25.0)) if case.mode == 'flash' else max(0.0, 1 - 0.003 * (tj_end - 25.0))
    return dict(case=case.name, led_j=m[tj_key], drv_j=m['j_drv'], buck_j=m['j_buck'], diodes=m['diodes'], board=m['board'],
                chip=m['chip'], housing=max(m['cover'], m['body']), glue=max(m['cover'], m['body']), lens=m['lens'],
                level_end=float(lvl_end), level_min=float(lev.min()), light_end=float(lvl_end * droop))


if __name__ == '__main__':
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    d0 = Design()
    net = build(d0)
    print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in net.items() if k not in ('caps', 'areas', 'f_sun')})
    print('G carte->capot %.3f, carte->corps %.3f, colle capot-corps %.3f, lentille %.3f W/K' %
          (net['g_cov'], net['g_bod'], net['g_glue'], net['g_lens']))
    cases = dict(P.CASES)
    cases['e'] = P.Case('e', 23.0, 0.0, 0.0, 'flash', 1800.0, pre_mode='off',
                        label='(e) essai photométrique R148 : 30 min de clignotement, 23 °C, air calme')
    results = {}
    for key, c in cases.items():
        for der in (True, False):
            d = d0 if der else replace(d0, derate_t0=999.0)
            r = simulate(c, d)
            s = summarize(r, c); s['derating'] = der
            results[f"{key}{'' if der else '_sans'}"] = s
            print(f"{c.label[:62]:62s} {'avec' if der else 'sans'} baisse : LED {s['led_j']:.0f}  pilote {s['drv_j']:.0f}  "
                  f"abaisseur {s['buck_j']:.0f}  ATtiny {s['chip']:.0f}  boîtier {s['housing']:.0f}  lentille {s['lens']:.0f} °C  "
                  f"niveau fin {s['level_end']*100:.0f} %  lumière fin {s['light_end']*100:.0f} %")
            if key == 'b':
                results[f"_curve_b_{der}"] = r['rec']
            if key == 'e':
                results[f"_curve_e_{der}"] = r['rec']
    # figure transitoire cas (b)
    fig, axs = plt.subplots(2, 1, figsize=(9, 7.5), sharex=True, gridspec_kw=dict(height_ratios=[3, 1]), constrained_layout=True)
    cols = dict(j_amb='#d95f02', j_drv='#7570b3', j_buck='#1b9e77', chip='#e7298a', body='#333333')
    lab = dict(j_amb='jonction LED ambre (moy.)', j_drv='jonction pilote STP16', j_buck='jonction abaisseur', chip='ATtiny (capteur)', body='boîtier alu')
    for der, ls in ((True, '-'), (False, '--')):
        rec = results[f"_curve_b_{der}"]
        tm = rec['t'] / 60
        for k in cols:
            axs[0].plot(tm, rec[k], ls, color=cols[k], lw=1.4, label=(lab[k] if der else None))
        axs[1].plot(tm, rec['level'] * 100, ls, color='k', lw=1.2, label='avec baisse' if der else 'sans baisse')
    for y, t in ((125, 'LED / ATtiny / abaisseur 125 °C'), (150, 'pilote 150 °C'), (95, 'début de baisse 95 °C')):
        axs[0].axhline(y, color='grey', lw=0.6, ls=':'); axs[0].text(0.1, y + 1, t, fontsize=7, color='grey')
    axs[0].set_ylabel('°C'); axs[0].legend(fontsize=8, loc='lower right')
    axs[0].set_title("Cas (b) : warnings 10 min à l'arrêt, 35 °C, plein soleil, air calme\n(trait plein : avec la baisse du firmware ; tirets : sans) — modèle A (réseau)", fontsize=10)
    axs[1].set_ylabel('intensité commandée %'); axs[1].set_xlabel('minutes'); axs[1].set_ylim(40, 105); axs[1].legend(fontsize=8)
    fig.savefig(OUT / 'reseau_cas_b.png', dpi=140)
    json.dump({k: v for k, v in results.items() if not k.startswith('_')}, open(OUT / 'reseau_resultats.json', 'w'), indent=1)
    print('->', OUT / 'reseau_cas_b.png')
