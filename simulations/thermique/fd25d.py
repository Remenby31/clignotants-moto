"""Modèle C : différences finies « 2,5D » de la capsule (contre-vérification du réseau A).

- Carte : 4 feuilles de cuivre (F.Cu, In1, In2, B.Cu) maillées en X-Z (0,5 x 0,3 mm), reliées entre elles à travers
  le FR4 (préimprégné 0,2 mm, cœur 0,455 mm), sources placées aux vraies positions (gen_pcb.py / hardware/interface-carte-boitier.md).
- Bords de carte -> alu : conductance linéique de la coupe 2D (coupe2d.py), répartie rail -> capot, épaulement/tranche -> corps.
- Boîtier : coque alu 1,2 mm dépliée (X -3..60 x périmètre 38,6 mm, maille 0,5 mm), capot et corps reliés par 2 cordons
  de 7091, lentille PMMA collée dans la fente (|Z| ≤ 2,2), convection naturelle/forcée + rayonnement + soleil par maille.
- Nœuds de jonction : 12 LED ambre, 6 LED position, pilote, abaisseur, 2 diodes.
- Transitoire implicite (Euler arrière), éclats résolus (90/min, 50 %), baisse du firmware lue sur l'ATtiny au début de chaque éclat.

Lancer : .venv/bin/python simulations/thermique/fd25d.py [cas ...]   (cas : b c e a d d2 ; défaut : b c e)
"""
import sys, json, math, time
from dataclasses import replace
from pathlib import Path
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
import params as P
import coupe2d
from reseau import Design, level_from_temp

OUT = Path(__file__).parent / 'out'
OUT.mkdir(exist_ok=True)
mm = 1e-3


