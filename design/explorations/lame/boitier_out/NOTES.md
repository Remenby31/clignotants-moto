# Boîtier « Lame » : notes de fabrication (v1, généré par design/explorations/lame/boitier.py)

**Architecture.** Corps alu d'une seule pièce, ouvert à l'arrière, et couvercle arrière collé.
- Toutes les poches font 4 à 8 mm de profondeur, depuis l'arrière ou l'avant. C'est du 3 axes standard en 4 prises, sans contre-dépouille.
- Un embout côté moto obligerait à creuser une poche de 50 mm de long pour 8 mm de large, trop profonde pour une fraise de 2 mm.
- Le couvercle n'est **pas vissé** : autour d'un PCB de 47 × 8 mm dans un corps de 52 × 11 mm, il reste 1,4 mm de paroi, trop peu pour une vis M2.

## Pièces
| Pièce | Matière / procédé | Où commander | Masse |
|---|---|---|---|
| `body` (corps) 52 × 14 × 11 | Alu 6061-T6, CNC 3 axes, anodisé noir | JLCCNC | 8,0 g |
| `cover` (couvercle) 49 × 5,3 × 11 | Alu 6061, CNC, anodisé noir | JLCCNC | 3,8 g |
| `lens` (diffuseur) 48 × 6 × 3,9 | Proto : résine 8001 finition « translucide ». Série : PMMA opale (Satinice 0D010 DF / WD300 DF) | JLC3DP / CNC PMMA | 0,5 g |
| `comb` (peigne réflecteur) 46,5 × 3,2 × 6 | Résine SLA **blanche** ou PA12 blanc | JLC3DP | 0,3 g |
| `stem` (tige) M8×1,25 L 18,6 | Tige filetée inox A2 coupée et percée Ø4 (ou tournage JLCCNC) | quincaillerie | ~5 g inox |
| `washer` (rondelle) Ø14/8,2 × 1,5 | EPDM | standard | — |
| Écrou M8×1,25 bas (DIN 439), pad thermique 0,25 mm, Dow 7091, Loctite 638 | — | — | — |

## Choix clés
- **Position du PCB.** Face avant à y = −0,5. Face des LED à y = 1,6. Diffuseur à y = 7. Distance LED → face extérieure du diffuseur : **5,4 mm** (minimum demandé : 4,4). Ce plan est la cote de référence.
- **Maintien et refroidissement du PCB.** La bande libre avant (z 3,1 à 4,0) appuie sur deux épaulements du corps. La bande libre arrière (z 3,2 à 4,0) est pincée par deux rails du couvercle, avec un pad de 0,2 mm. La chaleur passe donc par les deux faces, vers l'alu, et le PCB est bloqué contre les vibrations.
- **Cloisons dans une pièce séparée** (peigne blanc, 4 cloisons de 1 mm, 5 cellules en entonnoir de ±2,2 à ±1,4) :
  - le blanc renvoie la lumière, alors que l'alu anodisé noir l'absorbe ;
  - des ailettes de 0,8 mm dans l'alu coûteraient cher ;
  - on peut réimprimer le peigne pour régler l'optique.
  Les ailettes du peigne montent jusqu'à 0,1 mm du diffuseur, donc seuls les 2 mm d'opale mélangent la lumière entre segments.
- **Diffuseur.** Il est posé par l'avant sur un gradin de 0,6 mm (y = 5,0) et collé au 7091. Il affleure le corps et s'enroule sur le bout : un bloc descend jusqu'à y = 1,0.
- **Tige.** Pièce séparée, vissée dans un taraudage M8×1,25 de 2,9 mm de long dans le talon. Son axe est décalé de **1,5 mm vers l'arrière** pour que les 2 fils (Ø ≤ 1,3 mm) passent tout droit, derrière le PCB, des pastilles (x 4 à 7) jusqu'à l'alésage Ø4.

