"""2. Statique et abus : serrage de l'écrou M8, arrachement du filet dans la bague 6061, Loctite 638,
effort latéral de 50 N au bout, choc. Formules analytiques (sources dans rapport.md).

Lancer : .venv/bin/python simulations/mecanique/statique.py -> out_statique.json, fig/marges_statique.png
"""
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from common import MAT, FIG, HERE, STEM_Z_ROOT, STEM_A_ROOT, M8_D3, STEM_ID, M8_P, X_TIP

al, st = MAT["al6061"], MAT["a2"]
D = 8.0
X_NUT = -8.5            # face de l'écrou (platine 4 mm + rondelle 1,5)


def section_props(mask_fn, h=0.01):
    y, z = np.meshgrid(np.arange(-7, 7, h), np.arange(-6, 6, h), indexing="ij")
    m = mask_fn(y, z)
    yc, zc = y[m].mean(), z[m].mean()
    Iy = ((y[m] - yc) ** 2).sum() * h * h       # flexion selon Y
    Iz = ((z[m] - zc) ** 2).sum() * h * h       # flexion selon Z
    return dict(A=m.sum() * h * h, W_Y=Iy / np.abs(y[m] - yc).max(), W_Z=Iz / np.abs(z[m] - zc).max())


def stad(y, z, R):
    yy = np.clip(y, -1, 1)
    return (y - yy) ** 2 + z ** 2 <= R * R


def strip_area_internal(Le, ds_min=7.760, En_max=7.348, P=M8_P):
    """Aire de cisaillement du filet intérieur (FED-STD-H28 / Machinery's Handbook) pour une longueur Le."""
    n = 1 / P
    return np.pi * n * Le * ds_min * (1 / (2 * n) + 0.57735 * (ds_min - En_max))


