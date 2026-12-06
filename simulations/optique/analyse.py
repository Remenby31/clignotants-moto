"""Post-traitement : photométrie R148, balayage fumée T, uniformité, diaphonie séquentielle, figures + tables.

Usage : ../../.venv/bin/python analyse.py   (après run_sims.py). Écrit results.json, tables.md, fig_*.png.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import ndimage

import photometry as ph
from geom import CELL_EDGES, AMBER, POSL

HERE = Path(__file__).parent
CACHE = HERE / "cache"
HALF = 2.5            # demi-angle du cône de mesure (°)
T_LIST = (1.0, 0.8, 0.6, 0.4)

# ---------------------------------------------------------------- chargement / carte d'intensité

HB = np.arange(-180.5, 181.5, 1.0)
VB = np.arange(-90.5, 91.5, 1.0)
HC, VC = 0.5 * (HB[1:] + HB[:-1]), 0.5 * (VB[1:] + VB[:-1])
_yy, _xx = np.mgrid[-4:5, -4:5]
KERNEL = ((_xx ** 2 + _yy ** 2) <= HALF ** 2).astype(float)
KERNEL /= KERNEL.sum()


def load(name):
    z = np.load(CACHE / f"{name}.npz")
    out = {"label": str(z["label"]), "runtime_s": float(z["runtime_s"])}
    for g in ("amb", "pos"):
        d = z[f"{g}_dir"].astype(np.float64)
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        out[g] = dict(dir=d, exitp=z[f"{g}_exitp"].astype(np.float64), path=z[f"{g}_path"].astype(np.float64),
                      layer=z[f"{g}_layer"].astype(np.float64), src=z[f"{g}_src"].astype(int), nper=z[f"{g}_nper"],
                      stats=json.loads(str(z[f"{g}_stats"])))
        d = out[g]["dir"]
        out[g]["H"] = np.degrees(np.arctan2(d[:, 0], d[:, 1]))
        out[g]["V"] = np.degrees(np.arcsin(np.clip(d[:, 2], -1, 1)))
    return out


def tint(r, T, mode="bulk"):
    if T >= 1:
        return np.ones(len(r["path"]))
    if mode == "bulk":
        return T ** (r["path"] / ph.LENS_T_NOM)
    return T ** r["layer"]


def unit_weights(r, T=1.0, mode="bulk", leds=None):
    """Poids (lm) pour 1 lm émis par LED."""
    w = tint(r, T, mode) / r["nper"][r["src"]]
    if leds is not None:
        w = w * np.isin(r["src"], leds)
    return w


def imap(r, w):
    """Carte d'intensité (cd par lm/LED) sur la sphère, bins 1°, lissée par un cône de 2,5°."""
    h, _, _ = np.histogram2d(r["H"], r["V"], bins=(HB, VB), weights=w)
    ve = np.radians(np.clip(VB, -90, 90))
    om = np.radians(1.0) * (np.sin(ve[1:]) - np.sin(ve[:-1]))[None, :]
    hs = ndimage.convolve(h, KERNEL, mode="wrap")
    os_ = ndimage.convolve(np.broadcast_to(om, h.shape), KERNEL, mode="wrap")
    return hs / os_


def at(m, H, V):
    return m[np.searchsorted(HB, H) - 1, np.searchsorted(VB, V) - 1]


def evaluate(m_unit, func, flux):
    """m_unit : carte pour 1 lm/LED. Renvoie le détail de conformité."""
    _, imin, imax, floor = ph.FUNCS[func]
    m = m_unit * flux
    pts = {}
    for (V, H), pct in ph.GRID.items():
        need = imin * pct / 100
        val = float(at(m, H, V))
        pts[(V, H)] = (val, need, val >= need)
    hs = (HC >= ph.FIELD_H[0]) & (HC <= ph.FIELD_H[1])
    vs = (VC >= ph.FIELD_V[0]) & (VC <= ph.FIELD_V[1])
    field = m[np.ix_(hs, vs)]
    fmin = float(field.min())
    k = np.unravel_index(field.argmin(), field.shape)
    peak = float(m.max())
    worst = min(v / n for v, n, _ in pts.values())
    return dict(I0=float(at(m, 0, 0)), pts=pts, field_min=fmin, field_min_at=(float(HC[hs][k[0]]), float(VC[vs][k[1]])),
                peak=peak, worst_ratio=worst, ok_grid=all(p[2] for p in pts.values()), ok_floor=fmin >= floor,
                ok_max=peak <= imax, ok=all(p[2] for p in pts.values()) and fmin >= floor and peak <= imax)


