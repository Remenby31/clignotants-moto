"""Espace de conception : hauteur de bande × type de LED × type de lentille (modèle paramétrique simplifié).

Modèle paramétrique (pas les STL) : section gélule de hauteur Hb = bande + 6,6 mm (11 mm aujourd'hui), méplats 2 mm,
longueur 60. Lentille = bande |Z| ≤ h/2 extrudée X 4..56, peau extérieure R = Hb/2, face intérieure plane à 2,5 mm
sous le sommet. Peigne = bloc blanc avec fenêtres LED et entonnoirs vers la bande (cloisons 0,6/0,9 aux mêmes X).
Pas de boîtier modélisé : tout rayon qui ne sort pas par la peau de la lentille est perdu (≈ alu noir ρ 0,05).
Calage : à bande 4,4 le modèle est comparé au modèle CAO complet (run_sims.py) et corrigé par le rapport des deux.

Usage : ../../.venv/bin/python design_space.py   → cache_ds/*.npz, design_space.json, fig_espace_conception.png
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import trimesh
from shapely.geometry import Point, box as sbox

sys.path.insert(0, str(Path(__file__).parent))
import analyse as A          # noqa: E402
import photometry as ph      # noqa: E402
from geom import LENS, COMB, PCB, LEDPKG, DIVIDERS, _box, funnel_prism  # noqa: E402,F401
from tracer import emit, trace  # noqa: E402

HERE = Path(__file__).parent
CACHE = HERE / "cache_ds"
BANDS = (4.4, 6.0, 8.0, 10.0)
XA = 5.0 + 4.3 * np.arange(12)
XP = 5.0 + (2 * np.arange(6) + 0.5) * 4.3

LEDS = {   # boîtier (X, Z, hauteur), rayon de la surface émettrice (équivalent disque)
    "G6SP": dict(bx=3.5, bz=3.2, h=2.1, er=1.2),        # LY G6SP (actuelle), émetteur Ø 2,4
    "P2720": dict(bx=2.75, bz=2.0, h=0.6, er=1.1),      # Synios P2720 (KY DMLQ31.FY) : fenêtre phosphore ~1,8 × 2,6
}


def rows(band):
    """Rangées (Z ambre, Z position) : position collée au bas de la carte, ambre au plus près de l'axe de la bande."""
    if abs(band - 4.4) < 1e-6:
        return 1.5, -2.5                               # contrat hardware/interface-carte-boitier.md actuel
    hb = band + 6.6
    zp = -((hb - 2.6) / 2 - 1.75)
    za = max(0.0, zp + 1.75 + 0.3 + 1.6)
    return za, zp


