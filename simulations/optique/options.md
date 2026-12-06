# Options de conception · clignotant R148 (suite de rapport.md, 2026-12-05)

## TL;DR
1. **Le levier décisif est la LED, pas la taille du boîtier.** Remplacer la LY G6SP par la **Synios P2720 « jaune converti » (PC-ambre) OSRAM KY DMLQ31.FY** (LCSC **C17591985**, 780 en stock, ~0,70 $, AEC-Q102, 2,75 × 2,0 × 0,6 mm, même pas de 4,3 mm). À 100 mA, elle donne **×4 de flux au pire cas** (groupe faible, chaud). C'est du PC-ambre, donc il ne perd que **−7 % à 85 °C**, contre −30 % pour l'InGaAlP.
2. **Avec cette LED et une lentille claire microstructurée** (Fresnel + lentilles par LED), le boîtier actuel (bande 4,4) passe la cat. 11 avec **108 cd au pire cas à 66 mA** (123 cd typique). Il faut **2,9 W** par feu pendant l'éclat, contre ~4,2 W aujourd'hui. À 100 mA (limite du STP16), on a **161 cd au pire cas**, ce qui laisse de la place pour une **fumée jusqu'à T ≈ 0,56**.
3. **Mais l'aspect « sans points » coûte très cher.** Les lentilles Fresnel montrent les 12 LED : ondulation ±9-11 %, 12 taches, voir `fig_options_aspect.png`. Le seul aspect sans points qui passe 90 cd demande une bande de 8 mm (corps 14,6 × 16,6), un dépoli 15° et **171 mA, soit ~8 W par feu**, avec un nouveau pilote (> 100 mA). Le diffuseur g 0,85 pur demande **365 mA et 17 W** (bande 10) : irréaliste.
4. **Agrandir la bande aide peu** pour un diffuseur : un diffuseur lambertien donne I = Φ/π, quelle que soit sa surface. Avec la Fresnel, le gain est de +35 % de 4,4 à 6 mm, puis rien au-delà. **Garder les LY G6SP ne passe jamais** : au mieux 84 cd au pire cas, avec bande 10, Fresnel et 140 mA.
5. **Arrière :** 50 cd est facile avec la P2720 (~33 mA ou PWM). **Rouge de position :** toujours non résolu avec une lentille Fresnel, à cause de la fuite vers le haut. Il lui faut une optique à lui. **Blanc avant :** OK à ~55 % de PWM avec une bande basse dépolie.

## 1. Méthode (ce qui est calculé / estimé)
- **Modèle paramétrique** (`design_space.py`) :
  - section gélule de hauteur bande + 6,6 mm, longueur 60, peau de lentille R = H/2, lentille de 2,5 mm d'épaisseur ;
  - peigne à entonnoirs, cloisons aux mêmes X ;
  - rangée ambre ramenée au plus près de l'axe de la bande (Z = +1,5 à 4,4 comme aujourd'hui ; 0,5 à 6 mm ; 0 au-delà).
- **Calage** sur le modèle CAO complet de l'étude principale, à bande 4,4 : clair 1,00 ; Fresnel 0,97 ; diffuseur 0,96. Facteur 0,95 appliqué partout.
- **Lentille « Fresnel + lentilles »** :
  - modèle idéal (déviation paraxiale sur la face intérieure, focale ≈ distance LED-lentille + 0,6 mm, lentilles en X de 1,2 fz, dépoli 5°) ;
  - × **0,85** pour les pertes d'une vraie pièce **(estimé)**.
- **Ce qu'on compare** : le **pire point de la grille R148** (A3-I) ramené à l'axe, LED du groupe le plus faible, à chaud, avec une marge de 1,2 visée.
- **Plancher à 80° extérieur** : pas évalué ici (pas de dôme dans le modèle paramétrique). L'étude principale montre que le dôme y suffit.
- **Aspect** :
  - **ondulation de luminance au pas des LED** (harmonique 4,3 mm, insensible au bruit Monte Carlo) ;
  - **part de la hauteur de bande éclairée** à plus de 50 %.
  - « Sans points » = ondulation ≤ ±8 % et hauteur ≥ 70 %. Seuil calé à l'œil sur `fig_options_aspect.png` : à ±10-13 %, on voit encore nettement 12 taches.
- **Calcul** : ≈ 12 min au total pour cette suite (sweep 3 min × 3 passes, dépoli 2 min, aspect 15 s).