class Model:
    def __init__(self, d: Design = Design(), dx=0.5 * mm, dz=0.3 * mm, ds=0.5 * mm):
        self.d = d
        self.e = d.elec or P.Elec()
        if d.i_scale != 1.0:
            self.e = replace(self.e, i_led=self.e.i_led * d.i_scale)
        v = next(v for v in coupe2d.VARIANTS if v.name == d.edge)
        top, bot = coupe2d.solve(v, True), coupe2d.solve(v, False)
        # ---------------- carte
        self.bx = np.arange(P.PCB_X0 + dx / 2, P.PCB_X0 + P.PCB_L, dx)
        zcu = 4.2 * mm - v.cu_clear
        nzb = int(round(2 * zcu / dz)); self.bz = np.linspace(-zcu + zcu / nzb, zcu - zcu / nzb, nzb)
        dzb = 2 * zcu / nzb
        nbx, nbz = len(self.bx), len(self.bz)
        self.nb = nbx * nbz
        fill = [0.60, 0.90, 0.90, 0.45]                 # F.Cu, In1 (GND), In2 (VLED), B.Cu (GND)
        thick = [35e-6, 17.5e-6, 17.5e-6, 35e-6]
        kt = [P.K_CU * t * f for t, f in zip(thick, fill)]
        kt[1] += P.K_FR4_XY * 0.5e-3; kt[2] += P.K_FR4_XY * 0.5e-3
        h_between = [P.K_FR4_Z / 0.2e-3, P.K_FR4_Z / 0.455e-3, P.K_FR4_Z / 0.2e-3]
        # ---------------- coque
        L0, L1 = -3.0 * mm, 60.0 * mm
        self.sx = np.arange(L0 + dx / 2, L1, dx)
        ns = int(round(P.PERIM / ds)); self.ss = (np.arange(ns) + 0.5) * P.PERIM / ns
        dss = P.PERIM / ns
        nsx = len(self.sx)
        self.nshell = nsx * ns
        # nœuds : carte (4 couches), coque, jonctions
        off_shell = 4 * self.nb
        self.junctions = ([f'amb{i}' for i in range(12)] + [f'pos{k}' for k in range(6)] + ['drv', 'buck', 'dcatch', 'din'])
        off_j = off_shell + self.nshell
        self.N = off_j + len(self.junctions)
        self.jidx = {n: off_j + i for i, n in enumerate(self.junctions)}
        bidx = lambda layer, i, j: layer * self.nb + i * nbz + j
        sidx = lambda i, j: off_shell + i * ns + (j % ns)
        self.bidx, self.sidx = bidx, sidx
        rows, cols, vals = [], [], []
        def link(a, b, g):
            rows.extend((a, b)); cols.extend((b, a)); vals.extend((g, g))
        C = np.zeros(self.N)
        # carte : conduction dans le plan + entre couches
        for L in range(4):
            gx = kt[L] * dzb / dx; gz = kt[L] * dx / dzb
            for i in range(nbx):
                for j in range(nbz):
                    a = bidx(L, i, j)
                    if i + 1 < nbx: link(a, bidx(L, i + 1, j), gx)
                    if j + 1 < nbz: link(a, bidx(L, i, j + 1), gz)
                    if L < 3: link(a, bidx(L + 1, i, j), h_between[L] * dx * dzb)
        c_cell = P.C_BOARD / (4 * self.nb)
        C[:4 * self.nb] = c_cell
        # vias thermiques du pilote (4 x 0,2 mm, F.Cu <-> B.Cu)
        g_via = P.K_CU * math.pi * 0.2e-3 * 18e-6 / 1.0e-3
        for dxv in (-1.5, -0.5, 0.5, 1.5):
            i = np.argmin(abs(self.bx - (P.U4_XZ[0] + dxv * mm))); j = np.argmin(abs(self.bz - 0.79 * mm))
            link(bidx(0, i, j), bidx(3, i, j), g_via)
        # coque : régions
        S = self.ss
        theta = (S - 2 * mm) / P.R_OUT
        front = (S >= 2 * mm) & (S <= 19.28 * mm)
        lens_s = front & (np.abs(5.5 * np.cos(theta)) <= 2.2)
        back = S > 21.28 * mm
        psi = (S - 21.28 * mm) / P.R_OUT
        nz = np.where(S < 2 * mm, 1.0, np.where(front, np.cos(theta), np.where(back, -np.cos(psi), 0.0)))
        self.sun_w = np.clip(nz, 0, None)                         # ∑ sun_w ds = 13 mm (projection)
        self.is_lens = np.zeros((nsx, ns), bool); self.is_cover = np.zeros((nsx, ns), bool)
        for i, x in enumerate(self.sx):
            if x >= 4.0 * mm: self.is_lens[i] = lens_s
            if x >= 0.0: self.is_cover[i] = back
        kt_al, kt_lens = P.K_AL * P.WALL, P.K_PMMA * 2.3e-3
        g_glue_c = P.K_GLUE * 1.2e-3 / d.t_glue * dx                 # capot/corps par maille de longueur dx
        g_glue_l = P.K_GLUE * 1.3e-3 / 0.05e-3 * dx                  # lentille/corps
        for i in range(nsx):
            for j in range(ns):
                a = sidx(i, j)
                lens_a, cov_a = self.is_lens[i, j], self.is_cover[i, j]
                C[a] = (P.RHO_C_PMMA * 2.3e-3 if lens_a else P.RHO_AL * P.CP_AL * P.WALL) * dx * dss
                if i + 1 < nsx:
                    l2 = self.is_lens[i + 1, j]
                    if lens_a == l2:
                        k = kt_lens if lens_a else kt_al
                        link(a, sidx(i + 1, j), k * dss / dx)
                    else:   # extrémité intérieure de la lentille (x = 4) : collée
                        link(a, sidx(i + 1, j), P.K_GLUE * 1.3e-3 / 0.05e-3 * dss)
                j2 = (j + 1) % ns
                lens_b, cov_b = self.is_lens[i, j2], self.is_cover[i, j2]
                if lens_a != lens_b:
                    link(a, sidx(i, j2), g_glue_l)
                elif cov_a != cov_b:
                    link(a, sidx(i, j2), g_glue_c)
                else:
                    k = kt_lens if lens_a else kt_al
                    link(a, sidx(i, j2), k * dx / dss)
        # tige inox (6,2 g) : capacité ajoutée à la bague (x < 0)
        collar = [sidx(i, j) for i in range(nsx) if self.sx[i] < 0 for j in range(ns)]
        C[collar] += P.M_STEM * P.CP_STEM / len(collar)
        C[off_shell:off_j][self.is_lens.ravel()] += P.M_COMB * 1400.0 / self.is_lens.sum()
        # carte -> coque par les bords (coupe 2D), maille par maille en X
        def s_at(smm):
            return int(np.argmin(np.abs(((S - smm * mm + P.PERIM / 2) % P.PERIM) - P.PERIM / 2)))
        j_top_rail, j_bot_rail = s_at(38.0), s_at(21.9)
        j_top_body, j_bot_body = s_at(1.0), s_at(20.3)
        exits = [((nbz - 1), top['sinks']['rail'], j_top_rail, (0, 1, 2, 3)),
                 ((nbz - 1), top['sinks']['épaulement'] + top['sinks']['tranche'], j_top_body, (0, 1, 2, 3)),
                 (0, bot['sinks']['rail'], j_bot_rail, (0, 1, 2, 3)),
                 (0, bot['sinks']['tranche'] + bot['sinks']['épaulement'], j_bot_body, (0, 1, 2, 3))]
        for i, x in enumerate(self.bx):
            ish = int(np.argmin(abs(self.sx - x)))
            for jb, gp, js, layers in exits:
                for L in layers:
                    link(bidx(L, i, jb), sidx(ish, js), gp * dx / len(layers))
            # chemins parallèles faibles (air, peigne, rayonnement interne) : B.Cu -> capot, F.Cu -> corps
            for jb in range(nbz):
                link(bidx(3, i, jb), sidx(ish, s_at(30.0)), 0.7 * d.g_parallel / self.nb)
                link(bidx(0, i, jb), sidx(ish, s_at(5.0)), 0.3 * d.g_parallel / self.nb)
        # jonctions
        def cells(layer, xc, zc, hx, hz):
            ii = np.where(np.abs(self.bx - xc) <= hx)[0]; jj = np.where(np.abs(self.bz - zc) <= hz)[0]
            return [bidx(layer, i, j) for i in ii for j in jj]
        self.j_cells = {}
        for i, x in enumerate(P.AMBER_X):
            cl = cells(0, x, P.AMBER_Z, 1.5 * mm, 1.3 * mm); self.j_cells[f'amb{i}'] = cl
            for c in cl: link(self.jidx[f'amb{i}'], c, 1 / d.rth_js / len(cl))
            C[self.jidx[f'amb{i}']] = 0.003
        for k, x in enumerate(P.POS_X):
            cl = cells(0, x, P.POS_Z, 1.3 * mm, 1.5 * mm); self.j_cells[f'pos{k}'] = cl
            for c in cl: link(self.jidx[f'pos{k}'], c, 1 / d.rth_js / len(cl))
            C[self.jidx[f'pos{k}']] = 0.003
        drv_xz = (d.drv_x, P.U4_XZ[1]) if d.drv_x else P.U4_XZ
        for name, (xz, hx, hz, r, c) in dict(drv=(drv_xz, 1.6 * mm, 2.5 * mm, d.rjc_drv, 0.03),
                                              buck=(P.U1_XZ, 1.5 * mm, 1.4 * mm, d.rjb_buck, 0.005),
                                              dcatch=(P.D3_XZ, 1.6 * mm, 0.8 * mm, d.rjb_diode, 0.005),
                                              din=(P.D1_XZ, 1.6 * mm, 0.8 * mm, d.rjb_diode, 0.005)).items():
            cl = cells(3, xz[0], xz[1], hx, hz); self.j_cells[name] = cl
            for cc in cl: link(self.jidx[name], cc, 1 / r / len(cl))
            C[self.jidx[name]] = c
        self.cells_L1 = cells(3, P.L1_XZ[0], P.L1_XZ[1], 2.0 * mm, 2.0 * mm)
        self.cells_U2 = cells(3, P.U2_XZ[0], P.U2_XZ[1], 1.5 * mm, 1.3 * mm)
        self.cells_U3 = cells(3, P.U3_XZ[0], P.U3_XZ[1], 1.0 * mm, 1.0 * mm)
        self.lens_cells = off_shell + np.where(self.is_lens.ravel())[0]
        G = sp.coo_matrix((-np.array(vals), (rows, cols)), shape=(self.N, self.N)).tocsr()
        self.G0 = (G + sp.diags(-np.asarray(G.sum(axis=1)).ravel())).tocsc()
        self.C = C
        self.shell = slice(off_shell, off_j)
        self.area = np.full(self.nshell, dx * dss)
        self.eps = np.where(self.is_lens.ravel(), P.EPS_LENS, P.EPS_BODY)
        self.sun = np.tile(self.sun_w, nsx) * dx * dss
        self.shape = dict(nbx=nbx, nbz=nbz, nsx=nsx, ns=ns)

    # ------------------------------------------------------------------ sources et échanges
    def h_ext(self, T, case):
        Ts = T[self.shell]
        hc = np.array([P.h_conv(t, case.t_amb, case.v_air) for t in (Ts.min(), Ts.mean(), Ts.max())])
        hc = np.interp(Ts, [Ts.min(), Ts.mean(), Ts.max()], hc) if Ts.max() > Ts.min() + 1e-6 else np.full_like(Ts, hc[0])
        Tk, Ta = Ts + 273.15, case.t_amb + 273.15
        hr = self.eps * P.SIGMA * (Tk**2 + Ta**2) * (Tk + Ta)
        return (hc + hr) * self.area

    def _unit_vectors(self):
        N = self.N
        def vec(idx):
            v = np.zeros(N); idx = np.atleast_1d(idx); v[idx] += 1.0 / len(idx); return v
        self.i_amb = np.array([self.jidx[f'amb{i}'] for i in range(12)])
        self.i_pos = np.array([self.jidx[f'pos{k}'] for k in range(6)])
        self.u = dict(amb=vec(self.i_amb), pos=vec(self.i_pos), drv=vec(self.jidx['drv']), buck=vec(self.jidx['buck']),
                      dcatch=vec(self.jidx['dcatch']), din=vec(self.jidx['din']), l1=vec(self.cells_L1),
                      u2=vec(self.cells_U2), lens=vec(self.lens_cells))
        self.u_sun = np.zeros(N); self.u_sun[self.shell] = P.ALPHA_SUN * self.sun
        self.i_cov_notlens = np.arange(self.shell.start, self.shell.stop)[~self.is_lens.ravel()]

    def sources(self, T, mode, level, case):
        if not hasattr(self, 'u'):
            self._unit_vectors()
        tj = T[self.i_amb].mean() if mode == 'flash_on' else T[self.i_pos].mean()
        p = P.power(mode, level, tj, self.e)
        u = self.u
        q = (p['led'] * (u['amb'] if mode == 'flash_on' else u['pos']) + p['drv'] * u['drv'] + p['buck_ic'] * u['buck']
             + p['d_catch'] * u['dcatch'] + p['d_in'] * u['din'] + p['l1'] * u['l1'] + (p['ldo'] + p['logic']) * u['u2']
             + p['lens'] * u['lens'] + case.solar * self.u_sun)
        return q, p

    def chip(self, T):
        return T[self.cells_U3].mean()

    def probes(self, T):
        if not hasattr(self, 'u'):
            self._unit_vectors()
        amb, pos = T[self.i_amb], T[self.i_pos]
        Ts = T[self.i_cov_notlens]
        return dict(led_amb_max=float(amb.max()), led_amb_mean=float(amb.mean()), led_amb_hot=int(np.argmax(amb)),
                    led_pos_max=float(pos.max()), drv=float(T[self.jidx['drv']]), buck=float(T[self.jidx['buck']]),
                    dcatch=float(T[self.jidx['dcatch']]), din=float(T[self.jidx['din']]), chip=float(self.chip(T)),
                    board_max=float(T[:4 * self.nb].max()), shell_max=float(Ts.max()),
                    shell_min=float(Ts.min()), lens_max=float(T[self.lens_cells].max()))

    # ------------------------------------------------------------------ résolution
    def steady(self, case, mode, level=1.0, T=None):
        T = np.full(self.N, case.t_amb + 10.0) if T is None else T.copy()
        for it in range(30):
            H = np.zeros(self.N); H[self.shell] = self.h_ext(T, case)
            if mode == 'flash_avg':
                q1, _ = self.sources(T, 'flash_on', level, case); q0, _ = self.sources(T, 'flash_off', level, case)
                q = 0.5 * (q1 + q0)
            else:
                q, _ = self.sources(T, mode, level, case)
            q = q + H * case.t_amb
            Tn = spla.spsolve((self.G0 + sp.diags(H)).tocsc(), q)
            if np.max(np.abs(Tn - T)) < 0.01:
                T = Tn; break
            T = Tn
        return T

    def transient(self, case, dt=1 / 30, t_refactor=10.0, record_every=2.0, T0=None, derating=True):
        T = T0.copy() if T0 is not None else (self.steady(case, case.pre_mode) if case.pre_mode != 'off'
                                              else self.steady(case, 'off'))
        period = 60.0 / 90.0
        steps = int(round(case.duration / dt))
        Cdt = self.C / dt
        lu, t_next_fact = None, 0.0
        level, on_prev, next_upd = 1.0, False, 0.0
        rec, maxes, win = [], {}, {}
        next_rec = 0.0
        for k in range(steps + 1):
            t = k * dt
            if case.mode == 'flash':
                on = (t % period) < period / 2 - 1e-9
                mode = 'flash_on' if on else 'flash_off'
                if on and not on_prev and derating:
                    level = level_from_temp(self.chip(T), self.d)
                on_prev = on
            else:
                mode = 'position'
                if derating and t >= next_upd:
                    level = level_from_temp(self.chip(T), self.d); next_upd = t + 2.0
            if t >= t_next_fact:
                H = np.zeros(self.N); H[self.shell] = self.h_ext(T, case)
                lu = spla.splu((self.G0 + sp.diags(H) + sp.diags(Cdt)).tocsc(), permc_spec='MMD_AT_PLUS_A')
                t_next_fact = t + t_refactor
            q, p = self.sources(T, mode, level, case)
            if k > 0:
                T = lu.solve(q + H * case.t_amb + Cdt * T)
            pr = self.probes(T)
            for kk, vv in pr.items():
                if isinstance(vv, float):
                    maxes[kk] = max(maxes.get(kk, -1e9), vv)
                    win[kk] = max(win.get(kk, -1e9), vv)
            if t >= next_rec - 1e-9:      # maximum de la fenêtre = enveloppe des crêtes d'éclat
                win.update(t=t, level=level, heat=p['heat'], shell_min=pr['shell_min'], led_amb_mean=pr['led_amb_mean'])
                rec.append(win); win = {}; next_rec += record_every
        return T, rec, maxes, level

    # ------------------------------------------------------------------ figures
    def plot_map(self, T, title, fname):
        import matplotlib; matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        s = self.shape
        fig, axs = plt.subplots(3, 1, figsize=(10, 8.6), constrained_layout=True,
                                gridspec_kw=dict(height_ratios=[1, 1, 2.2]))
        vmin = T[self.shell].min(); vmax = max(T[:4 * self.nb].max(), max(T[self.jidx[n]] for n in self.junctions))
        ext = [self.bx[0] * 1e3, self.bx[-1] * 1e3, self.bz[0] * 1e3, self.bz[-1] * 1e3]
        for ax, L, nm in ((axs[0], 0, 'carte, face avant F.Cu (LED)'), (axs[1], 3, 'carte, face arrière B.Cu (composants)')):
            im = ax.imshow(T[L * self.nb:(L + 1) * self.nb].reshape(s['nbx'], s['nbz']).T, origin='lower', extent=ext,
                           aspect='auto', cmap='inferno', vmin=vmin, vmax=vmax)
            ax.set_title(nm, fontsize=9); ax.set_ylabel('Z (mm)')
            if L == 0:
                for i, x in enumerate(P.AMBER_X):
                    ax.text(x * 1e3, P.AMBER_Z * 1e3, f"{T[self.jidx[f'amb{i}']]:.0f}", ha='center', va='center', fontsize=6.5, color='c')
                for k, x in enumerate(P.POS_X):
                    ax.text(x * 1e3, P.POS_Z * 1e3, f"{T[self.jidx[f'pos{k}']]:.0f}", ha='center', va='center', fontsize=6.5, color='w')
            else:
                for nm2, xz in (('pilote', P.U4_XZ), ('abaiss.', P.U1_XZ), ('ATtiny', P.U3_XZ), ('diode', P.D3_XZ)):
                    key = dict(pilote='drv', abaiss='buck', diode='dcatch').get(nm2.rstrip('.'))
                    val = T[self.jidx[key]] if key else self.chip(T)
                    ax.text(xz[0] * 1e3, xz[1] * 1e3, f"{nm2}\n{val:.0f}", ha='center', va='center', fontsize=6.5, color='c')
        axs[0].text(0.995, 0.97, 'chiffres = jonctions (°C)', transform=axs[0].transAxes, ha='right', va='top', fontsize=7, color='w')
        Ts = T[self.shell].reshape(s['nsx'], s['ns']).T
        im = axs[2].imshow(Ts, origin='lower', extent=[self.sx[0] * 1e3, self.sx[-1] * 1e3, 0, P.PERIM * 1e3],
                           aspect='auto', cmap='inferno', vmin=vmin, vmax=vmax)
        for yv, t in ((1, 'méplat haut'), (10.6, 'lentille (avant)'), (20.3, 'méplat bas'), (30, 'capot arrière')):
            axs[2].text(1, yv, t, fontsize=7, color='c')
        axs[2].set_title('boîtier déplié (périmètre de la gélule)', fontsize=9)
        axs[2].set_xlabel('X (mm) — 0 = bague côté moto, 60 = bout'); axs[2].set_ylabel('périmètre (mm)')
        fig.colorbar(im, ax=axs, label='°C', shrink=0.8)
        fig.suptitle(title, fontsize=10)
        fig.savefig(OUT / fname, dpi=130); plt.close(fig)


