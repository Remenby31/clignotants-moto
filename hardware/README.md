<!-- capsule-fine:entete -->
<a href="../README.md"><picture><source media="(prefers-color-scheme: dark)" srcset="../docs/brand/logo/logo-sombre.svg"><img src="../docs/brand/logo/logo-clair.svg" alt="Capsule Fine" height="40"></picture></a>

# Matériel

Tout est généré par script. Ne modifiez pas les fichiers KiCad ou STEP à la main : modifiez le script qui les produit, puis relancez-le.

## Carte électronique (`pcb/`)

| Fichier | Rôle |
|---|---|
| `parts.py` | Nomenclature et réseaux : **la source de vérité** (références LCSC comprises) |
| `variant.py` | Choisit la variante avec `VARIANT=avant` ou `VARIANT=arriere` |
| `gen_sch.py` | Écrit le schéma KiCad depuis `parts.py` |
| `gen_pcb.py` | Écrit la carte : contour, placement, règles JLC, zones |
| `route.py`, `route_finish.py`, `mini_route.py` | Routage : plans internes, Freerouting, puis petit routeur A* pour les dernières liaisons |
| `fab.sh` | Panneau KiKit et fichiers JLCPCB d'une variante (`fab/avant/`, `fab/arriere/`) |
| `fab_combine.py` | Panneau commun avant + arrière et ses fichiers JLCPCB (`fab/combine/`), pour une seule commande |
| `tools/jlc.py` | Cherche une pièce dans le catalogue JLC/LCSC (stock, prix) |
| `lib/clignotant.pretty` | Empreintes : OSRAM SYNIOS P2720 (et sa version à polarité inversée `_KR`), bande thermique |

KiCad 10 est nécessaire. Les scripts `gen_pcb.py` et `route*.py` tournent avec le Python de KiCad (module `pcbnew`) :

```bash
KP=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3   # macOS
VARIANT=arriere $KP hardware/pcb/gen_pcb.py
```

`gen_pcb.py` repart d'une carte vide : il efface le routage. Pour un simple contrôle, lancez seulement le DRC.

Outils externes (non versionnés, à installer) :
- **KiKit** : `uv pip install --python $KP --target hardware/pcb/tools/pylib kikit`
- **Freerouting 2.6** (Java ≥ 25) : le `.jar` va dans `hardware/pcb/tools/`

## Boîtier (`boitier/`)

| Fichier | Rôle |
|---|---|
| `boitier_fine.py` | CAO build123d de la Capsule Fine v3.4 → `out/*.step`, `out/*.stl`, rendus, `checks.txt`, `NOTES.md` |
| `lens_v3/make_lens.py` | Lentille à micro-optiques (12 lentilles asphériques + bandes de position), avant et arrière |
| `collision_carte.py` | Charge le STEP de la vraie carte KiCad et vérifie qu'aucune pièce ne la touche (0,00000 mm³) |

Le contrat entre les deux (positions des LED, repères, cotes) : [`interface-carte-boitier.md`](interface-carte-boitier.md).
