<!-- capsule-fine:entete -->
<a href="../../../README.md"><picture><source media="(prefers-color-scheme: dark)" srcset="../../../docs/brand/logo/logo-sombre.svg"><img src="../../../docs/brand/logo/logo-clair.svg" alt="Capsule Fine" height="40"></picture></a>

# Capsule Fine v3.4 (avant et arrière) : notes de fabrication (généré par hardware/boitier/boitier_fine.py, contrôles dans checks.txt)

## Pièces
| Pièce | Matière, procédé | Service | Masse |
|---|---|---|---|
| `body` corps avant 63 × 13 × 11 | Alu 6061-T6, CNC 3 axes, microbillé puis anodisé noir mat | JLCCNC | 3,75 g |
| `cover` capot arrière 60 × 5,4 × 11 | idem ; pièce **structurelle** (collée à l'époxy) | JLCCNC | 3,06 g |
| `lens` lentille v3 56 × 5,3 × 3,9 (`lens_v3/lens_v3.step`) | **Série** : **PMMA résistant à la chaleur ou PC stabilisé UV** (l'étude thermique donne 89-91 °C au soleil), clair, usiné en **2 prises 3 axes** (peau depuis +Y, face intérieure depuis −Y à la fraise boule Ø0,5-1). **Poli optique** (Ra ≲ 0,05 µm) : peau extérieure et 12 coussins ambre ; bandes position laissées dépolies (~8°). **Proto** : résine claire JLC3DP imprimée **face intérieure vers le haut**, puis coussins poncés et polis (ou vernis au trempé) | JLCCNC / JLC3DP | 0,89 g |
| `comb` peigne + nervure v3, 52 × 3,9 × 7,8 | Résine SLA **blanche** (LEDO 6060 ou 9600, à confirmer au devis), une seule pièce | JLC3DP | 0,60 g |
| **Arrière** : `lens_arriere` (`lens_v3_rear.step`, bande rouge plus haute) et `comb_arriere` (peigne + `rib_v3_rear`) | mêmes matières et procédés que l'avant | idem | 0,79 g / 0,62 g |
| `stem` tige M8 × 1,25, longueur 21,1 | Tige filetée inox **A2-70** DIN 976-1 noircie, coupée, percée Ø4 au tour | quincaillerie | 6,2 g |
| Achats | Pad thermique mou 0,5 mm (2 bandes 0,35 × 51,5), gel thermique faible ressuage, pâte thermique, époxy structural 3M DP490 ou Loctite EA 9497, Dow 7091 noir, Loctite 638, rondelle **rigide** noire Ø11/8,4 × 1,5 (alu anodisé ou acier zingué noir), écrou M8 noir | — | — |

## Choix clés
- **Avant / arrière** : seules la lentille et le peigne changent. Avant : `lens` + `comb` (nervure `rib_v3`, Z −1,35..−0,1). Arrière : `lens_arriere` (coussins ambre limités à Z ≥ +0,6, bande rouge agrandie, rainure pour la nervure) + `comb_arriere` (nervure `rib_v3_rear`, lame Z 0..0,5 qui monte jusque dans la rainure de la lentille). Assemblages : `assembly.step` (avant) et `assembly_arriere.step`.
- **LED** : ambre OSRAM P2720 (2,0 × 2,75 × 0,6), mêmes centres. Position : **SYNIOS P2720** aussi (2,0 × 2,75 × 0,6, non tournées), centres inchangés (Z −2,5). Paramètres POS_W, POS_HZ, POS_H. Les LED ne descendent plus qu'à Z −3,875 : **plus de dégagements dans la paroi**, le corps fait 1,2 partout. Avec des LED plus petites, les cloisons du peigne font 0,9 partout (0,6 en v2).
- **Fente de lentille** : fente droite de 4,4 mm parallèle à Y, fraise plate Ø4 depuis l'avant, sans 4e axe. Au dôme elle s'arrête à Y = +1 (ligne de tangence) : 2 mm d'alu noir masquent le bout (pas de fuite de blanc vers l'arrière-côté).
- **Lentille v3** (étude optique) : la base est ma lentille affleurante, à laquelle s'ajoutent 12 coussins asphériques (un par LED ambre) et 6 bandes position dépolies sur la face intérieure. Joint silicone 7091 de **0,25** sur les flancs et le siège du dôme, **0,3** au bout intérieur (dilatation PMMA/alu ≈ 0,16 mm). Bande visible : 3,9 de lentille + 2 × 0,25 de joint noir. Lentille de secours (prisme simple) gardée dans le script : `make_lens()`.
- **Nervure v3** : nervure blanche de 0,4-0,5 mm dans chaque case, entre la rangée ambre et la rangée position, jusqu'à Y 3,9. Elle est fusionnée au peigne et coupe le trajet LED position → coussins ambre.
- **Corps** : ouvert derrière sur Y = −1, cavité offset R 4,3 (paroi 1,2). 3 prises : avant, arrière, bout (taraudage M8). Épaulement alu en haut (|Z| 3,6 à 4,2) : appui avant de la carte.
- **Capot** : demi-gélule arrière, collé à l'**époxy structural**, joint de **0,12** (0,10 à 0,15). Surfaces collées : 150 mm² sur la ligne de tangence et 24 mm² contre la bague. Mettre 1 % de billes de verre de 0,12 mm dans l'époxy pour tenir l'épaisseur. Rails sur les bandes de cuivre nu |Z| 3,85 à 4,2, pad 0,5 écrasé à 0,3. Poche au-dessus des composants : rien au-dessus de Y −3,4 dans |Z| ≤ 3,65.
- **Chaleur** : (1) cuivre nu des bords arrière → pad → rails → capot ; (2) bande avant haute → pâte thermique → épaulement du corps ; (3) bords longs de la carte → gel thermique faible ressuage (jeu 0,1) → méplats du corps.
- **Composants arrière** : X 3 à 54,5, |Z| ≤ 3,65, 2,2 de haut. U4 (HTSSOP-24 tourné, broches comprises |Z| ≤ 3,2) tient dans cette zone, à 0,65 du capot.
- **Peigne** : avec des LED de 0,6, les fenêtres s'arrêtent à Y 0,7 et l'entonnoir blanc part dès ce niveau : de Z −3,98..+3,0 au pied jusqu'à ±2,2 à Y 3,9. Le bas de l'entonnoir renvoie la lumière de position vers la bande basse de la lentille (Z −1,4 à −2,2). 6 cases (une pièce avec la nervure), cloisons à X = 11,45 / 20,05 / 28,65 / 37,25 / 45,85 (relevées sur la pièce dans checks.txt), 6e case ouverte jusqu'au dôme.
- **Encoches du peigne avant** : au-dessus des 0603 R7/R8/R9 (X 6,2-8,1 / 23,4-25,3 / 40,6-42,5, Z −1,08..+0,02, jusqu'à Y 0,65), jeu 0,15. Vérifié sur le STEP KiCad réel (avant et arrière) : 0,00000 mm³ pour toutes les pièces.
- **Fils** : 3 fils silicone AWG 26 (Ø ≤ 1,3), des pastilles (X 3,7 à 5,2) vers −X, puis dans l'alésage Ø4 de la tige. **Point de colle** sur les fils à moins de 3 mm des pastilles (anti-vibration).
- **Paramètres** : BODY_H, BODY_W et BAND_H sont en tête du script ; relancer refait pièces et contrôles (revoir Y_LENS_IN et LEDGE_Z si le corps grandit).

## Tolérances qui comptent
- **Carte en panneau** : languettes et mouse bites sur les **petits côtés seulement** (bouts en x) ; les grands côtés sont détourés. Enlever toute bavure aux points de languette avant d'insérer la carte (8,4 dans une cavité de 8,6, 0,1 de gel par côté).
- Face de joint Y = −1 : planéité 0,03 ; position par rapport aux méplats ±0,03 (affleurement du capot).
- Fente 4,40 +0,05/0 ; lentille 3,90 −0,05 ; fond de fente au dôme Y = 1,0 ±0,05 ; rails Y = −1,3 ±0,03 ; épaulement Y = 0 ±0,03.
- Cavité 8,60 +0,05/0 entre méplats (carte 8,4, gel 0,1 par côté). Taraudage M8 × 1,25-6H coaxial à 0,05 ; gorge Ø8,1 du capot coaxiale.
- Rainure à x = 0 : 0,5 × 0,3, fraise Ø0,5 (garde de 1,2 jusqu'au filet).

## Étanchéité (fermé, **sans évent**)
- Capot : époxy structural sur la ligne de tangence, contre la bague et dans la gorge de la tige. Lentille : 7091 noir seulement (joint souple).
- Tige : Loctite 638. Sortie des fils : bouchon de 7091 dans l'alésage. **Chaque lampe** : essai d'étanchéité dans l'eau à 60 °C (pas de bulles).

## Ordre de montage
1. Ébavurer, dégraisser à l'IPA, tout présenter à sec.
2. Tige : Loctite 638, visser jusqu'à x = 1,1 (17 mm dépassent). 24 h.
3. Lentille : 7091 noir sur flancs et siège du dôme (joint 0,25), poser par l'avant, affleurer, tenir au ruban. 24 h.
4. Souder les 3 fils, les passer dans la tige, point de colle à moins de 3 mm des pastilles.
5. Peigne : l'insérer par l'arrière, en appui sur l'arc intérieur.
6. Pâte thermique sur l'épaulement, gel sur les méplats ; poser la carte, LED dans les fenêtres du peigne.
7. Tester sous 12–14 V : balayage et feu de position.
8. Coller les 2 bandes de pad sur les rails du capot.
9. Époxy (avec billes 0,12) sur les faces de joint, poser le capot, le brider pendant le durcissement (DP490 : 24 h à 20 °C).
10. Boucher la tige au 7091, essai à l'eau à 60 °C. Monter sur la platine avec la rondelle rigide et l'écrou : **3 à 4 N·m**.

## Risques ouverts
- **Point connu (accepté)** : la poche du capot donne **1,13 mm** de paroi le long de ses 2 coins. Les dégagements à 1,05 mm du corps ont disparu avec les P2720.
- **Optique** : face ambre → extérieur de la lentille 5,69 (axe des LED ambre) et 5,90 (axe de bande). Face position (Y 0,6) → bord bas de bande 5,55. Ligne de vue : 12/18 LED voient la lentille droit devant ; les 6 LED position sont hors de la bande ±2,2 et passent en oblique (dégagé). Une bande plus haute réglerait ce point.
- **Arrière** : mêmes contrôles que l'avant (checks.txt, 2e partie). Jeu lentille ↔ nervure arrière 0,05 ; épaisseur mini de la lentille arrière 1,23 (pont au-dessus de la rainure).
- **Lentille v3** : jeux 0,05 avec le peigne et la nervure, 0,25 avec le corps, 0,51 avec les LED. Mesurer le premier proto poli au luxmètre (facteur × 0,88 estimé). Fumée à T 0,56 non atteinte (voir `simulations/optique/lens_v3.md`).
- **Filetage court** : 3 mm de filet plein plus 1,1 mm partiel ; essai de couple sur la 1re pièce.
- **Chaleur** : contacts étroits (2 × 0,35 derrière, 0,6 devant). Mesurer au thermocouple.
- **Hypothèses** : zone arrière X 3,0 à 3,7 libre pour les fils ; pas de composant avant hors LED sur |Z| 3,6 à 4,2. Capot collé, donc non démontable.
