<!-- capsule-fine:entete -->
<a href="../README.md"><picture><source media="(prefers-color-scheme: dark)" srcset="../docs/brand/logo/logo-sombre.svg"><img src="../docs/brand/logo/logo-clair.svg" alt="Capsule Fine" height="40"></picture></a>

# Simulations

Chaque dossier contient ses scripts, ses figures et un rapport qui commence par un résumé.
Les rapports séparent ce qui est **calculé**, ce qui est **estimé** (avec l'hypothèse et sa source) et ce qui ne peut être
confirmé que **sur prototype**.

| Étude | Méthode | Rapport à lire en premier | Verdict v3 |
|---|---|---|---|
| [optique/](optique/) | Lancer de rayons (trimesh + Embree) sur la vraie CAO, grille photométrique R148 | [lens_v3.md](optique/lens_v3.md) | ✅ avant et arrière conformes, perles ±15 % |
| [thermique/](thermique/) | Réseau thermique + différences finies 2,5D, régimes transitoires | [rapport_v3.md](thermique/rapport_v3.md) | ✅ toutes les limites tenues (abaisseur 108 °C / 125) |
| [electrique/](electrique/) | ngspice : impulsions ISO 7637-2 / ISO 16750-2, relais, Monte-Carlo des tolérances | [rapport_v3.md](electrique/rapport_v3.md) | ✅ VLED 8,4 V, marge ≥ 0,16 V de −30 à +100 °C |
| [mecanique/](mecanique/) | Éléments finis 3D (scikit-fem), vibrations, collages, étanchéité | [rapport.md](mecanique/rapport.md) | ✅ avec capot collé à l'époxy : marge ×3,6, > 700 Hz |

Les études ont été faites sur des versions successives de la CAO. Les dossiers `cad_snapshot/` et `cad_v3/` gardent
une copie figée des pièces simulées, pour que chaque résultat reste reproductible.

## Relancer

Depuis la racine du dépôt, après `pip install -r requirements.txt` (ngspice s'installe à part : `brew install ngspice`) :

```bash
cd simulations/optique && ../../.venv/bin/python run_sims.py && ../../.venv/bin/python lens_v3_verif.py   # ~4 min
.venv/bin/python simulations/thermique/v3.py front
cd simulations/electrique && ../../.venv/bin/python pire_cas_v3.py
.venv/bin/python simulations/mecanique/fea3d.py base
```

Le cache des rayons de l'étude optique (`optique/cache/`, ~180 Mo) n'est pas versionné : `run_sims.py` le recrée.
