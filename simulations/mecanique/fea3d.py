"""1-bis. Éléments finis 3D (scikit-fem, hexaèdres voxels de 0,4 mm) de la lampe sur sa tige.

Géométrie : STL v2.1 (cad_snapshot) voxelisés : corps + capot (alu), tige creuse (inox), couche « filet » (anneau
r 3,2..4,2 sur l'engagement x -3..1,2, module réduit pour représenter la souplesse des filets, voir vibration.py).
Masse non structurelle (lentille, peigne, carte, composants, colle, fils) étalée sur l'alu tranche par tranche.

Variantes :
  capot  : 'colle_rigide' (capot solidaire du corps) / 'non_porteur' (capot = masse seule : cordon silicone mou)
  serrage: 'caoutchouc' (tige encastrée à la face de l'écrou, x = -8,5 ; platine 4 mm + rondelle 1,5)
           'rigide'     (en plus, face de la bague plaquée sur Ø 8,2..11 : rondelle rigide)
  filet  : beta = 0,5 (E couche = beta·E_alu·t/d) ou 'parfait' (alu)
Sorties : fréquences propres (platine infiniment raide : on combine ensuite avec la platine par Dunkerley),
contraintes sous 50 N au bout (cas statique), fig/fea_modes.png, fig/fea_50N.png, out_fea3d.json.

Lancer : .venv/bin/python simulations/mecanique/fea3d.py [base capot_non_porteur rondelle_rigide]
(~3-5 min CPU par variante ; résultats fusionnés dans out_fea3d.json)
"""
import json
import time
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from common import MAT, SNAP, FIG, HERE, mass_props

H = 0.4
X_NUT = -8.5            # face d'appui de l'écrou (platine 4 mm + rondelle 1,5)
TIP_LOAD = 50.0         # N


def grid():
    xb = np.arange(-9.3, 60.4 + 1e-9, H)      # bord à -3,0 et -8,5 ... (-9,3 + k·0,4)
    yb = np.arange(-6.6, 6.6 + 1e-9, H)       # bord à Y = -1 (joint capot)
    zb = np.arange(-5.8, 5.8 + 1e-9, H)
    return xb, yb, zb


def voxelize():
    xb, yb, zb = grid()
    xc, yc, zc = (xb[:-1] + xb[1:]) / 2, (yb[:-1] + yb[1:]) / 2, (zb[:-1] + zb[1:]) / 2
    X, Y, Z = np.meshgrid(xc, yc, zc, indexing="ij")
    P = np.c_[X.ravel(), Y.ravel(), Z.ravel()]
    lab = np.zeros(len(P), int)                 # 0 vide, 1 corps, 2 capot, 3 tige
    for code, n in ((1, "body"), (2, "cover"), (3, "stem")):
        m = trimesh.load(SNAP / f"{n}.stl")
        inside = m.contains(P)
        lab[(lab == 0) & inside] = code
    lab = lab.reshape(X.shape)
    return (xb, yb, zb), (X, Y, Z), lab


def hexmesh(occ):
    """Nœuds et connectivité (ordre skfem MeshHex : 000 010 100 001 110 011 101 111)."""
    nx, ny, nz = occ.shape
    I, J, K = np.nonzero(occ)
    off = np.array([[0, 0, 0], [0, 1, 0], [1, 0, 0], [0, 0, 1], [1, 1, 0], [0, 1, 1], [1, 0, 1], [1, 1, 1]])
    corners = np.stack([(I + o[0]) * (ny + 1) * (nz + 1) + (J + o[1]) * (nz + 1) + (K + o[2]) for o in off], 1)
    uniq, inv = np.unique(corners, return_inverse=True)
    t = inv.reshape(corners.shape)
    ci = uniq // ((ny + 1) * (nz + 1)); cj = (uniq // (nz + 1)) % (ny + 1); ck = uniq % (nz + 1)
    return np.c_[ci, cj, ck], t, (I, J, K)


