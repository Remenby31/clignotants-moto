<!-- capsule-fine:entete -->
<a href="../../README.md"><picture><source media="(prefers-color-scheme: dark)" srcset="../../docs/brand/logo/logo-sombre.svg"><img src="../../docs/brand/logo/logo-clair.svg" alt="Capsule Fine" height="40"></picture></a>

# Lentille v3 « perles » (option A) — conception et vérification (2026-12-05)

## TL;DR
- ✅ **Clignotant avant cat. 11 conforme sur toute la grille.**
  - LED P2720 du groupe le plus faible (7JF), à chaud, pièce réelle comptée à × 0,88 : **147 cd dans l'axe** et pire point à **1,61 × le minimum** à 100 % de PWM.
  - **Réglage firmware : ambre avant 75 %** (soit l'équivalent de ~70 mA). On garde alors 1,2 de marge partout.
  - Plancher 0,3 cd jusqu'à 80° extérieur : ✅ (2,1 cd mini). Maximum : 356 cd avec le groupe le plus fort, pour 1000 autorisés ✅.
- ✅ **Arrière cat. 12 avec la même lentille** : à **PWM 50 %**, pire point à 1,45 × le minimum (74 cd dans l'axe). Il suffit de 42 %.
- ⚠️ **Perles** : ondulation **±15 %** au pas des LED (pile à la limite), pas de point dur, 75 % de la hauteur de bande éclairée. Le quart bas reste sombre pendant le clignotement : c'est la bande « position ».
- ❌ **Fumée : T ≥ 0,56 n'est pas atteint.** À 100 % de PWM, la limite est **T ≥ 0,76** si la fumée est teintée dans la masse (les coussins rallongent le trajet dans la matière à ~4 mm). Elle est de **T ≥ 0,63** si la fumée est une peau teintée en surface.
- **Feux de position** (bande basse dédiée + nervure séparatrice ajoutée au peigne) :
  - **Blanc avant : PWM 100 %** (4,8 cd au pire groupe ; il faut ≥ 99,5 %). ✅, mais sans marge supplémentaire.
  - **Rouge arrière :** le débordement vers le haut est maîtrisé (pic partout / pire point de grille = **3,3**). Mais la lumière manque : il faut une LED d'au moins **22,8 lm à 140 mA** (moitié haute du groupe 5D7E). On règle alors la PWM rouge **pour chaque feu** à 4,8 / (0,30 × Φ@94 mA), soit **~80-85 %** avec une LED du haut du groupe.
  - Avec une LED rouge du bas du groupe (14,3 lm), **impossible** (il faudrait 160 %). → Trier ou choisir un rouge plus lumineux (§ 5).
- Fichiers : `hardware/boitier/lens_v3/` (lens_v3.step/.stl, rib_v3.step/.stl, make_lens.py, lens_v3_params.json) ; figures `fig_v3_grilles.png`, `fig_v3_perles.png`, `fig_v3_polaires.png`.

## 1. Géométrie (hardware/boitier/lens_v3/make_lens.py, build123d)
- **Base** = `make_lens()` de `boitier_fine.py`, non modifié : bande |Z| ≤ 1,95 (fente 2,2 − joint 0,25), peau R 5,5, bouchon du dôme Y ≥ 1,25, bout intérieur arrondi.
- **12 coussins ambre**, un par LED, sur la face intérieure, pour Z ≥ −0,9. Surface **biconique asphérique**, convexe vers la LED :

  | Paramètre | Valeur |
  |---|---|
  | Sommet | Y = 1,99 (1,39 mm au-dessus du phosphore de la P2720) |
  | Rayon au sommet en X | 1,58 mm |
  | Rayon au sommet en Z | 2,05 mm |
  | Conique kx / kz | −2,33 / −2,69 (hyperboloïdes) |
  | Axe optique | Z = +1,67 (0,17 au-dessus de la LED, pour recentrer le faisceau ; la peau R 5,5 le rabat vers le bas) |
  | Légère pente | −0,024 |
  | Largeur en X | ±2,15 autour de la LED, ou jusqu'à 0,55 mm de chaque cloison |

  Le relief est **bas** : il plafonne à Y 4,06 et se fond dans la face Y 4,0.
- **6 bandes position** sous la bande, pour Z ≤ −1,4, entre les cloisons :
  - surface cylindrique asphérique en Z : sommet Y 2,55, rayon 1,17, conique −2,46, axe Z −2,33 (vers la LED de position) ;
  - **dépoli σ ≈ 8°**.
- **Nervure séparatrice blanche**, à ajouter au peigne (`rib_v3.step`, 83 mm³, même résine) dans chaque case, entre les cloisons. Section :
  - au ras de la carte, Z −0,6..−0,1, entre le boîtier P2720 (Z ≥ 0,125) et la LED de position (Z ≤ −0,75) ;
  - remontée jusqu'à Y 2,15 ;
  - puis, de Y 2,9 à Y 3,9, dans le vide de 0,5 mm laissé entre coussins et bande position (Z −1,35..−0,95).
  - Jeux : 0,05 avec la lentille, 0,15 avec la LED de position, 0,23 avec la P2720.
  - **Elle bloque le trajet LED de position → coussins ambre.** Sans elle, le rouge sortait à 20-40° vers le haut.
- **Contrôles faits sur le STL exporté :**
  - pas d'interpénétration avec le peigne (jeu 0,1), le corps (jeu 0,25) ni la nervure (jeu 0,05) ;
  - **épaisseur mini 2,16 mm** (≥ 1,2 exigé) ;
  - plus petit élément : la bande position, 0,55 mm de haut (≥ 0,3) ;
  - plus petit rayon : 1,17 mm ;
  - volume 744 mm³ (0,89 g de PMMA).
- **Le peigne n'a pas besoin d'autre changement.** Les coussins restent dans l'entonnoir (|Z| ≤ 1,95, à ≥ 0,55 des cloisons).

## 2. Résultats (lancer de rayons sur la vraie lentille STL, scène CAO v3, 1,8 M rayons ambre + 0,9 M position)

**Hypothèses**
- **Pièce réelle × 0,88** (estimé) : forme et polissage des coussins −8 %, absorption de la résine ou du PMMA clair sur ~4 mm −2 à −4 %. Sur une impression SLA non polie, compter plutôt × 0,7.
- **Courant** : 94 mA crête (Rext 200 Ω inchangée : **une seule Rext pour les 16 sorties du STP16**, donc on règle l'ambre par la PWM /OE et non par le courant).
- **Flux P2720** au pire cas : 7JF 59,4 lm @300 mA × 0,377 (94 mA) × 0,93 (chaud) = 20,8 lm, × 0,88 = 18,3 lm/LED.
- **Position** :
  - blanc LW G6SP-EAFA : 7,1-14 cd @140 mA ;
  - rouge LS G6SP.01-5D7E : 14,3-28,5 lm @140 mA (fiches LCSC) ;
  - les deux × 0,72 / 0,70 à 94 mA.

| Fonction | Réglage | Axe | Pire point / mini | Pic (partout, |V| ≤ 75°) | Plancher du champ | Verdict |
|---|---|---|---|---|---|---|
| Avant ambre cat. 11 (7JF chaud) | **PWM 75 %** | 109 cd | **1,20** | 119 cd (groupe fort : 356 à 100 %) | 1,8 cd ≥ 0,3 | ✅ |
| Avant ambre, 100 % | 100 % | 147 cd | 1,61 | — | 2,1 | ✅ |
| Arrière ambre cat. 12 (7JF chaud) | **PWM 50 %** | 74 cd | 1,45 | 77 cd ≤ 500 | 1,2 | ✅ |
| Blanc avant (groupe faible) | **PWM 100 %** | 4,8 cd | 1,20 | 15 cd (groupe fort ≤ 31) ≤ 140 | 0,27 ≥ 0,05 | ✅ (tout juste) |
| Rouge arrière, groupe faible (14,3 lm) | 100 % | 3,0 cd | 0,75 | 9 cd | 0,17 | ❌ trop faible |
| Rouge arrière, groupe fort (28,5 lm) | **PWM 83 %** | 5,1 cd | 1,27 | **15,9 cd ≤ 17** (grille 9,9) | 0,29 | ✅ |

**Rouge : fenêtres de PWM**
- Groupe fort : **80-86 %** (pic partout ≤ 17). Si l'on ne regarde que la grille : jusqu'à 134 %.
- Groupe faible : **aucune**.

**Blanc vu de l'arrière** (blanc groupe fort à 60 %) :
- 1,2 cd au plus juste derrière le plan transversal (H 95°, côté extérieur) ;
- **0,12 cd** dans la zone 150-180° ;
- 0 à 180°.

Le masque alu sous Y = 1 du boîtier v2.2 fait son travail. ⚠️ Ce résiduel de 0,12 cd sort par le bout du dôme : à voir au prototype, de nuit.

**Perles** (`fig_v3_perles.png`)
- Vue de face : 12 perles ovales, ondulation ±15 %, luminance moyenne ~780 kcd/m² (LED typiques, sans fumée).
- À 20° vers l'extérieur : perles plus étroites et plus nettes.
- À 10° vers le haut : perles en haut de bande.
- Il n'y a pas de point dur : chaque coussin est rempli. La bande basse (position) reste sombre pendant l'éclat.

**Fumée** (T = transmission interne de 2,3 mm de matière)
- La lumière traverse ~4,4 mm de matière. Une **teinte dans la masse** coûte donc deux fois plus : à 100 % de PWM, **T ≥ 0,76**.
- Une **peau teintée** (vernis fumé, film ou teinture de surface d'environ 0,1 mm) coûte une seule fois : **T ≥ 0,63**.
- Pour atteindre T 0,56, il faudrait +15 à +35 % de lumière ambre. Il n'y a plus de marge de courant (STP16 ≤ 100 mA).

## 3. Firmware (main.cpp) — valeurs à mettre
| Constante | Avant | Arrière |
|---|---|---|
| AMBER_PCT | **75** | **50** |
| POS_PCT | **100** (blanc) | **réglé au luxmètre sur chaque feu : 4,8 cd dans l'axe, sans dépasser ~85 %**. Avec une LED du haut du groupe : ~80-85 %. |

Si les LED rouges livrées sont du bas du groupe 5D7E, le rouge ne passe pas, quelle que soit la PWM.

## 4. Fabrication
- **Surfaces à polir optiquement** (Ra ≲ 0,05 µm, sans rayure ni lignes de couches) :
  1. la **peau extérieure** (bande + dôme) ;
  2. les **12 coussins** de la face intérieure (surfaces qui font l'image, les plus critiques) ;
  3. la face plane Y = 4,0 entre coussins : souhaitable.
- **Surfaces non optiques :**
  - bandes position : un fin dépoli (~8°) est **voulu**, le brut d'impression fin ou un sablage léger convient ;
  - flancs collés et siège du dôme.
- **Prototype JLC3DP résine claire** : la face intérieure est un champ de hauteurs vu de −Y. Il faut l'imprimer **face intérieure vers le haut** (coussins sans supports), puis poncer et polir les coussins, ou les vernir au trempé. Compter alors ~× 0,75 au lieu de × 0,88 → ambre avant à ~90 % de PWM au lieu de 75 %.
- **CNC PMMA** (série) : 2 prises en 3 axes. La peau se fait depuis +Y, la face intérieure depuis −Y (fraise boule Ø 0,5-1 pour des rayons ≥ 1,17), puis polissage vapeur ou au tampon. Aucune dépouille n'est nécessaire.
- **Peigne** : ajouter `rib_v3` au peigne (fusion des volumes, même résine blanche). La nervure fait 0,4 mm d'épaisseur dans la partie haute, 0,5 au ras de la carte.

## 5. Ce qui reste ouvert
- **Rouge de position.** Il manque de lumière avec le bas du groupe 5D7E. Trois solutions :
  - (a) trier les LED et calibrer chaque feu (ci-dessus) ;
  - (b) prendre un rouge plus lumineux au même pas, par exemple OSRAM LJ CRBP.01 (C17590353, 61-130 lm @350 mA, 1122 en stock). Empreinte et couleur à vérifier ;
  - (c) agrandir la bande position, mais au détriment de l’ambre (estimé : ~−10 à −15 % de cd ambre par 0,4 mm de bande position en plus).
- **Fumée à T 0,56** non atteinte (voir § 2).
- **Le facteur × 0,88 pour la vraie pièce est estimé.** Mesurer au luxmètre à ≥ 3,16 m le premier proto poli, à froid puis après 30 min de clignotement.
- **Les coussins ont été optimisés dans un modèle droit** (sans dôme ni bout arrondi), puis **vérifiés sur la pièce build123d complète** : la pièce réelle donne ~9 % de moins que le modèle droit (dôme, bout arrondi, nervure réelle). Les chiffres ci-dessus sont ceux de la pièce réelle.

Scripts : `lens3.py` (modèle), `lens3_search.py` (coussins ambre, Nelder-Mead), `lens3_pos_search.py` (bande position), `lens_v3_verif.py` (vérification sur le STL réel). Calcul total de cette étape ≈ 5 min.

---

## Mise à jour du 2026-12-05 : R3 = 221 Ω → 85 mA crête, et budget thermique des feux de position ≤ 0,8 W

### 1. Ambre à 85 mA (lens_v3_verif.py, I_LED = 85)
Calcul pour une P2720 7JF chaude, à 85 mA : 59,4 lm × 0,343 × 0,93 = 18,9 lm, × 0,88 pour la pièce réelle = 16,7 lm/LED.

| Fonction | Résultat | Firmware |
|---|---|---|
| Avant cat. 11, marge 1,2 sur toute la grille | À 100 % : 134 cd dans l'axe, pire point 1,46 × le minimum ; plancher 1,9 cd | **AMBER_PCT avant = 82 %** |
| Arrière cat. 12, marge 1,2 | 46 % suffisent ; à 50 % : pire point 1,31 (67 cd) | **AMBER_PCT arrière = 50 %** |
| Maximum à 99,5 mA (pire courant), groupe le plus fort, 100 % | ≈ 380 cd, sous les 1000 autorisés | ✅ |
| Fumée la plus sombre qui passe à 100 % | **T ≥ 0,81** (teinte dans la masse) / **T ≥ 0,70** (peau teintée) | ❌ objectif 0,56 |

### 2. Feux de position : LED plus efficaces (recherche LCSC, API jlc.py, fiches OSRAM lues)
| LED | LCSC · stock | Boîtier | Flux à 85 mA (groupe faible) | Remarques |
|---|---|---|---|---|
| Blanc **OSRAM KW DMLS31.SG** (Synios P2720, Cx 0,32 / Cy 0,33) | **C2842552 · 16** (C2830577 · 4) | 2,75 × 2,0 × 0,6 mm, **même empreinte que l'ambre** | 212-334 lm @700 mA × 0,16 (courbe de la fiche) = **34-53 lm** | AEC-Q102 ; ×2,3 sur la LW G6SP ; « pas pour nouveau design » ; 16 pièces = 2 feux avant + 4 de rechange |
| Rouge **OSRAM KR DMLS31.23-5K8L** (Synios P2720, 621 nm) | **C2899701 · 451** | 2,75 × 2,0 × 0,6 | 71-180 lm @700 mA × ~0,15 (estimé) = **11-27 lm** | même empreinte ; groupe plus serré : **-5L7L C50094142 · 73** (112-159 lm → 17-24 lm @85 mA) |
| Rouge OSRAM LJ CRBP.01-JZLX (OSLON Signal) | C17590353 · 1122 | 3,0 × 3,0, dôme silicone | 61-130 lm @350 mA × ~0,27 = 16-35 lm | λdom 612-637 nm : la borne basse touche la limite rouge ECE (à trier) ; pas AEC ; autre empreinte et optique non recalculée |
| (actuelles) LW G6SP-EAFA / LS G6SP.01-5D7E | C2892065 / C7527766 | 3,5 × 3,2 × 2,1 | blanc 14,6-29 lm ; rouge 9-18 lm | — |

**Optique.** La bande « position » de la lentille v3 plafonne à **~0,25-0,30 cd par lm et par LED** au pire point de grille, que la LED soit au format G6SP ou P2720. J'ai aussi essayé un « pied » collecteur qui descend vers la LED (lens3.lens_mesh_v3b) : rien de mieux, 0,24-0,36, bruit compris. La limite vient de la place : la bande position ne fait que 0,55 mm de haut (Z −1,95..−1,4), et les LED de position sont sous la bande. L'agrandir aux dépens de l'ambre n'a rien donné sans réoptimisation complète.

**PWM nécessaires** (P2720 de position, lentille v3 telle quelle, sans marge 1,2 / avec) :

| | PWM | Puissance (6 sorties) | Puissance en **paires série** (3 sorties) |
|---|---|---|---|
| Blanc avant KW DMLS31.SG, groupe faible | **47 % / 57 %** | 1,6 / 2,0 W ❌ | **0,82 / 0,99 W** ⚠️ |
| Rouge arrière KR DMLS31.23-5L7L, groupe faible | **95 % / > 100 %** ❌ | 3,3 W ❌ | 1,6 W ❌ |
| Rouge arrière KR DMLS31.23-5K8L, haut du groupe (27 lm), calibré par feu | ~60 % / 71 % | — | 1,0-1,2 W ❌ |

Puissance = sorties × 85 mA × PWM × 6,8 V.

**Verdict.**
- L'objectif « PWM ≤ 25 % » **n'est atteignable ni en blanc ni en rouge** avec cette bande de 0,55 mm.
- Le levier électrique le plus fort est de **câbler les LED de position en 3 paires série**. Le même courant de 85 mA allume alors 2 LED ; Vf blanc 2 × 2,65 = 5,3 V et rouge 2 × 2,1 = 4,2 V restent sous 6,8 V moins la marge du STP16. Cela **divise par deux la puissance** pour la même lumière, et le **blanc** rentre alors à ~0,8 W avec 47 % de PWM.
- Le **rouge** demande en plus une optique de position plus grande. Proposition : une lentille **arrière** spécifique. L'ambre arrière a ×2,2 de marge (46 % suffisent), on peut donc lui prendre de la hauteur de bande pour le rouge. C'est à concevoir : non fait ici, estimé ×2 sur le rouge.

---

## Gel (décision Main) : LED de position P2720 en 3 paires série (OUT6-8), 85 mA crête, lentille ARRIÈRE dédiée

### Lentille arrière `hardware/boitier/lens_v3/lens_v3_rear.step/.stl` (+ `rib_v3_rear.step/.stl`, paramètres `lens_v3_rear_params.json`)
Même extérieur que l'avant (`make_lens()` du boîtier), avec ces différences :
- **Coussins ambre identiques, limités à Z ≥ +0,6.** On consomme la marge de l'ambre arrière.
- **Bande rouge 1,85 mm de haut** (Z −1,95..−0,1) au lieu de 0,55 : face plate à Y 3,2, **texture dépolie ~σ 25°** (grain VDI ~27-30 ou sablage fin ; à valider sur le proto).
- **Rainure** Z −0,05..0,55 dans la lentille, jusqu'à 1,2 mm sous la peau. Sans elle, le rouge remontait par l'intérieur de la lentille et ressortait par les coussins, 20-70° vers le haut.
- **Nervure du peigne arrière** (`rib_v3_rear`, remplace `rib_v3` sur le peigne arrière) : lame Z 0..0,5, de Y 0,7 (0,1 au-dessus des P2720 ambre) jusqu'à 0,1 sous le fond de rainure, attachée aux cloisons.
- L'avant garde `lens_v3` + `rib_v3`.

### Vérification sur les STL réels (lens_v3_final.py, 1,4 M rayons par lentille, pièce réelle × 0,88, 85 mA)
| Fonction | Résultat | Réglage |
|---|---|---|
| Ambre avant cat. 11 (7JF chaud), marge 1,2 | pire point à 100 % = 1,45 × le minimum | **AMBER_PCT avant = 82 %** |
| Ambre arrière cat. 12 (lentille arrière), marge 1,2 | pire point à 100 % = 1,25 × le minimum ; maximum 223 cd ≤ 500 | **AMBER_PCT arrière = 96 %** (presque plus de marge) |
| Rouge arrière KR DMLS31.23 **-5L7L (C50094142, 73 en stock)** : 112-159 lm @700 mA → 14,8 (groupe faible, × 0,88) à 23,9 lm (groupe fort, 99,5 mA) | une seule PWM pour tout le groupe : **73 % (≥ 4 cd × 1,2 au pire point, groupe faible) … 92 % (≤ 17 cd partout, groupe fort, débordement vers le haut compris)** | **POS_PCT rouge = 82 %** → 4,4-15 cd |
| Rouge KR DMLS31.23 **-5K8L (C2899701)** : 71-180 lm, écart ×2,5 | aucune PWM ne convient : il faut ≥ 96 % pour le groupe faible et ≤ 81 % pour le groupe fort | ❌ **prendre la -5L7L** |
| Blanc avant KW DMLS31.SG (C2842552), lentille avant v3 inchangée | 4 cd × 1,2 au pire point (groupe faible) dès **87 %** ; 4 cd sans marge dès 72 % ; maximum ≤ 44 cd | **POS_PCT blanc = 87 %** ❌ objectif ≤ 60 % |

### Puissance en mode position (3 paires × 85 mA × PWM × 6,8 V, rail VLED, hors rendement du buck)
- Avant (blanc 87 %) : **1,5 W** (1,25 W à 72 % sans marge).
- Arrière (rouge 82 %) : **1,4 W**.
- → **L'objectif thermique de ≤ 0,8 W n'est pas tenu** : il manque ×1,8.

Leviers restants, non faits ici :
- **(a) Lentille avant à bande blanche agrandie, comme à l'arrière** (Z ≤ −0,1, coussins à partir de Z ≥ 0). Estimé : blanc ~60 % (~1,0 W), mais ambre avant à ~100 % de PWM (plus aucune marge ni fumée).
- **(b) Baisser la marge position de 1,2 à 1,0** : −17 %.
- **(c) Réduire VLED en mode position** (le STP16 n'a besoin que de Vf paire + ~0,5 V : 5,8 V en blanc, 4,7 V en rouge), si l'alimentation le permet : −15 à −30 %.
