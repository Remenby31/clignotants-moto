"""Modèles ngspice de la carte + lanceur (ngspice -b). Les netlists écrites sont gardées dans spice/ pour relecture."""
import math, subprocess, pathlib
import numpy as np
import params as P

HERE = pathlib.Path(__file__).parent
SPICE = HERE / "spice"
SPICE.mkdir(exist_ok=True)


def models(vbr=38.65, t=25.0, vset=None, iset=0.100, vf_pair=4.34, vknee=0.88, nseg=6, i3v3=P.I_3V3):
    """Bibliothèque : TVS bidirectionnel ajusté, Schottky, abaisseur moyenné, charge LED."""
    vset = vset or P.vled()
    vbr_t = vbr * (1 + P.TVS_TC * (t - 25))
    return f"""
* ---- SMF33CA bidirectionnel : I = 1 mA * exp((|V|-Vbr)/Vk) en série avec Rs (passe par 1 mA @ Vbr et 3,8 A @ 53,3 V pour Vbr max)
.subckt tvs a b
Rs a m {P.TVS_RS:.4f}
Bx x 0 V = (abs(V(m,b))-{vbr_t:.4f})/{P.TVS_VK}
Rx x 0 1meg
Bt m b I = sgn(V(m,b))*1e-3*((V(x)>10) ? 22026.47*(1+V(x)-10) : exp(V(x)))
Cj a b {P.TVS_CJ}
.ends
* ---- DS110W : VF ≈ 0,57 V @ 0,3 A, 0,76 V @ 1 A (max fiche 0,85 V)
.model ds110w D(IS=2e-7 N=1.4 RS=0.2 BV=110 IBV=1m CJO=60p M=0.5 VJ=0.5)
* ---- LMR16006Y moyenné : UVLO à hystérésis, démarrage progressif, régulation, chute en saturation, limite de courant,
*      courant d'entrée = (Pout + pertes)/Vin. Ne descend pas de courant (pas de puits) ; OVTP implicite.
.subckt lmr16006 vin vout gnd
Vone one gnd 1
S1 one en vin gnd suvlo
Ren en gnd 1meg
.model suvlo sw vt={(P.BUCK_UVLO_R + P.BUCK_UVLO_F) / 2} vh={(P.BUCK_UVLO_R - P.BUCK_UVLO_F) / 2} ron=1 roff=1e10
Css ss gnd 1n
Bss gnd ss I = (V(en)>0.5) ? (1-V(ss))/{P.BUCK_TSS / 3 / 1e-9:.6g} : -V(ss)/10k
Bil il gnd V = (V(en)>0.5) ? max(0, min({P.BUCK_ILIM_TYP}, min(50*({vset:.4f}*min(V(ss)/0.95,1)-V(vout)), ({P.BUCK_DMAX}*V(vin)-V(vout))/{P.BUCK_RDS + P.L_DCR}))) : 0
Ril il gnd 1meg
Bout gnd vout I = V(il)
Bd d gnd V = min(max(V(vout),0)/max(V(vin),1), 1)
Rd d gnd 1meg
Bin vin gnd I = (V(en)>0.5) ? (max(V(vout),0)*V(il) + V(il)*V(il)*({P.BUCK_RDS}*V(d)+{P.L_DCR}) + {P.BUCK_VD}*V(il)*(1-V(d)) + 0.5*V(vin)*V(il)*{P.BUCK_TSW*P.BUCK_FSW} + {P.BUCK_PFIX})/max(V(vin),1) : V(vin)/200k
.ends
* ---- charge sur VLED : {nseg} segments de 2 LED ambre (Iset {iset*1e3:.1f} mA, VF paire {vf_pair:.2f} V, coude pilote {vknee:.2f} V)
*      + 3,3 V (MCP1703 → ATtiny402 + STP16CP05 IDD)
.subckt load vled gnd gate
Bamb vled gnd I = V(gate)*{nseg * iset}*tanh(max(V(vled)-{vf_pair:.4f},0)/{vknee / 2:.4f})
B33 vled gnd I = {i3v3}*min(1, max(V(vled),0)/2.5)
.ends
"""


def board(inp_turn="turn", inp_pos="pos", gate=None):
    """Carte : entrées → TVS → Schottky → VIN → C1/C2 → abaisseur → VLED (C4/C5) → charge. Ampèremètres V*."""
    return f"""
VAt2 {inp_turn} t2a 0
XD2 t2a 0 tvs
VAt5 {inp_pos} t5a 0
XD5 t5a 0 tvs
VAd1 {inp_turn} d1a 0
D1 d1a vin ds110w
VAd4 {inp_pos} d4a 0
D4 d4a vin ds110w
R4 {inp_turn} vsense {P.R4}
R5 vsense 0 {P.R5}
C1 vin c1n {P.C1}
RC1 c1n 0 5m
C2 vin 0 {P.C2}
XU1 vin vled 0 lmr16006
C45 vled c45n {P.C4C5}
RC45 c45n 0 5m
XL vled 0 amber_gate load
""" + (gate or "Vgate amber_gate 0 1\n")


def run(name, netlist, vectors, tstop, tstep="1u", tmax=None, extra=""):
    """Écrit spice/<name>.cir, lance ngspice en mode batch, renvoie dict de numpy arrays (time + vecteurs)."""
    out = HERE / "out" / f"{name}.dat"
    tmax = tmax or tstep
    cir = f"""* {name}
{netlist}
.options method=gear reltol=5e-4 abstol=1e-9 vntol=1e-5 itl4=500 rshunt=1e10
.tran {tstep} {tstop} 0 {tmax}
.control
set wr_singlescale
set wr_vecnames
option numdgt=7
run
wrdata {out} {' '.join(vectors)}
quit
.endc
.end
"""
    out.unlink(missing_ok=True)
    path = SPICE / f"{name}.cir"
    path.write_text(cir)
    r = subprocess.run(["ngspice", "-b", str(path)], capture_output=True, text=True, timeout=600)
    if not out.exists():
        raise RuntimeError(f"ngspice a échoué pour {name}:\n{r.stdout[-3000:]}\n{r.stderr[-3000:]}")
    with open(out) as f:
        header = f.readline().split()
    data = np.loadtxt(out, skiprows=1)
    tend = float(eval(str(tstop).replace("m", "e-3").replace("u", "e-6")))
    if data[-1, 0] < 0.999 * tend:
        raise RuntimeError(f"{name}: ngspice s'est arrêté à t = {data[-1,0]:.4g} s\n{r.stdout[-1500:]}")
    res = {h: data[:, i] for i, h in enumerate(header)}
    res["time"] = res.get("time", data[:, 0])
    return res


def pwl(points):
    """Liste (t, v) → chaîne PWL ngspice."""
    return "PWL(" + " ".join(f"{t:.9g} {v:.6g}" for t, v in points) + ")"


def iso_exp_pulse(t0, us, tr, td, n=120, tail=3.0):
    """Impulsion ISO : montée linéaire 10-90 % en tr, puis décroissance exponentielle jusqu'à 10 % à td (τ = td/ln10)."""
    tau = td / math.log(10)
    pts = [(t0, 0.0), (t0 + tr, us)]
    for k in range(1, n + 1):
        t = (tail * td) * (k / n) ** 2
        pts.append((t0 + tr + t, us * math.exp(-t / tau)))
    return pts
