"""Paramètres de l'étude électrique. Chaque valeur porte sa source.
D = datasheet (valeur garantie ou typique lue), E = estimation (hypothèse explicite), P = hardware/pcb/parts.py.
"""

# ---------------------------------------------------------------- moto (docs/recherche/mt07.md §5)
UA = 13.5            # V, tension de test ISO 7637-2 (12 V)
V_REG_MIN, V_REG_MAX = 14.1, 14.9   # D : régulateur shunt MT-07 (SM p. 2-11)

# ---------------------------------------------------------------- TVS SMF33CA (D2, D5) bidirectionnel
TVS_VRWM = 33.0      # D
TVS_VBR_MIN, TVS_VBR_MAX = 36.7, 40.6   # D, à 1 mA, 25 °C
TVS_VC, TVS_IPP = 53.3, 3.8             # D, 10/1000 µs
TVS_PPK = 200.0      # W, D, 10/1000 µs, 25 °C
TVS_VK = 0.5         # V/décade-e du coude : E, choisi pour IR ≤ 1 µA à 33 V (D : IR max 1 µA à VRWM)
TVS_RS = (TVS_VC - (TVS_VBR_MAX + TVS_VK * 8.243)) / TVS_IPP   # Ω, ajusté pour passer par (3,8 A ; 53,3 V) : ln(3800)=8,243
TVS_TC = 0.001       # /K, coefficient de Vbr : E (typique famille SMF/SMAJ 33 V ≈ 0,1 %/K)
TVS_CJ = 150e-12     # F : E

# ---------------------------------------------------------------- Schottky DS110W (D1, D4) Jingdao, LCSC C123900
D_VRRM = 100.0       # V, D
D_IFSM = 30.0        # A, D (8,3 ms demi-sinus)
D_VF_1A = 0.85       # V max à 1 A, D
D_IR_100V_25C = 200e-6   # A max à 100 V, 25 °C, D (fiche LCSC)
D_IR_TYP_FACTOR = 0.1    # E : typique ≈ 1/10 du max (habituel sur les Schottky 100 V)
D_IR_DOUBLING_K = 17.0   # K : E, doublement tous les 17 K (Schottky 100 V : 0,5 mA à 25 °C → 10 mA à 100 °C, ex. SS110)
D_IR_VEXP = 0.5          # E : IR ∝ (VR/100 V)^0,5 (abaissement de barrière)

# ---------------------------------------------------------------- condensateurs d'entrée / sortie (P)
C1 = 2.2e-6 * 0.80   # F, 2,2 µF 100 V X7R 1206 ; E : −20 % à 14 V (polarisation DC)
C2 = 100e-9
C4C5 = 2 * 10e-6 * 0.65   # F, 2 × 10 µF 25 V X7R 0805 ; E : −35 % à 6,4 V
C7 = 2.2e-6

# ---------------------------------------------------------------- LMR16006Y (D : SNVSA24)
BUCK_VIN_MAX, BUCK_VIN_ABS = 60.0, 65.0
BUCK_UVLO_R, BUCK_UVLO_F = 3.55, 3.30     # V typiques (fig. 6) ; garantis : montée ≤ 4 V, descente ≥ 3 V
VFB_MIN, VFB_TYP, VFB_MAX = 0.747, 0.765, 0.782
R1, R2 = 73.2e3, 10e3                      # P
BUCK_RDS = 0.9      # Ω typ, D
L_DCR = 0.10        # Ω : E (FNR4018S 10 µH)
BUCK_ILIM_TYP = 1.2 # A, D (typ ; max 1,7 A, pas de min publié)
BUCK_IOUT_MAX = 0.6 # A, D (calibre)
BUCK_FSW = 2.1e6    # Hz, D (1,785-2,415)
BUCK_TON_MIN = 80e-9   # s, D
BUCK_DMAX = 0.97    # D (version Y)
BUCK_TSW = 20e-9    # s, temps de commutation équivalent : E
BUCK_VD = 0.45      # V, SS1060FL roue libre à 0,6 A : E
BUCK_TSS = 1e-3     # s, démarrage progressif interne : E (non chiffré dans la fiche TI)
BUCK_PFIX = 0.02    # W, pilotage de grille + Iq : E

