<!-- capsule-fine:entete -->
<a href="../../README.md"><picture><source media="(prefers-color-scheme: dark)" srcset="../../docs/brand/logo/logo-sombre.svg"><img src="../../docs/brand/logo/logo-clair.svg" alt="Capsule Fine" height="40"></picture></a>

# Étude électrique · clignotant « Capsule Fine » MT-07 (2026-12-05)

## TL;DR
1. **Les pics de tension ne cassent rien.** Sur les impulsions ISO demandées, VIN monte au plus à **50,6 V** (2a +50 V). C'est **55,2 V** si C1 manque. La limite de l'abaisseur est 60 V, abs. max 65 V. La diode d'entrée voit au plus **69 V** inverse, pour 100 V admis. ✅
2. **Le TVS SMF33CA est juste sur l'impulsion 1 à −100 V quand il est chaud.** Il prend 239 W crête. Il en admet 415 W à 25 °C mais seulement ~216 W à 85 °C. À −75 V, la marge est ≥ ×2. ⚠️
3. **Le plus grand risque est le fil clignotant au repos.** Le relais ouvert reste « en l'air ». Deux choses peuvent le faire monter au-dessus du seuil de 8,6-9,4 V : un relais qui s'alimente à travers la lampe (> 55 µA suffit), ou la fuite de la Schottky DS110W chaude (dès ~37 °C au maxi de la fiche). L'ambre reste alors **allumé en continu**. ❌ Il faut une diode silicium pour D1, 10 kΩ sur la carte, et 1 kΩ dans le câble si le relais l'exige.
4. **R3 = 200 Ω donne 100 mA nominal et non 94 mA.** Au pire on atteint 104-110 mA, au-delà des 100 mA abs. max du STP16CP05. L'abaisseur sort alors 611-674 mA pour 600 mA de calibre. **Il faut passer R3 à 221 Ω** : ≤ 99,5 mA et ≤ 612 mA, pour ~9 % de lumière en moins. ⚠️
5. **La marge des LED est bonne là où elle compte.** À chaud, le pilote garde ≥ +0,01 V au-dessus de son coude. À −30 °C le courant peut baisser de 12 %, mais la LED éclaire alors 1,6× plus. Le pilote dissipe jusqu'à **1,9 W pendant l'éclat** et **0,8 W en continu en feu de position**, à transmettre à l'étude thermique. La logique (seuils 6,7-7,3 V et 8,6-9,4 V) fonctionne de 11 à 17,6 V. ✅

Légende : ✅ conforme avec marge · ⚠️ conforme mais marge faible ou hypothèse forte · ❌ défaut à corriger.
Pour chaque chiffre, la nature est indiquée : **[calc]** = calculé ou simulé, **[est]** = estimé (hypothèse + source), **[proto]** = à confirmer sur prototype.

---

## 0. Ce qui a été modélisé (et comment relancer)

Netlist de référence : `hardware/pcb/parts.py`. `hardware/pcb/avant/clignotant_avant.net` date de la v1 (STP08CP05, R3 190 Ω) et n'a **pas** servi.

```
cd simulations/electrique
../../.venv/bin/python pulses.py     # étape 2 : impulsions ISO        → fig/p*.png, ld*, crank*, jump*, inverse*
../../.venv/bin/python relais.py     # étape 3 : relais, fuite, entrée → fig/relais_*.png, fuite_D1.png, entree_iv.png
../../.venv/bin/python pire_cas.py   # étapes 4-5 : Monte-Carlo, seuils → fig/mc_*.png, seuils_logique.png
../../.venv/bin/python bilan.py      # bilan de puissance en régime établi
```
ngspice-47 en mode batch. Chaque netlist générée est gardée dans `spice/*.cir`. Les données brutes `out/*.dat` sont régénérées par les scripts. Les résultats chiffrés sont dans `out/*.json` et `out/*_table.txt`. Tout tourne en moins d'une minute.