## Tolérances qui comptent
- Épaulements PCB (y = −0,5) par rapport à la face avant (y = 7) : ±0,05. Cette cote règle la garde LED/peigne (0,2) et l'affleurement.
- Poche PCB 47,2 × 8,2 (+0,1/0). Rayon intérieur max 1,0 (fraise Ø2). Dégagements Ø1,2 aux 4 coins du PCB.
- Fenêtre 4,0 (+0,05/0), gradin à 2,0 ±0,05 sous la face avant. Diffuseur 3,9 × 2,0 (−0,05), jeu de colle 0,05.
- Lumière 2,8 de haut pour des ailettes de 0,8. Lèvre du couvercle : jeu de 0,1 par côté (joint de colle).
- Taraudage M8×1,25 6H, fraisé (le fond est partiellement borgne). Les congés R2,5 de l'enveloppe sont ceux du concept. Le perçage Ø8 mord de 0,2 mm sur les congés de la face côté moto, sous la rondelle.

## Étanchéité (recommandé : joint colle Dow 7091, sans enrobage en v1)
- Couvercle : cordon de 7091 dans le jeu de la lèvre et sur la face de joint. Cela fait un joint formé en place, sans joint torique, puisqu'il n'y a pas de vis pour le comprimer.
- Diffuseur : 7091 sur le gradin et les flancs. Filet : Loctite 638. Sortie des fils : bouchon de 7091 au bout de la tige.
- Option enrobage, une fois l'électronique validée : remplir la cavité arrière (~1,1 cm³) de silicone thermoconductrice bi-composant (ex. Electrolube SC2003, à vérifier). On gagne en tenue aux vibrations, en refroidissement et en marge IP67, mais on ne peut plus réparer.

## Ordre de montage
1. Ébavurer, dégraisser à l'IPA. Présenter le PCB, le peigne et le diffuseur à sec.
2. Tige : Loctite 638 sur le filet, visser jusqu'en butée sur le talon. Attendre 24 h.
3. Diffuseur : cordon de 7091 sur le gradin, poser par l'avant, essuyer l'excédent pour qu'il affleure.
4. Peigne : l'insérer par l'arrière, ailettes dans la lumière, avec 3 points de colle.
5. Souder les 2 fils sur les pastilles arrière, puis les passer de l'intérieur dans la tige.
6. Mettre une fine couche de pâte thermique sur les épaulements. Poser le PCB, LED vers l'avant.
7. Tester le balayage sous 12–14 V.
8. Coller une bande de pad thermique de 0,25 mm sur les rails du couvercle (option enrobage à cette étape).
9. Mettre un cordon de 7091 sur la lèvre, poser le couvercle et le tenir avec un élastique 24 h.
10. Boucher la sortie de la tige au 7091. Monter la rondelle EPDM et l'écrou sur la platine, **≤ 4 N·m**.

## Risques ouverts
- **Filetage court** (2,9 mm, environ 2,3 filets dans l'alu) : arrachement estimé vers 4 à 5 kN, contre ~2,5 kN à 4 N·m. Faire un essai de couple sur la première pièce. Plan B : tige collée à l'époxy.
- **Taille mini JLCCNC pour le plastique** (30 × 20 × 8 mm d'après benchmark B.4) : le diffuseur fait 48 × 6 × 4 et risque d'être refusé. Faire le proto en JLC3DP 8001, puis le PMMA chez PCBWay ou avec un cadre sacrificiel.
- **Chaleur** : 1,4 W en moyenne pour ~29 cm² de surface. Écart estimé de 30 à 50 K à l'arrêt sans air (calcul à la main), beaucoup moins en roulant. À mesurer au thermocouple.
- Cloisons de 0,8 mm à la limite de la résine SLA. Avec 2 mm d'opale seulement, les points des LED peuvent se voir : essayer WD300 DF.
- Le couvercle collé se démonte mal (couper le 7091 à la lame). Tige décalée de 1,5 mm par rapport au concept ; la rondelle Ø14 dépasse du corps (déjà le cas dans le concept).