def vled(vfb=VFB_TYP, r1=R1, r2=R2):
    return vfb * (1 + r1 / r2)

# ---------------------------------------------------------------- STP16CP05 (D : DS4850 rév. 14)
STP_K = 20.0         # V·Ω : I_OUT ≈ 20 V / Rext (tableau 9 : 200 Ω → 100 mA, 1006 Ω → 20 mA)
STP_IOL3 = (0.096, 0.100, 0.104)   # A à Rext = 200 Ω, VO = 1,3 V (garanti)
STP_DBIT = 0.03      # ±3 % max entre sorties (ΔIOL3)
STP_IO_ABS = 0.100   # A, maxi absolu par sortie
STP_VO_SPEC = 1.3    # V : tension de sortie à laquelle la précision est garantie
STP_VDROP = {0.003: 0.020, 0.005: 0.037, 0.010: 0.079, 0.020: 0.160, 0.050: 0.422, 0.080: 0.700, 0.100: 0.880}  # typ à 3,3 V, 25 °C
STP_VDROP_HOT = 1.15 # E : coude +15 % à chaud (Ron du MOS de sortie)
STP_RTHJA = 37.5     # °C/W, carte JEDEC 4 couches, D (sur la carte 8 mm : pire, voir étude thermique)
STP_IDD = 0.012      # A, D (IDD ON ≈ 11,7 mA à Rext 250 Ω)
R3 = 200.0           # Ω, P

# ---------------------------------------------------------------- LED (D : OSRAM LY G6SP v1.8, LW G6SP v1.7)
LY_VF140 = (2.05, 2.25, 2.65)       # min/typ/max à 140 mA, 25 °C (groupes 3B..5A, une seule bobine = un seul groupe)
LY_DVF_140_TO_100 = -0.08           # V : lu sur la courbe IF = f(VF) (2,25 → 2,17 V)
LY_DVF_T = {-40: 0.18, -30: 0.15, -20: 0.12, 0: 0.06, 25: 0.0, 60: -0.06, 85: -0.10, 100: -0.12, 110: -0.135, 120: -0.15}  # V, courbe ΔVF(Tj)
LY_IV_T = {-40: 2.1, -30: 1.95, 0: 1.45, 25: 1.0, 60: 0.62, 85: 0.45, 100: 0.33, 110: 0.27}   # Iv/Iv(25 °C), courbe
LW_VF140 = (2.90, 3.30, 4.10)       # blanc, groupes 4..7
LW_DVF_140_TO_100 = -0.12           # E (InGaN, ~3 Ω dynamique)
LW_TC = -0.003                      # V/K : E (InGaN)
LS_VF140 = (1.90, 2.20, 2.65)       # rouge LS G6SP.01 : E (AlInGaP, comme LY)

# ---------------------------------------------------------------- logique (P + firmware/src/main.cpp)
R4, R5 = 100e3, 22e3
VIN_OFF_ADC, VIN_ON_ADC = 391, 503
VDD, VDD_TOL = 3.3, 0.02            # MCP1703A ±2 % (brief)
ADC_TUE_LSB = 4                     # E : erreur totale ADC tinyAVR 0 en réf. VDD
BOD = 2.6                           # V, platformio.ini
MCU_I = 0.003                       # A à 5 MHz : E
I_3V3 = STP_IDD + MCU_I             # A tiré sur 3,3 V
ATTINY_IINJ = 1e-3                  # A, injection par broche (±1 mA, valeur la plus stricte de la famille tinyAVR 0)

# ---------------------------------------------------------------- faisceau (E)
HARNESS_R = 0.15     # Ω aller+retour, ~1,5 m de 0,5 mm² + contacts
HARNESS_L = 2e-6     # H
RELAY_RON = 0.02     # Ω, MOSFET du relais électronique : E
