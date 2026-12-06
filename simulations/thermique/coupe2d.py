"""Modèle B : coupe 2D (Y-Z) du bord de carte -> pad -> rail du capot / épaulement du corps.
Volumes finis sur grille non uniforme qui résout le cuivre (17,5-35 µm), le vernis (20 µm) et l'anodisation.
Sortie : conductance linéique G' (W/m·K) entre les plans de cuivre (à 1,2 mm du bord) et l'alu,
pour le bord haut (rail + épaulement + tranche) et le bord bas (rail + tranche), et pour des variantes.

Lancer : .venv/bin/python simulations/thermique/coupe2d.py
"""
from dataclasses import dataclass, replace
from pathlib import Path
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
import params as P

OUT = Path(__file__).parent / 'out'
OUT.mkdir(exist_ok=True)


@dataclass
class Edge:
    name: str
    rail_z0: float = 3.85e-3       # pad/rail de |Z| rail_z0 à 4,2
    cu_clear: float = 0.30e-3      # cuivre arrêté à cette distance du bord (règle KiCad du projet)
    mask_on_strip: bool = True     # vernis sous le pad
    ledge: bool = True             # épaulement avant |Z| 3,6..4,2 (bord haut seulement)
    r_ledge: float = 1 / 1500.0    # contact sec vernis / alu anodisé, m²K/W [E 1/3000 .. 1/500]
    k_pad: float = 3.0             # pad ≥ 3 W/m·K [D]
    r_pad_contact: float = 2e-5    # par face, pad mou [E]
    gap_k: float = P.K_AIR         # 0,1 mm entre tranche de carte et méplat alu
    edge_plating: bool = False     # tranche métallisée reliée aux plans (option JLC)


VARIANTS = [
    Edge('v2.1 (actuel)'),
    Edge('v2 (rail 0,9, sans épaulement)', rail_z0=3.3e-3, ledge=False),
    Edge('R1 : cuivre à 0,2 du bord + pas de vernis sous le pad', cu_clear=0.2e-3, mask_on_strip=False),
    Edge('R2 : R1 + rail 0,6 (|Z| 3,6..4,2)', cu_clear=0.2e-3, mask_on_strip=False, rail_z0=3.6e-3),
    Edge('R3 : R2 + graisse/gel sur l\'épaulement', cu_clear=0.2e-3, mask_on_strip=False, rail_z0=3.6e-3, r_ledge=1e-4),
    Edge('R4 : R3 + gel thermique dans le jeu de tranche 0,1', cu_clear=0.2e-3, mask_on_strip=False, rail_z0=3.6e-3,
         r_ledge=1e-4, gap_k=3.0),
    Edge('R6 : R1 + graisse épaulement + gel en tranche (rails 0,35 gardés)', cu_clear=0.2e-3, mask_on_strip=False,
         r_ledge=1e-4, gap_k=3.0),
    Edge('R5 : R4 + tranche métallisée', cu_clear=0.0, mask_on_strip=False, rail_z0=3.6e-3, r_ledge=1e-4, gap_k=3.0,
         edge_plating=True),
]


def _axis(breaks, h):
    """Arêtes de cellules : chaque intervalle [b_i, b_i+1] découpé en pas ≤ h."""
    e = [breaks[0]]
    for a, b in zip(breaks[:-1], breaks[1:]):
        n = max(1, int(np.ceil((b - a) / h - 1e-9)))
        e += list(np.linspace(a, b, n + 1)[1:])
    return np.array(e)


