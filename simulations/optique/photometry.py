"""Hypothèses photométriques (sources) et grille R148, partagées par analyse.py.

Toutes les intensités LED sont des valeurs « à nu » dans l'axe ; le modèle étant lambertien, flux = π × Iv.
"""
import numpy as np

# --- LED ambre OSRAM LY G6SP-CBEB-36 (C2830610) : groupes de luminosité CB..EB = 3,55..11,2 cd à 140 mA, 25 °C.
# Typique 4,5 cd (fiche LCSC, docs/recherche/benchmark.md) ; recoupement : 44 lm/W × 140 mA × ~2,2 V = 13,6 lm ≈ π × 4,3 cd.
AMB_IV140 = {"min": 3.55, "typ": 4.5, "max": 11.2}
K_CUR_AMB = 0.70     # Iv(94 mA)/Iv(140 mA) : courbe InGaAlP quasi linéaire, légèrement sur-linéaire à bas courant (0,67 linéaire)
K_HOT = 0.70         # Tj 85 °C : −0,5 %/K × 60 K ≈ −30 % (R148 : mesure après 1 min et 30 min de clignotement)
REAR_AMB_PWM = 0.55  # firmware AMBER_PCT arrière

# --- feux de position (une LED par case, 6 LED, PWM sur /OE à 94 mA crête)
WHITE_IV140, K_CUR_W, PWM_W = 14.0, 0.72, 0.30   # LW G6SP (InGaN, un peu sous-linéaire → 0,72)
RED_IV140, K_CUR_R, PWM_R = 10.0, 0.70, 0.25      # LS G6SP.01 (InGaAlP)
POS_BIN_SPREAD = (0.7, 1.4)                        # dispersion de groupe supposée (pas de fiche lue) : min / max

N_AMB, N_POS = 12, 6
LENS_T_NOM = 2.3     # mm : définition de T = transmission interne de 2,3 mm de lentille, incidence normale, hors Fresnel

# --- R148 Annexe 3 fig. A3-I (lu dans EUR-Lex 42021X1719) : % du minimum dans l'axe. H > 0 = vers l'extérieur.
GRID = {
    (+10, -5): 20, (+10, 0): 20, (+10, 5): 20,
    (+5, -20): 10, (+5, -10): 20, (+5, 0): 70, (+5, 10): 20, (+5, 20): 10,
    (0, -20): 25, (0, -10): 70, (0, -5): 90, (0, 0): 100, (0, 5): 90, (0, 10): 70, (0, 20): 25,
    (-5, -20): 10, (-5, -10): 20, (-5, 0): 70, (-5, 10): 20, (-5, 20): 10,
    (-10, -5): 20, (-10, 0): 20, (-10, 5): 20,   # ligne 10° bas : figure symétrique, non exigée si montage ≤ 750 mm
}
# Visibilité géométrique cat. 11/12 et position moto : H 20° intérieur / 80° extérieur, V ±15° (5° bas si ≤ 750 mm)
FIELD_H = (-20, 80)
FIELD_V = (-15, 15)

FUNCS = {
    #  nom                       groupe  min_axe  max   plancher_champ
    "avant_ambre_cat11": ("amb", 90.0, 1000.0, 0.3),
    "arriere_ambre_cat12": ("amb", 50.0, 500.0, 0.3),
    "avant_blanc_position": ("pos", 4.0, 140.0, 0.05),
    "arriere_rouge_position": ("pos", 4.0, 17.0, 0.05),
}


def amber_iv(bin_="typ", hot=False, pwm=1.0, current_k=K_CUR_AMB):
    return AMB_IV140[bin_] * current_k * (K_HOT if hot else 1.0) * pwm


def led_flux_per_led(func, bin_="typ", hot=False, amber_pwm=None, bin_k=1.0):
    """Flux moyen (lm) par LED pour une fonction. Lambertien : Φ = π Iv."""
    if func == "avant_ambre_cat11":
        iv = amber_iv(bin_, hot, 1.0 if amber_pwm is None else amber_pwm)
    elif func == "arriere_ambre_cat12":
        iv = amber_iv(bin_, hot, REAR_AMB_PWM if amber_pwm is None else amber_pwm)
    elif func == "avant_blanc_position":
        iv = WHITE_IV140 * K_CUR_W * PWM_W * bin_k
    else:
        iv = RED_IV140 * K_CUR_R * PWM_R * bin_k
    return np.pi * iv


def u_hv(H, V):
    H, V = np.radians(H), np.radians(V)
    return np.stack([np.cos(V) * np.sin(H), np.cos(V) * np.cos(H), np.sin(V)], -1)
