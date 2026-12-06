"""Paramètres communs de l'étude thermique (clignotant avant « Capsule Fine » v2.1).

Chaque valeur porte son statut :
  [C]  calculé ici,  [D]  donnée du projet (hardware/interface-carte-boitier.md, parts.py, hardware/boitier, firmware),
  [E]  estimation (hypothèse + source / ordre de grandeur), à confirmer sur prototype.
Unités SI sauf mention (mm dans les commentaires).
"""
from dataclasses import dataclass, field, replace
import math

SIGMA = 5.670e-8

# ----------------------------------------------------------------------------- géométrie [D]
L_BODY = 60.0e-3          # corps x 0..60 (+ bague x -3..0)
L_COLLAR = 3.0e-3
R_OUT = 5.5e-3            # section gélule 13 x 11, rayon 5,5, méplats 2 mm
FLAT = 2.0e-3
WALL = 1.2e-3
PERIM = 2 * FLAT + 2 * math.pi * R_OUT          # 38,56 mm [C]
D_HYD = 4 * (math.pi * R_OUT**2 + FLAT * 2 * R_OUT) / PERIM   # 12,1 mm [C]
A_PROJ_TOP = (L_BODY + L_COLLAR) * 13e-3        # vue de dessus 63 x 13 mm = 8,2 cm² [C]
PCB_L, PCB_W, PCB_T = 51.5e-3, 8.4e-3, 1.0e-3
PCB_X0 = 3.0e-3                                   # bord côté moto à X = 3
AMBER_X = [5.0e-3 + 4.3e-3 * i for i in range(12)]; AMBER_Z = 1.5e-3
POS_X = [5.0e-3 + (2 * k + 0.5) * 4.3e-3 for k in range(6)]; POS_Z = -2.5e-3
# composants face arrière (hardware/pcb/gen_pcb.py PLACE, carte x,y -> X = 3 + x, Z = 4,2 - y)
def _xz(x, y):
    return (PCB_X0 + x * 1e-3, 4.2e-3 - y * 1e-3)
U4_XZ = _xz(45.0, 4.2)     # STP16CP05 (HTSSOP-24, semelle 3,2 x 5)
U1_XZ = _xz(14.6, 1.9)     # LMR16006 (SOT-23-6)
D3_XZ = _xz(14.6, 6.5)     # SS1060FL roue libre
L1_XZ = _xz(20.0, 4.2)     # self 10 µH
D1_XZ = _xz(10.0, 1.3)     # DS110W entrée clignotant
D4_XZ = _xz(10.0, 3.75)    # DS110W entrée position
U2_XZ = _xz(29.4, 1.9)     # MCP1703
U3_XZ = _xz(34.9, 4.2)     # ATtiny402 = capteur du firmware

# boîtier v2.1 (hardware/boitier/boitier_fine.py) [D]
RAIL_W = 4.2e-3 - 3.85e-3     # bande de pad sous chaque rail : |Z| 3,85..4,2 -> 0,35 mm
PAD_T = 0.3e-3                # pad 0,5 écrasé à 0,3
LEDGE_W = 4.2e-3 - 3.6e-3     # épaulement alu sur la face avant, en haut seulement : 0,6 mm
EDGE_GAP = 0.1e-3             # tranche de carte -> méplat intérieur (air)
L_CONTACT = PCB_L             # rails et épaulement sur toute la longueur de la carte

# ----------------------------------------------------------------------------- matériaux
K_AL = 167.0               # 6061-T6 [D]
RHO_AL, CP_AL = 2700.0, 896.0
K_CU = 390.0
K_FR4_Z, K_FR4_XY = 0.30, 0.80          # [E] FR4 classique
RHO_C_FR4 = 1850.0 * 1100.0
K_MASK, T_MASK = 0.25, 20e-6            # vernis épargne [E]
K_ANOD, T_ANOD = 0.7, 15e-6             # anodisation type II [E]
K_AIR = 0.028
K_GLUE = 0.25                           # Dow 7091, silicone non chargé [E] (fiche : ~0,2-0,3)
K_PMMA = 0.19; RHO_C_PMMA = 1190.0 * 1450.0
EPS_BODY = 0.85                         # anodisé noir mat [donné]
ALPHA_SUN = 0.90                        # [donné]
EPS_LENS = 0.90

# masses (hardware/boitier/out/checks.txt v2.1) [D]
M_BODY, M_COVER = 3.74e-3, 3.12e-3
M_STEM, CP_STEM = 6.24e-3, 500.0        # inox, vissé + Loctite dans la bague
M_LENS, M_COMB = 0.74e-3, 0.37e-3
C_HOUSING = (M_BODY + M_COVER) * CP_AL + M_STEM * CP_STEM     # ≈ 9,3 J/K [C]
C_BOARD = PCB_L * PCB_W * PCB_T * RHO_C_FR4 + 0.45            # FR4 + cuivre + composants ≈ 1,3 J/K [C+E]
C_LENS = M_LENS * 1450.0 + M_COMB * 1400.0


