"""Re-vérification thermique v3 (P2720 PC-ambre, VLED 6,8 V, 85 mA, PWM, position en 3 paires série,
bords de carte améliorés, gel, pâte, capot époxy, baisse 85 -> 105 °C). Réutilise les modèles A et C.
Lancer : .venv/bin/python simulations/thermique/v3.py [front|rear]  -> out/v3_<lampe>.json, out/v3_cas_b_<lampe>.png
"""
import sys, json
from dataclasses import dataclass, replace
from pathlib import Path
import params as P
import reseau
from reseau import Design
from fd25d import Model

OUT = Path(__file__).parent / 'out'


@dataclass
class ElecV3:
    v_bat: float = 14.4
    v_led: float = 6.8                 # R1 78,7 k [D coordinateur]
    i_led: float = 0.085               # crête par sortie (R3 221 Ω) [D]
    vf_amber: float = 2.85             # KY DMLQ31.FY, 2,75-2,95 V [D]
    vf_pos: float = 2.95               # KW DMLQ31.SG blanc [E] ; rouge KR DMLS31.23 ≈ 2,15 V [E]
    pwm_amber: float = 0.82            # avant 82 %, arrière 96 % [D]
    pwm_pos: float = 0.87              # blanc 87 %, rouge 82 % [D]
    tc_vf: float = -2.0e-3
    eta_buck: float = 0.85
    vf_d_in: float = 0.62
    vf_d_catch: float = 0.50
    dcr_l: float = 0.15
    p_l_core: float = 0.02
    i_logic: float = 0.010
    eta_opt_amber: float = 0.25        # PC-ambre (InGaN + phosphore) [E]
    eta_opt_pos: float = 0.35          # blanc [E] (rouge AlInGaP ≈ 0,25)
    lens_abs: float = 0.5


def power_v3(mode, level=1.0, tj_led=25.0, e: ElecV3 = ElecV3()):
    p = dict(led=0.0, led_light_out=0.0, lens=0.0, drv=0.0, buck_ic=0.0, d_catch=0.0, l1=0.0,
             d_in=0.0, ldo=0.0, logic=0.0, n_led=0, led_each_el=0.0)
    if mode == 'off':
        p['total_el'] = 0.0; p['heat'] = 0.0; return p
    dvf = e.tc_vf * (tj_led - 25.0)
    if mode == 'flash_on':        # 12 ambre = 6 sorties x 2 en série
        duty, n_ch, vf, eta = e.pwm_amber * level, 6, e.vf_amber + dvf, e.eta_opt_amber
    elif mode == 'position':      # 6 LED = 3 sorties x 2 en série
        duty, n_ch, vf, eta = e.pwm_pos * level, 3, e.vf_pos + dvf, e.eta_opt_pos
    else:
        duty, n_ch, vf, eta = 0.0, 0, 0.0, 0.0
    i_ch = e.i_led * duty
    p_led_el = n_ch * 2 * i_ch * vf
    light = eta * p_led_el
    p['led'] = p_led_el - light
    p['lens'] = light * e.lens_abs
    p['led_light_out'] = light * (1 - e.lens_abs)
    p['drv'] = n_ch * i_ch * max(e.v_led - 2 * vf, 0.3) + 3.3 * 0.007
    i_out = n_ch * i_ch + e.i_logic
    p_out = e.v_led * i_out
    p_in = p_out / e.eta_buck
    loss = p_in - p_out
    v_in = e.v_bat - e.vf_d_in
    d = (e.v_led + e.vf_d_catch) / (v_in + e.vf_d_catch)
    p['d_catch'] = i_out * e.vf_d_catch * (1 - d)
    p['l1'] = i_out**2 * e.dcr_l + (e.p_l_core if i_out > 0.05 else 0.003)
    p['buck_ic'] = max(loss - p['d_catch'] - p['l1'], 0.0)
    i_in = p_in / v_in
    p['d_in'] = i_in * e.vf_d_in
    p['ldo'] = (e.v_led - 3.3) * e.i_logic
    p['logic'] = 3.3 * 0.003
    p['total_el'] = e.v_bat * i_in + 14.4**2 / 122e3
    p['heat'] = p['total_el'] - p['led_light_out']
    p['i_in'] = i_in
    return p


