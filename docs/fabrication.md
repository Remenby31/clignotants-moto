<!-- capsule-fine:entete -->
<a href="../README.md"><picture><source media="(prefers-color-scheme: dark)" srcset="brand/logo/logo-sombre.svg"><img src="brand/logo/logo-clair.svg" alt="Capsule Fine" height="40"></picture></a>

# Fabriquer ses clignotants

Ce guide va de la commande au premier essai sur la moto. Comptez 2 à 3 semaines de délai de livraison et une soirée de montage
par paire. Prix détaillés : [achats.md](achats.md). Risques et essais : [essais-et-risques.md](essais-et-risques.md).

## 1. Commander les cartes (JLCPCB)

Les cartes avant et arrière ne diffèrent que par les LED de position : blanches devant, rouges derrière, avec une empreinte inversée.
**Conseillé : une seule commande** avec le panneau commun (1 carte avant + 1 carte arrière par panneau). Les frais de lancement
et de références JLC ne sont payés qu'une fois (~40-60 € d'économie estimée). Demandez quand même les deux devis : JLC peut
facturer un supplément « 2 designs » sur un panneau qui en contient deux.

| Variante | Dossier | Fichiers |
|---|---|---|
| **Avant + arrière (une commande)** | [`hardware/pcb/fab/combine/`](../hardware/pcb/fab/combine/) | `clignotant-combine-gerbers.zip`, `-bom.csv`, `-pos.csv` · commander 3 panneaux assemblés |
| Avant (blanc) | [`hardware/pcb/fab/avant/`](../hardware/pcb/fab/avant/) | `clignotant-avant-gerbers.zip`, `-bom.csv`, `-pos.csv` |
| Arrière (rouge) | [`hardware/pcb/fab/arriere/`](../hardware/pcb/fab/arriere/) | `clignotant-arriere-gerbers.zip`, `-bom.csv`, `-pos.csv` |

Réglages : 4 couches, 1,0 mm, assemblage des **deux faces**. La carte fait moins de 10 mm de large, donc elle est livrée
**en panneau** (cadre de 5 mm, attaches sur les petits côtés). Le panneau est déjà dans les Gerbers.

Avant de payer :
- dans l'aperçu 3D de JLC, la **petite pastille** de chaque LED doit être du côté du bord haut de la carte ;
- réserver le stock : LED blanche KW DMLQ31.SG (C2842552, stock souvent faible), LED rouge KR DMLS31.23 **lot -5L7L**
  (C50094142, ce lot précis est obligatoire), pilote STP16CP05XTTR (C2969824) ;
- commander toutes les LED d'une couleur dans un seul lot, pour que les 4 clignotants aient la même teinte.

## 2. Imprimer ou usiner le boîtier

Les pièces sont dans [`hardware/boitier/out/`](../hardware/boitier/out/), en STEP et en STL. Les notes de fabrication
pièce par pièce sont dans [`NOTES.md`](../hardware/boitier/out/NOTES.md).

| Pièce | Avant | Arrière | Prototype | Série |
|---|---|---|---|---|
| Corps | `body` | `body` | nylon MJF PA12 noir (JLC3DP) | alu 6061 anodisé noir mat |
| Capot | `cover` | `cover` | nylon MJF PA12 noir | alu 6061 |
| Lentille | `lens` | `lens_arriere` | résine claire, poncée puis polie | PMMA haute température usiné et poli |
| Peigne | `comb` | `comb_arriere` | résine blanche | résine blanche |
| Tige | `stem` | `stem` | tige M8 × 1,25 inox A2-70, percée Ø 4 | idem |

Le nylon MJF est plus solide que la résine et tient la chaleur, mais il est moins précis (environ ±0,2 mm) : la lentille peut
entrer juste dans sa fente. Prévoir un ponçage léger de la fente au montage.

## 3. Programmer chaque carte

Il faut un adaptateur USB-série en 3,3 V et une résistance de 470 Ω. Le câblage et les commandes sont dans
[`firmware/README.md`](../firmware/README.md). Écrire les fusibles **une fois par carte** (démarrage en 1 ms), puis le programme :
`avant` pour une carte blanche, `arriere` pour une carte rouge.

Test sur table, avec une alimentation de labo à 12 V :
- 12 V sur « position » → blanc (ou rouge) fixe ;
- 12 V pulsé sur « clignotant » → les 6 segments ambre balayent ; la position revient 1 s après le dernier éclat.

## 4. Assembler

Version illustrée étape par étape : **[la notice de montage](https://remenby31.github.io/clignotants-moto/docs/notice/)** ([en PDF](notice/notice.pdf)).
L'ordre vient de [`NOTES.md`](../hardware/boitier/out/NOTES.md) :

1. Ébavurer, dégraisser à l'IPA, tout présenter à sec. Polir la lentille (face extérieure et 12 bosses intérieures).
2. Coller la tige dans le corps (Loctite 638 + activateur), 17 mm dépassent. 24 h.
3. Coller la lentille par l'avant au silicone Dow 7091 noir (joint de 0,25 mm), à fleur. 24 h.
4. Souder les 3 fils, les passer dans la tige, point de colle souple à moins de 3 mm des pastilles.
5. Glisser le peigne par l'arrière, puis la carte (pâte thermique sur la marche, gel sur les côtés plats).
6. Tester sous 12-14 V avant de fermer.
7. Pad thermique sur les rails du capot, puis coller le capot à l'**époxy structurale** (3M DP490, 1 % de billes de verre
   de 0,12 mm), sous serrage. 24 h. Un silicone ne suffit pas : le capot porte une partie de l'effort.
8. Boucher la tige au silicone, puis essai d'étanchéité dans l'eau à 60 °C (aucune bulle).

## 5. Monter sur la moto

- Remplacer le relais clignotant par un **relais compatible LED** (sinon le clignotement s'emballe).
- Brancher les 3 fils : clignotant, +12 V position, masse. Utiliser des câbles adaptateurs pour ne pas couper le faisceau.
- Fixation avant : platine en **alu ≥ 4 mm**, pas imprimée (elle résonnerait). Serrage 4 N·m maximum.
- Exemple complet pour la Yamaha MT-07 2014-2020 : [recherche/mt07.md](recherche/mt07.md).

## 6. Mesurer

Ces mesures confirment ce que les simulations prédisent :

| Mesure | Comment | Attendu |
|---|---|---|
| Intensité ambre | luxmètre à 1 m dans l'axe (lux = cd) | ≥ 90 cd avant, ≥ 50 cd arrière |
| Chaleur | thermocouple sur le dessus, 10 min de warnings | ~73 °C |
| Étanchéité | chaque lampe dans l'eau à 60 °C | aucune bulle |
| Relais | fil clignotant relais ouvert, sur la moto | ambre éteint au repos |
| Balayage | ralenti du téléphone (240 images/s) | 6 segments en ~120 ms |