## 2. LED candidates trouvées chez LCSC/JLC (API `hardware/pcb/tools/jlc.py`, fiches OSRAM/Lumileds lues)

| LED | LCSC · stock | Techno | Flux au courant d'essai | Vf | Efficacité | Chute à 85 °C | Boîtier · tient au pas de 4,3 ? | AEC-Q102 | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| **OSRAM KY DMLQ31.FY-Z7JF11** (Synios P2720) | **C17591985 · 780** | jaune converti (PC-ambre), Cx 0,57 / Cy 0,42 | **59,4-118 lm @300 mA** (le stock LCSC = groupe 7JF : 59,4-66,9 lm) ; ~24-47 lm @100 mA | 2,80 V @100 mA, 2,95 @300 | **85-170 lm/W @100 mA** | **−7 %** (courbe de la fiche) | 2,75 × 2,0 × 0,6 · ✅ | ✅ | **retenue** |
| OSRAM LCY CEUP (OSLON Compact CL) | C2899838 · **10** | jaune converti | 125-224 lm @700 mA | 3,15 V | 57-102 lm/W | faible (PC) | 1,9 × 1,5 · ✅ | ✅ | excellente, mais stock trop faible |
| OSRAM LY H9PP-HZKX (OSLON Black Flat) | C2830612 · 54 | InGaAlP 590 nm | 39-82 lm @350 mA | 2,26 V | 49-104 lm/W | ~−30 % (estimé, InGaAlP) | 3,75 × 3,75 · ❌ (6 LED au pas de 8,6) | ✅ | « pas pour nouveau design », boîtier noir |
| OSRAM LY G6SP-CBEB (actuelle) | C2830610 · 1210 | InGaAlP | 11-35 lm @140 mA (3,55-11,2 cd) | 2,2 V | 44 lm/W | −30 % | 3,5 × 3,2 · ✅ | ✅ | trop faible |
| OSRAM LCY G6SP-CBEA | C5122774 · 65 | jaune converti en TOPLED | 12-24 lm @140 mA | 3,3 V | 30 lm/W | faible | 3,3 × 3,0 · ✅ | ✅ | pas mieux |
| Lumileds L1C1-PCA (LUXEON C PC Amber) | C17271282 · **0** | PC-ambre | 80-110 lm @350 mA, **mesuré à Tj 85 °C** | 2,75 V | 83-114 lm/W | déjà à chaud | 2 × 2 · ✅ | non indiqué | très bonne, introuvable chez LCSC |
| OSRAM KY DMLQ31.23 (Synios, InGaAlP) | C17187013 · 0 | InGaAlP | 39-97 lm @350 mA | 2,37 V | 47-117 lm/W | ~−30 % | 2,8 × 2,0 · ✅ | ✅ | arrêtée, 0 stock |
| OSRAM GY CSHPM1.23 (3030) | C2899671 · 0 | InGaAlP | 76-97 lm @350 mA | 2,2 V | ~110 lm/W | ~−30 % | 3,0 × 3,0 · ✅ | ? | 0 stock |
| XINGLIGHT XL-HD3535UYC-A4 | C49652881 · 487 | 590 nm, 3535 | **non publié** (pas de fiche) | 1,8-2,4 V | ? | ? | 3,5 × 3,5 · limite | ❌ | inutilisable sans fiche |
| XINGLIGHT XL-HD6070YWC-A2 « amber 1800-2000 K » | C48586651 · 638 | blanc très chaud | 90-110 lm @350 mA | 2,8-3,4 V | ~100 lm/W | ? | 6,0 × 7,0 · ❌ | ❌ | **couleur hors du gabarit ambre ECE** (1800 K ≈ x 0,549 / y 0,408 < 0,790 − 0,670x = 0,422) |

**Couleur de la P2720 FY.** Cx 0,57 / Cy 0,42 est dans le gabarit ambre (y ≤ x − 0,12 ✓ ; y ≥ 0,39 ✓ ; y ≥ 0,790 − 0,670x = 0,408 ✓). La marge n'est que de **0,012 côté blanc**. Les groupes 5F..8E8G sont à vérifier sur la bobine. La teinte fumée peut décaler la couleur.

## 3. Espace de conception (clignotant avant) — `fig_options.png`, détail complet dans `options_tables.md`

Pire point de la grille R148 ramené à l'axe, en cd, avec LED faibles et chaudes : G6SP à 94 mA, P2720 à 100 mA. « Sans points » est la contrainte d'aspect explicite.