def build(band, led):
    L = LEDS[led]
    hb = band + 6.6
    R = hb / 2
    h2 = band / 2 - 0.05
    y_out = 1 + R
    y_in = y_out - 2.5
    za, zp = rows(band)
    parts, mats = [], []

    def add(m, k):
        parts.append(m)
        mats.append(np.full(len(m.faces), k, np.int8))

    # lentille : (Y, Z) = disque R centré (Y 1, Z 0) ∩ |Z| ≤ h2 ∩ Y ≥ y_in ; extrudée en X
    sec = Point(1.0, 0.0).buffer(R, quad_segs=64).intersection(sbox(y_in, -h2, y_out + 1, h2))
    rot = lambda x0: np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])
    lens = trimesh.creation.extrude_polygon(sec, 56.0 - 4.05, transform=rot(4.05))
    add(lens, LENS)
    # peigne : bloc Y 0..y_in-0.1, Z ±(R-1.25), moins fenêtres et entonnoirs
    zlo, zhi = zp - 1.75 - 0.1, za + L["bz"] / 2 + 0.1
    zlo = min(zlo, -h2)
    comb = _box(2.35, 54.5, 0.0, y_in - 0.1, -(R - 1.25), R - 1.25)
    cuts = []
    starts, ends = np.r_[3.15, DIVIDERS], np.r_[DIVIDERS, 60.0]
    for i, (a, b) in enumerate(zip(starts, ends)):
        la, lb = (a if i == 0 else a + 0.3), b - 0.3
        cuts.append(_box(la, lb, -0.1, 2.2, zlo, zhi))
        fa, fb = (a if i == 0 else a + 0.45), b - 0.45
        yz = [(2.19, zlo), (2.19, zhi), (y_in - 0.1, h2 + 0.05), (y_in + 0.3, h2 + 0.05), (y_in + 0.3, -h2 - 0.05), (y_in - 0.1, -h2 - 0.05)]
        cuts.append(trimesh.convex.convex_hull(np.array([(x, y, z) for x in (fa, fb) for y, z in yz])))
    comb = trimesh.boolean.difference([comb] + cuts, engine="manifold")
    add(comb, COMB)
    add(_box(3.0, 54.5, -1.0, 0.0, -(hb - 2.6) / 2, (hb - 2.6) / 2), PCB)
    for x in XA:
        add(_box(x - L["bx"] / 2, x + L["bx"] / 2, 0.0, L["h"], za - L["bz"] / 2, za + L["bz"] / 2), LEDPKG)
    for x in XP:   # LED de position : LW/LS G6SP tournées (inchangées)
        add(_box(x - 1.6, x + 1.6, 0.0, 2.1, zp - 1.75, zp + 1.75), LEDPKG)
    scene = trimesh.util.concatenate(parts)
    mat = np.concatenate(mats)
    c, n = scene.triangles_center, scene.face_normals
    rr = np.hypot(c[:, 1] - 1.0, c[:, 2])
    outer = (mat == LENS) & (np.abs(rr - R) < 0.05) & (n[:, 1] > 0.05)
    return (scene, mat, outer), dict(hb=hb, R=R, y_in=y_in, za=za, zp=zp, d=y_in - L["h"])


def lens_cfgs(band, led, geo):
    """Lentilles comparées : diffuseur g 0,85 (3 forces) et Fresnel idéal Z + lentilles X (dépoli 5°)."""
    fz = geo["d"] + 0.6                                  # calé : 2,5 mm optimal à 1,9 mm de distance (étude principale)
    out = {"fresnel": dict(ideal=dict(fz=fz, z0=geo["za"], fx=1.2 * fz, xc=XA), rho_pcb=0.8, surf_sigma_deg=5.0)}
    for musr in (0.3, 1.0, 2.5):
        out[f"diff{musr:g}"] = dict(mus=musr / 0.15, g=0.85)
    out["clair"] = dict()
    return out


def to_rays(r):
    a = dict(dir=r["dir"].astype(float), exitp=r["exitp"].astype(float), path=r["path"].astype(float),
             layer=r["layer"].astype(float), src=r["src"].astype(int), nper=r["n_per"])
    a["dir"] /= np.linalg.norm(a["dir"], axis=1, keepdims=True)
    a["H"] = np.degrees(np.arctan2(a["dir"][:, 0], a["dir"][:, 1]))
    a["V"] = np.degrees(np.arcsin(np.clip(a["dir"][:, 2], -1, 1)))
    return a


def dots(L, band=None):
    """Aspect vu de face (luminance lissée 1 mm) :
    - points = max/min du profil en X (moyenné sur la hauteur éclairée), hors ±1 mm autour des cloisons, X 7..52 ;
    - remplissage = part de la hauteur de bande où la luminance moyenne dépasse 50 % du maximum ;
    - haut/bas = moitié haute / moitié basse de la bande."""
    from scipy import ndimage
    xc, zc = 0.5 * (A.XB[1:] + A.XB[:-1]), 0.5 * (A.ZB[1:] + A.ZB[:-1])
    Ls = ndimage.gaussian_filter(L, 4)
    zp = Ls.mean(0)
    hb = (band / 2 if band else np.abs(zc[zp > 0.05 * zp.max()]).max())
    inb = np.abs(zc) <= hb
    fill = float((zp[inb] > 0.5 * zp[inb].max()).mean())
    lit = inb & (zp > 0.5 * zp.max())
    prof = Ls[:, lit].mean(1)
    keep = (xc >= 7) & (xc <= 52) & (np.min(np.abs(xc[:, None] - DIVIDERS[None, :]), 1) > 1.0)
    top = Ls[:, (zc > 0.2 * hb) & inb].mean()
    bot = Ls[:, (zc < -0.2 * hb) & inb].mean()
    # ondulation au pas des LED (4,3 mm) : amplitude relative de l'harmonique 1/4,3 mm⁻¹ sur X 7..52 (insensible au bruit MC)
    sel = (xc >= 7) & (xc <= 52)
    p = prof[sel]
    ripple = float(2 * np.abs(np.sum(p * np.exp(-2j * np.pi * xc[sel] / 4.3))) / p.sum())
    return dict(dot=ripple, maxmin=float(prof[keep].max() / max(prof[keep].min(), 1e-9)), fill=fill, topbot=float(top / max(bot, 1e-9)))