| Bloc | Modèle | Source |
|---|---|---|
| SMF33CA ×2 (D2, D5) | Bidirectionnel. I = 1 mA·exp((\|V\|−Vbr)/0,5 V) en série avec Rs = 2,26 Ω. Passe par 1 mA à Vbr et par 3,8 A à 53,3 V pour Vbr max. Vbr dérive de +0,1 %/K. Cj = 150 pF. | Vbr 36,7-40,6 V, Vc, Ipp, 200 W : fiche [calc]. Coude 0,5 V choisi pour IR ≤ 1 µA à 33 V [est]. Coefficient thermique [est] |
| Coins TVS | « bas » = Vbr 36,7 V à −30 °C (34,7 V). « haut » = Vbr 40,6 V à +85 °C (43,0 V). | [est] |
| DS110W ×2 (D1, D4) | Diode SPICE : 0,57 V à 0,33 A, 0,76 V à 1 A. IFSM 30 A. Fuite 200 µA max à 100 V, 25 °C. | Fiche LCSC C123900 (Jingdao). Fuite à chaud : doublement tous les 17 K [est, typique des Schottky 100 V] |
| C1 / C2 / C4+C5 | 1,76 µF (2,2 µF −20 % à 14 V) / 100 nF / 13 µF (2 × 10 µF −35 % à 6,4 V) | Effet de la tension continue sur X7R [est] |
| LMR16006Y | Modèle moyenné. UVLO 3,55 / 3,30 V. Démarrage progressif 1 ms. Régulation à VFB·(1+R1/R2) = 6,36 V. Saturation à Dmax 0,97 avec Rds 0,9 Ω + DCR 0,1 Ω. Limite 1,2 A. Courant d'entrée = (Pout + pertes)/VIN : conduction, commutation 20 ns, diode 0,45 V. | TI SNVSA24 (UVLO fig. 6, VFB, Rds, ILIM, Dmax, ton min 80 ns) [calc]. Démarrage 1 ms et pertes de commutation [est] |
| Charge | 6 segments × 100 mA × tanh((VLED − 2·VF)/(coude/2)), VF paire 4,34 V, coude 0,88 V. Plus 15 mA sur le 3,3 V (STP16 IDD 12 mA + MCU 3 mA). Dans `relais.py` : un firmware simplifié (démarrage après 2 ms, position à 30 % tant que l'entrée < 9 V, ambre au-dessus de 9 V). | STP16CP05 tableaux 9-10, OSRAM LY G6SP courbe IF(VF) |
| Faisceau / relais | 0,15 Ω + 2 µH, relais Ron 20 mΩ. Réseau artificiel ISO 5 µH pour les impulsions 1 et 3. | [est] |

Limites du modèle : l'abaisseur est moyenné (pas d'ondulation à 2,1 MHz, pas de boucle réelle). Les inductances parasites du PCB ne sont pas modélisées, donc rien n'est fiable sous ~10 ns. Le TVS ne s'échauffe pas pendant l'impulsion : c'est inclus dans Rs, ajusté sur Vc. La fiche de la DS110W ne donne pas la fuite à chaud.

---

## 1-2. Impulsions : résultats par essai

Conditions : impulsion appliquée **sur les deux entrées à la fois**, chacune avec son générateur. C'est le pire cas pour le TVS et pour le fonctionnement. On garde le pire des deux coins TVS. Classe de fonctionnement ISO 16750-1 : A = rien ne se voit · B = défaut passager · C = arrêt pendant l'essai, redémarrage seul.

