"""Lancer de rayons Monte Carlo (analogique) dans la Capsule Fine.

Physique modélisée :
- LED : disque émetteur Ø 2,4 mm à Y = 2,1, lambertien (angle de vue 120°).
- Lentille PMMA n = 1,49 : Fresnel (non polarisé), réfraction, réflexion totale, diffusion en volume Henyey-Greenstein
  (coefficient mus, anisotropie g). L'absorption de la fumée n'est PAS tirée au hasard : on enregistre pour chaque rayon
  le chemin parcouru dans la lentille et on pondère après coup (une seule simulation sert pour toutes les teintes T).
- Option : face intérieure dépolie (diffuseur de surface, déviation gaussienne sigma).
- Option : lentille idéale mince (Fresnel cylindrique en Z, et/ou lentilles en X centrées sur les LED ambre) gravée sur la
  face intérieure : déviation paraxiale -(z - z0)/fz et -(x - xc)/fx appliquée juste avant la réfraction d'entrée.
- Peigne blanc, alu anodisé noir, carte, boîtiers LED : réflexion lambertienne (albédo donné). Peigne optionnellement
  translucide (transmission diffuse qui décroît avec l'épaisseur traversée).
"""
import numpy as np
from trimesh.ray.ray_pyembree import RayMeshIntersector

from geom import LENS, COMB, BLACK, PCB, LEDPKG, LED_TOP, EMIT_R

EPS = 2e-4
MAT = {COMB: "peigne", BLACK: "alu", PCB: "carte", LEDPKG: "led"}


def onb(n):
    a = np.where(np.abs(n[:, :1]) < 0.9, np.array([[1.0, 0, 0]]), np.array([[0, 1.0, 0]]))
    t = np.cross(n, a)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    b = np.cross(n, t)
    return t, b


def lambert(n, rng):
    u1, u2 = rng.random(len(n)), rng.random(len(n))
    ct, phi = np.sqrt(u1), 2 * np.pi * u2
    st = np.sqrt(1 - ct ** 2)
    t, b = onb(n)
    return (st * np.cos(phi))[:, None] * t + (st * np.sin(phi))[:, None] * b + ct[:, None] * n


def hg(d, g, rng):
    m = len(d)
    u = rng.random(m)
    if abs(g) < 1e-6:
        ct = 1 - 2 * u
    else:
        s = (1 - g * g) / (1 - g + 2 * g * u)
        ct = np.clip((1 + g * g - s * s) / (2 * g), -1, 1)
    st = np.sqrt(1 - ct ** 2)
    phi = 2 * np.pi * rng.random(m)
    t, b = onb(d)
    return (st * np.cos(phi))[:, None] * t + (st * np.sin(phi))[:, None] * b + ct[:, None] * d


def emit(centers, n_per, rng, emit_r=EMIT_R, led_top=LED_TOP):
    """Rayons d'une liste de LED (x, z) : disque (Ø 2,4 par défaut) à Y = 2,1, lambertien vers +Y. Renvoie pos, dir, src."""
    k = len(centers)
    src = np.repeat(np.arange(k), n_per)
    r = emit_r * np.sqrt(rng.random(len(src)))
    a = 2 * np.pi * rng.random(len(src))
    pos = np.c_[centers[src, 0] + r * np.cos(a), np.full(len(src), led_top + EPS), centers[src, 1] + r * np.sin(a)]
    d = lambert(np.tile([0.0, 1.0, 0.0], (len(src), 1)), rng)
    return pos, d, src


DEFAULT = dict(n=1.49, mus=0.0, g=0.0, rho_comb=0.90, tau_comb=0.0, tau_len=0.65, rho_black=0.05, rho_pcb=0.20,
               rho_led=0.50, surf_sigma_deg=0.0, max_iter=400, ideal=None, frost_zmax=99.0)