def darkest_T(r, func, flux, mode="bulk", grid_only=True):
    """Plus petite transmission T (la plus sombre) qui passe encore toute la grille (bisection). None si T = 1 échoue."""
    def ok(T):
        e = evaluate(imap(r, unit_weights(r, T, mode)), func, flux)
        return e["ok_grid"] if grid_only else e["ok"]
    if not ok(1.0):
        return None
    lo, hi = 0.02, 1.0
    if ok(lo):
        return lo
    for _ in range(12):
        mid = 0.5 * (lo + hi)
        if ok(mid):
            hi = mid
        else:
            lo = mid
    return hi


# ---------------------------------------------------------------- luminance / uniformité / diaphonie

XB = np.arange(3.0, 61.0, 0.25)
ZB = np.arange(-2.5, 2.5001, 0.25)
FRONT_CONE = 15.0


def lum_map(r, w):
    """Luminance (cd/m² pour 1 lm/LED) vue de face (rayons à < 15° de l'axe), position de sortie sur la lentille."""
    c = r["dir"][:, 1]
    s = c > np.cos(np.radians(FRONT_CONE))
    om = 2 * np.pi * (1 - np.cos(np.radians(FRONT_CONE)))
    h, _, _ = np.histogram2d(r["exitp"][s, 0], r["exitp"][s, 2], bins=(XB, ZB), weights=w[s] / c[s])
    return h / (0.25e-3 ** 2 * om)


def uniformity(L):
    xc, zc = 0.5 * (XB[1:] + XB[:-1]), 0.5 * (ZB[1:] + ZB[:-1])
    Ls = ndimage.gaussian_filter(L, (4, 4))     # σ 1 mm ≈ 1 minute d'arc à 3,4 m (distance d'observation typique)
    mx = (xc >= 7) & (xc <= 54)
    mz = np.abs(zc) <= 1.75
    sub = Ls[np.ix_(mx, mz)]
    prof = ndimage.gaussian_filter1d(L[:, mz].mean(1), 4)[mx]
    zprof = L[mx][:, :].mean(0)
    return dict(max_min=float(sub.max() / max(sub.min(), 1e-9)), p98_p2=float(np.percentile(sub, 98) / max(np.percentile(sub, 2), 1e-9)),
                x_peak_valley=float(prof.max() / max(prof.min(), 1e-9)), mean=float(sub.mean()),
                z_top_bottom=float(zprof[zc > 1.0].mean() / max(zprof[zc < -1.0].mean(), 1e-9)))


def crosstalk(r, T=1.0):
    """Segment k seul allumé (LED 2k, 2k+1) : part de la lumière vue de face qui sort au-dessus des cases voisines."""
    c = r["dir"][:, 1] > np.cos(np.radians(30))
    cell = np.clip(np.searchsorted(CELL_EDGES, r["exitp"][:, 0]) - 1, 0, 5)
    w = unit_weights(r, T)
    width = np.diff(CELL_EDGES)
    res = []
    for k in range(1, 5):
        sel = c & np.isin(r["src"], [2 * k, 2 * k + 1])
        f = np.bincount(cell[sel], weights=w[sel], minlength=6)
        tot = f.sum()
        lum = f / width
        res.append(dict(k=k, own=f[k] / tot, next=f[k + 1] / tot, prev=f[k - 1] / tot,
                        lum_next=lum[k + 1] / lum[k], lum_prev=lum[k - 1] / lum[k]))
    keys = res[0].keys()
    return {kk: float(np.mean([d[kk] for d in res])) for kk in keys if kk != "k"}


def rear_leak(r, w):
    m = imap(r, w)
    H = HC[:, None] * np.ones_like(VC)[None, :]
    V = np.ones_like(HC)[:, None] * VC[None, :]
    rear = (np.abs(H) > 90) & (np.abs(V) <= 15)
    zone = (np.abs(H) >= 150) & (np.abs(V) <= 15)
    k = np.unravel_index(np.where(rear, m, -1).argmax(), m.shape)
    return dict(max_rear=float(m[rear].max()), at=(float(HC[k[0]]), float(VC[k[1]])), max_150_180=float(m[zone].max()),
                I180=float(at(m, 180, 0) if True else 0))