| Essai | Pic entrée | **VIN max** (≤ 60 V) | TVS crête / énergie | TVS admis (même durée) 25 °C / 85 °C | Diode : VR max (≤ 100 V) / IF crête (IFSM 30 A) | LED / MCU | Verdict |
|---|---|---|---|---|---|---|---|
| **1** −75 V, 10 Ω, 2 ms | −51,7 V | 18,6 V | 127 W / 33 mJ | 469 / 244 W | 56 V / 3,2 A | Éteintes et reset : la batterie est coupée 20 ms. Classe C, normale pour cet essai | ✅ marge ×1,9 à 85 °C |
| **1** −100 V | −56,5 V | 18,6 V | **239 W** / 80 mJ | 415 / **216 W** | 61 V / 3,2 A | Idem, classe C | ⚠️ ×1,7 à 25 °C, **×0,9 à 85 °C** |
| 1 −100 V sur le **seul fil clignotant** (position à 13,5 V) | −56,5 V | 13,0 V | 239 W | 415 / 216 W | **69,4 V** / 0,4 A | Ambre coupé 2 ms puis nouveau balayage. MCU vivant, classe B | ⚠️ (TVS), diode ✅ marge 31 % |
| **2a** +37 V, 2 Ω, 50 µs | +43,2 V | 42,7 V | 57 W | 3,5 / 1,8 kW | 23 V / 13 A | Rien ne bouge (classe A) | ✅ |
| **2a** +50 V | +51,1 V | **50,6 V** | 188 W / 1,4 mJ | 2,8 / 1,4 kW | 31 V / **18 A** pendant ~5 µs | Classe A | ✅ marge 9,4 V |
| 2a +50 V, C1 à 1 µF (−55 % à 50 V) | +52,8 V | 52,3 V | 137 W | 3,5 kW | 30 V / 16 A | Classe A | ✅ 7,7 V |
| 2a +50 V, **sans C1** (fissuré) | +55,7 V | **55,2 V** | 210 W | 3,6 kW | — | Classe A | ⚠️ 4,8 V |
| **3a** −150 V, 50 Ω, 100 ns ×5 | −42,1 V | 13,7 V | 28 W, < 1 µJ | 33 kW | 55 V / 0,5 A | Classe A | ✅ |
| **3b** +150 V | +14,2 V (C1 absorbe) | 13,1 V | 0 | — | — / 3,1 A | Classe A | ✅ |
| **Délestage B** 35 V, 400 ms, Ri 0,5 Ω | 35,0 V | **34,5 V** | 15 mJ à −30 °C (Vbr 34,7 V) | — | — | Classe A. Ton = 88 ns, proche du minimum de 80 ns : saut d'impulsions possible, invisible | ✅ marge 25 V |
| Délestage B, Ri 4 Ω | 34,7 V | 34,3 V | 9 mJ | — | — | Classe A | ✅ |
| Délestage A **non écrêté** (79-101 V) | — | ~64-90 V [est] | ~20 A, centaines de ms | — | — | TVS et abaisseur détruits | ❌ hors cible : le régulateur shunt de la MT-07 écrête (essai B) |
| Batterie inversée −14 V, 60 s | −14 V | 0 V | 0 (sous Vbr) | — | 14 V / 0 | Carte éteinte, rien ne conduit. PA7 reçoit −0,11 mA (MCU non alimenté) | ✅ |
| Démarrage de secours **+26 V**, 60 s (couvre 24 V) | 26 V | 25,5 V | 0 (Vbr ≥ 34,7 V) | — | — | Classe A. Rendement 85 %, LMR16006 +7 K | ✅ |
| Fermeture du relais sous 26 V | 40,6 V | **39,7 V** (oscillation faisceau + C1) | 0,1 A | — | — / 19 A, 3 µs | Classe A | ✅ |
| **Démarrage à froid** 6 V (15 ms) puis 6,5 V | 6,0 V | 5,4 V | 0 | — | — | VLED 4,78 V : ambre à −24 % pendant 15 ms, −5 % à 6,5 V. Pas de reset (3,3 V tenu). **Le firmware coupe l'éclat**, car l'entrée est sous 7 V | ✅ électrique, ⚠️ fonction (classe C, acceptable) |

Figures : `fig/p1_100V_bas.png`, `fig/p2a_50V_haut.png`, `fig/p3a_haut.png`, `fig/ldB_Ri0.5_bas.png`, `fig/crank_6V_haut.png`, etc. Chaque essai a une figure par coin, en 4 panneaux : tensions, puissance TVS, VLED et 3,3 V, courant LED.

