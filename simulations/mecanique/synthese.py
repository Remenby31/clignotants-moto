"""Synthèse : combine les fréquences 3D (platine infiniment raide, out_fea3d.json) avec la souplesse des platines
(Dunkerley : 1/f² = 1/f_3D² + 1/f_platine²), et imprime le tableau du rapport.

Lancer après vibration.py et fea3d.py : .venv/bin/python simulations/mecanique/synthese.py
"""
import json
import numpy as np
from common import HERE, PLATE_CASES, X_COLLAR, WASHER_T, mass_props
from vibration import plate_ktheta

fea = json.loads((HERE / "out_fea3d.json").read_text())
M, cg, J, _ = mass_props(x_cut=X_COLLAR - WASHER_T)
print(f"{'platine':26s} " + " ".join(f"{k:>22s}" for k in fea))
for name, (E, t, w, L) in PLATE_CASES.items():
    kp = plate_ktheta(E, t, w, L) * 1e-3                       # N·m/rad
    x_n = X_COLLAR - WASHER_T - t
    J_O = (J[1, 1] + M * (cg[0] - x_n) ** 2) * 1e-9            # kg·m²
    f_p = np.sqrt(kp / J_O) / (2 * np.pi)
    row = []
    for k, r in fea.items():
        f3 = r["freqs"][0]
        row.append(f"{1 / np.sqrt(1 / f3**2 + 1 / f_p**2):8.0f} Hz (3D {f3:5.0f})")
    print(f"{name:26s} (lampe rigide sur platine {f_p:5.0f} Hz) " + " ".join(row))


def figure():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from common import FIG
    labels = {"capot_non_porteur": "capot au 7091 (non porteur), rondelle caoutchouc",
              "base": "capot collé rigide (époxy), rondelle caoutchouc",
              "rondelle_rigide": "capot collé rigide + rondelle rigide"}
    cols = {"capot_non_porteur": "#c0392b", "base": "#2471a3", "rondelle_rigide": "#1e8449"}
    plates = list(PLATE_CASES)
    fig, ax = plt.subplots(figsize=(10, 4.8))
    wbar = 0.26
    for j, k in enumerate(labels):
        f3 = fea[k]["freqs"][0]
        vals = []
        for name in plates:
            E, t, w, L = PLATE_CASES[name]
            kp = plate_ktheta(E, t, w, L) * 1e-3
            J_O = (J[1, 1] + M * (cg[0] - (X_COLLAR - WASHER_T - t)) ** 2) * 1e-9
            fp = np.sqrt(kp / J_O) / (2 * np.pi)
            vals.append(1 / np.sqrt(1 / f3**2 + 1 / fp**2))
        xs = np.arange(len(plates)) + (j - 1) * wbar
        ax.bar(xs, vals, wbar, color=cols[k], label=f"{labels[k]} (platine infinie : {f3:.0f} Hz)")
        for x, v in zip(xs, vals):
            ax.text(x, v + 15, f"{v:.0f}", ha="center", fontsize=7)
    ax.axhline(333, color="k", lw=1); ax.text(3.45, 340, "ordre 2 à 10 000 tr/min", fontsize=7, ha="right")
    ax.axhline(333 * 1.41, color="k", lw=1, ls="--"); ax.text(3.45, 480, "√2 × 333 = 470 Hz (cible)", fontsize=7, ha="right")
    ax.set_xticks(range(len(plates))); ax.set_xticklabels(plates, fontsize=8)
    ax.set_ylabel("1re fréquence propre (Hz)")
    ax.set_title("f1 de la lampe montée : éléments finis 3D (coque + tige + filet) combinés à la platine (Dunkerley)", fontsize=9)
    ax.legend(fontsize=7, loc="upper right"); ax.grid(alpha=0.3, axis="y"); ax.set_ylim(0, 1000)
    fig.tight_layout(); fig.savefig(FIG / "f1_synthese.png", dpi=140); plt.close(fig)


figure()
