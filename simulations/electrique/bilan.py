"""Bilan de puissance en régime établi (même loi de pertes que le modèle ngspice moyenné).
Usage : ../../.venv/bin/python bilan.py → out/bilan.json"""
import json, math
import params as P

def point(vbus, iled=6 * 0.100, vled=P.vled()):
    iout = iled + P.I_3V3
    vf_d1 = 1.4 * 0.02585 * math.log(1 + 0.33 / 2e-7) + 0.2 * 0.33      # VF DS110W du modèle à ~0,33 A
    vin = vbus - vf_d1
    d = min(vled / vin, 1)
    p_hs = iout ** 2 * P.BUCK_RDS * d
    p_sw = 0.5 * vin * iout * P.BUCK_TSW * P.BUCK_FSW
    p_diode = P.BUCK_VD * iout * (1 - d)
    p_l = iout ** 2 * P.L_DCR
    pout = vled * iout
    pin = pout + p_hs + p_sw + p_diode + p_l + P.BUCK_PFIX
    iin = pin / vin
    return dict(vbus=vbus, vin=round(vin, 2), duty=round(d, 3), t_on_ns=round(d / P.BUCK_FSW * 1e9, 0), pout=round(pout, 2),
                p_ic=round(p_hs + p_sw + P.BUCK_PFIX, 3), p_diode=round(p_diode, 3), p_l=round(p_l, 3),
                eta=round(pout / pin, 3), iin=round(iin, 3), p_d1=round(iin * vf_d1, 3),
                dT_lmr_jedec=round((p_hs + p_sw + P.BUCK_PFIX) * 102, 1), p_total_board=round(pin + iin * vf_d1, 2))

out = [point(v) for v in (9.0, 11.0, 12.5, 14.4, 14.9, 18.0, 26.0, 35.0)]
json.dump(out, open("out/bilan.json", "w"), indent=1)
for r in out:
    print(r)