def solve(v: Edge, top=True, return_field=False):
    mm = 1e-3
    # couches de la carte (Y), de l'arrière (-1,0) vers l'avant (0,0)
    t_mask, t_o, t_i, t_pp = P.T_MASK, 35e-6, 17.5e-6, 0.2e-3
    t_core = 1.0e-3 - 2 * t_mask - 2 * t_o - 2 * t_i - 2 * t_pp
    yb = [-1.0 * mm]
    for t in (t_mask, t_o, t_pp, t_i, t_core, t_i, t_pp, t_o, t_mask):
        yb.append(yb[-1] + t)
    lay = ['mask', 'Bcu', 'pp', 'In2', 'core', 'In1', 'pp', 'Fcu', 'mask']
    y_pad0 = -1.0 * mm - P.PAD_T
    t_led = 0.05 * mm
    ybreaks = sorted(set([y_pad0 - 0.02 * mm, y_pad0, *yb, t_led, t_led + 0.02 * mm]))   # + 1 rangée d'alu de chaque côté
    ye = _axis(ybreaks, 0.01 * mm)
    z_in, z_edge, z_al = 3.0 * mm, 4.2 * mm, 4.3 * mm
    zc = z_edge - v.cu_clear
    zb = sorted(set([z_in, zc, v.rail_z0, 3.6 * mm, z_edge, z_al, z_al + 0.02 * mm]))
    ze = _axis(zb, 0.01 * mm)
    yc, zcn = 0.5 * (ye[1:] + ye[:-1]), 0.5 * (ze[1:] + ze[:-1])
    dy, dz = np.diff(ye), np.diff(ze)
    ny, nz = len(yc), len(zcn)
    Y, Z = np.meshgrid(yc, zcn, indexing='ij')
    ky = np.zeros((ny, nz)); kz = np.zeros((ny, nz))     # 0 = hors domaine (adiabatique)
    dirichlet = np.full((ny, nz), np.nan)
    tag = np.full((ny, nz), '', dtype=object)

    def put(mask, kyy, kzz, name):
        ky[mask] = kyy; kz[mask] = kzz; tag[mask] = name

    inboard = (Y > -1.0 * mm) & (Y < 0) & (Z < z_edge)
    for (y0, y1), name in zip(zip(yb[:-1], yb[1:]), lay):
        m = inboard & (Y > y0) & (Y < y1)
        if name in ('pp', 'core'):
            put(m, P.K_FR4_Z, P.K_FR4_XY, 'fr4')
        elif name == 'mask':
            put(m, P.K_MASK, P.K_MASK, 'mask')
            if not v.mask_on_strip and y0 < -0.9 * mm:
                put(m & (Z > v.rail_z0), 1.0, 1.0, 'mask')        # pad directement sur le cuivre / FR4
        else:
            cu = m & (Z <= zc)
            put(m & (Z > zc), P.K_FR4_Z, P.K_FR4_XY, 'fr4')
            put(cu, P.K_CU * 0.9, P.K_CU * 0.9, 'cu')
    if v.edge_plating:   # tranche métallisée 25 µm : on remplace la dernière colonne de la carte par du cuivre
        last = inboard & (Z > z_edge - 0.03 * mm)
        put(last, P.K_CU, P.K_CU, 'cu')
    # pad entre carte et rail (Y -1,3..-1,0), |Z| rail_z0..4,2 ; anodisation + contacts repliés dans k_eff
    r_pad = P.PAD_T / v.k_pad + P.T_ANOD / P.K_ANOD + 2 * v.r_pad_contact
    k_pad_eff = P.PAD_T / r_pad
    put((Y > y_pad0) & (Y < -1.0 * mm) & (Z > v.rail_z0) & (Z < z_edge), k_pad_eff, k_pad_eff, 'pad')
    # jeu d'air (ou de gel) entre la tranche et le méplat alu (Z 4,2..4,3), sur l'épaisseur de carte + pad
    put((Y > y_pad0) & (Y < 0) & (Z > z_edge) & (Z < z_al), v.gap_k, v.gap_k, 'gap')
    # épaulement (bord haut) : couche de contact Y 0..0,05 en |Z| 3,6..4,2
    if top and v.ledge:
        k_l = t_led / (v.r_ledge + P.T_ANOD / P.K_ANOD)
        put((Y > 0) & (Y < t_led) & (Z > 3.6 * mm) & (Z < z_al), k_l, k_l, 'ledge')
        put((Y > 0) & (Y < t_led) & (Z > z_edge) & (Z < z_al), 0.0, 0.0, '')   # coin : déjà dans l'alu
    # conditions de Dirichlet
    dirichlet[(Z > z_al)] = 0.0                                  # méplat alu
    dirichlet[(Y < y_pad0) & (Z > v.rail_z0)] = 0.0              # rail
    if top and v.ledge:
        dirichlet[(Y > t_led) & (Z > 3.6 * mm)] = 0.0            # épaulement
    cu_in = (tag == 'cu') & (Z < z_in + 0.02 * mm)
    dirichlet[cu_in] = 1.0                                        # plans de cuivre loin du bord
    active = (ky > 0) | ~np.isnan(dirichlet)
    kyd = np.where(np.isnan(dirichlet), ky, 1e4); kzd = np.where(np.isnan(dirichlet), kz, 1e4)

    idx = -np.ones((ny, nz), int); idx[active] = np.arange(active.sum())
    rows, cols, vals = [], [], []
    b = np.zeros(active.sum())
    diag = np.zeros(active.sum())
    links = []

    def link(i0, j0, i1, j1, g):
        a, c = idx[i0, j0], idx[i1, j1]
        links.append((a, c, g))

    for i in range(ny):
        for j in range(nz):
            if not active[i, j]:
                continue
            if i + 1 < ny and active[i + 1, j] and (kyd[i, j] > 0 and kyd[i + 1, j] > 0):
                r = 0.5 * dy[i] / kyd[i, j] + 0.5 * dy[i + 1] / kyd[i + 1, j]
                link(i, j, i + 1, j, dz[j] / r)
            if j + 1 < nz and active[i, j + 1] and (kzd[i, j] > 0 and kzd[i, j + 1] > 0):
                r = 0.5 * dz[j] / kzd[i, j] + 0.5 * dz[j + 1] / kzd[i, j + 1]
                link(i, j, i, j + 1, dy[i] / r)
    a_, c_, g_ = map(np.array, zip(*links))
    n = active.sum()
    G = sp.coo_matrix((np.r_[-g_, -g_], (np.r_[a_, c_], np.r_[c_, a_])), shape=(n, n)).tocsr()
    G = G + sp.diags(np.asarray(-G.sum(axis=1)).ravel())
    dval = dirichlet[active]
    fixed = ~np.isnan(dval)
    free = ~fixed
    T = np.zeros(n); T[fixed] = dval[fixed]
    Aff = G[free][:, free]; Afx = G[free][:, fixed]
    T[free] = spla.spsolve(Aff.tocsc(), -Afx @ T[fixed])
    q = G @ T                                     # flux net sortant de chaque nœud (W/m)
    src = fixed & (dval == 1.0)
    Gp = q[src].sum()                             # W/m pour ΔT = 1 K
    # répartition des sorties
    Tfull = np.full((ny, nz), np.nan); Tfull[active] = T
    sinks = {}
    sink_mask = fixed & (dval == 0.0)
    ys, zs = Y[active], Z[active]
    for name, m in (('rail', ys < y_pad0 + 1e-9), ('épaulement', ys > t_led - 1e-9), ):
        sinks[name] = -q[sink_mask & m].sum()
    sinks['tranche'] = -q[sink_mask].sum() - sum(sinks.values())
    res = dict(Gp=Gp, sinks=sinks)
    if return_field:
        res.update(Y=Y, Z=Z, T=Tfull, tag=tag)
    return res