| Bande (corps H × P) | LED | Lentille | Sans points ? (ondulation / hauteur éclairée) | Pire cas | Typique froid | P2720 : courant pour 90 cd × 1,2 · P entrée/feu |
|---|---|---|---|---|---|---|
| 4,4 (11 × 13, actuel) | G6SP | Fresnel + lentilles | ❌ ±16 % / 72 % | 29 ❌ | 52 | — |
| 4,4 | G6SP | diffuseur g 0,85 léger → moyen | ✅ ±5-7 % | 5-8 ❌ | 8-15 | — |
| 4,4 | **P2720** | **Fresnel + lentilles** | ⚠️ ±11 % / 83 % | **161 ✅** | 183 | **66 mA · 2,9 W** |
| 4,4 | P2720 | Fresnel + dépoli 15° | ⚠️ ±10 % | 58 ❌ | 66 | 217 mA · 9,8 W |
| 4,4 | P2720 | diffuseur g 0,85 léger / moyen | ✅ ±4-7 % | 27 / 15 ❌ | 31 / 18 | > 400 mA (impossible) |
| 6 (12,6 × 14,6) | P2720 | **Fresnel + lentilles** | ⚠️ ±10 % / 79 % | **217 ✅** | 247 | **47 mA · 2,0 W** |
| 6 | P2720 | diffuseur léger | ✅ ±6 % | 32 ❌ | 36 | > 400 mA |
| 8 (14,6 × 16,6) | G6SP | Fresnel + lentilles | ❌ ±11 % / 69 % | 58 ❌ (83 à 140 mA) | 105 | — |
| 8 | **P2720** | **Fresnel + lentilles + dépoli 15°** | **✅ ±8 % / 78 %** (limite) | 70 ❌ à 100 mA | 80 | **171 mA · 7,7 W** |
| 8 | P2720 | diffuseur léger / moyen | ✅ ±5-6 % | 32 / 25 ❌ | 36 / 28 | > 400 mA |
| 10 (16,6 × 18,6) | G6SP | Fresnel + lentilles | ❌ ±9 % / 62 % | 58 ❌ (84 à 140 mA) | 106 | — |
| 10 | P2720 | diffuseur g 0,85 léger | ✅ ±5 % / 100 % | 37 ❌ | 42 | 365 mA · **17 W** |

À lire ainsi :
- Avec **LY G6SP, rien ne passe**, quelle que soit la bande.
- Avec **P2720 + Fresnel, tout passe**, mais on voit les points.
- **Sans points + 90 cd** n'existe qu'au prix de 7-17 W par feu pendant l'éclat.

## 4. Les 3 combinaisons les plus prometteuses