def hex_ke(E, nu, h):
    """Matrice de rigidité 24x24 d'un cube de côté h (intégration 2x2x2), ordre des nœuds 'off' ci-dessus."""
    off = np.array([[0, 0, 0], [0, 1, 0], [1, 0, 0], [0, 0, 1], [1, 1, 0], [0, 1, 1], [1, 0, 1], [1, 1, 1]], float)
    s = 2 * off - 1                                      # coordonnées de référence ±1
    lam = E * nu / ((1 + nu) * (1 - 2 * nu)); mu = E / (2 * (1 + nu))
    D = np.zeros((6, 6)); D[:3, :3] = lam; D[np.arange(3), np.arange(3)] += 2 * mu; D[3:, 3:] = np.eye(3) * mu
    g = 1 / np.sqrt(3)
    Ke = np.zeros((24, 24))
    for a in (-g, g):
        for b in (-g, g):
            for c in (-g, g):
                xi = np.array([a, b, c])
                dN = np.zeros((8, 3))
                for n in range(8):
                    f = 1 + s[n] * xi
                    dN[n, 0] = s[n, 0] * f[1] * f[2] / 8
                    dN[n, 1] = s[n, 1] * f[0] * f[2] / 8
                    dN[n, 2] = s[n, 2] * f[0] * f[1] / 8
                dN *= 2 / h                                  # d/dx = (2/h) d/dxi
                B = np.zeros((6, 24))
                for n in range(8):
                    B[0, 3 * n] = dN[n, 0]; B[1, 3 * n + 1] = dN[n, 1]; B[2, 3 * n + 2] = dN[n, 2]
                    B[3, 3 * n] = dN[n, 1]; B[3, 3 * n + 1] = dN[n, 0]
                    B[4, 3 * n + 1] = dN[n, 2]; B[4, 3 * n + 2] = dN[n, 1]
                    B[5, 3 * n] = dN[n, 2]; B[5, 3 * n + 2] = dN[n, 0]
                Ke += B.T @ D @ B * (h / 2) ** 3
    return Ke, D


def B_center(h):
    off = np.array([[0, 0, 0], [0, 1, 0], [1, 0, 0], [0, 0, 1], [1, 1, 0], [0, 1, 1], [1, 0, 1], [1, 1, 1]], float)
    s = 2 * off - 1
    dN = s / 8 * (2 / h)
    B = np.zeros((6, 24))
    for n in range(8):
        B[0, 3 * n] = dN[n, 0]; B[1, 3 * n + 1] = dN[n, 1]; B[2, 3 * n + 2] = dN[n, 2]
        B[3, 3 * n] = dN[n, 1]; B[3, 3 * n + 1] = dN[n, 0]
        B[4, 3 * n + 1] = dN[n, 2]; B[4, 3 * n + 2] = dN[n, 1]
        B[5, 3 * n] = dN[n, 2]; B[5, 3 * n + 2] = dN[n, 0]
    return B


def assemble(t, mats, rho_el):
    """K et M (masses concentrées) ; mats = liste (E, nu) par élément, regroupés par matériau."""
    ndof = 3 * (t.max() + 1)
    dofs = (3 * t[:, :, None] + np.arange(3)).reshape(len(t), 24)
    rows, cols, vals = [], [], []
    for (E, nu), idx in mats:
        Ke, _ = hex_ke(E, nu, H)
        d = dofs[idx]
        rows.append(np.repeat(d, 24, axis=1).ravel()); cols.append(np.tile(d, (1, 24)).ravel())
        vals.append(np.broadcast_to(Ke.ravel(), (len(idx), 576)).ravel())
    K = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(ndof, ndof))
    m_node = np.zeros(t.max() + 1)
    np.add.at(m_node, t.ravel(), np.repeat(rho_el * H**3 / 8, 8))
    M = sp.diags(np.repeat(m_node, 3))
    return K, M, dofs


