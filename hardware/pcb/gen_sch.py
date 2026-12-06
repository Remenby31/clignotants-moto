"""Génère le schéma KiCad du clignotant « Lame » (hardware/pcb/avant/clignotant_avant.kicad_sch).

Schéma par étiquettes : chaque broche reçoit une étiquette de réseau. Les symboles viennent
des bibliothèques officielles KiCad, copiés dans lib_symbols (le fichier est autonome).
Lancer : .venv/bin/python hardware/pcb/gen_sch.py
"""
import uuid, copy
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent))
import sexpdata as S
from sexpdata import Symbol as Y

LIB = Path("/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols")
ROOT_UUID = "6f1c2a3e-1d2b-4c5d-9e8f-0a1b2c3d4e5f"
U = lambda: str(uuid.uuid4())

from parts import PARTS, FLAGS, LED_FP
from variant import KDIR, PROJECT, VARIANT

# ---------------------------------------------------------------- lecture des bibliothèques
_cache = {}
def lib(name):
    if name not in _cache:
        _cache[name] = S.loads((LIB / f"{name}.kicad_sym").read_text())
    return _cache[name]

def find(tree, name):
    for e in tree[1:]:
        if isinstance(e, list) and e and e[0] == Y("symbol") and e[1] == name:
            return e
    raise KeyError(name)

def flat_symbol(lib_id):
    """Symbole autonome nommé 'Lib:Nom' (résout 'extends')."""
    libname, name = lib_id.split(":")
    t = lib(libname)
    s = copy.deepcopy(find(t, name))
    ext = [e for e in s if isinstance(e, list) and e and e[0] == Y("extends")]
    if ext:
        base = copy.deepcopy(find(t, ext[0][1]))
        props = {e[1]: e for e in s if isinstance(e, list) and e and e[0] == Y("property")}
        out = [Y("symbol"), name]
        for e in base[2:]:
            if isinstance(e, list) and e and e[0] == Y("property") and e[1] in props:
                out.append(props.pop(e[1]))
            elif isinstance(e, list) and e and e[0] == Y("symbol"):
                e[1] = e[1].replace(ext[0][1], name, 1); out.append(e)
            else:
                out.append(e)
        out[2:2] = list(props.values())
        s = out
    s[1] = f"{libname}:{name}"
    return s

def pins_of(sym):
    res = {}
    def walk(x):
        if isinstance(x, list):
            if x and x[0] == Y("pin"):
                at = num = None
                for e in x:
                    if isinstance(e, list) and e:
                        if e[0] == Y("at"): at = e[1:]
                        if e[0] == Y("number"): num = e[1]
                res[num] = at
            for y in x: walk(y)
    walk(sym)
    return res

# ---------------------------------------------------------------- écriture
def fnt(size=1.27): return [Y("effects"), [Y("font"), [Y("size"), size, size]]]

def prop(name, val, x, y, hide=False):
    eff = fnt()
    if hide: eff.append([Y("hide"), Y("yes")])
    return [Y("property"), name, val, [Y("at"), x, y, 0], eff]

def label(net, x, y, pin_angle):
    # la broche part du point de connexion vers le corps ; l'étiquette part dans l'autre sens
    ang, just = {0: (0, "right"), 180: (0, "left"), 90: (270, "right"), 270: (90, "right")}[int(pin_angle) % 360]
    if int(pin_angle) % 360 == 90: ang, just = (90, "right")   # broche du bas : texte vers le bas
    if int(pin_angle) % 360 == 270: ang, just = (90, "left")   # broche du haut : texte vers le haut
    return [Y("label"), net, [Y("at"), round(x, 2), round(y, 2), ang], [Y("fields_autoplaced"), Y("yes")],
            [Y("effects"), [Y("font"), [Y("size"), 1.27, 1.27]], [Y("justify"), Y(just), Y("bottom")]], [Y("uuid"), U()]]

def noconnect(x, y):
    return [Y("no_connect"), [Y("at"), round(x, 2), round(y, 2)], [Y("uuid"), U()]]