| | **A · « minimal » (recommandée)** | **B · bande 6 mm** | **C · « sans points »** |
|---|---|---|---|
| Boîtier | **inchangé** : bande 4,4, corps 11 × 13 × 60 | corps **12,6 × 14,6** × 60 (rayon 6,3), bande 6 | corps **14,6 × 16,6** × 60 (rayon 7,3), bande 8 |
| LED ambre | 12 × KY DMLQ31.FY (P2720 PC-ambre), mêmes X, rangée possible à Z ≈ +0,55 (boîtier 2,0 mm de haut) | idem, rangée à Z ≈ +0,5 | idem, rangée à Z = 0 |
| Lentille | PMMA **claire**, face intérieure : Fresnel cylindrique (f ≈ 4 mm, axe sur la rangée ambre) + lentilles par LED (f ≈ 5 mm) + dépoli 5° | idem (f ≈ 4,8 / 5,8 mm) | idem + **dépoli 15°** |
| Courant / LED (90 cd × 1,2 au pire cas) | **66 mA** | **47 mA** | **171 mA** |
| Avant : pire cas / typique froid | **108 / 123 cd** ✅ | **108 / 123 cd** ✅ | **108 / 123 cd** ✅ |
| À 100 mA (limite STP16) | 161 / 183 cd → fumée **T ≥ 0,56** | 217 / 247 cd → **T ≥ 0,42** | 70 cd ❌ (il faut ≥ 171 mA) ; T ≥ 0,73 à 200 mA |
| Aspect allumé | ⚠️ 12 taches douces (±11 %), haut un peu plus clair (1,5:1) ; à 20° : 0,43 × la luminance de face | ⚠️ 12 taches (±10 %), bande remplie à 79 % | ✅ presque uniforme (±8 %), bande remplie à 78 % |
| Puissance électrique / feu pendant l'éclat (thermique) | LED **2,2 W** ; entrée 12 V **2,9-3,4 W** (selon VLED 6,1-7,2 V) | LED 1,5 W ; entrée 2,0-2,4 W | LED **5,9 W** ; entrée **7,7-9 W** |
| Carte | nouvelle empreinte P2720 aux mêmes positions ; **VLED → ~7,0-7,2 V** (Vf max 2 × 3,3 + marge STP16) ; Rext ≈ 285 Ω (66 mA) ; même STP16CP05 | carte plus haute : 9,8 mm au lieu de 8,4 | carte de 12 mm ; **nouveau pilote > 100 mA** (le STP16CP05 plafonne à 100 mA/sortie) : TPS92630-Q1 ou puits de courant à MOSFET |
| Fumée possible à l'avant | jusqu'à T ≈ 0,56 en passant à 100 mA (4,4 W d'entrée) | jusqu'à T ≈ 0,42 à 100 mA | quasi rien sans dépasser ~10 W |
| Risques | Fresnel réelle à concevoir et usiner (bornes « idéal × 0,85 ») ; couleur PC-ambre proche du bord blanc | idem + refaire toute la forme (design figé à 11 mm) | thermique (~8-9 W pendant l'éclat dans 60 mm d'alu), nouveau pilote, gros corps |

Référence pour mémoire : le diffuseur opale pur sans points (bande 10, P2720) demande **365 mA, 17 W** par feu. ❌

## 5. Arrière et feux de position (réponse rapide)
- **Ambre arrière cat. 12 (50 cd).**
  - Avec l'optique A : **~33 mA** suffisent (1,4 W d'entrée). Autre façon : même courant qu'à l'avant avec PWM ~50 %.
  - Avec B : ~22 mA. Avec C : ~85 mA (3,7 W).
  - **Un arrière sans points** au diffuseur (bande 4,4, g 0,85 léger) demande ~265 mA / ~9 W : à éviter, ou à accepter seulement à l'arrière avec un nouveau pilote.
- **Rouge de position arrière (4 à 17 cd).** Il ne dépend pas de la LED ambre.
  - Avec une lentille Fresnel pensée pour l'ambre, le rouge (rangée Z −2,5, sous la bande) sort à **26 cd typ / 37 cd groupe max vers H 34°, V +39°** à 25 % de PWM. Dans l'axe, il ne fait que 2,3 cd. ❌ des deux côtés (étude principale, variante 2 zones).
  - Il faut une **optique propre à la rangée de position** : bande basse avec son propre prisme ou Fresnel visé dans l'axe, plus un **séparateur opaque** pour empêcher le rouge d'entrer dans la zone Fresnel ambre. Non simulé.
  - Autre solution : un diffuseur g 0,85 léger seulement sur l'arrière. Il donne une fenêtre PWM 46-74 % ✅, mais l'ambre arrière demande alors ~265 mA.
- **Blanc de position avant (4 à 140 cd).** La lentille 2 zones (bande basse dépolie 25°) donne une fenêtre PWM **44-66 %** ✅ (étude principale). Régler POS_PCT avant à ~55 %.
- **Avec la P2720, les rangées se rapprochent.** Le boîtier ambre ne fait plus que 2,0 mm de haut au lieu de 3,2. La rangée ambre descend vers Z ≈ +0,55 et libère ~1 mm pour remonter la rangée de position. Les deux faisceaux se recentrent un peu.

## 6. Ce qui reste à confirmer
- Une **vraie** Fresnel / lentille par LED doit être dessinée, usinée, puis mesurée. Ici, elle est idéale × 0,85.
- Le **groupe de flux et de couleur** réellement livré pour la P2720 (le stock LCSC annonce 7JF, le plus faible).
- Une mesure au luxmètre à ≥ 3,16 m, à froid puis après 30 min de clignotement.
- Le modèle paramétrique ignore le dôme et l'alu (calage ±5 % à 4,4 mm). Les bandes de 6 à 10 mm sont des extrapolations du même modèle.

Fichiers : `design_space.py`, `fresnel_depoli.py`, `options.py`, `aspect.py`, `design_space.json`, `options_tables.md`, `options_rows.json`, `fig_options.png`, `fig_options_aspect.png`.
