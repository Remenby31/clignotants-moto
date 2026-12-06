<!-- capsule-fine:entete -->
<a href="../../README.md"><picture><source media="(prefers-color-scheme: dark)" srcset="../../docs/brand/logo/logo-sombre.svg"><img src="../../docs/brand/logo/logo-clair.svg" alt="Capsule Fine" height="40"></picture></a>

# Étude optique / photométrie R148 · Capsule Fine (2026-12-05)

## TL;DR
1. ❌ **Le clignotant avant n'atteint pas 90 cd, même sans fumée.** Avec les 12 LY G6SP à 94 mA, la lentille claire donne **27 cd** (LED typiques, à froid) et **15 cd** (LED du groupe le plus faible, à chaud). Un diffuseur opale donne **9 à 18 cd**. Il manque **×3,5 à ×19** selon la lentille. **Aucune teinte fumée ne passe, pour aucun g**, même T = 1.
2. ❌ **L'arrière (cat. 12, 50 cd) échoue aussi** : 5 à 15 cd à 55 % de PWM, et 27 cd au mieux à 100 %. ❌ **Le rouge de position** fait 1 à 3 cd dans l'axe (il faut 4). Avec une lentille claire, il dépasse en plus les 17 cd vers le haut (V ≈ +37°). ⚠️ **Le blanc avant** fait 2 à 5 cd (il faut 4) : il faut monter la PWM de 30 % à ~55 %.
3. **C'est une limite physique, pas un réglage.** Pour 90 cd, la bande (238 mm² vue de face) doit briller en moyenne à **378 kcd/m²**. Une LED du groupe le plus faible, à chaud, ne brille qu'à **385 kcd/m²**. Une optique parfaite plafonne donc à **84 cd** avec les LED actuelles. Un diffuseur, qui étale la lumière dans tout le demi-espace, ne peut pas y arriver.
4. ✅ **Une combinaison passe sur le papier : 99 cd** (LED min, chaudes), avec 3 changements. (a) Lentille claire avec une microstructure sur la face intérieure : Fresnel cylindrique centré sur la rangée ambre + lentilles par LED + dépoli léger 5° (gain ×2,3 sur la lentille claire, ×7 sur l'opale). (b) LED du groupe ≥ EA (≥ 7,1 cd) : ×2,0. (c) 140 mA au lieu de 94 : ×1,43. Il ne reste alors **aucune marge pour la fumée à l'avant (T ≥ 0,92)**. L'arrière peut prendre T ≈ 0,5-0,6 à 100 % de PWM.
5. ⚠️ **Défaut CAO trouvé : `hardware/boitier/out/comb.stl` (v2.1, 21:39) ne correspond pas à son code.** Les entonnoirs sont décalés de ~+0,9 mm en X. La cloison X = 37,25 manque au-dessus des LED, donc les cases 4 et 5 sont fusionnées (diaphonie 15 %). La **6e case n'est pas creusée** : le plafond est à Y = 2,2 au-dessus des LED 11 et 12, qui sont aveugles. J'ai simulé le peigne « tel que dessiné », reconstruit depuis les cotes, et à part le fichier tel quel.

Calculé = lancer de rayons Monte Carlo sur les STL réels. Estimé = flux LED, réflectances, lentille Fresnel « idéale ». À confirmer sur prototype = tout le reste (voir § 7).

---

## 1. Ce qui a été simulé

**Géométrie** (repère hardware/interface-carte-boitier.md : X le long, +X vers l'extérieur, Y vers l'avant, Z vers le haut)
- STL v2.1 copiés dans `cad_snapshot/` : lentille, corps, capot.
- Peigne : reconstruit d'après `make_comb()` (cloisons 0,6 / 0,9, entonnoir de Z −3,9..3,2 à Y 2,19 vers ±2,2 à Y 3,9), voir § 6.
- Ajoutés : carte (face LED à Y = 0), 12 boîtiers ambre 3,5 × 3,2 × 2,1 à Z = +1,5, 6 boîtiers position tournés à Z = −2,5.

**Matériaux**
- LED : disque émetteur Ø 2,4 mm à Y = 2,1, lambertien.
- Lentille : PMMA n = 1,49, avec Fresnel non polarisé, réfraction et réflexion totale.
- Diffuseur en volume : Henyey-Greenstein, g ∈ {0 ; 0,6 ; 0,85}, à deux forces de diffusion réduite μs' = μs(1−g) : « léger » 0,3 /mm et « fort » 1,0 /mm, soit τ' ≈ 0,7 et 2,3 sur 2,3 mm. La comparaison se fait donc à pouvoir masquant égal.
- Variante diffuseur de surface : face intérieure dépolie, σ = 10°.
- Peigne blanc lambertien ρ = 0,90. Variante « SLA translucide » : ρ 0,82 + transmission diffuse 0,30·e^(−e/0,65 mm), soit ~12 % à travers une cloison de 0,6.
- Alu anodisé noir ρ = 0,05. Carte ρ = 0,20 (vernis vert ; variante blanche 0,8). Boîtiers LED ρ = 0,5.

**Fumée**
- T = transmission interne de 2,3 mm de lentille, en incidence normale, hors Fresnel.
- Chaque rayon garde son chemin parcouru dans la lentille, et la teinte est appliquée après coup. Une seule simulation couvre donc toutes les valeurs de T.
- Deux modes :
  - **dans la masse** : T^(L/2,3) ;
  - **en surface** : peau teintée côté extérieur, T^(Σ 1/cos).
- Les deux donnent presque la même chose (table B).

**Intensité**
- Champ lointain, cône de 2,5° autour de chaque point de la grille.
- Grille R148 lue dans le texte officiel : Annexe 3, fig. A3-I, EUR-Lex 42021X1719.
- Plancher dans le champ de visibilité géométrique (H 20° intérieur / 80° extérieur, V ±15°) : 0,3 cd pour un clignotant, 0,05 cd pour un feu de position.
- Maximum : dans toutes les directions (§ 4.8.3.2).

**Calcul**
- 1,8 M rayons ambre + 0,36 M rayons position par configuration, 17 configurations.
- Environ 3 min de calcul + 35 s d'analyse.
- Bruit Monte Carlo : ±2 à 4 % dans l'axe.

### Hypothèses de flux (estimées, avec leur source)
| Grandeur | Valeur | Source / raisonnement |
|---|---|---|
| LY G6SP-CBEB à 140 mA, 25 °C | 3,55 cd (groupe CB, min) / **4,5 typ** / 11,2 (EB, max) | Code de commande CBEB = groupes CB..EB. 4,5 cd typ = fiche LCSC (docs/recherche/benchmark.md). Recoupement : 44 lm/W × 0,14 A × ~2,2 V = 13,6 lm ≈ π × 4,3 cd |
| Facteur 94 mA / 140 mA | **0,70** | Courbe Iv(I) des InGaAlP presque linéaire (linéaire pur = 0,67), un peu sur-linéaire à bas courant |
| Chute à chaud | **0,70** | −0,5 %/K × 60 K (Tj 85 °C). R148 impose la conformité après 1 min et après 30 min de clignotement, donc le cas chaud compte |
| Flux par LED | Φ = π·Iv | Émetteur lambertien. Typ : 9,9 lm ; min chaud : 5,5 lm |
| Blanc LW G6SP | 14 cd @140 mA × 0,72 × PWM 30 % = 3,0 cd/LED | Brief. Groupes ±30-40 % supposés (pas de fiche lue) |
| Rouge LS G6SP.01 | 10 cd @140 mA × 0,70 × PWM 25 % = 1,75 cd/LED | Brief, même dispersion supposée |
| Ambre arrière | PWM 55 % | `firmware/src/main.cpp` AMBER_PCT |

Les 12 LED ambre nues donnent dans l'axe 37,8 cd (typ, froid), 20,9 cd (min, chaud) et 94 cd (max, froid). **Même nues, sans boîtier, elles ne font 90 cd qu'avec le meilleur groupe.**

---

## 2. Verdicts R148 par fonction (design actuel probable : lentille diffusante, fumée)

`fig_grille_actuel.png` : diffuseur g = 0,6 fort, T = 0,6. Chaque case donne le rapport mesuré / minimum au point de grille.

| Fonction | Exigence | Lentille claire T=1 | Diffuseur g 0,85 léger T=1 | Diffuseur g 0,6 fort T=0,6 | Verdict |
|---|---|---|---|---|---|
| Avant ambre cat. 11 | ≥ 90 cd axe, grille A3-I, ≤ 1000 | 27 (typ froid) / 15 (min chaud) | 15 / 8 | 3 / 1,5 | ❌ ×3,5 à ×60 trop faible |
| Arrière ambre cat. 12 à 55 % | ≥ 50 cd, ≤ 500 | 15 / 8 | 8 / 4,5 | 2 / 1 | ❌ |
| Blanc position avant 30 % | 4 à 140 cd | 2,1 (min-bin 1,4) | 5,4 (3,8) | 1,9 | ❌ en l'état ; ✅ à PWM ≥ 32-62 % selon le diffuseur |
| Rouge position arrière 25 % | 4 à **17** cd | 1,2 ; pic 23 cd vers V +36° (max-bin) | 3,1 ; pic 5,7 | 1,1 | ❌ en l'état ; ✅ avec diffuseur à PWM 46-74 % (g 0,85 léger) |
| Plancher 0,3 cd dans le champ (jusqu'à 80° extérieur) | | ⚠️ 0,54 typ / 0,30 min chaud (à H 80°, V 15°) | ✅ 1,2 / 0,7 | ❌ 0,1 (min chaud) | le coin H 80° / V ±15° est le point faible ; la fumée le fait tomber |
| Pas de blanc vers l'arrière | | 0,07 cd dans 150-180° ; 4 cd à H 95° (juste derrière le plan transversal, côté extérieur) | 0,07 / 0,25 | 0,03 | ⚠️ voir § 5 |

Détail de tous les points : `tables.md` (tables A à F) et `results.json`.

**Orientation du faisceau (calculée).** La rangée ambre est à Z = +1,5, au-dessus de l'axe de la bande. Avec une lentille claire, le faisceau ambre **pique 26° vers le bas** : son maximum est 2,5 fois la valeur dans l'axe. Le faisceau blanc/rouge, venu de Z = −2,5, **part 36-39° vers le haut** (`fig_polaires.png`). C'est pour cela que la lentille claire perd des cd dans l'axe et que le rouge dépasse 17 cd en haut.

---

## 3. Balayage fumée : « T le plus sombre qui passe encore 90 cd à l'avant »

Intensité dans l'axe à l'avant, en cd, au format typ froid / min chaud. Fumée dans la masse ; en surface, c'est à ±1 cd près. Voir `fig_balayage_fumee.png`.

| Lentille | T = 1 | 0,8 | 0,6 | 0,4 | **T le plus sombre qui passe** (typ froid / min chaud / LED max froides) |
|---|---|---|---|---|---|
| claire polie | 27 / 15 | 21 / 12 | 16 / 9 | 11 / 6 | **aucun / aucun / aucun** |
| volume g = 0, léger | 18 / 10 | 13 / 7 | 9 / 5 | 6 / 3 | aucun / aucun / aucun |
| volume g = 0, fort | 11 / 6 | 6 / 3 | 4 / 2 | 2 / 1 | aucun / aucun / aucun |
| volume g = 0,6, léger | 16 / 9 | 11 / 6 | 7 / 4 | 5 / 2 | aucun / aucun / aucun |
| volume g = 0,6, fort | 9 / 5 | 5 / 3 | 3 / 1 | 1 / 1 | aucun / aucun / aucun |
| volume g = 0,85, léger | 15 / 8 | 10 / 5 | 7 / 4 | 4 / 2 | aucun / aucun / aucun |
| volume g = 0,85, fort | 9 / 5 | 4 / 2 | 2 / 1 | 1 / 1 | aucun / aucun / aucun |
| surface dépolie σ 10° | 27 / 15 | 21 / 12 | 16 / 9 | 10 / 6 | aucun / aucun / aucun |
| Fresnel idéal Z+X + dépoli 5° (proposé) | 63 / 35 | 50 / 27 | 37 / 20 | 24 / 13 | aucun / aucun / **0,59** |
| idem, LED ≥ EA + 140 mA (estimé par mise à l'échelle) | ~180 / 99 | ~143 / 79 | ~106 / 58 | ~69 / 38 | **≈ 0,5 / 0,92 / —** |

**Meilleur diffuseur, si on en garde un.** À pouvoir masquant égal, g change peu le rendement. Le diffuseur vers l'avant **g ≈ 0,85, léger** (μs' ≈ 0,3 /mm) est le meilleur compromis :
- 15 cd ;
- uniformité max/min 3,8 ;
- meilleur pour le blanc et le rouge.

Mais aucun diffuseur ne s'approche de 90 cd. Le diffuseur fort perd 76 % du flux : la lumière renvoyée vers l'intérieur est absorbée par l'alu, les boîtiers LED et la carte.

Bilan d'une lentille claire :
- 55 % du flux sort ;
- 17 % est absorbé par les boîtiers LED ;
- 16 % par l'alu ;
- 8 % par le peigne ;
- 3 % par la carte.

---

## 4. Uniformité et balayage séquentiel (calculé, LED typ, vue de face ±15°, lissage 1 mm)

| Lentille | max/min sur la bande | crête/creux le long de X | haut/bas de la bande | lumière vers la case voisine éteinte (luminance) |
|---|---|---|---|---|
| claire | 36 | 2,25 (12 points nets) | bas presque noir | **0,8 %** |
| volume g 0 léger / fort | 14 / 4,2 | 2,2 / 1,9 | | 4 % / 8 % |
| volume g 0,6 léger / fort | 5,3 / 2,8 | 1,9 / 1,8 | | 6 % / 10 % |
| volume g 0,85 léger / fort | 3,8 / 2,6 | 1,9 / 1,7 | | 8 % / 10 % |
| Fresnel Z+X (proposé) | 5,5 | 1,6 | rangée ambre visible en haut | **0,5 %** |
| peigne SLA translucide (g 0,6 fort) | 2,7 | 1,7 | | 10 % (+0,5 point) |
| **comb.stl tel quel** (g 0,6 fort) | 238 (6e case noire) | 165 | | **15 %** (cases 4-5 fusionnées) |

`fig_luminance.png` et `fig_diaphonie.png` montrent :
- **Points chauds.** Avec la lentille claire, on voit 12 points ronds, et la moitié basse de la bande reste sombre. Avec un diffuseur, la bande est remplie, mais une modulation de ~1,8:1 au pas de 4,3 mm reste visible de près.
- **Bout de la bande.** Le bout du dôme (X 54,5 → 60) reste **sombre dans toutes les variantes** : la dernière LED est à X = 52,3. L'effet « la lumière s'enroule sur le bout » n'existe pas.
- **Netteté du balayage.** Elle est bonne : ≤ 10 % de lumière dans la case suivante, même avec un diffuseur fort. La lumière déborde de ~2 mm au-delà de la cloison, par guidage dans la lentille. Le peigne SLA translucide ne change presque rien.

---

## 5. Blanc vu de l'arrière (calculé)
- Dans la zone 150-180° (vers l'arrière), V ±15° : **≤ 0,07 cd** avec une lentille claire ou un diffuseur léger, **0,4 cd** avec la lentille 2 zones. À 180° exactement : 0.
- Juste derrière le plan transversal (H ≈ 95°, côté extérieur) : **jusqu'à 4 cd**. Cette lumière sort par le bouchon de lentille du dôme, sur Y 0,25..1. Là, la peau de la lentille regarde vers ±X, donc elle est géométriquement visible depuis l'arrière-extérieur.
- ⚠️ R48/R53 jugent la visibilité du blanc vers l'arrière de façon géométrique, pas par une intensité. Pour être tranquille : rendre la partie du bouchon située sous Y = 1 opaque (noircir ou masquer), ou arrêter la lentille à Y ≥ 1 au bout. Je n'ai pas lu le paragraphe exact de R53.

---

## 6. Défaut du peigne `comb.stl` v2.1 (calculé, à corriger dans la CAO)
J'ai sondé `comb.stl` en distance signée le long de X, à Z = 0 :
- **Au niveau des LED (Y 1..2)** : les cloisons sont bien à 11,45 / 20,05 / 28,65 / 37,25 / 45,85 (0,6 mm d'épaisseur).
- **Dans l'entonnoir (Y 2,4..3,85)** : la matière se trouve à X 3,17-4,17 / 11,87-12,82 / 20,47-21,37 / 29,12-30,02 / **46,27-54,52**. Cela veut dire :
  - les entonnoirs sont **décalés d'environ +0,9 mm** ;
  - la **cloison 37,25 manque**, donc les cases 4 et 5 ne font plus qu'une ;
  - la **6e case est pleine** : les LED ambre 11 et 12 et la LED de position 6 sont murées. Le test « jeu LED → peigne » ne le voit pas, car le plafond est à 0,1 mm au-dessus des LED ;
  - X 2,35-3,17 est ouvert au-dessus de Y 2,2.
- Le code `make_comb()` paraît correct. Le défaut vient probablement d'un booléen OCC. Correctif suggéré : vérifier `comb.stl` en coupe, ou faire chaque soustraction séparément et contrôler le volume. J'obtiens 226 mm³ « tel que dessiné », contre 307 mm³ dans le STL.
- Effet simulé du STL tel quel : −17 % dans l'axe, case 6 noire, diaphonie 15 %.

---

## 7. Recommandations de conception (gains prédits)

| # | Changement | Gain prédit (calculé sauf mention) | Coût / risque |
|---|---|---|---|
| 1 | **Pas de diffuseur à l'avant** : lentille claire au lieu d'une opale | ×1,7 (léger) à ×3 (fort) | La lentille claire seule laisse voir 12 points et un faisceau vers le bas |
| 2 | **Microstructure sur la face intérieure.** Fresnel cylindrique, axe sur la rangée ambre (Z = +1,5), focale ≈ 2,5 mm ; lentilles par LED en X (f ≈ 3 mm) ; dépoli léger σ 5° | ×2,3 sur la claire, ×7 sur l'opale g 0,6 fort. Faisceau recentré (pic à V +5° au lieu de −26°). Diaphonie 0,5 % | **Estimé** : lentille « idéale » paraxiale, sans pertes de facettes (compter −10 à −20 %). À concevoir et usiner : facettes de ~0,1 mm, en PMMA usiné ou en résine fine. Il faut **encocher les cloisons** si le relief descend sous Y = 3,9 |
| 3 | **LED du groupe ≥ EA** (7,1-11,2 cd), commande à groupe serré, ou une version plus lumineuse (LY G6SP.02, ~10 cd typ, à vérifier) | ×2,0 sur le pire cas | Prix, disponibilité. Aucun changement de carte |
| 4 | **140 mA** (Rext 200 → ~133 Ω) | ×1,43 | +50 % de chaleur (~3,7 W pendant l'éclat). La chute à chaud empire → à valider par l'étude thermique |
| 2+3+4 | Ensemble | **99 cd** (min, chaud) / 180 cd (typ, froid) : ✅ cat. 11 avec ~10 % de marge. **Fumée avant T ≥ 0,92** (pratiquement claire). Arrière : cat. 12 dès 51-56 % de PWM ; fumée T ≈ 0,5-0,6 possible à 100 % | `fig_grille_propose.png` (variante 2 zones : 90,0 cd, pile à la limite) |
| 5 | **Firmware.** Ambre arrière à ≥ 60 % (avec 2+3+4), sinon 100 %. **Blanc avant à ~55 %** (au lieu de 30). Rouge à 46-74 % avec un diffuseur g 0,85 léger | Fenêtres de PWM : table E | Facile. Le rouge doit rester ≤ 17 cd dans **toutes** les directions |
| 6 | **Rangée de position.** Elle est mal servie par une lentille faite pour l'ambre : avec Fresnel, le rouge pique à ~37 cd (max-bin) vers H 34° / V 39°. Il faut une zone d'optique à elle : bande basse avec son propre prisme ou Fresnel centré sur Z = −2,5 et visé dans l'axe, ou un masque noir qui coupe le faisceau vers le haut | Non résolu par la simulation. La variante « 2 zones » (bas dépoli 25°) suffit pour le blanc à 44-66 % de PWM, **pas pour le rouge** | Travail d'optique dédié, puis mesure au luxmètre |
| 7 | **Rapprocher la rangée ambre de l'axe de la bande.** Z +1,5 → +1,15 est le maximum possible avec la rangée de position actuelle. Mieux : LED bicolores ambre/blanc (ou ambre/rouge) sur une seule rangée à Z = 0 | Moins de basculement du faisceau ; la lentille simple suffit davantage | Refaire la carte ; les LED bicolores ne sont souvent pas AEC-Q102 |
| 8 | Corriger `comb.stl` (§ 6) | +17 % dans l'axe, case 6 rallumée, diaphonie 15 % → 10 % | CAO |
| 9 | Vernis de carte blanc | ≈ 0 (la carte est presque toute cachée par le peigne) | Inutile |
| 10 | Fond du dôme blanc ou une 13e LED pour éclairer le bout | Le bout s'allume (esthétique), sans effet sur l'axe | CAO / carte |
| 11 | Bouchon de lentille opaque sous Y = 1 | Supprime le blanc visible de l'arrière-côté (4 cd à 95°) | CAO |

**Si on veut garder une lentille fumée qui diffuse** (« noire éteinte, la lumière apparaît d'un coup ») : ce n'est compatible avec R148 cat. 11 qu'avec environ **×10 de flux en plus**. Ce n'est pas réaliste dans une bande de 4,4 mm avec 12 LED de ce boîtier. Le choix est entre l'esthétique (fumée + diffuseur, hors norme d'un facteur ~10) et l'homologabilité (lentille claire microstructurée, LED triées, 140 mA, pas de fumée à l'avant).

---

## 8. Ce qui reste à confirmer sur prototype
- **Iv réel des LED reçues** (groupe imprimé sur la bobine) et chute réelle à chaud : mesurer Tj par la tension directe.
- Réflectances réelles : résine blanche du peigne (et sa translucidité), boîtiers LED, colle 7091 (indice proche de celui de la lentille sur les flancs : le modèle y a mis de l'air).
- Transmission et diffusion de la vraie résine 8001 « translucide » et de la fumée choisie : mesurer T sur une plaque de 2,3 mm.
- **Mesure photométrique** : luxmètre à ≥ 3,16 m dans l'axe (E × d² = I), puis à H ±5/10/20°, V ±5/10°, à froid puis après 30 min de clignotement à 1,5 Hz et 50 %.
- Le gain de la microstructure Fresnel est une **borne haute idéale** : il faut un vrai dessin d'optique et une pièce.

## 9. Fichiers (tout dans simulations/optique/)
- `geom.py` : scène (STL figés dans `cad_snapshot/` + peigne reconstruit + carte + LED).
- `tracer.py` : moteur Monte Carlo (embree via trimesh).
- `run_sims.py` : 17 configurations → `cache/*.npz` (178 Mo, régénérable, peut être supprimé).
- `photometry.py` : hypothèses LED et grille R148.
- `analyse.py` : photométrie, balayage T, uniformité, diaphonie, PWM → `tables.md`, `results.json`, figures.
- Figures : `fig_luminance.png`, `fig_polaires.png`, `fig_balayage_fumee.png`, `fig_grille_actuel.png`, `fig_grille_propose.png`, `fig_diaphonie.png`.
- Relancer : `cd simulations/optique && ../../.venv/bin/python run_sims.py && ../../.venv/bin/python analyse.py` (~4 min). Paquets ajoutés à la .venv : trimesh, rtree, embreex, manifold3d, shapely, networkx.