# ---------------------------------------------------------------- réglages et variantes de conception

def _need_factor(ev, floor):
    return max(1 / ev["worst_ratio"], floor / max(ev["field_min"], 1e-9))


def pwm_windows(e):
    """Fenêtres de PWM (fraction) : mini = LED du groupe le plus faible passent grille + plancher ; maxi = groupe le plus
    fort ne dépasse pas le maximum dans aucune direction. Mise à l'échelle linéaire depuis les réglages actuels."""
    out = {}
    out["blanc"] = (ph.PWM_W * _need_factor(e["blanc_min"], 0.05), ph.PWM_W * 140 / (e["blanc"]["peak"] * ph.POS_BIN_SPREAD[1]))
    out["rouge"] = (ph.PWM_R * _need_factor(e["rouge_min"], 0.05), ph.PWM_R * 17 / e["rouge_max"]["peak"])
    ar_min = e["ar_min_chaud"]
    out["ambre_arriere_min_chaud"] = (ph.REAR_AMB_PWM * _need_factor(ar_min, 0.3), ph.REAR_AMB_PWM * 500 / (e["ar_typ_froid"]["peak"] * 11.2 / 4.5))
    out["ambre_arriere_typ_froid"] = (ph.REAR_AMB_PWM * _need_factor(e["ar_typ_froid"], 0.3),)
    out["ambre_avant_facteur_manquant_min_chaud"] = _need_factor(e["av_min_chaud"], 0.3)
    out["ambre_avant_facteur_manquant_typ_froid"] = _need_factor(e["av_typ_froid"], 0.3)
    return out


COMBO_CFGS = ("clair", "vol_g0.85_leger", "vol_g0.6_fort", "surf_s10", "fresnelZ", "fresnelZX_blanc_s5", "fresnelZX_2zones")
LED_OPTIONS = {   # multiplicateur appliqué au cas « LED du groupe le plus faible, chaudes »
    "actuel (CB-EB, 94 mA)": 1.0,
    "groupe ≥ EA (≥ 7,1 cd)": 7.1 / 3.55,
    "140 mA": 1 / ph.K_CUR_AMB,
    "≥ EA + 140 mA": 7.1 / 3.55 / ph.K_CUR_AMB,
}


def combos(a):
    res = {}
    base = ph.led_flux_per_led("avant_ambre_cat11", "min", True)
    mu = imap(a, unit_weights(a))
    for k, mlt in LED_OPTIONS.items():
        ev = evaluate(mu, "avant_ambre_cat11", base * mlt)
        res[k] = dict(I0=ev["I0"], worst=ev["worst_ratio"], ok=ev["ok"],
                      darkest_T=darkest_T(a, "avant_ambre_cat11", base * mlt, grid_only=False),
                      rear_pwm_min=ph.REAR_AMB_PWM * _need_factor(evaluate(mu, "arriere_ambre_cat12", ph.led_flux_per_led(
                          "arriere_ambre_cat12", "min", True) * mlt), 0.3))
    return res


# ---------------------------------------------------------------- principal