Remarques :
- **Méthode de déclassement du TVS [est].** La fiche donne 200 W en 10/1000 µs. Pour une impulsion exponentielle de constante τ, on a appliqué P ∝ τ^−½ (loi de Wunsch-Bell), puis un déclassement linéaire de 100 % à 25 °C jusqu'à 0 % à 150 °C (allure courante des fiches TVS). Pour l'impulsion 1, la conduction dure τ ≈ 0,29-0,34 ms, soit environ ×1,7 la puissance admise en 10/1000.
- **Pourquoi l'impulsion 2a ne charge presque pas le TVS.** C1 la prend d'abord, à travers D1. D1 encaisse alors 18 A pendant ~5 µs. C'est très en dessous de son IFSM de 30 A (8,3 ms) en I²t.
- **Courant injecté dans PA7 (ATtiny402) [calc].** Au plus +0,35 mA (2a) et −0,54 mA (impulsion 1). La limite la plus stricte de la famille tinyAVR 0 est ±1 mA, donc ✅ marge 46 %.
- **Réalisme.** Sur une moto, le fil clignotant n'alimente que des lampes. Il n'y a pas de grosse charge inductive pour produire une impulsion 1 à −100 V. Le niveau −75 V est déjà prudent.

## 3. Le relais 2 broches

**Appel de courant à la fermeture [calc]** (`fig/relais_appel.png`, `fig/relais_appel_zoom.png`) :
- Position éteinte, 14,4 V : **10,2 A crête pendant ~3 µs**, 40 µC. C'est C1 + C2 qui se chargent à travers le faisceau. VIN dépasse jusqu'à **21,5 V** (résonance 2 µH / 1,8 µF). Un front lent de 5 µs ne change presque rien (10,0 A).
- Démarrage progressif : VLED atteint 90 % **0,46 ms** après la fermeture [est : démarrage 1 ms non chiffré par TI]. C4/C5 sont chargés par l'abaisseur, donc sans appel sur le fil.
- Régime établi pendant l'éclat (avant, ambre 100 %) : **0,323 A sous 14,4 V**, soit 4,65 W par clignotant. Sous 11 V : 0,425 A. Sous 26 V : 0,18 A. Rendement de l'abaisseur 0,88 [est]. D1 dissipe 0,19 W.
- Position déjà allumée : appel de 0,17 A seulement, car VIN est déjà chargé par D4.
- Le relais doit accepter 10 A pendant 3 µs. Les relais électroniques filtrent leur détection de court-circuit sur des millisecondes (l'appel d'une ampoule froide dure plusieurs ms), donc c'est très probablement ✅ **[proto]**.

**Ouverture du relais [calc].** Le fil passe sous 6,7 V en **16 µs**. Les LED s'éteignent en **95 µs**, le temps que C4/C5 se vident. Le retour inductif du faisceau part côté relais, pas côté carte : aucun négatif sur TURN_RAW.

**Impédance d'entrée, carte éteinte [calc]** (`fig/entree_iv.png`, position éteinte, montée lente de la tension) :
- 0 à 3,7 V : ~0,03-0,07 mA. C'est le pont R4+R5 (122 kΩ) plus la fuite de C1 et de l'abaisseur à l'arrêt.
- ~3,8 V : l'abaisseur démarre (UVLO 3,55 V + diode). En dessous de ~10 mA disponibles, il **oscille en marche-arrêt** (hiccup).
- 4,5 à 9 V : le MCU démarre et allume la position (30 %), d'où ~0,2 A. Au-dessus de 9 V, l'ambre démarre (0,3-0,4 A).

**Relais qui s'alimente à travers la lampe** (`fig/relais_courant_repos.png`, `fig/relais_reveil.png`) :
- **Position éteinte** (contact coupé, feux de détresse) [calc] : avec 1, 3 ou 10 mA de courant de repos du relais, VLED ne dépasse pas 0,5, 0,8 et 1,8 V. Le MCU ne démarre jamais, **donc aucune lueur**. Les LED ne peuvent briller qu'à travers le pilote, et le pilote est commandé par le MCU. Il faut ~30 mA pour un démarrage isolé. ✅
- **Position allumée** (cas normal en roulant) : D1 est bloquée, donc le fil clignotant ne voit que 122 kΩ. La tension du fil relais ouvert vaut I_repos × 122 kΩ. Dès **55 µA**, elle dépasse le seuil bas de fin d'éclat (6,7 V). Le firmware ne voit alors **jamais la fin de l'éclat** : l'ambre reste allumé en fixe après le premier éclat. ❌ si le relais tire plus de ~50 µA **et** que rien d'autre ne tire le fil vers la masse.
  - Ce qui peut sauver la situation sur la moto : le témoin clignotant du tableau, s'il est câblé entre ce fil et la masse, tient le fil vers ~2-3 V **[proto : à mesurer]**.
  - Résistance de fuite à ajouter (tension du fil sous 3 V) :