def run(cases, d=Design(), tag=''):
    t0 = time.time()
    m = Model(d)
    print(f"maillage : {m.N} nœuds, construit en {time.time()-t0:.1f} s")
    allres = {}
    cases_all = dict(P.CASES)
    cases_all['e'] = P.Case('e', 23.0, 0.0, 0.0, 'flash', 1800.0, pre_mode='off', label='(e) R148 : 30 min, 23 °C, air calme')
    for key in cases:
        c = cases_all[key]
        for der in (True, False):
            t1 = time.time()
            dt = 1.0 if c.mode != 'flash' else (1 / 15 if c.duration > 900 else 1 / 30)
            T, rec, mx, lvl = m.transient(c, dt=dt, derating=der)
            r = dict(max=mx, level_end=lvl, rec=rec)
            allres[f'{key}_{"avec" if der else "sans"}'] = r
            print(f"{c.label[:60]:60s} {'avec' if der else 'sans'} : LED max {mx['led_amb_max'] if c.mode=='flash' else mx['led_pos_max']:.0f} "
                  f"(moy {rec[-1]['led_amb_mean']:.0f})  pilote {mx['drv']:.0f}  abaisseur {mx['buck']:.0f}  diodes {max(mx['dcatch'], mx['din']):.0f}  "
                  f"ATtiny {mx['chip']:.0f}  boîtier {mx['shell_max']:.0f} (min {rec[-1]['shell_min']:.0f})  lentille {mx['lens_max']:.0f}  "
                  f"niveau fin {lvl*100:.0f} %  [{time.time()-t1:.0f} s]")
            if der and key in ('b', 'c', 'e'):
                m.plot_map(T, f"Modèle C, fin du cas {c.label} (avec baisse firmware)", f'carte_temp_{key}{tag}.png')
    return allres


if __name__ == '__main__':
    cases = sys.argv[1:] or ['b', 'c', 'e']
    res = run(cases)
    slim = {k: dict(max=v['max'], level_end=v['level_end'],
                    curve=[{kk: (float(vv) if not isinstance(vv, int) else vv) for kk, vv in r.items()} for r in v['rec']])
            for k, v in res.items()}
    fn = OUT / f"fd25d_{'_'.join(cases)}.json"
    json.dump(slim, open(fn, 'w'))
    print('->', fn)