def main():
    r = {}
    # ---------------- 1. serrage -> précharge (T = K·F·d)
    Ks = dict(lubrifié=0.15, nominal=0.20, inox_sec=0.30)
    torques = [2.0, 4.0, 8.0]          # 4 = NOTES.md ; 8 = Kellermann (écrou autobloquant M8, trou Ø8,5)
    r["precharge_N"] = {f"{T} N·m": {k: T * 1e3 / (K * D) for k, K in Ks.items()} for T in torques}

    # ---------------- 2. arrachement du filet de la bague 6061-T6
    Le_full = 3.0 - 0.5 * M8_P                     # 3 mm moins ~1/2 pas d'entrée (chanfrein du taraudage)
    Le_part = 1.1 * 0.58                           # x 0..1,1 : filet sur 58 % du tour (moitié corps, Y > -1)
    A_lo = strip_area_internal(Le_full)
    A_hi = strip_area_internal(3.0 + Le_part)
    r["arrachement"] = dict(A_cis_mm2=[A_lo, A_hi], F_arrachement_N=[A_lo * al["tau_u"], A_hi * al["tau_u"]],
                            A_par_mm=strip_area_internal(1.0))
    # tige creuse : traction au fond de filet (As - alésage)
    r["tige_traction"] = dict(A_mm2=STEM_A_ROOT, F_Rp_A2_70=STEM_A_ROOT * st["Rp70"], F_Rp_A2_50=STEM_A_ROOT * st["Rp50"])

    # ---------------- 3. bague : pression radiale des filets (60°) -> contrainte circonférentielle (tube épais)
    def hoop(F, ro, ri=4.0, L=3.0):
        Fr = F * np.tan(np.radians(30))           # sans frottement : borne haute
        p = Fr / (np.pi * 7.19 * L)
        return p * (ro**2 + ri**2) / (ro**2 - ri**2)
    r["bague_circonf"] = {f"F={F:.0f} N": dict(paroi_1_5=hoop(F, 5.5), gorge_1_2=hoop(F, 5.2))
                          for F in (2500, 5000)}

    # ---------------- 4. Loctite 638 : couple que la liaison tige/bague supporte
    tau638 = dict(acier=29.0, inox=28.0, alu=17.0)          # MPa, ISO 10123, TDS Henkel 2024
    A_thread = np.pi * 7.19 * 3.0 * 1.15 + np.pi * 7.19 * 1.1 * 0.58 * 1.15   # surface des flancs (~1/cos 30°)
    A_groove = np.pi * 8.0 * 1.2 * 0.42                    # gorge Ø8,1 du capot côté Y < -1 (42 % du tour)
    T638 = tau638["alu"] * (A_thread * 3.6 + A_groove * 4.0) / 1e3          # N·m
    r["loctite638"] = dict(A_flancs_mm2=A_thread, A_gorge_mm2=A_groove, T_cap_Nm=T638,
                           T_cap_anodise_sans_activateur_Nm=0.5 * T638,
                           couple_transmis_par_ecrou_Nm={f"{T} N·m": 0.45 * T for T in torques})

    # ---------------- 5. 50 N au bout de la lampe
    F = 50.0
    M_nut = F * (X_TIP - X_NUT)            # N·mm, pied de tige (rondelle caoutchouc : tout passe par la tige)
    M_collar = F * (X_TIP - (-0.9))        # milieu de l'engagement
    M_groove = F * (X_TIP - 0.0)
    sig_stem = M_nut / STEM_Z_ROOT
    collar = section_props(lambda y, z: stad(y, z, 5.5) & (y**2 + z**2 > 16))
    groove = section_props(lambda y, z: stad(y, z, 5.2) & (y**2 + z**2 > 16))
    # pression de contact filet (goupille rigide, répartition linéaire) p = 6M/(d L²), sur flancs ~0,6 d L
    p_thr = {f"L={L}": 6 * M_collar / (D * L**2) / 0.6 for L in (3.0, 4.1)}
    r["charge_50N"] = dict(M_pied_tige_Nmm=M_nut, sigma_tige=sig_stem,
                           SF_tige_A2_70=st["Rp70"] / sig_stem, SF_tige_A2_50=st["Rp50"] / sig_stem,
                           sigma_bague_nom=M_collar / min(collar["W_Y"], collar["W_Z"]),
                           sigma_gorge_nom=M_groove / min(groove["W_Y"], groove["W_Z"]),
                           sigma_gorge_loc_Kt2_2=2.2 * M_groove / min(groove["W_Y"], groove["W_Z"]),
                           W_bague=collar, W_gorge=groove, pression_flancs=p_thr,
                           platine={"alu 4 mm": M_nut / (20 * 16 / 6), "PETG 5 mm": M_nut / (20 * 25 / 6)})
    # décollement de la face de la bague (rondelle rigide) : M_sep ≈ F_p (Do² + Di²)/(8 Do)
    Do, Di = 11.0, 8.2
    r["decollement_face_Nm"] = {f"Fp={Fp}": Fp * (Do**2 + Di**2) / (8 * Do) / 1e3 for Fp in (500, 1000, 2500)}

    # ---------------- 6. choc : effort au bout qui plie la tige (plastification complète)
    Zp = (M8_D3**3 - STEM_ID**3) / 6
    for cls in ("70", "50"):
        Mp = st[f"Rp{cls}"] * Zp
        r[f"choc_A2_{cls}"] = dict(Mp_Nm=Mp / 1e3, F_bout_N=Mp / (X_TIP - X_NUT),
                                   sigma_gorge_quand_tige_plie=Mp / (X_TIP - X_NUT) * (X_TIP - 0)
                                   / min(groove["W_Y"], groove["W_Z"]),
                                   effort_filet_par_basculement_N=Mp / 5.5 + 2500)
    # chute de la lampe seule (16,6 g avec tige) d'1 m sur le dôme : poinçonnement plastique de l'alu
    E_j = 0.0166 * 9.81 * 1.0
    V = E_j * 1e3 / (3 * al["Rp"])       # mm³ refoulés (pression moyenne ≈ 3 Rp)
    delta = np.sqrt(V / (np.pi * 5.5))
    r["chute_1m"] = dict(energie_J=E_j, volume_refoule_mm3=V, profondeur_marque_mm=delta,
                         diametre_marque_mm=2 * np.sqrt(2 * 5.5 * delta))

    # ---------------- figure des marges
    rows = [
        ("Arrachement filet bague / précharge 4 N·m (K 0,2)", r["arrachement"]["F_arrachement_N"][0] / 2500),
        ("Arrachement filet bague / précharge 8 N·m (K 0,2)", r["arrachement"]["F_arrachement_N"][0] / 5000),
        ("Traction tige A2-70 / précharge 8 N·m", r["tige_traction"]["F_Rp_A2_70"] / 5000),
        ("Bague circonf. (paroi 1,2) Rp / σ à 4 N·m", al["Rp"] / r["bague_circonf"]["F=2500 N"]["gorge_1_2"]),
        ("Loctite 638 (anodisé, sans activateur) / couple écrou 4 N·m", r["loctite638"]["T_cap_anodise_sans_activateur_Nm"] / (0.45 * 4)),
        ("Loctite 638 (avec activateur) / couple écrou 8 N·m", T638 / (0.45 * 8)),
        ("50 N : tige A2-70 Rp / σ", r["charge_50N"]["SF_tige_A2_70"]),
        ("50 N : tige A2-50 Rp / σ", r["charge_50N"]["SF_tige_A2_50"]),
        ("50 N : gorge bague Rp / σ local (Kt 2,2)", al["Rp"] / r["charge_50N"]["sigma_gorge_loc_Kt2_2"]),
        ("50 N : platine PETG 5 mm (σy ≈ 50) / σ", 50 / r["charge_50N"]["platine"]["PETG 5 mm"]),
    ]
    fig, ax = plt.subplots(figsize=(10, 5))
    names, vals = zip(*rows)
    cols = ["#c0392b" if v < 1.5 else "#e67e22" if v < 2.5 else "#27ae60" for v in vals]
    ax.barh(range(len(vals)), vals, color=cols)
    for i, v in enumerate(vals):
        ax.text(v + 0.05, i, f"{v:.1f}", va="center", fontsize=8)
    ax.set_yticks(range(len(vals))); ax.set_yticklabels(names, fontsize=8); ax.invert_yaxis()
    ax.axvline(1, color="k", lw=1); ax.axvline(2, color="k", lw=0.8, ls="--")
    ax.set_xlabel("coefficient de sécurité (résistance / sollicitation)")
    ax.set_title("Statique et abus : marges (rouge < 1,5 ; orange < 2,5)", fontsize=10)
    fig.tight_layout(); fig.savefig(FIG / "marges_statique.png", dpi=140); plt.close(fig)
    r["marges"] = dict(rows)
    (HERE / "out_statique.json").write_text(json.dumps(r, indent=1, ensure_ascii=False, default=float))
    return r


if __name__ == "__main__":
    print(json.dumps(main(), indent=1, ensure_ascii=False, default=lambda x: round(float(x), 2)))