def trace(scene, mat, outer, pos, d, src, cfg, rng, verbose=False):
    c = {**DEFAULT, **cfg}
    I = RayMeshIntersector(scene)
    fn = scene.face_normals
    N = len(pos)
    pos, d = pos.copy(), d.copy()
    inside = np.zeros(N, bool)
    path = np.zeros(N)           # mm parcourus dans la lentille
    layer = np.zeros(N)          # somme des 1/cos aux interactions avec la peau extérieure (fumée en surface)
    exitp = np.full((N, 3), np.nan)
    alive = np.ones(N, bool)
    esc = np.zeros(N, bool)
    stats = dict(leak=0, maxiter=0, scat_events=0)
    inner = (mat == LENS) & (~outer) & (fn[:, 1] < -0.9)   # face intérieure plane de la lentille (Y = 4,0)
    frost = inner if c["surf_sigma_deg"] > 0 else np.zeros(len(mat), bool)
    ideal = c["ideal"]
    sig = np.radians(c["surf_sigma_deg"])

    for it in range(c["max_iter"]):
        idx = np.flatnonzero(alive)
        if len(idx) == 0:
            break
        tri_all = np.full(len(idx), -1)
        dist = np.full(len(idx), np.inf)
        tri, ray, loc = I.intersects_id(pos[idx], d[idx], multiple_hits=False, return_locations=True)
        tri_all[ray] = tri
        dist[ray] = np.linalg.norm(loc - pos[idx][ray], axis=1)

        # --- diffusion en volume
        ins = inside[idx]
        if c["mus"] > 0:
            s = -np.log(rng.random(len(idx))) / c["mus"]
            sc = ins & (s < dist)
            if sc.any():
                j = idx[sc]
                pos[j] += s[sc, None] * d[j]
                path[j] += s[sc]
                d[j] = hg(d[j], c["g"], rng)
                stats["scat_events"] += sc.sum()
            keep = ~sc
            idx, tri_all, dist, ins = idx[keep], tri_all[keep], dist[keep], ins[keep]

        # --- pas de surface touchée
        miss = tri_all < 0
        if miss.any():
            j = idx[miss]
            lk = inside[j]
            stats["leak"] += lk.sum()
            esc[j[~lk]] = True
            alive[j] = False
            idx, tri_all, dist, ins = idx[~miss], tri_all[~miss], dist[~miss], ins[~miss]
        if len(idx) == 0:
            continue
        path[idx[ins]] += dist[ins]
        pos[idx] += dist[:, None] * d[idx]
        m = mat[tri_all]
        nf = fn[tri_all]

        # incohérence (rayon « dans la lentille » qui touche autre chose) : on le remet dans l'air
        bad = ins & (m != LENS)
        if bad.any():
            stats["leak"] += bad.sum()
            inside[idx[bad]] = False

        # --- interface lentille
        L = m == LENS
        if L.any():
            j, n_out, tL = idx[L], nf[L], tri_all[L]
            if ideal is not None:
                k = inner[tL] & (np.einsum("ij,ij->i", d[j], n_out) < 0) & (pos[j, 2] >= ideal.get("zmin", -99))
                if k.any():
                    jk = j[k]
                    v = d[jk] / d[jk][:, 1:2]
                    if ideal.get("fz"):
                        v[:, 2] -= (pos[jk, 2] - ideal["z0"]) / ideal["fz"]
                    if ideal.get("fx"):
                        xc = ideal["xc"][np.abs(pos[jk, 0][:, None] - ideal["xc"][None, :]).argmin(1)]
                        v[:, 0] -= (pos[jk, 0] - xc) / ideal["fx"]
                    d[jk] = v / np.linalg.norm(v, axis=1, keepdims=True)
            dd = d[j]
            cosd = np.einsum("ij,ij->i", dd, n_out)
            from_in = cosd > 0
            n1 = np.where(from_in, c["n"], 1.0)
            n2 = np.where(from_in, 1.0, c["n"])
            nn = np.where(from_in[:, None], -n_out, n_out)            # normale côté incident
            ci = np.abs(cosd)
            eta = n1 / n2
            st2 = eta ** 2 * (1 - ci ** 2)
            tir = st2 >= 1
            ct = np.sqrt(np.clip(1 - st2, 0, 1))
            rs = (n1 * ci - n2 * ct) / (n1 * ci + n2 * ct)
            rp = (n2 * ci - n1 * ct) / (n2 * ci + n1 * ct)
            R = np.where(tir, 1.0, 0.5 * (rs ** 2 + rp ** 2))
            refl = rng.random(len(j)) < R
            # fumée de surface : chaque interaction avec la peau extérieure, côté intérieur
            ou = outer[tL] & from_in
            ci_in = np.where(from_in, ci, ct)
            layer[j] += np.where(ou, np.where(refl, 2.0, 1.0) / np.maximum(ci_in, 0.05), 0.0)
            newd = np.where(refl[:, None], dd + 2 * ci[:, None] * nn,
                            eta[:, None] * dd + (eta * ci - ct)[:, None] * nn)
            tr = ~refl
            fr = tr & frost[tL] & (pos[j, 2] < c.get("frost_zmax", 99))
            if fr.any():
                t1, t2 = onb(newd[fr])
                pert = newd[fr] + sig * (rng.normal(size=fr.sum())[:, None] * t1 + rng.normal(size=fr.sum())[:, None] * t2)
                pert /= np.linalg.norm(pert, axis=1, keepdims=True)
                side = np.einsum("ij,ij->i", pert, -nn[fr]) > 0.02
                newd[np.flatnonzero(fr)[side]] = pert[side]
            newd /= np.linalg.norm(newd, axis=1, keepdims=True)
            d[j] = newd
            inside[j] = np.where(tr, ~from_in, from_in)
            side_n = np.where(tr[:, None], -nn, nn)
            pos[j] += EPS * side_n
            ex = tr & from_in & outer[tL]
            exitp[j[ex]] = pos[j[ex]]

        # --- surfaces diffusantes
        for mm, rho in ((COMB, c["rho_comb"]), (BLACK, c["rho_black"]), (PCB, c["rho_pcb"]), (LEDPKG, c["rho_led"])):
            S = m == mm
            if not S.any():
                continue
            j, n_f = idx[S], nf[S]
            nn = np.where((np.einsum("ij,ij->i", d[j], n_f) < 0)[:, None], n_f, -n_f)
            u = rng.random(len(j))
            ref = u < rho
            tr = np.zeros(len(j), bool)
            if mm == COMB and c["tau_comb"] > 0:
                cand = ~ref
                if cand.any():
                    jc = j[cand]
                    o2 = pos[jc] - EPS * nn[cand]
                    t2, r2, l2 = I.intersects_id(o2, -nn[cand], multiple_hits=False, return_locations=True)
                    thick = np.full(len(jc), np.inf)
                    hit_m = np.full(len(jc), -1)
                    thick[r2] = np.linalg.norm(l2 - o2[r2], axis=1)
                    hit_m[r2] = mat[t2]
                    p_tr = c["tau_comb"] * np.exp(-thick / c["tau_len"]) / max(1e-9, 1 - rho)
                    ok = (hit_m == COMB) & (rng.random(len(jc)) < p_tr)
                    if ok.any():
                        jo = jc[ok]
                        pos[jo] = o2[ok] - (thick[ok] + EPS)[:, None] * nn[cand][ok]
                        d[jo] = lambert(-nn[cand][ok], rng)
                        tr[np.flatnonzero(cand)[ok]] = True
            dead = ~(ref | tr)
            stats[f"abs_{MAT[mm]}"] = stats.get(f"abs_{MAT[mm]}", 0) + int(dead.sum())
            alive[j[dead]] = False
            jr = j[ref]
            d[jr] = lambert(nn[ref], rng)
            pos[jr] += EPS * nn[ref]
        if verbose and it % 20 == 0:
            print(f"  it {it:3d} vivants {alive.sum():8d} sortis {esc.sum():8d}")

    stats["maxiter"] = int(alive.sum())
    e = esc & ~np.isnan(exitp[:, 0])
    stats["escaped_without_lens"] = int((esc & np.isnan(exitp[:, 0])).sum())
    return dict(dir=d[e].astype(np.float32), exitp=exitp[e].astype(np.float32), src=src[e].astype(np.int16),
                path=path[e].astype(np.float32), layer=layer[e].astype(np.float32), n_launched=N,
                n_per=np.bincount(src, minlength=src.max() + 1), stats=stats)