def main():
    names = sorted(p.stem for p in CACHE.glob("*.npz"))
    order = ["clair", "vol_g0_leger", "vol_g0_fort", "vol_g0.6_leger", "vol_g0.6_fort", "vol_g0.85_leger", "vol_g0.85_fort",
             "surf_s10", "clair_pcbblanc", "fresnelZ", "fresnelZX_blanc", "fresnelZX_blanc_s5", "fresnelZX_2zones", "clair_peigneSLA",
             "vol_g0.6_fort_peigneSLA", "clair_combSTL", "vol_g0.6_fort_combSTL"]
    names = [n for n in order if n in names]
    D = {n: load(n) for n in names}
    R = {}
    for n, d in D.items():
        a, p = d["amb"], d["pos"]
        bare = np.pi ** -1          # intensité axiale à nu d'une LED lambertienne de 1 lm
        res = dict(label=d["label"], esc_amb=len(a["src"]) / a["nper"].sum(), stats=a["stats"], runtime=d["runtime_s"])
        for T in T_LIST:
            for mode in ("bulk", "surface"):
                mu = imap(a, unit_weights(a, T, mode))
                mp = imap(p, unit_weights(p, T, mode))
                key = f"T{T:g}_{mode}"
                res[key] = dict(
                    gain_axe=float(at(mu, 0, 0) / (ph.N_AMB * bare)),
                    av_typ_froid=evaluate(mu, "avant_ambre_cat11", ph.led_flux_per_led("avant_ambre_cat11", "typ")),
                    av_min_chaud=evaluate(mu, "avant_ambre_cat11", ph.led_flux_per_led("avant_ambre_cat11", "min", True)),
                    av_max_froid=evaluate(mu, "avant_ambre_cat11", ph.led_flux_per_led("avant_ambre_cat11", "max")),
                    ar_typ_froid=evaluate(mu, "arriere_ambre_cat12", ph.led_flux_per_led("arriere_ambre_cat12", "typ")),
                    ar_min_chaud=evaluate(mu, "arriere_ambre_cat12", ph.led_flux_per_led("arriere_ambre_cat12", "min", True)),
                    ar100_typ_froid=evaluate(mu, "arriere_ambre_cat12", ph.led_flux_per_led("arriere_ambre_cat12", "typ", amber_pwm=1.0)),
                    blanc=evaluate(mp, "avant_blanc_position", ph.led_flux_per_led("avant_blanc_position")),
                    blanc_min=evaluate(mp, "avant_blanc_position", ph.led_flux_per_led("avant_blanc_position", bin_k=ph.POS_BIN_SPREAD[0])),
                    rouge=evaluate(mp, "arriere_rouge_position", ph.led_flux_per_led("arriere_rouge_position")),
                    rouge_max=evaluate(mp, "arriere_rouge_position", ph.led_flux_per_led("arriere_rouge_position", bin_k=ph.POS_BIN_SPREAD[1])),
                    rouge_min=evaluate(mp, "arriere_rouge_position", ph.led_flux_per_led("arriere_rouge_position", bin_k=ph.POS_BIN_SPREAD[0])),
                )
        res["leak_blanc_arriere"] = rear_leak(p, unit_weights(p) * ph.led_flux_per_led("avant_blanc_position"))
        La = lum_map(a, unit_weights(a)) * ph.led_flux_per_led("avant_ambre_cat11", "typ")
        Lp = lum_map(p, unit_weights(p)) * ph.led_flux_per_led("avant_blanc_position")
        res["unif_amb"] = uniformity(La)
        res["unif_pos"] = uniformity(Lp)
        res["crosstalk"] = crosstalk(a)
        res["darkest_T"] = {case: darkest_T(a, "avant_ambre_cat11", ph.led_flux_per_led("avant_ambre_cat11", *case_args))
                            for case, case_args in (("typ_froid", ("typ",)), ("min_chaud", ("min", True)),
                                                    ("max_froid", ("max",)))}
        res["pwm"] = pwm_windows(res["T1_bulk"])
        res["combos"] = combos(a) if n in COMBO_CFGS else None
        R[n] = res
        e = res["T1_bulk"]
        print(f"{n:26s} sortie {res['esc_amb']:.2f} gain_axe {e['gain_axe']:.2f}  avant typ {e['av_typ_froid']['I0']:6.1f} cd "
              f"(pire pt {e['av_typ_froid']['worst_ratio']:.2f})  min-chaud {e['av_min_chaud']['I0']:5.1f}  "
              f"blanc {e['blanc']['I0']:5.1f} rouge {e['rouge']['I0']:5.1f} (pic {e['rouge_max']['peak']:.1f})  "
              f"unif {res['unif_amb']['max_min']:.1f} prof {res['unif_amb']['x_peak_valley']:.2f}  "
              f"fuite suiv {res['crosstalk']['lum_next']:.2f}  T* {res['darkest_T']}", flush=True)
    figures(D, R)
    tables(R)
    js = {n: {k: (v if not isinstance(v, dict) else _clean(v)) for k, v in r.items()} for n, r in R.items()}
    (HERE / "results.json").write_text(json.dumps(js, indent=1, ensure_ascii=False))


def _clean(o):
    if isinstance(o, dict):
        return {(f"V{k[0]:+d}_H{k[1]:+d}" if isinstance(k, tuple) else k): _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_clean(v) for v in o]
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, np.bool_):
        return bool(o)
    return o


