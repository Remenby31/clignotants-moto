# Capsule Fine v2.1 : notes de fabrication (généré par hardware/boitier/boitier_fine.py, contrôles dans checks.txt)

## Pièces
| Pièce | Matière, procédé | Service | Masse |
|---|---|---|---|
| `body` corps avant 63 × 13 × 11 | Alu 6061-T6, CNC 3 axes, microbillé puis anodisé noir mat | JLCCNC | 3,7 g |
| `cover` capot arrière 60 × 5,5 × 11 | idem | JLCCNC | 3,1 g |
| `lens` lentille 56 × 6,3 × 4,3 | Proto : résine claire 8001, finition « translucide », puis teintée fumée. Série : PMMA coulé fumé usiné | JLC3DP (proto) | 0,74 g |
| `comb` peigne 52 × 3,9 × 7,8 | Résine SLA **blanche** (LEDO 6060 ou 9600, à confirmer au devis) | JLC3DP | 0,37 g |
| `stem` tige M8 × 1,25, longueur 21,1 | Tige filetée inox A2 DIN 976-1 noircie, coupée, percée Ø4 au tour. Ou tournée chez JLCCNC | quincaillerie | 6,2 g |
| Achats | 2 bandes de pad thermique mou 0,5 mm × 0,35 × 51,5 (≥ 3 W/m·K), rondelle caoutchouc Ø11/8,2 × 1,5, écrou M8 noir, Dow 7091, Loctite 638 | — | — |

## Choix clés
- **Fente de lentille** : une fente droite de 4,4 mm, parallèle à Y, fraisée depuis l'avant avec une fraise plate Ø4. Au dôme, elle descend jusqu'à Y = 0,2. Le dôme est donc traversé sans 4e axe ni fraise boule. C'est la lentille imprimée qui porte la forme 3D du bout.
- **Lentille** : 2,1 à 2,5 mm d'épaisseur sur la partie droite, pleine dans le dôme. Elle reste en Y > 0,2, donc on ne la voit pas de derrière.
- **Corps** : il est ouvert derrière sur Y = −1 (ligne de tangence). Sa cavité est l'offset R 4,3 de l'extérieur, donc la paroi fait 1,2 partout. Il se fait en 3 prises : avant (extérieur et fente), arrière (cavité à la fraise boule Ø4, dégagements, face de joint), bout (taraudage M8).
- **Capot** : demi-gélule arrière, de x = 0 au bout. Il se fait en 2 prises. La face arrière de la carte porte des composants sur toute sa longueur (X 3 à 54,5, |Z| ≤ 3,65, 2,2 de haut). Le capot ne touche donc la carte que par 2 rails, sur les bandes de bord |Z| 3,85 à 4,2 (0,35 de large), à travers le pad (0,5 écrasé à 0,3). Au-dessus des composants, une poche laisse 0,2 de jeu (rien au-dessus de Y −3,4) et 0,1 sur les côtés. Il n'y a **pas de vis** : la paroi de 1,2 est trop fine.
- **Chaleur, 2 chemins** : (1) cuivre des bords arrière → pad → rails → capot ; (2) bande avant haute de la carte (|Z| 3,6 à 4,2, sans LED) en appui direct sur un épaulement alu du corps, avec un film de pâte thermique. Cet épaulement fixe aussi la position de la carte en Y.
- **Empilage** : capot → pad → carte → épaulement alu en haut, et cloisons du peigne → arc intérieur en bas. Le pad donne la précharge. Le peigne s'arrête 0,1 sous la lentille pour ne jamais la pousser vers l'extérieur.
- **Peigne** : 6 cases, cloisons à X = 11,45 / 20,05 / 28,65 / 37,25 / 45,85. Les cloisons font 0,9 dans l'entonnoir et 0,6 entre les LED. Le peigne s'arrête sous l'épaulement (Z ≤ 3,55). L'entonnoir va de Z −3,9..+3,2 (les 2 rangées) à ±2,2 (la bande). La dernière case est ouverte vers le dôme.
- **Fils** : 3 fils silicone AWG 26 (Ø ≤ 1,3). Ils partent des pastilles SMD arrière (X 3,7 à 5,2, Z −2,85 / 0 / +2,85) vers −X, sortent de sous la carte à x = 3, remontent et se resserrent dans la chambre x 1,2..2,3, puis entrent dans l'alésage Ø4 de la tige.