| Tirage vers la masse | Courant de repos de relais toléré (fil < 6,7 V / < 3 V) | Puissance (14,9 V, éclat 50 %) |
|---|---|---|
| aucun (actuel) | 55 µA / 25 µA | — |
| 10 kΩ sur la carte | 0,72 mA / 0,33 mA | 22 mW (0805) |
| **1 kΩ dans le câble adaptateur** | **6,7 mA / 3 mA** | 0,22 W en marche, 0,11 W en moyenne → **0,5 W** |
| 470 Ω dans le câble | 14 mA / 6,4 mA | 0,47 W en marche → **1 W** |

## 4. Pire cas des LED et du pilote (Monte-Carlo, 200 000 tirages par variante)

Tirages : VFB uniforme sur 0,747-0,782 V. R1, R2, R3 à ±1 %. Régulation ±0,5 % [est]. Courant du STP16 : ±4 % par puce (IOL3 96-104 mA), ±3 % entre sorties, ±2 % de dérive en température [est]. VF ambre : un des 4 groupes 3B-5A (2,05-2,65 V à 140 mA), −0,08 V à 100 mA (courbe), dérive ΔVF(Tj) lue sur la courbe OSRAM (+0,15 V à −30 °C, −0,135 V à 110 °C), Tj = carte + 10 K. Coude du pilote : tableau 10 (0,88 V à 100 mA, 0,80 V à 90 mA), dispersion ×0,9-1,25, +15 % à chaud [est]. Script : `pire_cas.py`. Tableaux complets : `out/pire_cas_table.txt`.

**Courant réel [calc].** Le tableau 9 du STP16CP05 donne 20 V / Rext : **200 Ω → 100 mA**, pas 94 mA. Le « ≈ 94 mA » de `parts.py` vient de la formule du STP08CP05 (v1). Sur les tirages, le courant va de 90,5 à 110 mA. **50 % des sorties dépassent les 100 mA abs. max**, et même la fiche seule garantit 96-104 mA. L'abaisseur sort 611 mA typique et 674 mA au pire, pour un calibre de 0,6 A. ⚠️

| Design actuel (R3 200 Ω, VLED 6,36 V) | −30 °C | 0 °C | 25 °C | 60 °C | 85 °C | 110 °C |
|---|---|---|---|---|---|---|
| VO min = VLED − 2·VF (V) | 0,73 | 0,90 | 1,00 | 1,12 | 1,20 | 1,27 |
| Marge min sur le coude (V) | −0,34 | −0,18 | −0,07 | −0,02 | +0,01 | +0,03 |
| Tirages sous le coude | 2,9 % | 0,2 % | 0 | 0 | 0 | 0 |
| Courant min / consigne | 0,88 | 0,93 | 0,95 | 0,96 | 0,96 | 0,97 |
| Intensité min vs 25 °C nominal (courant × courbe Iv(T)) | **1,56** | 1,18 | 0,85 | 0,53 | 0,36 | 0,26 |
| Pilote, ambre, 6 sorties à 100 % : max / médiane (W) | 1,52 / 0,95 | 1,63 | 1,70 / 1,11 | 1,77 | 1,82 | **1,87** / 1,27 |
| Position blanche : VO min / puissance à 100 % max (W) | 1,97 / 2,35 | | 2,13 / 2,46 | | | 2,39 / 2,63 |
| Position rouge : VO min / puissance à 100 % max (W) | 3,43 / 3,03 | | 3,56 / 3,12 | | | 3,70 / 3,21 |