# ----------------------------------------------------------------------------- électronique
@dataclass
class Elec:
    """Paramètres électriques [D] sauf mention."""
    v_bat: float = 14.4
    v_led: float = 6.36
    i_led: float = 0.094
    vf_amber: float = 2.25          # à 94 mA, 25 °C [donné]
    vf_white: float = 3.00          # LW G6SP à ~94 mA [E]
    vf_red: float = 2.20            # LS G6SP.01 [E]
    tc_vf: float = -2.0e-3          # V/K, AlInGaP / InGaN [E] (ordre de grandeur fiches OSRAM)
    eta_buck: float = 0.85          # [donné]
    vf_d_in: float = 0.62           # DS110W à 0,3 A [E]
    vf_d_catch: float = 0.50        # SS1060FL à 0,57 A [E]
    dcr_l: float = 0.15             # FNR4018S-100 [E]
    p_l_core: float = 0.02          # [E]
    i_logic: float = 0.010          # ATtiny ~3 mA + STP16 IDD ~7 mA, pris sur VLED via le LDO [E]
    eta_opt_amber: float = 0.12     # rendement lumineux radiométrique AlInGaP ambre ~ 50-60 lm/W [E]
    eta_opt_white: float = 0.35     # [E]
    lens_abs: float = 0.5           # part de la lumière absorbée par la lentille fumée [E]
    pos_pct: float = 0.30           # PWM position avant (firmware POS_PCT) [D]
    amber_pct: float = 1.00         # AMBER_PCT avant [D]


def power(mode, level=1.0, tj_led=25.0, e: Elec = Elec()):
    """Bilan de puissance instantané (W) pour une lampe avant.
    mode : 'flash_on' (éclat en cours), 'flash_off' (entre deux éclats), 'position', 'off'.
    level : réduction du firmware (1 = 100 %, 0,5 = 50 %) appliquée au PWM /OE.
    Retourne un dict : chaleur par composant + total électrique + lumière sortie."""
    p = dict(led=0.0, led_light_out=0.0, lens=0.0, drv=0.0, buck_ic=0.0, d_catch=0.0, l1=0.0,
             d_in=0.0, ldo=0.0, logic=0.0, n_led=0, led_each_el=0.0)
    if mode == 'off':
        p['total_el'] = 0.0; p['heat'] = 0.0; return p
    dvf = e.tc_vf * (tj_led - 25.0)
    if mode == 'flash_on':
        duty = e.amber_pct * level
        n_led, n_ch, vf, eta = 12, 6, e.vf_amber + dvf, e.eta_opt_amber
        v_ch = e.v_led - 2 * vf
    elif mode == 'position':
        duty = e.pos_pct * level
        n_led, n_ch, vf, eta = 6, 6, e.vf_white + dvf, e.eta_opt_white
        v_ch = e.v_led - vf
    else:   # flash_off : seule la logique tourne (fil position alimente la carte, LED éteintes)
        duty, n_led, n_ch, vf, eta, v_ch = 0.0, 0, 0, 0.0, 0.0, 0.0
    i_ch = e.i_led * duty
    p_led_el = n_led * e.i_led * duty * vf
    light = eta * p_led_el
    p['n_led'] = n_led; p['led_each_el'] = e.i_led * duty * vf
    p['led'] = p_led_el - light                 # chaleur dans les jonctions
    p['lens'] = light * e.lens_abs              # lumière absorbée par la lentille fumée
    p['led_light_out'] = light * (1 - e.lens_abs)
    p['drv'] = n_ch * i_ch * v_ch + 3.3 * 0.007
    i_out = n_ch * i_ch + e.i_logic
    p_out = e.v_led * i_out
    p_in_buck = p_out / e.eta_buck
    loss = p_in_buck - p_out
    v_in = e.v_bat - e.vf_d_in
    d = (e.v_led + e.vf_d_catch) / (v_in + e.vf_d_catch)
    p['d_catch'] = i_out * e.vf_d_catch * (1 - d)
    p['l1'] = i_out**2 * e.dcr_l + (e.p_l_core if i_out > 0.05 else 0.003)
    p['buck_ic'] = max(loss - p['d_catch'] - p['l1'], 0.0)
    i_in = p_in_buck / v_in
    p['d_in'] = i_in * e.vf_d_in
    p['ldo'] = (e.v_led - 3.3) * e.i_logic
    p['logic'] = 3.3 * 0.003
    p['i_in'] = i_in; p['i_out'] = i_out
    p['total_el'] = e.v_bat * i_in + 14.4 ** 2 / 122e3     # + pont de mesure 100k/22k
    p['heat'] = p['total_el'] - p['led_light_out']
    return p


def flash_avg(level=1.0, tj_led=25.0, e: Elec = Elec()):
    on, off = power('flash_on', level, tj_led, e), power('flash_off', level, tj_led, e)
    return {k: 0.5 * (on[k] + off[k]) for k in on if isinstance(on[k], float)}


