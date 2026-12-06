<!-- capsule-fine:entete -->
<a href="../../README.md"><picture><source media="(prefers-color-scheme: dark)" srcset="../../docs/brand/logo/logo-sombre.svg"><img src="../../docs/brand/logo/logo-clair.svg" alt="Capsule Fine" height="40"></picture></a>

# Étude thermique · clignotant avant « Capsule Fine » v2.1

*2026-12-05 · scripts et figures dans `simulations/thermique/` · lampe avant (la plus chargée ; l'arrière chauffe moins : 1,25 W en moyenne en clignotant, 1,15 W en position)*

## TL;DR
1. **Bilan :** pendant un éclat, la lampe consomme **4,5 W**, dont **4,3 W** restent en chaleur. En moyenne, le clignotant fait **2,2 W** et le feu de position **1,3 W**. Le pilote STP16 dissipe **1,07 W** pendant l'éclat, presque la moitié de ce que dissipent les LED.
2. **Le goulot est la surface extérieure :** 24 cm² en air calme, soit **≈ 27 K/W** vers l'air. Avec 2,2 W et le soleil, le boîtier atteint **95-102 °C** (cas b). La carte ajoute ensuite **7,5 K/W** jusqu'à l'alu, surtout parce que le cuivre s'arrête à 0,3 mm du bord, là où appuient les rails de 0,35 mm.
3. **Cas b (warnings 10 min, 35 °C, soleil) :** sans la baisse du firmware ❌, la LED la plus chaude atteint **131 °C** et l'abaisseur **130 °C** (limite 125). Avec la baisse ⚠️, on a **LED 118 °C, abaisseur 117 °C, pilote 121 °C et intensité 77 %** : la baisse suffit, mais il ne reste que 7-8 K de marge. Les cas a, c, d ✅ et la colle ✅ (95 °C au plus pour 150) sont tranquilles.
4. **Lumière :** à chaud, l'ambre perd beaucoup. À l'**essai R148 de 30 min à 23 °C**, la jonction vaut ≈ 103 °C, donc on n'a plus que **≈ 60 % de la lumière à froid** (il faut viser ≥ 150 cd à froid pour garder 90 cd). En fin de cas b, il reste **≈ 45 %**.
5. **À faire :** (1) amener le cuivre de masse à 0,2 mm du bord et supprimer le vernis sous le pad, (2) mettre du gel thermique dans le jeu de 0,1 mm de la tranche et de la pâte sur l'épaulement, (3) passer VLED de 6,36 à 5,9 V, (4) régler la baisse sur 85 → 105 °C. Résultat prévu pour le cas b : **LED 105 °C, pilote 105 °C, abaisseur 106 °C**, donc ≈ 20 K de marge. Il faut aussi une **lentille qui tienne ≥ 110 °C** (PMMA standard ⚠️, résine de prototype ❌ au soleil).

Statut des chiffres : **[C]** calculé ici, **[E]** estimation (hypothèse et source dans `params.py`), **[P]** à mesurer sur le prototype.

---

## 1. Bilan de puissance (lampe avant) [C sur hypothèses E]
Script : `params.py` (fonction `power`). Hypothèses : VF ambre 2,25 V à 94 mA, VLED 6,36 V, buck 85 % sous 14,4 V. Les autres sont des estimations : VF de la diode d'entrée DS110W 0,62 V, roue libre 0,5 V, DCR de la self 0,15 Ω, 10 mA de logique, rendement lumineux ambre 12 % (~55 lm/W), lentille fumée qui absorbe la moitié de la lumière.

| W | Éclat (on) | Entre éclats | **Moyenne clignotant** | **Position (30 % PWM)** |
|---|---|---|---|---|
| LED (chaleur dans les jonctions) | 2,23 (2,54 électrique) | 0 | 1,12 | 0,33 (6 blanches, VF ≈ 3,0 V) |
| Pilote STP16CP05 : 6 × 94 mA × (6,36 − 2 × 2,25) | **1,07** | 0,02 | 0,55 | **0,59** (6,36 − 3,0 V par voie) |
| Abaisseur LMR16006 (CI) | 0,43 | 0,01 | 0,22 | 0,13 |
| Diode de roue libre SS1060FL | 0,15 | 0 | 0,08 | 0,05 |
| Self 10 µH | 0,07 | 0 | 0,04 | 0,03 |
| Diode d'entrée DS110W (0,31 A) | 0,19 | 0 | 0,10 | 0,06 |
| LDO + ATtiny + pont de mesure | 0,04 | 0,04 | 0,04 | 0,04 |
| Écrêteur SMF33CA (fuite µA) | ≈ 0 | ≈ 0 | ≈ 0 | ≈ 0 |
| Lumière absorbée par la lentille | 0,15 | 0 | 0,08 | 0,09 |
| **Total électrique / chaleur dans la lampe** | **4,49 / 4,34** | 0,08 | **2,29 / 2,21** | **1,40 / 1,31** |

À retenir :
- En position, **le pilote chauffe plus que les LED**. Une seule LED blanche de 3 V par voie laisse 3,4 V de chute dans le pilote.
- Le courant de sortie de l'abaisseur vaut **0,574 A pour 0,6 A nominal (96 %)**. Ce point est à signaler à l'étude électrique.
- Quand les LED chauffent, VF baisse (−2 mV/K [E]). La chaleur passe alors des LED vers le pilote (+0,18 W à +80 K), mais le total ne change pas. Les modèles en tiennent compte.

## 2. Modèles
| Modèle | Ce qu'il fait | Script |
|---|---|---|
| **B · coupe 2D du bord de carte** | Volumes finis en Y-Z sur une grille qui résout le cuivre de 17,5-35 µm, le vernis de 20 µm, le pad de 0,3 mm, l'épaulement, le jeu de tranche et l'anodisation. Il donne la conductance carte → alu par mètre de bord. | `coupe2d.py` |
| **A · réseau de résistances** | 9 nœuds : jonctions LED ambre et position, carte, pilote, abaisseur, diodes, capot, corps, lentille. Formules à la main. Transitoire à 30 pas par seconde, éclats résolus, baisse du firmware. | `reseau.py` |
| **C · différences finies « 2,5D »** (contre-vérification) | Carte en 4 couches de cuivre (0,5 × 0,3 mm), coque alu dépliée (0,5 mm), lentille, 2 cordons de 7091, 22 nœuds de jonction aux vraies positions (`gen_pcb.py`), convection, rayonnement et soleil maille par maille. Il compte 20 400 nœuds. Une simulation de 10 min avec éclats résolus prend 40 s. | `fd25d.py` |

J'ai écrit C moi-même plutôt qu'avec scikit-fem : c'est plus léger, et la coque de 1,2 mm comme le cuivre de 35 µm se modélisent mieux en couches qu'en maillage 3D. L'accord entre A et C est **de 2 à 7 K** sur les jonctions et de 3 K sur le boîtier (§ 4). C est la référence pour les points chauds.

**Chemin de la chaleur et valeurs [C] :**
- **Jonction LED → point de soudure :** 50 K/W [donné].
- **Étalement autour de chaque LED :** 6,5 K/W (F.Cu + In1).
- **Ligne de LED → bords de carte :** 1,2 K/W.
- **Carte → alu : 7,5 K/W (v2.1).** Il se répartit entre les rails du capot par le pad de 0,35 mm (≈ 55 %), l'épaulement à sec (≈ 30 %) et le jeu d'air de 0,1 mm sur la tranche (≈ 15 %). La figure `out/coupe_bord_carte.png` montre la chute : elle a lieu dans les 0,3 mm de FR4 nu au bord, pas dans le pad.
- **Capot ↔ corps :** 2,9 K/W (2 cordons de 7091 de 0,1 mm) [E].
- **Lentille ↔ corps :** 1,4 K/W.
- **Boîtier → air (24 cm², ε 0,85) :**
  - à l'arrêt, convection naturelle **6-9 W/m²K** (Churchill-Chu, cylindre de D_h 12,1 mm) + rayonnement **6-7,5 W/m²K**, soit **≈ 27 K/W** ;
  - à 50 km/h, **91 W/m²K** (Churchill-Bernstein, avec 60 % de la vitesse vue par la lampe [E]), soit ≈ 4 K/W.
- **Soleil :** 0,9 × 1000 W/m² × 8,2 cm² projetés = **0,74 W**. Rien qu'au soleil, la lampe éteinte monte à **57 °C** sous 35 °C ambiant.
- **Capacité thermique :** ≈ 12 J/K (alu 6,9 g, tige inox 6,2 g, carte, lentille). La constante de temps du boîtier est **≈ 5 min** à l'arrêt.

## 3. Résultats (modèle C ; maxima en crête d'éclat)
Limites : jonction LED 125 °C, pilote 150 °C, abaisseur 125 °C, ATtiny 125 °C, colle 7091 150 °C. Pour la lentille, l'HDT du PMMA coulé est ≈ 90-100 °C [E].

| Cas | LED max (moyenne) | Pilote | Abaisseur | ATtiny (capteur) | Boîtier = colle | Lentille | Intensité commandée | Lumière ambre restante* |
|---|---|---|---|---|---|---|---|---|
| **(a)** roulage 50 km/h, 25 °C, clignotant 30 s (après la position) | 62 (57) ✅ | 64 ✅ | 62 ✅ | 45 | 33 ✅ | 33 | 100 % | ≈ 87 % |
| **(b) avec baisse** : arrêt, warnings 10 min, 35 °C, soleil | **118** (113) ⚠️ marge 7 | 121 ✅ marge 29 | **117** ⚠️ marge 8 | 104 | 95 ✅ marge 55 | **95** ⚠️ | 77 % | **≈ 45 %** |
| (b) **sans baisse** | **131** ❌ −6 | 136 ✅ marge 14 | **130** ❌ −5 | 114 | 102 | **102** ❌ | 100 % | ≈ 53 % |
| (b) avec baisse, prolongé 1 h (modèle A) | stable ≈ 111 (moyenne) | 118 | 115 | 108 | 93 | 93 | 72 % (stable) | ≈ 41 % |
| **(c)** position seule 1 h, 35 °C, soleil | blanche 105 ✅ marge 20 | 113 ✅ | 100 ✅ | 96 | 89 ✅ | 88 ⚠️ | 98 % | blanc ≈ 80 % [E −0,3 %/K] |
| **(d)** −20 °C, roulage 50 km/h, clignotant 30 s | 17 ✅ | 17 | 17 | 0 | −12 | −12 | 100 % | ≈ 110 % |
| **(d′)** −20 °C, départ à froid, warnings 10 min à l'arrêt | 64 ✅ | 66 | 64 | 47 | 35 | 35 | 100 % | ≈ 85 % |
| **(e)** essai R148 : 30 min de clignotement, 23 °C, air calme | 111 (≈ 103) ✅ | 115 ✅ | 110 ✅ | **94** (baisse à 95) | 81 | 81 | 100 % (à 1 K près) | **≈ 60 %** |

\* Lumière restante = intensité commandée × (1 − 0,5 %/K × (Tj moyenne − 25 °C)), rapportée à 25 °C [E, valeur donnée]. Le rouge et l'ambre AlInGaP décrochent vite : vérifier la courbe Iv(Tj) de la fiche LY G6SP. La teinte ambre dérive d'environ **+0,1 nm/K** [E], soit **≈ +8 nm à 110 °C** (590 → ~598 nm). C'est près de la limite rouge de la zone ambre : à vérifier par l'étude optique.

Figures :
- `out/cas_b_transitoire.png` : courbes du cas b, modèles A et C, avec et sans baisse, intensité et lumière.

  ![cas b](out/cas_b_transitoire.png)
- `out/carte_temp_b.png` : carte des températures (faces avant et arrière de la carte, boîtier déplié) à la fin du cas b. `out/carte_temp_c.png` et `out/carte_temp_e.png` donnent la même vue pour les cas c et e.

  ![carte b](out/carte_temp_b.png)
- `out/reseau_cas_b.png` : modèle A seul.
- `out/recos_cas_b.png` : conception actuelle contre conception recommandée.

**Lecture :**
- **Le point chaud est au bout de la carte (X ≈ 48)**, là où se trouvent le pilote (1,07 W sur 16 mm² de semelle) et les LED 10-11. La carte n'étale presque pas la chaleur le long de X : en tenant compte des fuites par les bords, la chaleur ne s'étale que sur environ 9 mm. Le pilote fait donc un point chaud local de +15 K.
- **L'ATtiny lit environ 14 K de moins que la LED la plus chaude et 17 K de moins que le pilote.** La baisse 95 → 115 °C « lue » arrête donc la LED vers 118 °C et non vers 95 °C.
- **Avec la baisse, la LED reste sous 125 °C, même après 1 h.** Le régime se stabilise vers 73-77 % d'intensité, sans emballement. La marge (7 K) reste plus petite que l'incertitude du capteur interne : une lecture trop basse de 10 K amène la LED à **≈ 125 °C** (modèle A, `recos.py`).
- **Pendant l'essai R148 (e), l'ATtiny arrive à 94 °C, à 1 K du seuil.** Selon l'erreur du capteur, la baisse peut se déclencher pendant l'homologation et retirer encore de la lumière.
- **Brûlure au toucher :** au-delà d'environ 60-65 °C, l'alu brûle en 1 s (ordre de grandeur ISO 13732-1). C'est le cas dans les cas b, c et e. Ce n'est pas une limite des composants, mais il faut le savoir.

## 4. Confiance dans les chiffres
**Accord A / C sur le cas b, régime établi sans baisse :**

| | Modèle A | Modèle C |
|---|---|---|
| LED (moyenne) | 125 | 127 |
| Pilote | 134 | 139 |
| Abaisseur | 128 | 130 |
| Boîtier | 105 | 107 |
| ATtiny | 124 | 119 (A ne voit pas la position exacte du capteur) |

**Sensibilités (cas b sans baisse, modèle A, `recos.py`) :**
- buck à 80 % au lieu de 85 % : +3,5 K ;
- ambiance 40 °C : +4 K ;
- soleil 800 W/m² : −3 K ;
- Rjc du pilote 8 K/W au lieu de 4 : +2,7 K sur le pilote ;
- VF en bas de classe (2,10 V) : +2,5 K sur le pilote ;
- chemins parasites (air, peigne) supprimés : +1,3 K ;
- colle de 0,3 mm : +0,2 K ;
- contact sec de l'épaulement entre 500 et 3000 W/m²K : carte → alu de 8,7 à 6,5 K/W.

**Plus grosses incertitudes :**
- les **coefficients d'échange extérieurs** (±20 %, soit ±10 K sur le boîtier en air calme) ;
- le **contact réel carte → alu** (pad écrasé, contact sec, vernis) ;
- le **remplissage de cuivre** : la carte n'est pas encore routée dans `clignotant_avant.kicad_pcb` (0 piste), j'ai supposé F.Cu 60 %, In1/In2 90 %, B.Cu 45 % [E] ;
- Rjc et RθJB des CI [E] ;
- l'**erreur du capteur de l'ATtiny** (quelques °C, jusqu'à ±10 °C selon la fiche, à vérifier).

## 5. Recommandations (effet prédit)
Le modèle C donne le régime établi du cas b **sans** baisse (pour isoler l'effet du changement), puis le transitoire **avec** baisse. Script : `fd_recos.py` (et `recos.py` pour le modèle A).

| # | Changement | Coût | LED max | Pilote | Abaisseur | Carte → alu |
|---|---|---|---|---|---|---|
| 0 | v2.1 actuel | — | 133 | 139 | 130 | 7,5 K/W |
| 1 | **PCB :** bande de masse sur les 2 bords longs, cuivre à **0,2 mm** du bord (au lieu de 0,3), **sans vernis** sous le pad (B.Cu) | gratuit (règles KiCad) | 128 (−5) | 133 (−6) | 126 | 5,0 |
| 2b | 1 + **gel thermique** (k ≈ 3) dans le jeu de 0,1 mm entre la tranche et le méplat + **pâte** sur l'épaulement (contact sec aujourd'hui) | quelques € | 120 (−13) | 125 (−14) | 121 | 2,1 |
| 2 | 2b + rails élargis à 0,6 mm (\|Z\| 3,6-4,2) | refaire le placement (composants jusqu'à \|Z\| 3,8 aujourd'hui) | 119 | 124 | 120 | 1,7 → peu de gain, **non retenu** |
| 3 | 2 + tranche métallisée (option JLC) | ≈ +20-40 € le lot [E] | (modèle A : −13) | | | 0,6 |
| 4 | **VLED 6,36 → 5,9 V** (R1 73,2 k → 66,5-68,1 k ; −0,26 W dans le pilote pendant l'éclat, −0,08 W en position) | gratuit | 127 (−6) | 130 (−9) | 125 | — |
| 5 | Déplacer le pilote au milieu de la carte | refaire le placement | 131 (−2) | 139 (0) | 135 (+5) | **inutile** |
| 6 | **Firmware :** baisse de **85 à 105 °C** (au lieu de 95 à 115) | gratuit | avec baisse (A) : 104 | 109 | — | — |
| 7 | Courant LED 94 → 75 mA | −20 % de lumière | 112 sans baisse (A) | 119 | — | — |
| **R** | **1 + 2b + 4 + 6** | ≈ gratuit | **116** sans baisse ; **105 avec baisse** | **118 ; 105** | **116 ; 106** | 2,1 |

Recommandés : **1, 2b, 4 et 6**. Avec la combinaison R, le cas b à 10 min avec baisse donne **LED 105, pilote 105, abaisseur 106, ATtiny 94, boîtier 93 °C, intensité 77 %**. On gagne ≈ 13 K de marge pour la même lumière. À l'essai R148 (e), le modèle A prévoit **100 % d'intensité et ≈ 67 % de lumière**, contre 60 % aujourd'hui.

**Détails et précautions :**
- **Point 1.** Les bandes de bord doivent être de la **masse** sur les 4 couches. Ne pas laisser de VLED nu face à l'alu : l'anodisation isole, mais une arête rayée et une tige M8 vissée sur un support relié à la masse suffisent à faire un court-circuit. Sous l'épaulement (face avant), garder le vernis.
- **Point 2b.** Choisir une pâte ou un gel **sans relargage d'huile silicone** (gap-filler qui polymérise, ou pâte « non-silicone »). L'huile qui migre fait de la buée grasse sur la lentille.
- **Point 4.** À valider par l'étude électrique : **VF max de classe à 94 mA, à froid (−20 °C, VF +0,09 V par LED [E])** + 0,85 V de marge du pilote ≤ 5,9 V. Sinon, prendre 6,0 V : le gain est d'environ 2/3.
- **Point 6.**
  - Les seuils seuls coûtent de la lumière pendant l'essai R148 : 87 % d'intensité avec la carte actuelle (modèle A). Il faut donc les combiner avec 1 et 2b.
  - Autre solution ou complément : mesurer le **décalage du capteur pièce par pièce** (lecture à 25 °C connu, stockée en EEPROM).
  - Si la carte est replacée un jour, mettre **l'ATtiny à environ 5 mm du pilote** : il lirait ≈ +5 K de plus, d'après la carte C, et verrait mieux le point chaud.
  - Tel quel, le firmware n'a pas de 2e palier. Ce n'est pas nécessaire d'après les calculs : le régime se stabilise.
- **Lentille.**
  - Elle suit le boîtier à 1 K près : 95 °C en cas b avec baisse, 102 °C sans, 88 °C en cas c. Le PMMA standard est à sa limite.
  - Pour la série, prendre un **PMMA haute température (HDT ≥ 105-110 °C)** ou un **PC stabilisé UV**.
  - La **résine 8001** du prototype a une HDT de l'ordre de 50-60 °C [E, à vérifier sur la fiche JLC] : **ne pas faire l'essai au soleil avec elle**, ou accepter de la déformer.
- **Conflit mécanique.** Hors de mon périmètre, mais la lecture de `clignotant_avant.kicad_pcb` le montre (`check_rails_kicad.py`) : le boîtier de U4 (HTSSOP-24 de 7,8 mm, posé dans le sens de la hauteur de carte) va jusqu'à **\|Z\| ≈ 3,9**, alors que les rails commencent à 3,85. Il y a ≈ 0,05 mm d'interférence possible : à vérifier par le contrôle de collision. Avant la v2.1, le contrat supposait des composants à \|Z\| ≤ 3,2, ce que le placement actuel ne respecte pas (U1, U2, U3, U4, D1, D2…).

## 6. Froid, choc thermique et buée (cas d) [C, `froid.py`]
- **Températures :** à −20 °C en roulant, les jonctions restent entre −12 et 17 °C. Aucune limite basse n'est atteinte (ATtiny −40 °C, céramiques X7R −55 °C). La lumière est même **+10 %**.
- **Choc thermique :**
  - à chaque éclat, la jonction LED fait ≈ 8 K aller-retour et le point de soudure moins de 1 K : fatigue négligeable ;
  - le grand cycle journalier va de −20 à 110 °C, soit 130 K ;
  - **lentille PMMA contre alu :** glissement de 0,12 mm en bout entre 20 et 110 °C, soit **≈ 230 % de cisaillement** pour un joint 7091 de 0,05 mm. **Recommandation : jeu de colle ≥ 0,15-0,2 mm sur les flancs** (≈ 60 %) ;
  - carte FR4 contre alu : 0,06 mm, repris par le pad.
- **Buée :**
  - de l'air enfermé à 20 °C / 50 % HR a un point de rosée de 9 °C. Il contient ≈ 26 µg d'eau dans ≈ 3 cm³, soit ≈ 0,1 µm d'eau sur la lentille : un voile visible quand elle est la surface la plus froide (froid, pluie sur une lampe chaude) ;
  - le silicone 7091 laisse passer la vapeur, donc la cavité finit par prendre l'humidité extérieure ;
  - en plus, une lampe scellée à 20 °C puis chauffée à 110 °C est en **surpression de 31 kPa**, soit **7,6 N** sur la lentille. En refroidissant (pluie, Kärcher), la dépression aspire l'eau par le moindre défaut ;
  - **recommandation : membrane d'évent type Gore** (déjà citée dans `docs/essais-et-risques.md`) ou, au minimum, montage à l'air sec avec un dessiccant.

## 7. Ce qu'il faut mesurer sur le prototype [P] et comment
Matériel : multimètre à thermocouple K, de préférence à fil fin de 0,1-0,2 mm. Collage au Kapton + une goutte de colle cyanoacrylate ou époxy.

1. **Boîtier, cas e (le plus utile, il cale tout le reste).**
   - Thermocouple sur le **méplat haut à X ≈ 48** (au-dessus du pilote), lampe à 14,4 V en alim de labo, clignotement 90/min, 30 min, dans un carton fermé (air calme) à environ 23 °C.
   - Prévu : **≈ 73 °C à 10 min, 79 °C à 20 min, 81 °C à 30 min**.
   - Si on mesure plus de 8 K au-dessus, les échanges extérieurs sont plus faibles que prévu.
   - Relever aussi le **courant d'entrée** : prévu **0,31 A pendant l'éclat** et 0,10 A en position. Cela valide le bilan et le rendement du buck.
2. **Carte → alu.** Avant de fermer, coller un 2e thermocouple sur le **boîtier de U4** et le faire sortir avec les 3 fils par la tige. Prévu en fin de cas e : ≈ 110 °C sur U4, soit ≈ 30 K au-dessus du boîtier. Si l'écart est nettement plus grand, le contact pad / épaulement est moins bon que les 7,5 K/W calculés.
3. **Capteur de l'ATtiny.** Le firmware garde la dernière température dans une variable ; on la lit par UPDI (`pymcuprog read`). Mesurer à 25 °C, puis carte posée sur une plaque chauffante à environ 85 °C avec le thermocouple sur U3. Cela donne le décalage à corriger.
4. **Lumière à chaud.** Au luxmètre à 1 m dans l'axe, à 1 min et à 30 min de clignotement. Prévu : **≈ −35 à −40 %** entre l'état froid et 30 min.
5. **Seulement après ces mesures :** cas b au soleil, sans dépasser 10 min et **pas avec la lentille en résine**. Optionnel : la tension de jonction d'un segment, carte hors boîtier, pour mesurer Tj par la méthode VF après étalonnage au four.

## 8. Fichiers
| Fichier | Rôle |
|---|---|
| `params.py` | Géométrie, matériaux, bilan électrique, corrélations, cas. `python params.py` affiche le bilan. |
| `coupe2d.py` | Modèle B, conductance du bord. Produit `out/coupe_bord_carte.png`. |
| `reseau.py` | Modèle A, tous les cas avec et sans baisse. Produit `out/reseau_cas_b.png` et `out/reseau_resultats.json`. |
| `fd25d.py` | Modèle C. `python fd25d.py b c e a d d2` dure ≈ 6 min CPU ; `b` seul ≈ 1,5 min. Produit les cartes `out/carte_temp_*.png` et les JSON. |
| `figure_cas_b.py` | Figure finale du cas b (A + C). |
| `recos.py`, `fd_recos.py` | Variantes de conception, capteur, sensibilités. |
| `froid.py` | Buée, pression interne, dilatations. |
| `check_rails_kicad.py` | Composants arrière contre bandes de pad (Python de KiCad). |

Tout se lance avec `.venv/bin/python simulations/thermique/<script>.py`, depuis `simulations/thermique/`.