## Tolérances qui comptent
- Face de joint Y = −1 : planéité 0,03. Position par rapport aux méplats : ±0,03 (sinon une marche se voit sur la ligne de tangence).
- Fente 4,40 +0,05/0. Lentille 4,30 −0,03. Fond de fente au dôme Y = 0,2 ±0,05. Rails du capot à Y = −1,3 ±0,03 (règle l'écrasement du pad). Épaulement du corps à Y = 0 ±0,03.
- Cavité : 8,60 +0,05/0 entre méplats intérieurs (carte de 8,4). Arc R 4,3 ±0,05 (c'est lui qui positionne le peigne).
- Taraudage M8 × 1,25-6H, coaxial à 0,05 près, perpendiculaire à la face de la bague. Gorge Ø8,1 du capot coaxiale.
- Rainure à x = 0 : 0,5 × 0,3, fraise Ø0,5. La garde jusqu'au filet est de 1,2 : ne pas creuser plus profond.

## Étanchéité
- Capot : cordon de 7091 sur les 2 bandes de joint (1,2 × 57 mm), sur le bloc d'extrémité et dans la gorge de la tige. Casser l'arête intérieure à 0,2 × 45° : elle sert de réservoir de colle.
- Lentille : 7091 sur les flancs de la fente (environ 1,3 mm de haut) et sur le siège du dôme. Tige : Loctite 638.
- Sortie des fils : bouchon de 7091 dans l'alésage de la tige.

## Ordre de montage
1. Ébavurer, dégraisser à l'IPA, tout présenter à sec (carte, peigne, lentille, capot).
2. Tige : Loctite 638 sur le filet, visser jusqu'à ce que le bout intérieur soit à x = 1,1 (17 mm dépassent de la bague). Attendre 24 h.
3. Lentille : 7091 sur les flancs et le siège du dôme, poser par l'avant, l'affleurer et la tenir au ruban. Attendre 24 h.
4. Souder les 3 fils sur les pastilles arrière, puis les passer dans la tige depuis l'intérieur.
5. Peigne : l'insérer par l'arrière, en appui sur l'arc intérieur.
6. Carte : poser les LED dans les fenêtres du peigne et tirer doucement les fils.
7. Tester sous 12–14 V : balayage clignotant et feu de position.
8. Coller les 2 bandes de pad (0,35 de large) sur les rails du capot. Mettre un film de pâte thermique sur l'épaulement avant l'étape 6.
9. Mettre le 7091 sur les faces de joint, poser le capot (il écrase le pad), le tenir avec un élastique 24 h.
10. Boucher la tige au 7091. Monter la rondelle et l'écrou sur la platine, **≤ 4 N·m**.

## Risques ouverts
- **Point connu, accepté (LED position)** : les LED restent à Z = −2,5 et descendent à −4,25. 6 dégagements locaux laissent **1,05 mm** de paroi sur 3,5 × 1,1 mm.
- **Poche du capot** : pour garder 0,2 au-dessus des composants jusqu'à |Z| 3,65, la paroi tombe à **1,13 mm** le long des 2 coins de la poche, sur toute la longueur. Avec 1,2 partout, le jeu au coin des composants ne serait que de 0,07.
- **Optique** : 4,40 mm sur l'axe de la bande (règle du plan), mais **4,19** dans l'axe des LED ambre (Z = +1,5), car le dessus est arrondi. On ne peut pas corriger sans reculer la carte. LED position → bord de bande : 3,97.
- **Filetage court** : 3 mm de filet plein dans la bague, plus 1,1 mm de filet partiel. Faire un essai de couple sur la 1re pièce. Plan B : époxy.
- **Peigne** : cloisons de 0,6 entre LED (JLC conseille 0,8) et biseau fin (0,2) au bas de l'entonnoir. Les vérifier à l'impression.
- **Chaleur** : environ 2,5 W en moyenne. Bandes de contact étroites (2 × 0,35 derrière, 0,6 devant en haut) : prévoir du cuivre nu sur ces bandes et mesurer au thermocouple.
- **Lentille 8001** : la finition translucide est dépolie. Il faut polir et vernir l'extérieur pour qu'il brille. Elle jaunit aux UV. En PMMA, JLCCNC refuse les pièces plus petites que 30 × 20 × 8 : passer par PCBWay ou usiner avec un cadre sacrificiel.
- **Hypothèses** : la zone arrière X 3,0 à 3,7, entre le bord de carte et les pastilles, est libre pour les fils. Pas de composant avant hors LED sur |Z| 3,6 à 4,2. Le capot est collé, donc il ne se démonte pas.
