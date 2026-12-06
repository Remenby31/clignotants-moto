"""Style des figures et métriques communes."""
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import params as P

BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN = "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"
CRIT = "#c62828"     # limites (rouge réservé aux seuils)
TXT2 = "#666666"

plt.rcParams.update({
    "figure.dpi": 110, "savefig.dpi": 130, "font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6, "axes.edgecolor": "#999999",
    "axes.labelcolor": "#191919", "xtick.color": TXT2, "ytick.color": TXT2, "lines.linewidth": 1.6,
    "legend.frameon": False, "legend.fontsize": 8,
})


def limit(ax, y, label, color=CRIT, ls="--"):
    ax.axhline(y, color=color, ls=ls, lw=1)
    ax.annotate(label, xy=(1, y), xycoords=("axes fraction", "data"), xytext=(-2, 2), textcoords="offset points",
                ha="right", va="bottom", fontsize=7.5, color=color)


def tvs_rating(t_eff, temp=25.0):
    """Puissance crête admissible du SMF33CA pour une impulsion exponentielle de constante τ = t_eff.
    E : loi de Wunsch-Bell (P ∝ t^-1/2) recalée sur 200 W en 10/1000 µs (τ = 1000 µs/ln2 = 1443 µs),
    déclassement linéaire 100 % à 25 °C → 0 % à 150 °C (allure usuelle des fiches TVS)."""
    tau_ref = 1000e-6 / math.log(2)
    p = P.TVS_PPK * math.sqrt(tau_ref / max(t_eff, 1e-9))
    return p * max(0.0, min(1.0, (150 - temp) / 125))


def tvs_metrics(t, v, i):
    p = np.abs(v * i)
    e = np.trapezoid(p, t)
    ppk = p.max()
    t_eff = e / ppk if ppk > 0 else 0.0
    return ppk, e, t_eff


def led_fraction(vled, vf_pair=4.34, vknee=0.88):
    """Fraction du courant LED nominal (même loi que la charge ngspice)."""
    return np.tanh(np.maximum(vled - vf_pair, 0) / (vknee / 2))


def v3v3(vled):
    return np.minimum(3.3, np.maximum(vled - 0.06, 0))


def dur_below(t, x, thr):
    """Durée totale où x < thr."""
    m = x < thr
    if not m.any():
        return 0.0
    dt = np.diff(t, append=t[-1])
    return float(dt[m].sum())


def injection(v_turn, vdd=P.VDD):
    """Courant injecté dans PA7 via R4 quand les diodes de protection conduisent (VDD+0,5 V / −0,5 V).
    Une partie du courant de R4 part dans R5 ; le reste entre dans la broche."""
    vc_hi, vc_lo = vdd + 0.5, -0.5
    pos = np.maximum((v_turn - vc_hi) / P.R4 - vc_hi / P.R5, 0)
    neg = np.minimum((v_turn - vc_lo) / P.R4 - vc_lo / P.R5, 0)
    return float(pos.max()), float(neg.min())