# ----------------------------------------------------------------------------- échanges extérieurs
def air_props(t_film_c):
    """Air sec à 1 atm (interpolation linéaire, Incropera A.4) [E ±2 %]."""
    T = t_film_c + 273.15
    k = 0.0241 + 7.6e-5 * (T - 273.15)
    nu = 1.33e-5 * (T / 273.15) ** 1.75
    pr = 0.71
    return k, nu, nu / pr


def h_natural(t_s, t_a, d=D_HYD):
    """Convection naturelle, cylindre horizontal, Churchill & Chu (1975) [C]."""
    dT = max(abs(t_s - t_a), 0.05)
    k, nu, alpha = air_props(0.5 * (t_s + t_a))
    beta = 1.0 / (0.5 * (t_s + t_a) + 273.15)
    ra = 9.81 * beta * dT * d**3 / (nu * alpha)
    pr = nu / alpha
    nu_d = (0.60 + 0.387 * ra ** (1 / 6) / (1 + (0.559 / pr) ** (9 / 16)) ** (8 / 27)) ** 2
    return nu_d * k / d


def h_forced(v, t_s, t_a, d=D_HYD):
    """Convection forcée, cylindre en écoulement transverse, Churchill & Bernstein (1977) [C]."""
    k, nu, alpha = air_props(0.5 * (t_s + t_a))
    pr = nu / alpha
    re = v * d / nu
    nu_d = 0.3 + 0.62 * re**0.5 * pr ** (1 / 3) / (1 + (0.4 / pr) ** (2 / 3)) ** 0.25 * (1 + (re / 282000) ** 0.625) ** 0.8
    return nu_d * k / d


def h_conv(t_s, t_a, v_air):
    hn = h_natural(t_s, t_a)
    if v_air <= 0:
        return hn
    hf = h_forced(v_air, t_s, t_a)
    return (hf**3 + hn**3) ** (1 / 3)        # combinaison mixte (Churchill)


def h_rad(t_s, t_a, eps=EPS_BODY):
    Ts, Ta = t_s + 273.15, t_a + 273.15
    return eps * SIGMA * (Ts**2 + Ta**2) * (Ts + Ta)


# ----------------------------------------------------------------------------- cas d'étude
@dataclass
class Case:
    name: str
    t_amb: float
    v_air: float               # m/s d'air vu par la lampe
    solar: float               # W/m² (sur la surface projetée vue du dessus)
    mode: str                  # 'flash' (clignotant ou warnings) | 'position'
    duration: float            # s
    pre_mode: str = 'off'      # régime établi avant : 'off' ou 'position'
    derating: bool = True
    label: str = ''


V_RIDE_50 = 0.6 * 50 / 3.6     # 50 km/h, 60 % de la vitesse vue par la lampe (sillage carénage) [E]
CASES = {
    'a': Case('a', 25.0, V_RIDE_50, 0.0, 'flash', 30.0, pre_mode='position',
              label='(a) roulage 50 km/h, 25 °C, clignotant 30 s'),
    'b': Case('b', 35.0, 0.0, 1000.0, 'flash', 600.0, pre_mode='off',
              label='(b) arrêt, warnings 10 min, 35 °C, plein soleil, air calme'),
    'c': Case('c', 35.0, 0.0, 1000.0, 'position', 3600.0, pre_mode='off',
              label='(c) feu de position seul 1 h, 35 °C, soleil, air calme'),
    'd': Case('d', -20.0, V_RIDE_50, 0.0, 'flash', 30.0, pre_mode='position',
              label='(d) hiver −20 °C, roulage 50 km/h, clignotant 30 s'),
    'd2': Case('d2', -20.0, 0.0, 0.0, 'flash', 600.0, pre_mode='off',
               label="(d') hiver −20 °C, départ à froid, warnings 10 min à l'arrêt"),
}

# limites [D/donné]
LIMITS = dict(led=125.0, drv=150.0, mcu=125.0, buck=125.0, glue=150.0, lens_pmma=90.0)


if __name__ == '__main__':
    e = Elec()
    print(f"périmètre {PERIM*1e3:.2f} mm, D_h {D_HYD*1e3:.1f} mm, surface projetée dessus {A_PROJ_TOP*1e4:.1f} cm²")
    print(f"C boîtier {C_HOUSING:.1f} J/K, C carte {C_BOARD:.2f} J/K, C lentille+peigne {C_LENS:.2f} J/K")
    for m in ('flash_on', 'flash_off', 'position'):
        p = power(m)
        print(m, {k: round(v, 3) for k, v in p.items() if isinstance(v, float)})
    print('moyenne clignotant', {k: round(v, 3) for k, v in flash_avg().items()})
    for dT in (10, 30, 60):
        print(f"h nat ΔT={dT}: {h_natural(35 + dT, 35):.1f}  h rad: {h_rad(35 + dT, 35):.1f}")
    print(f"h forcé 50 km/h (60 %) : {h_forced(V_RIDE_50, 40, 25):.0f} ; 100 % : {h_forced(50/3.6, 40, 25):.0f} W/m²K")