# ---------------------------------------------------------------- figures

def figures(D, R):
    # 1. cartes de luminance vue de face
    show = [n for n in ("clair", "vol_g0_fort", "vol_g0.6_fort", "vol_g0.85_leger", "vol_g0.85_fort", "fresnelZX_2zones") if n in D]
    fig, axs = plt.subplots(len(show), 1, figsize=(12, 1.55 * len(show) + 0.6))
    for ax, n in zip(axs, show):
        a = D[n]["amb"]
        L = lum_map(a, unit_weights(a)) * ph.led_flux_per_led("avant_ambre_cat11", "typ")
        Ls = ndimage.gaussian_filter(L, 1.2)
        im = ax.imshow(Ls.T / 1e3, origin="lower", extent=(XB[0], XB[-1], ZB[0], ZB[-1]), cmap="inferno", aspect="equal",
                       vmin=0, vmax=np.percentile(Ls, 99.5) / 1e3)
        for x in AMBER[:, 0]:
            ax.plot([x], [1.5], marker="v", color="cyan", ms=3)
        for x in CELL_EDGES[1:-1]:
            ax.axvline(x, color="w", lw=0.4, ls=":")
        u = R[n]["unif_amb"]
        ax.set_title(f"{R[n]['label']} — max/min {u['max_min']:.1f}, crête/creux en X {u['x_peak_valley']:.2f}", fontsize=8.5, loc="left")
        ax.set_yticks([-2, 0, 2])
        plt.colorbar(im, ax=ax, fraction=0.025, pad=0.01, label="kcd/m²")
    axs[-1].set_xlabel("X (mm) — bague à gauche, dôme à droite ; ▼ = LED ambre ; pointillés = cloisons")
    fig.suptitle("Luminance de la bande vue de face (cône ±15°), clignotant avant, LED typ. 94 mA, T = 1", fontsize=10)
    fig.tight_layout()
    fig.savefig(HERE / "fig_luminance.png", dpi=150)
    plt.close(fig)

    # 2. courbes polaires H et V (avant ambre, LED min chaudes, T = 1)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 4.6), subplot_kw=dict(projection="polar"))
    flux = ph.led_flux_per_led("avant_ambre_cat11", "typ")
    for n in [n for n in ("clair", "vol_g0_fort", "vol_g0.6_fort", "vol_g0.85_leger", "fresnelZX_2zones") if n in D]:
        m = imap(D[n]["amb"], unit_weights(D[n]["amb"])) * flux
        hh = np.arange(-180, 181)
        a1.plot(np.radians(hh), [at(m, h, 0) for h in hh], label=n, lw=1.2)
        vv = np.arange(-89, 90)
        a2.plot(np.radians(vv), [at(m, 0, v) for v in vv], label=n, lw=1.2)
    gh = [(H, ph.GRID[(0, H)] * 0.9) for H in (-20, -10, -5, 0, 5, 10, 20)]
    a1.plot(np.radians([g[0] for g in gh]), [g[1] for g in gh], "k^", ms=5, label="minimum R148 cat. 11")
    gv = [(V, ph.GRID[(V, 0)] * 0.9) for V in (-10, -5, 0, 5, 10)]
    a2.plot(np.radians([g[0] for g in gv]), [g[1] for g in gv], "k^", ms=5)
    for ax, t in ((a1, "plan horizontal V = 0 (0° = axe, + = extérieur, ±180° = arrière)"), (a2, "plan vertical H = 0 (+ = haut)")):
        ax.set_theta_zero_location("N")
        ax.set_theta_direction(-1)
        ax.set_title(t, fontsize=9, pad=18)
        ax.set_rlim(0, 100)
    a1.legend(loc="lower left", bbox_to_anchor=(-0.35, -0.12), fontsize=7.5)
    fig.suptitle("Intensité du clignotant avant (cd), LED typ. 4,5 cd@140 mA → 94 mA, froid, T = 1 (droite = extérieur / haut)", fontsize=10, y=1.08)
    fig.savefig(HERE / "fig_polaires.png", dpi=150, bbox_inches="tight")
    plt.close(fig)

    # 3. balayage fumée : intensité axiale avant vs T
    fig, ax = plt.subplots(figsize=(8, 4.6))
    Ts = np.linspace(0.3, 1.0, 15)
    for n in [n for n in ("clair", "vol_g0_leger", "vol_g0_fort", "vol_g0.6_fort", "vol_g0.85_leger", "vol_g0.85_fort", "fresnelZX_2zones") if n in D]:
        a = D[n]["amb"]
        f = ph.led_flux_per_led("avant_ambre_cat11", "typ")
        ax.plot(Ts, [at(imap(a, unit_weights(a, T)), 0, 0) * f for T in Ts], label=n)
    ax.axhline(90, color="r", ls="--", lw=1)
    ax.text(0.31, 92, "minimum cat. 11 (90 cd)", color="r", fontsize=8)
    ax.axhline(50, color="orange", ls="--", lw=1)
    ax.text(0.31, 52, "minimum cat. 12 arrière (50 cd)", color="orange", fontsize=8)
    ax.set_xlabel("transmission de la fumée T (2,3 mm, dans la masse)")
    ax.set_ylabel("intensité dans l'axe (cd)")
    ax.set_title("Clignotant avant, 12 LED typ. à 94 mA, froid : intensité dans l'axe selon la fumée", fontsize=10)
    ax.legend(fontsize=7.5)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(HERE / "fig_balayage_fumee.png", dpi=150)
    plt.close(fig)

    # 4. grilles conforme / non conforme
    K = 7.1 / 3.55 / ph.K_CUR_AMB      # LED groupe ≥ EA + 140 mA
    for n, T, tag in (("vol_g0.6_fort", 0.6, "actuel"), ("fresnelZX_2zones", 1.0, "propose")):
        if n not in D:
            continue
        a, p = D[n]["amb"], D[n]["pos"]
        mu, mp = imap(a, unit_weights(a, T)), imap(p, unit_weights(p, T))
        f = ph.led_flux_per_led
        if tag == "actuel":
            cases = [("avant ambre cat. 11 — LED min, chaudes", evaluate(mu, "avant_ambre_cat11", f("avant_ambre_cat11", "min", True))),
                     ("avant ambre cat. 11 — LED typ, froides", evaluate(mu, "avant_ambre_cat11", f("avant_ambre_cat11", "typ"))),
                     ("arrière ambre cat. 12, PWM 55 % — LED typ", evaluate(mu, "arriere_ambre_cat12", f("arriere_ambre_cat12", "typ"))),
                     ("blanc position avant, PWM 30 % — typ", evaluate(mp, "avant_blanc_position", f("avant_blanc_position"))),
                     ("rouge position arrière, PWM 25 % — typ", evaluate(mp, "arriere_rouge_position", f("arriere_rouge_position")))]
        else:
            cases = [("avant ambre — LED ≥ EA, 140 mA, min chaudes", evaluate(mu, "avant_ambre_cat11", f("avant_ambre_cat11", "min", True) * K)),
                     ("avant ambre — LED actuelles typ, froides", evaluate(mu, "avant_ambre_cat11", f("avant_ambre_cat11", "typ"))),
                     ("arrière ambre PWM 60 % — LED ≥ EA 140 mA min chaudes", evaluate(mu, "arriere_ambre_cat12", f("arriere_ambre_cat12", "min", True, amber_pwm=0.60) * K)),
                     ("blanc position avant, PWM 55 % — typ", evaluate(mp, "avant_blanc_position", f("avant_blanc_position") * 0.55 / ph.PWM_W)),
                     ("rouge position arrière, PWM 25 % — typ", evaluate(mp, "arriere_rouge_position", f("arriere_rouge_position")))]
        fig, axs = plt.subplots(1, len(cases), figsize=(4.2 * len(cases), 3.5))
        Hs, Vs = [-20, -10, -5, 0, 5, 10, 20], [10, 5, 0, -5, -10]
        for ax, (t, ev) in zip(axs, cases):
            M = np.full((len(Vs), len(Hs)), np.nan)
            for (V, H), (val, need, ok) in ev["pts"].items():
                M[Vs.index(V), Hs.index(H)] = val / need
            ax.imshow(np.where(np.isnan(M), np.nan, (M >= 1).astype(float)), cmap="RdYlGn", vmin=0, vmax=1, aspect="auto")
            for i in range(len(Vs)):
                for j in range(len(Hs)):
                    if not np.isnan(M[i, j]):
                        ax.text(j, i, f"{M[i, j]:.2f}", ha="center", va="center", fontsize=7)
            ax.set_xticks(range(len(Hs)), [f"{h:+d}" for h in Hs], fontsize=7)
            ax.set_yticks(range(len(Vs)), [f"{v:+d}" for v in Vs], fontsize=7)
            ax.set_xlabel("H (°, + = extérieur)   ↑ V (°)", fontsize=7)
            ok = "CONFORME" if ev["ok"] else "NON conforme"
            ax.set_title(f"{t}\naxe {ev['I0']:.1f} cd · pic {ev['peak']:.1f} · min champ {ev['field_min']:.2f} → {ok}", fontsize=7)
        fig.suptitle(f"{R[n]['label']}, fumée T = {T:g} — mesuré / minimum R148 par point (vert ≥ 1)", fontsize=9)
        fig.tight_layout()
        fig.savefig(HERE / f"fig_grille_{tag}.png", dpi=150)
        plt.close(fig)

    # 5. diaphonie : segment 2 seul, profil en X
    fig, ax = plt.subplots(figsize=(10, 3.4))
    for n in [n for n in ("clair", "clair_peigneSLA", "vol_g0.6_fort", "vol_g0.6_fort_peigneSLA", "vol_g0.85_fort") if n in D]:
        a = D[n]["amb"]
        L = lum_map(a, unit_weights(a, 1.0, leds=[4, 5]))
        xc, zc = 0.5 * (XB[1:] + XB[:-1]), 0.5 * (ZB[1:] + ZB[:-1])
        p = ndimage.gaussian_filter1d(L[:, np.abs(zc) <= 1.75].mean(1), 2)
        ax.semilogy(xc, p / p.max(), label=n)
    for x in CELL_EDGES[1:-1]:
        ax.axvline(x, color="k", lw=0.5, ls=":")
    ax.set_ylim(1e-3, 1.5)
    ax.set_xlabel("X (mm)")
    ax.set_ylabel("luminance relative")
    ax.set_title("Diaphonie : seul le segment 3 (LED 4 et 5, case 20-28,6 mm) est allumé", fontsize=10)
    ax.legend(fontsize=7.5)
    ax.grid(alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig(HERE / "fig_diaphonie.png", dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------- tables

def tables(R):
    L = []
    L.append("## Table A — synthèse par lentille (T = 1, fumée dans la masse)\n")
    L.append("| config | sortie | gain axe / LED nues | avant axe typ froid (cd) | avant axe min chaud (cd) | pire point grille / mini (typ froid) | facteur manquant (min chaud) | arrière 55 % typ (cd) | blanc pos. (cd) | rouge pos. axe / pic max-bin (cd) | uniformité max/min | crête/creux X | fuite case suivante |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for n, r in R.items():
        e = r["T1_bulk"]
        miss = 1 / e["av_min_chaud"]["worst_ratio"]
        L.append(f"| {n} | {r['esc_amb']:.0%} | {e['gain_axe']:.2f} | {e['av_typ_froid']['I0']:.1f} | {e['av_min_chaud']['I0']:.1f} | "
                 f"{e['av_typ_froid']['worst_ratio']:.2f} | ×{miss:.1f} | {e['ar_typ_froid']['I0']:.1f} | {e['blanc']['I0']:.1f} | "
                 f"{e['rouge']['I0']:.1f} / {e['rouge_max']['peak']:.1f} | {r['unif_amb']['max_min']:.1f} | {r['unif_amb']['x_peak_valley']:.2f} | "
                 f"{r['crosstalk']['lum_next']:.0%} |")
    L.append("\n## Table B — intensité avant dans l'axe (cd) selon la fumée T (LED typ froid / min chaud), dans la masse | en surface\n")
    L.append("| config | " + " | ".join(f"T={T:g}" for T in T_LIST) + " | T le plus sombre qui passe 90 cd (typ froid / min chaud / max froid) |")
    L.append("|---|" + "---|" * (len(T_LIST) + 1))
    for n, r in R.items():
        cells = []
        for T in T_LIST:
            b, s = r[f"T{T:g}_bulk"], r[f"T{T:g}_surface"]
            cells.append(f"{b['av_typ_froid']['I0']:.0f} / {b['av_min_chaud']['I0']:.0f} \\| {s['av_typ_froid']['I0']:.0f} / {s['av_min_chaud']['I0']:.0f}")
        dt = r["darkest_T"]
        f = lambda v: "aucun" if v is None else f"{v:.2f}"
        L.append(f"| {n} | " + " | ".join(cells) + f" | {f(dt['typ_froid'])} / {f(dt['min_chaud'])} / {f(dt['max_froid'])} |")
    L.append("\n## Table C — position et fuite du blanc vers l'arrière (T = 1)\n")
    L.append("| config | blanc avant axe typ (min-bin) | blanc champ min | rouge arrière axe typ (min-bin) | rouge pic max-bin (≤ 17) | rouge champ min | blanc vers l'arrière : max |H|>90° (cd, où) | max 150-180° (cd) |")
    L.append("|---|---|---|---|---|---|---|---|")
    for n, r in R.items():
        e = r["T1_bulk"]
        lk = r["leak_blanc_arriere"]
        L.append(f"| {n} | {e['blanc']['I0']:.1f} ({e['blanc_min']['I0']:.1f}) {'✅' if e['blanc_min']['ok'] else '❌'} | {e['blanc']['field_min']:.2f} | "
                 f"{e['rouge']['I0']:.1f} ({e['rouge_min']['I0']:.1f}) {'✅' if e['rouge_min']['ok_grid'] else '❌'} | {e['rouge_max']['peak']:.1f} {'✅' if e['rouge_max']['ok_max'] else '❌'} | "
                 f"{e['rouge']['field_min']:.2f} | {lk['max_rear']:.3f} (H {lk['at'][0]:.0f}°, V {lk['at'][1]:.0f}°) | {lk['max_150_180']:.4f} |")
    L.append("\n## Table D — diaphonie (segment k seul, cases 2 à 5, moyenne)\n")
    L.append("| config | lumière vue de face sortant de sa case | vers case suivante | vers case précédente | luminance case suivante / case allumée |")
    L.append("|---|---|---|---|---|")
    for n, r in R.items():
        c = r["crosstalk"]
        L.append(f"| {n} | {c['own']:.0%} | {c['next']:.1%} | {c['prev']:.1%} | {c['lum_next']:.1%} |")
    L.append("\n## Table E — réglages PWM nécessaires (T = 1). Fenêtre [mini groupe faible ; maxi groupe fort]\n")
    L.append("| config | blanc avant (actuel 30 %) | rouge arrière (actuel 25 %, max 17 cd) | ambre arrière cat. 12 (actuel 55 %) : mini LED min chaudes / typ froides | facteur manquant avant (min chaud / typ froid) |")
    L.append("|---|---|---|---|---|")
    pc = lambda v: f"{100 * v:.0f} %"
    for n, r in R.items():
        p = r["pwm"]
        w, rr, am = p["blanc"], p["rouge"], p["ambre_arriere_min_chaud"]
        okw = "✅" if w[0] <= min(w[1], 1) else "❌"
        okr = "✅" if rr[0] <= min(rr[1], 1) else "❌"
        L.append(f"| {n} | {pc(w[0])} … {pc(min(w[1], 9.99))} {okw} | {pc(rr[0])} … {pc(rr[1])} {okr} | {pc(am[0])} / {pc(p['ambre_arriere_typ_froid'][0])} | "
                 f"×{p['ambre_avant_facteur_manquant_min_chaud']:.1f} / ×{p['ambre_avant_facteur_manquant_typ_froid']:.1f} |")
    L.append("\n## Table F — variantes LED × lentille : clignotant avant, LED du groupe le plus faible, chaudes (cas d'homologation)\n")
    L.append("| lentille | LED | axe (cd) | pire point / mini | conforme T = 1 | T le plus sombre conforme | PWM arrière mini (cat. 12) |")
    L.append("|---|---|---|---|---|---|---|")
    for n, r in R.items():
        if not r.get("combos"):
            continue
        for k, c in r["combos"].items():
            dt = "aucun" if c["darkest_T"] is None else f"{c['darkest_T']:.2f}"
            L.append(f"| {n} | {k} | {c['I0']:.0f} | {c['worst']:.2f} | {'✅' if c['ok'] else '❌'} | {dt} | {pc(c['rear_pwm_min'])} |")
    (HERE / "tables.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