def instance(ref, lib_id, value, fp, lcsc, x, y, unit=1, power=False):
    nobom = power or lib_id == "Connector:TestPoint"      # pastilles : rien à poser chez JLC
    sym = [Y("symbol"), [Y("lib_id"), lib_id], [Y("at"), x, y, 0], [Y("unit"), unit],
           [Y("exclude_from_sim"), Y("no")], [Y("in_bom"), Y("no") if nobom else Y("yes")],
           [Y("on_board"), Y("no") if power else Y("yes")], [Y("dnp"), Y("no")], [Y("uuid"), U()],
           prop("Reference", ref, x + 3, y - 5, hide=power), prop("Value", value, x + 3, y + 5, hide=power),
           prop("Footprint", fp, x, y, hide=True), prop("Datasheet", "~", x, y, hide=True),
           prop("Description", "", x, y, hide=True)]
    if lcsc: sym.append(prop("LCSC", lcsc, x, y, hide=True))
    return sym

def g(v): return round(round(v / 2.54) * 2.54, 2)

def main():
    syms, items, used = {}, [], {}
    for ref, lib_id, value, fp, lcsc, pinmap, (x, y) in PARTS:
        x, y = g(x), g(y)
        if lib_id not in syms: syms[lib_id] = flat_symbol(lib_id)
        pins = pins_of(syms[lib_id])
        inst = instance(ref, lib_id, value, fp, lcsc, x, y)
        for num in pins: inst.append([Y("pin"), num, [Y("uuid"), U()]])
        inst.append([Y("instances"), [Y("project"), PROJECT, [Y("path"), f"/{ROOT_UUID}", [Y("reference"), ref], [Y("unit"), 1]]]])
        items.append(inst)
        for num, (px, py, pa) in pins.items():
            ax, ay = x + px, y - py
            net = pinmap.get(num, "__missing__")
            if net == "__missing__": raise SystemExit(f"{ref} pin {num} sans réseau")
            items.append(noconnect(ax, ay) if net is None else label(net, ax, ay, pa))
            if net: used.setdefault(net, []).append(f"{ref}.{num}")
    syms["power:PWR_FLAG"] = flat_symbol("power:PWR_FLAG")
    for ref, net, (x, y) in FLAGS:
        x, y = g(x), g(y)
        inst = instance(ref, "power:PWR_FLAG", "PWR_FLAG", "", "", x, y, power=True)
        inst.append([Y("pin"), "1", [Y("uuid"), U()]])
        inst.append([Y("instances"), [Y("project"), PROJECT, [Y("path"), f"/{ROOT_UUID}", [Y("reference"), ref], [Y("unit"), 1]]]])
        items.append(inst); items.append(label(net, x, y, 90))
    texts = [[Y("text"), t, [Y("at"), x, y, 0], fnt(2.0 if i == 0 else 1.5) + [[Y("justify"), Y("left")]], [Y("uuid"), U()]] for i, (t, x, y) in enumerate([
        (f"Clignotant « Capsule Fine » MT-07 · v3 · carte {VARIANT.upper()} · copie de TI TIDA-01007 + feu de position (3 fils)", 20, 12),
        ("Entrée + protections", 25, 22), ("Abaisseur 6 V (LED)", 120, 22), ("3,3 V logique", 35, 105),
        ("Micro-contrôleur : relance le balayage à chaque éclat", 95, 105), ("Pilote LED 8 voies, courant constant (R3)", 180, 105),
        ("12 LED ambre = 6 segments · 6 LED position", 300, 15)])]
    sch = [Y("kicad_sch"), [Y("version"), 20250114], [Y("generator"), "gen_sch.py"], [Y("generator_version"), "1.0"],
           [Y("uuid"), ROOT_UUID], [Y("paper"), "A3"],
           [Y("title_block"), [Y("title"), "Clignotant Lame MT-07"], [Y("rev"), "v1"], [Y("date"), "2026-12-05"]],
           [Y("lib_symbols"), *syms.values()], *texts, *items,
           [Y("sheet_instances"), [Y("path"), "/", [Y("page"), "1"]]]]
    OUT = KDIR; OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{PROJECT}.kicad_sch").write_text(S.dumps(sch, pretty_print=True) if hasattr(S, "dumps") else S.dumps(sch))
    single = {n: p for n, p in used.items() if len(p) == 1}
    print(f"{len(PARTS)} composants, {len(used)} réseaux ; réseaux à une seule broche : {single or 'aucun'}")

if __name__ == "__main__":
    main()