def metrics(a, p, band=None):
    mu = A.imap(a, A.unit_weights(a))          # cd par (lm/LED)
    grid = {k: float(A.at(mu, H, V)) for (V, H), _ in ph.GRID.items() for k in [(V, H)]}
    worst = min(grid[k] / (pct / 100) for k, pct in ph.GRID.items())   # en « cd axe équivalent par lm/LED »
    L = A.lum_map(a, A.unit_weights(a))
    out = dict(I0=grid[(0, 0)], worst_eq=worst, **dots(L, band),
               xt=A.crosstalk(a)["lum_next"], esc=len(a["src"]) / a["nper"].sum())
    if p is not None:
        mp = A.imap(p, A.unit_weights(p))
        hs = (A.HC >= -20) & (A.HC <= 80)
        vs = (A.VC >= -15) & (A.VC <= 15)
        out["pos"] = dict(I0=float(A.at(mp, 0, 0)), worst_eq=min(float(A.at(mp, H, V)) / (pct / 100) for (V, H), pct in ph.GRID.items()),
                          peak=float(mp.max()), field_min=float(mp[np.ix_(hs, vs)].min()))
        out["amb_field_min"] = float(mu[np.ix_(hs, vs)].min())
        out["amb_peak"] = float(mu.max())
    return out


def main():
    A.ZB = np.arange(-5.25, 5.2501, 0.25)      # fenêtre de luminance assez haute pour la bande de 10 mm
    CACHE.mkdir(exist_ok=True)
    rng = np.random.default_rng(7)
    res = {}
    t0 = time.time()
    for band in BANDS:
        for led in ("G6SP", "P2720"):
            scene, geo = build(band, led)
            for lname, cfg in lens_cfgs(band, led, geo).items():
                if led == "P2720" and lname.startswith("diff") and lname != "diff1":
                    continue          # le diffuseur dépend peu de la LED : une seule force recalculée
                if lname == "clair" and band != 4.4:
                    continue
                n_a = 30000 if lname.startswith("diff") else 60000
                pos, d, src = emit(np.c_[XA, np.full(12, geo["za"])], n_a, rng, emit_r=LEDS[led]["er"], led_top=LEDS[led]["h"])
                ra = to_rays(trace(*scene, pos, d, src, {**cfg, "max_iter": 1500}, rng))
                rp = None
                if led == "G6SP":
                    pos, d, src = emit(np.c_[XP, np.full(6, geo["zp"])], 20000, rng)
                    rp = to_rays(trace(*scene, pos, d, src, {**cfg, "max_iter": 1500}, rng))
                m = metrics(ra, rp, band)
                m.update(geo)
                res[f"{band:g}|{led}|{lname}"] = m
                print(f"{time.time() - t0:6.0f}s bande {band:4.1f} {led:5s} {lname:8s} I0 {m['I0']:.2f} cd/(lm/LED)  pire/éq {m['worst_eq']:.2f}  "
                      f"ondulation {m['dot']:.0%} remplissage {m['fill']:.2f} haut/bas {m['topbot']:.1f}  fuite {m['xt']:.1%}  d {geo['d']:.1f}", flush=True)
    (HERE / "design_space.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
