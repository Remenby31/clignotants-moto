"""Compromis Fresnel + dépoli plus fort (P2720) : intensité vs ondulation. Ajoute les entrées à design_space.json."""
import json
from pathlib import Path

import numpy as np

import analyse as A
import design_space as DS
from tracer import emit, trace

HERE = Path(__file__).parent


def main():
    A.ZB = np.arange(-5.25, 5.2501, 0.25)
    res = json.loads((HERE / "design_space.json").read_text())
    rng = np.random.default_rng(13)
    for band in (4.4, 6.0, 8.0):
        scene, geo = DS.build(band, "P2720")
        base = DS.lens_cfgs(band, "P2720", geo)["fresnel"]
        for sig in (10, 15, 20, 30):
            cfg = {**base, "surf_sigma_deg": float(sig), "max_iter": 1500}
            pos, d, src = emit(np.c_[DS.XA, np.full(12, geo["za"])], 60000, rng, emit_r=DS.LEDS["P2720"]["er"], led_top=DS.LEDS["P2720"]["h"])
            m = DS.metrics(DS.to_rays(trace(*scene, pos, d, src, cfg, rng)), None, band)
            m.update(geo)
            res[f"{band:g}|P2720|fresnel_s{sig}"] = m
            print(f"bande {band:4.1f} σ {sig:2d}°  pire/éq {m['worst_eq']:.2f} cd/(lm/LED)  ondulation ±{m['dot']:.0%}  hauteur {m['fill']:.0%}", flush=True)
    (HERE / "design_space.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
