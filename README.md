<div align="center">

<img src="docs/brand/banniere-readme.png" alt="Capsule Fine · clignotants moto open source" width="100%">

**Clignotants LED séquentiels open source pour moto, avec feu de position intégré.**<br>
Une seule ligne de lumière, uniforme, dans 60 × 11 × 13 mm d'alu noir mat.

[![Matériel : CERN-OHL-S-2.0](https://img.shields.io/badge/mat%C3%A9riel-CERN--OHL--S--2.0-FF9A1F?labelColor=121418)](LICENSES/CERN-OHL-S-2.0.txt)
[![Logiciel : MIT](https://img.shields.io/badge/logiciel-MIT-FF9A1F?labelColor=121418)](LICENSES/MIT.txt)
[![Docs : CC BY-SA 4.0](https://img.shields.io/badge/docs-CC%20BY--SA%204.0-FF9A1F?labelColor=121418)](LICENSES/CC-BY-SA-4.0.txt)
[![firmware](https://github.com/Remenby31/clignotants-moto/actions/workflows/firmware.yml/badge.svg)](https://github.com/Remenby31/clignotants-moto/actions/workflows/firmware.yml)
<br>
![KiCad 10](https://img.shields.io/badge/KiCad-10-3A3F48?labelColor=121418)
![DRC 0](https://img.shields.io/badge/DRC-0%20erreur-1F9D55?labelColor=121418)
![ATtiny402](https://img.shields.io/badge/MCU-ATtiny402-3A3F48?labelColor=121418)
![build123d](https://img.shields.io/badge/CAO-build123d-3A3F48?labelColor=121418)
![Statut](https://img.shields.io/badge/statut-prototype%20%C3%A0%20fabriquer-FF9A1F?labelColor=121418)

**[Voir en 3D](https://remenby31.github.io/clignotants-moto/)** ·
**[Notice de montage](https://remenby31.github.io/clignotants-moto/docs/notice/)** ·
[Fabriquer les siens](docs/fabrication.md) ·
[Toutes les docs](docs/README.md) ·
[Kit de marque](https://remenby31.github.io/clignotants-moto/docs/brand/) ·
[English](README.en.md)

</div>

---

> [!WARNING]
> **Pas homologué pour la route.** Ces feux n'ont pas de marquage E. En France, rouler avec, c'est une amende de 3e classe
> (68 €) et parfois une contre-visite au contrôle technique. Les calculs visent quand même les exigences des
> règlements ONU R148 et R53 (détails dans [docs/recherche/legal.md](docs/recherche/legal.md)).
>
> **Pas encore fabriqué.** Tout est prêt à commander, et tout a été vérifié en simulation. Le premier prototype reste à faire :
> les essais à mener sont listés dans [docs/essais-et-risques.md](docs/essais-et-risques.md).

## Pourquoi

<p align="center"><img src="docs/images/demo.gif" alt="Feu de position blanc, puis balayage ambre ; puis version arrière, feu rouge et balayage" width="720"></p>

La plupart des clignotants séquentiels du commerce montrent une rangée de points. Celui-ci vise l'inverse :
une lentille à micro-optiques étale 12 LED en une seule bande continue, qui balaie de l'intérieur vers l'extérieur en 120 ms.
Au repos, la même bande sert de feu de position, blanc à l'avant et rouge à l'arrière.

<div align="center">
<img src="docs/images/trois-etats.png" alt="Trois états : position blanche à l'avant, clignotant ambre, position rouge à l'arrière" width="720">
<br><sub>Position avant (blanc) · clignotant (ambre, 12 « perles » fondues) · position arrière (rouge)</sub>
</div>

## Points forts

- **Séquentiel conforme R148 en simulation.** 6 segments, plein en 120 ms (limite 200 ms). L'ambre avant garde 20 % de marge sur toute la grille photométrique, avec les LED les plus faibles et à chaud.
- **Feu de position intégré.** 6 LED dédiées et une nervure blanche qui sépare les deux lumières dans la même lentille.
- **Aucun réglage moto.** Il se branche sur le fil du clignotant d'origine et sur un fil +12 V de position. Le programme démarre à chaque éclat du relais.
- **Robuste.** Il tient les pics ISO 7637 et l'inversion de polarité, baisse sa puissance tout seul au-dessus de 85 °C, et a une première fréquence propre au-dessus de 700 Hz.
- **Entièrement en code.** Schéma, carte, boîtier, lentille et simulations sont générés par des scripts Python relançables.

## Comment c'est fait

<p align="center"><img src="docs/images/eclate.png" alt="Vue éclatée du boîtier" width="720"></p>

| Pièce | Matière |
|---|---|
| Corps + capot | alu 6061 usiné, anodisé noir mat (prototype : nylon MJF noir) |
| Lentille | PMMA clair poli, 12 lentilles asphériques, une par LED |
| Peigne + nervure | résine blanche : cloisons entre segments |
| Carte | 4 couches, 51,5 × 8,4 × 1,0 mm |
| Fixation | tige M8 × 1,25 creuse inox, rondelle rigide |

Les cotes viennent de [`hardware/boitier/boitier_fine.py`](hardware/boitier/boitier_fine.py) (build123d).
Le contrat carte ↔ boîtier est dans [`hardware/interface-carte-boitier.md`](hardware/interface-carte-boitier.md).

### L'électronique

```mermaid
flowchart LR
    T["Fil clignotant<br>+12 V pulsé"] --> P["Protections<br>TVS 400 W · diodes"]
    Q["Fil position<br>+12 V fixe"] --> P
    P --> B["Abaisseur<br>LMR16006Y · 8,4 V"]
    B --> D["Pilote 16 voies<br>STP16CP05 · 90 mA"]
    B --> M["ATtiny402<br>balayage · PWM · T°"]
    M -- "16 bits + PWM /OE" --> D
    D --> A["12 LED ambre<br>6 segments"]
    D --> W["6 LED position<br>blanc ou rouge"]
    T -. "détection d'éclat" .-> M
```

Architecture reprise de la référence TI [TIDA-01007](https://www.ti.com/tool/TIDA-01007). Détails et chiffres :
[`hardware/pcb/architecture.md`](hardware/pcb/architecture.md).

<p align="center">
<img src="docs/images/carte/pcb_avant_top.png" alt="Carte, face LED" width="49%">
<img src="docs/images/carte/pcb_avant_bottom.png" alt="Carte, face composants" width="49%">
<br><sub>Carte avant : face LED (12 ambre + 6 position) · face composants (alimentation, ATtiny402, pilote)</sub>
</p>

## Vérifié avant fabrication

Quatre études ont été faites avant la première commande, chacune avec ses scripts et son rapport.

| Étude | Résultat | Rapport |
|---|---|---|
| **Optique** (lancer de rayons sur la vraie CAO) | ✅ Grille R148 passée à l'avant et à l'arrière, perles ±15 % | [lens_v3.md](simulations/optique/lens_v3.md) |
| **Thermique** (différences finies, 10 min de warnings au soleil) | ✅ Pièce la plus chaude 108 °C pour une limite de 125 °C | [rapport_v3.md](simulations/thermique/rapport_v3.md) |
| **Électrique** (ngspice, pics ISO 7637, Monte-Carlo) | ✅ Marge LED ≥ 0,16 V de −30 à +100 °C | [rapport_v3.md](simulations/electrique/rapport_v3.md) |
| **Mécanique** (éléments finis 3D, vibrations) | ✅ 50 N au bout : marge ×3,6 ; 1re fréquence propre > 700 Hz | [rapport.md](simulations/mecanique/rapport.md) |

<img src="simulations/optique/fig_v3_grilles.png" alt="Grilles photométriques R148">
<sub>Intensité mesurée / minimum R148, point par point (vert = conforme). La 4e grille montre une LED rouge du lot le plus
faible : non conforme. C'est pourquoi le lot rouge <code>-5L7L</code> est imposé à l'achat (5e grille).</sub>

<table>
<tr>
<td width="33%"><img src="simulations/thermique/out/v3_carte_b_front.png" alt="Carte des températures"><br><sub>Températures, warnings au soleil</sub></td>
<td width="33%"><img src="simulations/mecanique/fig/fea_50N_base.png" alt="Contraintes sous 50 N"><br><sub>Contraintes, 50 N au bout</sub></td>
<td width="33%"><img src="simulations/electrique/fig/v3_marge.png" alt="Marge de tension des LED"><br><sub>Marge de tension des LED</sub></td>
</tr>
</table>

Ces études ont trouvé six défauts avant la fabrication : une LED rouge à polarité inversée, une tension LED trop basse,
un capot trop souple, et d'autres. Tous sont corrigés, et le [journal des décisions](docs/journal-des-decisions.md) raconte chacun.

## Caractéristiques

| | Avant | Arrière |
|---|---|---|
| Dimensions | 60 × 11 × 13 mm, tige M8 | idem |
| Clignotant | ambre, catégorie R148 11 (≥ 90 cd) | ambre, catégorie 12 (≥ 50 cd) |
| Position | blanc, 4 à 140 cd | rouge, 4 à 17 cd |
| Balayage | 6 segments en 120 ms, de l'intérieur vers l'extérieur | idem |
| Alimentation | 12 V moto (7 à 16 V utile), 3 fils | idem |
| Puissance | ~2,9 W pendant l'éclat, ~2 W en position | ~1,3 W / ~1,8 W |
| Étanchéité | collé époxy + silicone, sans évent | idem |

## Fabriquer les siens

1. **Cartes** : envoyer `hardware/pcb/fab/combine/` à JLCPCB : une seule commande pour les cartes avant et arrière (Gerbers, BOM, positions déjà au bon format). Les dossiers `avant/` et `arriere/` permettent de les commander séparément.
2. **Boîtiers** : faire imprimer les STL de `hardware/boitier/out/` (corps et capot en nylon MJF, lentille et peigne en résine) pour le prototype, ou les usiner en alu pour la série.
3. **Programme** : une commande par carte avec un adaptateur USB-série à 5 € ([`firmware/README.md`](firmware/README.md)).
4. **Montage et essais** : la [notice de montage illustrée](https://remenby31.github.io/clignotants-moto/docs/notice/) ([PDF](docs/notice/notice.pdf)), étape par étape.

Budget prototype : **~350-490 €** pour 4 clignotants, hors outils ([docs/achats.md](docs/achats.md)).

## Adapter à sa moto

Il faut un faisceau 12 V, un **relais clignotant compatible LED** (sinon le clignotement s'emballe) et un trou de fixation M8.
Le projet a été dessiné sur une **Yamaha MT-07 (2014-2020)**, qui sert d'exemple d'intégration :
relais 2 broches séparé, câbles adaptateurs, fil de position
([docs/recherche/mt07.md](docs/recherche/mt07.md)). Sur une autre moto, seuls le câblage et la platine de fixation changent.

## Organisation du dépôt

```
├── index.html              page de présentation en 3D (GitHub Pages)
├── hardware/
│   ├── pcb/                électronique KiCad 10, générée par script
│   │   ├── parts.py        nomenclature et réseaux : la source de vérité
│   │   ├── gen_sch.py      → schéma        gen_pcb.py → carte        route.py → routage
│   │   ├── avant/ arriere/ projets KiCad des deux variantes
│   │   ├── lib/            empreintes (OSRAM SYNIOS P2720…)
│   │   └── fab/            Gerbers, BOM et positions JLCPCB, prêts à envoyer
│   ├── boitier/            CAO build123d → STEP/STL, lentille v3, contrôle de collision
│   └── interface-carte-boitier.md
├── firmware/               ATtiny402 (PlatformIO) + tests sur ordinateur
├── simulations/            optique · thermique · électrique · mécanique
├── design/                 croquis 2D, plan coté, explorations de forme
└── docs/                   fabrication, achats, risques, loi, journal des décisions
```

## Régénérer et vérifier

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt   # Python 3.12

# Programme : tests sur ordinateur (15 tests) puis compilation des deux variantes
./firmware/test/run.sh
pio run -d firmware

# Boîtier : STEP/STL + contrôle de collision avec la carte (0,00000 mm³ attendu)
.venv/bin/python hardware/boitier/boitier_fine.py
.venv/bin/python hardware/boitier/collision_carte.py

# Électronique : schéma depuis parts.py, puis ERC/DRC
VARIANT=avant .venv/bin/python hardware/pcb/gen_sch.py
kicad-cli pcb drc --schematic-parity hardware/pcb/avant/clignotant_avant.kicad_pcb

# Fichiers de fabrication (KiKit installé dans hardware/pcb/tools/pylib)
./hardware/pcb/fab.sh avant && ./hardware/pcb/fab.sh arriere
```

Outils : [KiCad 10](https://www.kicad.org/), [PlatformIO](https://platformio.org/) + [megaTinyCore](https://github.com/SpenceKonde/megaTinyCore),
[build123d](https://github.com/gumyr/build123d), [ngspice](https://ngspice.sourceforge.io/), [KiKit](https://github.com/yaqwsx/KiKit),
[Freerouting](https://github.com/freerouting/freerouting). Détails dans [hardware/README.md](hardware/README.md).

## Feuille de route

- [x] Cahier des charges, loi, choix de forme
- [x] Électronique avant et arrière routée (DRC 0, ERC 0, parité schéma 0)
- [x] Boîtier, lentille à micro-optiques, contrôle de collision carte ↔ boîtier
- [x] Simulations optique, thermique, électrique et mécanique
- [x] Programme testé sur ordinateur et compilé
- [ ] Prototype : commande des cartes et des boîtiers en résine
- [ ] Mesures : luxmètre à 1 m, thermocouple, test d'eau à 60 °C, essai avec le vrai relais
- [ ] Version alu usinée et lentille PMMA

## Le design, étape par étape

| | |
|---|---|
| <img src="docs/images/design/1-formes.png" alt="Quatre pistes de forme"> | <img src="docs/images/design/2-capsules.png" alt="Dérivés de la capsule"> |
| Quatre pistes de forme | Les dérivés de la capsule |
| <img src="docs/images/design/3-croquis.png" alt="Croquis 2D"> | <img src="docs/images/design/4-plan.png" alt="Plan coté"> |
| Croquis 2D et règles de design | Plan coté de la Capsule Fine |

Toute l'histoire : [design/README.md](design/README.md).

## Licences

Ce projet est un projet de matériel libre (open hardware) :

- **Matériel** (KiCad, CAO, STL/STEP, fichiers de fabrication) : [CERN-OHL-S-2.0](LICENSES/CERN-OHL-S-2.0.txt)
- **Logiciel** (firmware, scripts Python) : [MIT](LICENSES/MIT.txt)
- **Documentation et images** : [CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt)

Les fiches techniques et les marques citées appartiennent à leurs auteurs.