LAMP = sys.argv[1] if len(sys.argv) > 1 else 'front'
EV = ElecV3() if LAMP == 'front' else ElecV3(pwm_amber=0.96, pwm_pos=0.82, vf_pos=2.15, eta_opt_pos=0.25)
P.power = lambda mode, level=1.0, tj_led=25.0, e=None: power_v3(mode, level, tj_led, EV)   # les modèles A et C l'appellent

D3 = Design(name='v3', edge='R6 : R1 + graisse épaulement + gel en tranche (rails 0,35 gardés)',
            rth_js=10.0,            # P2720 sur carte 4 couches [E ; à vérifier fiche, sensibilité ci-dessous]
            t_glue=0.03e-3,         # capot collé époxy structurale (k ≈ 0,4, 0,05 mm) ≈ 7091 sur 0,03 mm
            derate_t0=85.0, derate_t1=105.0)
DROOP = 0.0025                      # PC-ambre : −0,25 %/K de flux par rapport à 25 °C [E, à lire sur la courbe OSRAM]

if __name__ == '__main__':
    for m in ('flash_on', 'position'):
        p = power_v3(m, e=EV)
        print(LAMP, m, {k: round(v, 3) for k, v in p.items() if isinstance(v, float)})
    fa = {k: 0.5 * (power_v3('flash_on', e=EV)[k] + power_v3('flash_off', e=EV)[k]) for k in ('heat', 'total_el')}
    print(LAMP, 'moyenne clignotant', {k: round(v, 2) for k, v in fa.items()})
    m = Model(D3)
    cases = dict(b=P.CASES['b'], c=P.CASES['c'],
                 e=P.Case('e', 23.0, 0.0, 0.0, 'flash', 1800.0, pre_mode='off', label='(e) R148 30 min 23 °C'))
    res = {}
    runs = [('b', True), ('b', False), ('c', True), ('e', True)] if LAMP == 'front' else [('b', True), ('c', True)]
    for key, der in runs:
        c = cases[key]
        dt = 1.0 if c.mode != 'flash' else (1 / 15 if c.duration > 900 else 1 / 30)
        T, rec, mx, lvl = m.transient(c, dt=dt, derating=der)
        tj_end = rec[-1]['led_amb_mean'] if c.mode == 'flash' else mx['led_pos_max']
        flux = lvl * (1 - DROOP * (tj_end - 25))
        led = mx['led_amb_max'] if c.mode == 'flash' else mx['led_pos_max']
        res[f'{key}_{der}'] = dict(max=mx, level_end=lvl, tj_mean_end=tj_end, light=flux)
        a = reseau.summarize(reseau.simulate(c, D3 if der else replace(D3, derate_t0=999.0),
                                             dt=(1 / 30 if c.duration <= 900 else 1 / 15)), c)
        print(f"{LAMP} {c.label[:45]:45s} {'avec' if der else 'sans'} baisse | C : LED max {led:.0f} (moy fin {tj_end:.0f})  "
              f"pilote {mx['drv']:.0f}  abaisseur {mx['buck']:.0f}  ATtiny {mx['chip']:.0f}  boîtier {mx['shell_max']:.0f}  "
              f"lentille {mx['lens_max']:.0f}  PWM fin {lvl*100:.0f} %  lumière {flux*100:.0f} % | A : LED {a['led_j']:.0f} pilote {a['drv_j']:.0f}", flush=True)
        if key == 'b' and der:
            m.plot_map(T, f"v3 {LAMP}, fin du cas (b) avec baisse 85→105 °C", f'v3_carte_b_{LAMP}.png')
    # sensibilité RthJS (cas b avec baisse, modèle A)
    for r in (10.0, 25.0):
        s = reseau.summarize(reseau.simulate(cases['b'], replace(D3, rth_js=r)), cases['b'])
        print(f"{LAMP} modèle A, (b) avec baisse, RthJS {r:.0f} K/W : LED {s['led_j']:.0f}")
    json.dump(res, open(OUT / f'v3_{LAMP}.json', 'w'), indent=1, default=float)
