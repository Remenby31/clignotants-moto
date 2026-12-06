"""Cas (d) : chiffres simples pour le froid, la buée, la pression interne et la dilatation lentille / alu.
Lancer : .venv/bin/python simulations/thermique/froid.py
"""
import math


def p_sat(t):          # Pa, Magnus (Alduchov & Eskridge 1996), eau liquide
    return 610.94 * math.exp(17.625 * t / (t + 243.04))


def dew(t, rh):
    g = math.log(rh) + 17.625 * t / (t + 243.04)
    return 243.04 * g / (17.625 - g)


V_AIR = 3.0e-6         # m³ d'air dans la cavité [C approx. : section intérieure 75 mm² x 57 mm - carte, peigne, composants]
for t, rh in ((20, 0.5), (25, 0.7), (30, 0.8)):
    w = rh * p_sat(t) / (461.5 * (t + 273.15)) * V_AIR * 1e9      # µg
    print(f"air enfermé à {t} °C / {rh*100:.0f} % HR : point de rosée {dew(t, rh):.1f} °C, eau {w:.0f} µg "
          f"(film moyen {w*1e-9/1000/250e-6*1e6:.2f} µm sur 2,5 cm² de lentille)")
for t_seal, t_hot in ((20, 110), (20, 90), (-20, 110)):
    dp = (t_hot + 273.15) / (t_seal + 273.15) - 1
    print(f"scellé à {t_seal} °C, chauffé à {t_hot} °C : surpression {dp*100:.0f} kPa -> force sur la lentille "
          f"(56 x 4,4 mm) {dp*1e5*56e-3*4.4e-3:.1f} N")
a_pmma, a_al, L_half, t_glue = 70e-6, 23.6e-6, 28e-3, 0.05e-3
for t0, t1 in ((20, 110), (20, -20)):
    dl = (a_pmma - a_al) * abs(t1 - t0) * L_half
    print(f"lentille PMMA / alu de {t0} à {t1} °C : glissement en bout {dl*1e3:.3f} mm -> cisaillement du joint 0,05 mm "
          f"{dl/t_glue*100:.0f} % (joint 0,2 mm : {dl/0.2e-3*100:.0f} %)")
a_fr4 = 15e-6
print(f"carte FR4 / alu sur 51,5 mm, -20 -> 110 °C : {(a_al-a_fr4)*130*51.5:.3f} mm (repris par le pad)")