def run(variant_cover="colle_rigide", clamp="caoutchouc", thread_beta=0.5, static=True):
    (xb, yb, zb), (X, Y, Z), lab = VOX
    lab = lab.copy()
    if variant_cover == "non_porteur":
        cover_vox = lab == 2
        lab[cover_vox] = 0
    # tige : seulement à partir de x = -9,3 (le reste est derrière l'écrou)
    occ = lab > 0
    nodes_ijk, t, (I, J, K_) = hexmesh(occ)
    p = np.c_[xb[nodes_ijk[:, 0]], yb[nodes_ijk[:, 1]], zb[nodes_ijk[:, 2]]]
    el_lab = lab[I, J, K_]
    xc, yc, zc = X[I, J, K_], Y[I, J, K_], Z[I, J, K_]
    r = np.hypot(yc, zc)
    thread = (xc > -3.0) & (xc < 1.2) & (r > 3.2) & (r < 4.2) & (el_lab != 2)
    al = MAT["al6061"]; st = MAT["a2"]
    E_thr = al["E"] if thread_beta is None else thread_beta * al["E"] * H / 8.0
    E_el = np.where(el_lab == 3, st["E"], al["E"]).astype(float)
    E_el[thread] = E_thr
    nu_el = np.where(el_lab == 3, st["nu"], al["nu"])
    # unités : N, mm, t (tonne)
    rho_el = np.where(el_lab == 3, st["rho"], al["rho"]).astype(float) * 1e-6     # g/mm3 -> t/mm3 (1 g = 1e-6 t)
    # masse non structurelle étalée par tranche de 1 mm sur l'alu (corps + capot)
    Mtot, cg, J, items = mass_props(x_cut=-4.5)
    ns = [(n, m, c) for n, m, c, _ in items if n not in ("body", "cover", "stem")]
    if variant_cover == "non_porteur":
        ns += [(n, m, c) for n, m, c, _ in items if n == "cover"]
    ns_mass = np.zeros(70)
    bins = np.arange(-5, 65)
    xs_dist = {"lens": (4.05, 60), "comb": (2.35, 54.5), "pad": (3, 54.5), "carte FR4": (3, 54.5), "LED (18)": (3.25, 54.25),
               "composants arrière + soudure": (3, 54.5), "colle 7091": (0, 60), "fils internes": (-3, 5), "cover": (0, 60)}
    for n, m, c in ns:
        a, b = xs_dist[n]
        w = np.clip(np.minimum(bins + 1, b) - np.maximum(bins, a), 0, None)
        ns_mass += m * w / w.sum()
    al_el = (el_lab != 3)
    for k, xbin in enumerate(bins):
        sel = al_el & (xc >= xbin) & (xc < xbin + 1)
        if sel.any() and ns_mass[k] > 0:
            vol = sel.sum() * H**3
            rho_el[sel] += ns_mass[k] / vol * 1e-6
    groups = {}
    for i, key in enumerate(zip(E_el, nu_el)):
        groups.setdefault(key, []).append(i)
    mats = [(k, np.array(v)) for k, v in groups.items()]
    t0 = time.time()
    Kg, Mg, dofs = assemble(t, mats, rho_el)
    # conditions aux limites
    node_is_stem = np.zeros(len(p), bool); node_is_stem[t[el_lab == 3].ravel()] = True
    fixed_nodes = node_is_stem & (p[:, 0] <= X_NUT + 1e-6)
    if clamp == "rigide":
        node_body = np.zeros(len(p), bool); node_body[t[el_lab == 1].ravel()] = True
        rn = np.hypot(p[:, 1], p[:, 2])
        x_face = p[node_body, 0].min()          # face de la bague (grille : -2,9)
        fixed_nodes |= node_body & (np.abs(p[:, 0] - x_face) < 1e-6) & (rn >= 4.1) & (rn <= 5.5)
        res_face = int((node_body & (np.abs(p[:, 0] - x_face) < 1e-6) & (rn >= 4.1) & (rn <= 5.5)).sum())
    fixed = (3 * np.nonzero(fixed_nodes)[0][:, None] + np.arange(3)).ravel()
    free = np.setdiff1d(np.arange(Kg.shape[0]), fixed)
    Kf = Kg[free][:, free].tocsc(); Mf = Mg.tocsr()[free][:, free]
    nd = len(free)
    # solveur : multigrille algébrique (pyamg) + LOBPCG (SuperLU est trop lent en 3D à ~180 000 ddl)
    import pyamg
    pf = p[free // 3]
    comp = free % 3
    Bn = np.zeros((nd, 6))
    for c in range(3):
        Bn[comp == c, c] = 1.0
    x_, y_, z_ = pf[:, 0], pf[:, 1], pf[:, 2]
    Bn[comp == 0, 3] = -y_[comp == 0]; Bn[comp == 1, 3] = x_[comp == 1]
    Bn[comp == 1, 4] = -z_[comp == 1]; Bn[comp == 2, 4] = y_[comp == 2]
    Bn[comp == 0, 5] = z_[comp == 0]; Bn[comp == 2, 5] = -x_[comp == 2]
    ml = pyamg.smoothed_aggregation_solver(Kf.tocsr(), B=Bn, max_coarse=2000)
    rng = np.random.default_rng(0)
    X0 = rng.standard_normal((nd, 8))
    w2, V = spla.lobpcg(Kf.tocsr(), X0, B=Mf, M=ml.aspreconditioner(), largest=False, tol=1e-4, maxiter=300)
    o = np.argsort(w2)[:6]; w2, V = w2[o], V[:, o]
    f = np.sqrt(np.abs(w2)) / (2 * np.pi)
    mass_g = Mg.diagonal().sum() / 3 * 1e6
    res = dict(n_noeuds_face_bloques=res_face if clamp == "rigide" else 0, variant_cover=variant_cover, clamp=clamp, thread_beta=thread_beta, ndof=int(nd), n_el=int(len(t)),
               mass_model_g=mass_g, freqs=f.tolist(), t_solve_s=time.time() - t0)
    # effective mass along Y and Z of each mode (to identify directions)
    U = np.zeros((Kg.shape[0], 6)); U[free] = V
    md = []
    for k in range(6):
        u = U[:, k].reshape(-1, 3)
        amp = np.abs(u).max(0)
        tip = p[:, 0] > 58
        md.append(dict(f=f[k], dir="XYZ"[int(np.argmax(np.abs(u[tip]).mean(0)))]))
    res["modes"] = md
    if static:
        out = {}
        for d, lab_d in ((1, "Y (avant-arrière)"), (2, "Z (vertical)")):
            F = np.zeros(Kg.shape[0])
            tipn = np.nonzero((p[:, 0] >= 58.0) & ~fixed_nodes)[0]
            F[3 * tipn + d] = -TIP_LOAD / len(tipn)
            u = np.zeros(Kg.shape[0]); u[free] = ml.solve(F[free], tol=1e-7, accel="cg", maxiter=1000)
            # contraintes au centre des éléments
            Bc = B_center(H)
            ue = u[dofs]                                   # (nel, 24)
            eps = ue @ Bc.T                                 # (nel, 6)
            lam = E_el * nu_el / ((1 + nu_el) * (1 - 2 * nu_el)); mu = E_el / (2 * (1 + nu_el))
            tr = eps[:, :3].sum(1)
            sig = np.zeros_like(eps)
            sig[:, :3] = lam[:, None] * tr[:, None] + 2 * mu[:, None] * eps[:, :3]
            sig[:, 3:] = mu[:, None] * eps[:, 3:]
            vm = np.sqrt(0.5 * ((sig[:, 0] - sig[:, 1])**2 + (sig[:, 1] - sig[:, 2])**2 + (sig[:, 2] - sig[:, 0])**2)
                         + 3 * (sig[:, 3:]**2).sum(1))
            def q(mask, pc=99.0):
                return float(np.percentile(vm[mask], pc)) if mask.any() else float("nan")
            zones = {
                "tige entre écrou et bague (x -8,5..-3)": (el_lab == 3) & (xc < -3) & ~thread,
                "bague alu x -3..0 (paroi filetée)": (el_lab == 1) & (xc > -3) & (xc < 0) & ~thread,
                "col x 0..1,2 (bague -> coque, gorge)": (el_lab == 1) & (xc > 0) & (xc < 1.2) & ~thread,
                "corps x 1,2..6 (départ coque)": (el_lab == 1) & (xc > 1.2) & (xc < 6),
                "corps x 6..40": (el_lab == 1) & (xc > 6) & (xc < 40),
                "capot x 0..10": (el_lab == 2) & (xc > 0) & (xc < 10),
                "couche filet (contrainte de contact équiv.)": thread,
            }
            out[lab_d] = dict(tip_defl_mm=float(np.abs(u.reshape(-1, 3)[p[:, 0] > 59, d]).mean()),
                              zones_vm_p99={k: q(m) for k, m in zones.items()},
                              zones_vm_max={k: float(vm[m].max()) if m.any() else float("nan") for k, m in zones.items()})
            if variant_cover == "colle_rigide":
                # contrainte normale (σ_yy) et cisaillement dans la 1re couche du capot contre le joint Y = -1
                joint = (el_lab == 2) & (np.abs(yc - (-1.2)) < 1e-6)
                out[lab_d]["joint_capot"] = dict(sigma_yy_max=float(np.abs(sig[joint, 1]).max()),
                                                 tau_max=float(np.abs(sig[joint][:, [3, 4]]).max()),
                                                 area_mm2=float(joint.sum() * H * H))
            if d == 1:
                res["_vm_plot"] = (xc, yc, zc, vm, el_lab)
        res["static_50N"] = out
    return res


VARIANTS = {
    "base": ("colle_rigide", "caoutchouc", 0.5, True),
    "capot_non_porteur": ("non_porteur", "caoutchouc", 0.5, True),
    "rondelle_rigide": ("colle_rigide", "rigide", 0.5, False),
}


def main(names):
    global VOX
    import sys
    t0 = time.time()
    VOX = voxelize()
    lab = VOX[2]
    vols = {n: float((lab == c).sum() * H**3) for c, n in ((1, "body"), (2, "cover"), (3, "stem (x>-9,3)"))}
    print(f"voxels {time.time() - t0:.1f} s ; volumes {vols}")
    path = HERE / "out_fea3d.json"
    allres = json.loads(path.read_text()) if path.exists() else {}
    for name in names:
        vc, cl, tb, stat = VARIANTS[name]
        r = run(vc, cl, tb, static=stat)
        print(f"{name}: {vc} {cl} filet {tb} ndof {r['ndof']} masse {r['mass_model_g']:.2f} g  "
              f"f = {np.round(r['freqs'], 0)} Hz ({[m['dir'] for m in r['modes']]})  {r['t_solve_s']:.0f} s")
        for dname, d in r.get("static_50N", {}).items():
            print(f"   50 N {dname}: flèche bout {d['tip_defl_mm']:.3f} mm ; σVM p99 / max :")
            for k in d["zones_vm_p99"]:
                print(f"      {k:45s} {d['zones_vm_p99'][k]:7.1f} / {d['zones_vm_max'][k]:7.1f} MPa")
            if "joint_capot" in d:
                print(f"      joint capot (colle rigide) : {d['joint_capot']}")
        vmp = r.pop("_vm_plot", None)
        if vmp is not None:
            xc, yc, zc, vm, el = vmp
            fig, ax = plt.subplots(2, 1, figsize=(13, 6.8))
            ix = np.round((xc - xc.min()) / H).astype(int)
            for a, (other, title, lab_v) in zip(ax, ((yc, "maximum dans l'épaisseur Z (vue de côté)", "Y (mm)"),
                                                   (zc, "maximum dans l'épaisseur Y (vue de dessus)", "Z (mm)"))):
                io = np.round((other - other.min()) / H).astype(int)
                img = np.full((ix.max() + 1, io.max() + 1), np.nan)
                np.fmax.at(img, (ix, io), vm)
                ext = (xc.min() - H / 2, xc.max() + H / 2, other.min() - H / 2, other.max() + H / 2)
                im = a.imshow(img.T, origin="lower", extent=ext, cmap="inferno", vmin=0, vmax=150, aspect="equal",
                              interpolation="nearest")
                a.set_title(f"[{name}] σ Von Mises sous 50 N au bout (direction -Y), {title} ; tige encastrée "
                            "à la face de l'écrou (x = -8,5)", fontsize=8.5)
                a.set_xlabel("x (mm)"); a.set_ylabel(lab_v)
                fig.colorbar(im, ax=a, label="MPa (écrêté à 150)")
            fig.tight_layout(); fig.savefig(FIG / f"fea_50N_{name}.png", dpi=140); plt.close(fig)
        allres[name] = r
        path.write_text(json.dumps(allres, indent=1, ensure_ascii=False, default=float))
    print(f"total {time.time() - t0:.0f} s")


if __name__ == "__main__":
    import sys
    main(sys.argv[1:] or list(VARIANTS))