def all_variants(verbose=True):
    rows = []
    for v in VARIANTS:
        t, bt = solve(v, top=True), solve(v, top=False)
        G_tot = (t['Gp'] + bt['Gp']) * P.L_CONTACT
        rows.append(dict(name=v.name, top=t, bot=bt, G=G_tot, R=1 / G_tot))
        if verbose:
            s = t['sinks']
            print(f"{v.name:58s} G' haut {t['Gp']:.2f} (rail {s['rail']:.2f} / épaul. {s['épaulement']:.2f} / tranche {s['tranche']:.2f})"
                  f"  bas {bt['Gp']:.2f} W/m·K  -> carte→alu {G_tot:.3f} W/K = {1/G_tot:.1f} K/W")
    return rows


if __name__ == '__main__':
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    rows = all_variants()
    # sensibilité au contact sec de l'épaulement (v2.1)
    for r in (1 / 3000, 1 / 1500, 1 / 500):
        v = replace(VARIANTS[0], r_ledge=r)
        g = (solve(v, True)['Gp'] + solve(v, False)['Gp']) * P.L_CONTACT
        print(f"  v2.1, contact sec épaulement h = {1/r:.0f} W/m²K -> {1/g:.1f} K/W")
    # figure : champ de température dans la coupe, v2.1 et R4
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2), constrained_layout=True)
    for ax, v in zip(axs, (VARIANTS[0], VARIANTS[5])):
        f = solve(v, top=True, return_field=True)
        im = ax.pcolormesh(f['Z'] * 1e3, f['Y'] * 1e3, f['T'], cmap='inferno', shading='auto', vmin=0, vmax=1)
        ax.set_xlabel('Z (mm) → bord haut de la carte (4,2)'); ax.set_ylabel('Y (mm) ← arrière | avant →')
        ax.set_title(f"{v.name}\nG' haut = {f['Gp']:.2f} W/m·K", fontsize=9)
        ax.axvline(4.2, color='w', lw=0.5, ls=':'); ax.axhline(-1.0, color='w', lw=0.5, ls=':'); ax.axhline(0, color='w', lw=0.5, ls=':')
        ax.set_xlim(3.0, 4.32); ax.set_ylim(-1.32, 0.06)
    fig.colorbar(im, ax=axs, label='température réduite (1 = plans de cuivre, 0 = alu)')
    fig.savefig(OUT / 'coupe_bord_carte.png', dpi=140)
    print('figure', OUT / 'coupe_bord_carte.png')