À retenir :
- **Coude du pilote.** C'est 0,88 V typique à 100 mA et ~0,83 V à 94 mA (tableau 10). La précision n'est **garantie qu'à VO ≥ 1,3 V**. 6 % des tirages sont sous 1,3 V à 25 °C, d'où une petite baisse de courant possible avec les LED du groupe 5A.
- **Le froid ne gêne pas.** Le seul vrai manque de tension est à froid, et la LED éclaire alors 1,5-2× plus (courbe OSRAM). **Il n'est pas utile de monter VLED.** La variante VLED 6,64 V (R1 76,8 kΩ) supprime tout passage sous le coude mais ajoute ~0,2 W au pilote. Non retenue.
- **Le chaud baisse la lumière, pas la marge.** À chaud l'intensité tombe à 36 % à 85 °C et 26 % à 110 °C. C'est la LED, pas la marge électrique : à voir avec les études thermique et optique.
- **Position blanche.** La LED blanche (3,2 V typique, groupes 4-7 jusqu'à 4,10 V à 140 mA) a largement assez de tension : **VO ≥ 1,97 V**, pour un coude de 0,88 V. ✅ Le vrai sujet est l'inverse : la tension en trop est brûlée dans le pilote. Le blanc à 30 % fait **0,79 W en moyenne**, le rouge à 25 % **0,80 W**, et ce **en continu** tant que la position est allumée. Le rouge est en plus une hypothèse : VF du LS G6SP.01 pris comme le LY [est].
- **Puissance du pilote, pour l'étude thermique.** Éclat avant : 1,1 W typique et 1,9 W au pire pendant l'éclat, soit ~0,55-0,95 W en moyenne à 50 %. L'arrière fait ×0,55. Position : ~0,8 W permanent. Le RthJA de la fiche est 37,5 °C/W sur carte JEDEC 4 couches ; sur une carte de 8,4 mm ce sera nettement plus. Le LMR16006 dissipe ~0,36 W (0,53 W à 35 V) et D1 0,19 W.

## 5. Logique (seuils du firmware)

Calcul [calc] : code = V × R5/(R4+R5) / VDD × 1024. VDD ±2 %, résistances 1 %, erreur ADC ±4 LSB [est]. Figure : `fig/seuils_logique.png`.

| | Nominal | Plage au pire |
|---|---|---|
| « éclat » (code > 503) | 9,01 V | **8,61-9,41 V** |
| « fin d'éclat » (code < 391) | 6,99 V | **6,67-7,32 V** |
| Saturation de l'ADC (1023) | 18,3 V | ≥ 17,6 V (sans danger : lu comme « éclat ») |

- **11 V, moteur arrêté** : code 589-643, soit ≥ 86 pas au-dessus du seuil (≈ 1,6 V de marge). ✅
- **15 V** : code 804-876, sans saturation. ✅
- **Démarrage à froid sous 7 V** : l'éclat est coupé, puis relancé au retour au-dessus de 9 V. ⚠️ Acceptable.
- **Position allumée, fil clignotant en l'air** (`fig/fuite_D1.png`) : D1 a 13,9 V en inverse. Sa fuite remonte le fil, que seuls 122 kΩ tirent vers la masse.
  - Fuite **maxi de fiche** (200 µA à 100 V, 25 °C) : le fil dépasse 8,6 V dès **37 °C**. C'est un faux « éclat » : l'ambre s'allume seul et reste allumé.
  - Fuite **typique** (1/10 du max) [est] : à partir de ~92 °C.
  - Ajouter **10 kΩ** : on monte à ~100 °C au maxi de fiche.
  - Une **diode silicium 1 A** (fuite 5 µA max à 25 °C, ×10 par 75 K [est]) donne 2,2 V à 110 °C, donc ✅.
  - ❌ dans l'état actuel, car le seul garde-fou est ce qui pend sur le fil côté moto (témoin du tableau) **[proto]**.

## 6. Modifications recommandées et marges après modification

| # | Modification | Pourquoi | Marge prévue après |
|---|---|---|---|
| 1 | **D1 : DS110W → diode silicium rapide 1 A, faible fuite, SOD-123F** (famille ES1x / US1x / RS1x, IR ≤ 5 µA à 25 °C, VRRM ≥ 200 V ; choisir une référence « basic » LCSC). D4 peut rester en DS110W, ou passer au même composant pour une seule référence. | Faux éclat par la fuite de D1 dès ~37 °C (maxi de fiche) | Fil en l'air ≤ 2,2 V à 110 °C, pour un seuil de 8,6 V. Coût : ≈ +0,35 V de chute, soit ≈ +0,12 W dans D1 pendant l'éclat, et un décrochage un peu plus tôt au démarrage à froid (déjà coupé par le firmware). Les essais d'impulsions restent valables (VR ≥ 200 V, IFSM ≥ 30 A à vérifier sur la référence). |
| 2 | **R6 = 10 kΩ 0805 de TURN_RAW à la masse** (sur la carte) | Rend la carte insensible jusqu'à 0,7 mA de courant de repos, et permet un essai sur banc sans résistance de câble | 22 mW sous 14,9 V. 0,12 W pendant le délestage 35 V (400 ms). 68 mW sous 26 V (60 s), ce qui tient en 0805 (125 mW). Courant d'éclat +1,5 mA. |
| 3 | **1 kΩ 0,5 W dans le câble adaptateur, entre fil clignotant et masse** (une par côté suffit). **470 Ω 1 W** si le relais tire plus de 3 mA ouvert. | Relais LED 2 broches qui s'alimente à travers la lampe | Fil relais ouvert < 3 V jusqu'à 3 mA (1 kΩ) ou 6,4 mA (470 Ω). Seuil 6,7 V. **[proto] : mesurer la tension du fil relais ouvert, carte et témoin branchés.** Sous 1 V, on peut s'en passer. |
| 4 | **R3 : 200 Ω → 221 Ω** (ou 220 Ω) | 100 mA nominal = maxi absolu du STP16CP05. L'abaisseur dépasse 0,6 A | Courant max 99,5 mA (était 110 mA). Abaisseur ≤ 612 mA (était 674 mA), 557 mA typique. Pilote −8 % (1,72 W max). Lumière **−9,5 %** à confirmer par l'étude optique. Compromis possible : 210 Ω, avec max 104,8 mA (= la fenêtre garantie par ST à 200 Ω), lumière −5 %. |
| 5 | **SHDN (broche 4 du LMR16006) : 100 kΩ en série vers VIN** au lieu d'un lien direct. Option : 33 kΩ de SHDN à la masse pour un UVLO ≈ 5 V [est, à régler sur banc] | TI : « 100 kΩ or larger resistor is recommended » si SHDN est relié à une tension haute. L'option supprime le marche-arrêt vers 3,8 V. | SHDN est protégé des pics de 55 V. Avec l'option, la carte reste éteinte sous ~5,5 V sur le fil au lieu de ~3,9 V. |
| 6 | (optionnel) **TVS 400 W** en SOD-123FL (série SMF4L33CA, disponibilité à vérifier) ou SMAJ33CA (SMA) si la place le permet | Impulsion 1 à −100 V à 85 °C : ratio 0,9 | Ratio ≈ ×1,8 à 85 °C. Pas nécessaire pour −75 V. |

Ce qui ne change pas : **SMF33CA 33 V**, c'est le bon choix. Un 30 V (Vbr min 33,3 V, ~31,5 V à −30 °C) conduirait des centaines de mA pendant le délestage B à 35 V × 400 ms, et serait détruit. C1/C2 en 100 V ne changent pas non plus. Les seuils firmware non plus.

Annexe pour Main (documents à corriger, hors de mon dossier) :
- `parts.py` R3 « ≈ 94 mA » : c'est 100 mA.
- `architecture.md` décrit encore le STP08CP05 et 5 segments.
- `avant/clignotant_avant.net` est la v1.

## Ce qui reste à confirmer sur prototype
1. La tension du fil clignotant relais ouvert sur la moto, avec les 2 lampes et le témoin. Cela décide des modifications 2 et 3.
2. Le courant de repos du relais LED choisi : relais seul + 10 kΩ en charge, lire la tension.
3. Que le relais accepte l'appel de 10 A / 3 µs sans passer en clignotement rapide.
4. La fuite réelle de la DS110W à 85 °C (sèche-cheveux + multimètre), si on la garde.
5. La température du STP16CP05 en feu de position permanent (0,8 W) et en warnings (étude thermique).
6. Le démarrage progressif réel du LMR16006 (temps jusqu'au premier segment), qui compte pour les 200 ms de R148.
