<!-- capsule-fine:entete -->
<a href="../README.md"><picture><source media="(prefers-color-scheme: dark)" srcset="brand/logo/logo-sombre.svg"><img src="brand/logo/logo-clair.svg" alt="Capsule Fine" height="40"></picture></a>

# Journal des décisions

Toutes les décisions du projet, dans l'ordre où elles ont été prises (5-6 décembre 2026).
Chacune a un identifiant stable, une date, le choix et sa raison. Le projet est parti d'une Yamaha MT-07 2018,
d'où le préfixe `MT07.` des identifiants.

## MT07.moto.annee — 2026-12-05
**Choix :** MT-07 **2018** (phase 2, restylage 2018-2020).
**Conséquence :** clignotants d'origine à ampoule, clignotement par relais séparé (à confirmer par la recherche MT-07).

## MT07.methode.go — 2026-12-05
**Choix :** L’auteur dit « lance tout » et veut d'abord voir à quoi le produit ressemblera.
**Conséquence :** une page de concept visuelle (rendus 3D + animation) avant le PCB.

## MT07.forme.silhouette — 2026-12-05
**Choix :** (a) **Lame** 52 × 11 × 14 mm, balayage séquentiel intérieur → extérieur.
**Pourquoi :** seule forme qui donne l'animation voulue dans les règles (R148 : forme ≥ 1,7× plus large que haute, balayage ≤ 200 ms).
**Débloque :** schéma électronique, PCB, boîtier.

## MT07.elec.architecture — 2026-12-05 (décision technique)
**Choix :** copie de TI TIDA-01007 (alimentation par le fil du clignotant, segments à courant constant, balayage relancé à chaque éclat).
Fait maison : abaisseur 6 V LMR16006 (rendement, chaleur) + ATtiny402 (le pilote 8 voies STP08CP05 n'a pas d'effacement, et 555 + registre ne tiennent pas dans 8 mm).
10 LED OSRAM LY G6SP en 5 segments de 2 (au lieu de 12/6 : l'empreinte réelle de la LED impose un pas de 4,4 mm sur 47 mm).

## MT07.pcb.couches — 2026-12-05 (décision technique)
**Choix :** carte 4 couches 1,0 mm (masse + 6 V en plans internes). En 2 couches, Freerouting laissait 15 liaisons non routées sur 47 × 8 mm. Surcoût JLC faible (~5 €).

## MT07.boitier.v1 — 2026-12-05 (décision technique)
**Choix :** corps alu ouvert derrière + couvercle collé (Dow 7091), peigne blanc 5 cases imprimé, lentille résine translucide (proto) puis PMMA opale. Pas de vis : parois de 1,4 mm trop fines.

## MT07.fonction.position — 2026-12-05 (choix de l’auteur)
**Choix :** allumé par défaut. Feu de position **blanc à l'avant**, **rouge à l'arrière** ; le clignotant prend la main quand il s'active.
**Conséquence :** 2 couleurs de LED par carte (ambre + blanc / ambre + rouge), 3 fils (position, clignotant, masse), routage relancé.

## MT07.forme.v2 — 2026-12-05 (choix de l’auteur)
**Demande :** une forme plus travaillée que le rectangle, inspirée de références réelles. → 3 directions en 3D à comparer.

## MT07.fonction.stop — 2026-12-05 (choix de l’auteur)
**Choix :** (a) feux de **position seuls** : blanc permanent à l'avant (×2), rouge permanent à l'arrière (×2). Pas de feu stop.

## MT07.methode.2d — 2026-12-05 (choix de l’auteur)
**Choix :** itérer la forme en **croquis 2D** (vues de face / dessus / coupe) avant la 3D. Règles de design appliquées et annotées.

## MT07.forme.lentille — 2026-12-05 (choix de l’auteur)
**Choix :** **lentille fumée** par défaut (noire éteinte, la lumière apparaît d'un coup). Famille retenue : la **Capsule**.

## MT07.forme.pure-fine — 2026-12-05 (choix de l’auteur : « F »)
**Choix :** **F · Capsule Fine** : 60 × 11 × 13 mm, bande de 4,4 mm qui s'enroule sur le bout, lentille fumée.
**Conséquences :** section intérieure ~8,6 mm → carte 8,4 mm de haut, 2 rangées : ambre (décalée +1,5 mm) et position (LED tournées, −2,5 mm) ;
carte allongée à ~52 mm (corps de 60) → 12 LED ambre en 6 segments (plus de lumière, routage plus facile).

## MT07.forme.integration — 2026-12-05 (choix de l’auteur : « MT-07 2018 full black »)
**Appliqué :** corps alu noir mat microbillé, lentille fumée brillante, visserie noire, bague de même section que le corps,
bande à bout intérieur arrondi (R 2,2), blanc ~6000 K comme les veilleuses de la moto. Règle 4 (poids près de la fixation) non respectée → question posée.

## MT07.forme.effilage — 2026-12-05 (choix de l’auteur)
**Choix :** (a) section constante (R 5,5 partout). Forme figée : Capsule Fine 60 × 11 × 13, plan design/plan-fine.html.

## MT07.methode.simulations — 2026-12-05 (choix de l’auteur)
**Demande :** « faire le maximum de tests et de simulations en amont », l’auteur ne pourra pas beaucoup tester après.
**Plan :** 4 études en parallèle (optique/photométrie R148, thermique, électrique/transitoires ISO 7637, mécanique/vibrations)
+ tests du programme sur ordinateur + contrôle de collision carte 3D ↔ boîtier. Chaque étude : scripts + rapport + marges.

## MT07.boitier.v2.1 — 2026-12-05 (décision technique)
Boîtier Capsule Fine v2.1 (hardware/boitier/) : capot à 2 rails sur les bandes |Z| 3,85-4,2, pad thermique 0,35 mm, marche alu côté avant
(2e chemin thermique), fils sortant vers −X. Parois : 1,2 partout sauf 1,05 (6 poches LED position) et 1,13 (coins du capot) : acceptés
(alu anodisé, efforts faibles ; à revoir si l'étude mécanique dit le contraire).

## MT07.elec.v2.1 — 2026-12-05 (d'après la simulation électrique simulations/electrique/)
- **Défaut trouvé : ambre bloqué allumé** (fuite de diode / relais sur le fil clignotant flottant quand la position est allumée)
  → D1/D4 en 1N4007W (fuite faible), R6 10 k de rappel à la masse sur l'entrée clignotant, + 1 kΩ 0,5 W dans le câble adaptateur si besoin.
- TVS 200 W → **SMF4L33CA 400 W** (marge ×1,8 sur l'impulsion ISO 7637 n°1 à chaud).
- R3 200 → **221 Ω** : courant ≤ 99,5 mA (le pilote est limité à 100 mA, l'abaisseur à 600 mA) ; ~9 % de lumière en moins.
- SHDN de l'abaisseur laissé relié à VIN (légal : 65 V max > 53 V d'écrêtage ; la résistance série recommandée n'a pas la place).

## MT07.optique.constat — 2026-12-05 (simulation optique simulations/optique/)
**Constat :** en l'état (bande 56 × 4,4 mm diffusante, 12 × LY G6SP à 94 mA), ambre avant **15-27 cd** pour 90 exigées, arrière 5-15 cd pour 50,
positions sous 4 cd. Limite physique : 90 cd sur 238 mm² demandent ~378 kcd/m² de luminance moyenne, autant qu'une LED nue.
Aucun fumé possible à l'avant. Défaut CAO du peigne (6e case murée) → corrigé dans la CAO.
**Suite :** étude des options (bande plus haute, LED plus efficaces type PC-amber, optique Fresnel) avant de trancher.

## MT07.thermique.constat — 2026-12-05 (simulation thermique simulations/thermique/)
4,5 W par éclat dans 24 cm² d'alu : warnings 10 min au soleil → LED 131 °C sans protection, 118 °C avec (lumière réduite à ~45 %).
Correctifs quasi gratuits identifiés (cuivre jusqu'au bord, gel thermique, VLED 5,9 V, protection 85→105 °C) → ~105 °C.
**Conséquence pour l'optique :** impossible d'augmenter le courant dans ce volume ; plus de lumière = LED plus efficaces et/ou boîtier plus grand.

## MT07.meca.constat — 2026-12-05 (simulation mécanique simulations/mecanique/)
- **Défaut : capot collé au silicone = demi-coque ouverte** → 50 N au bout le tordent (328 MPa > 276), 1re fréquence 365-391 Hz ≈ ordre 2 du moteur à la zone rouge.
  Correctif : **capot collé à l'époxy structurale** (alu/alu) → ~730-1046 Hz, marge 3,6. Le silicone reste pour la lentille.
- Platine : alu ≥ 4-5 mm ou acier 2 mm (pas de platine imprimée : résonance à 5000 tr/min).
- Écrou 3-4 N·m, rondelle rigide, tige A2-70, Loctite 638 + activateur. Fils collés à < 3 mm des pastilles.
- Joint de lentille : jeu de colle 0,25-0,4 mm (au lieu de 0,05). Étanche sans évent + test d'étanchéité à 60 °C par lampe.

## MT07.premium.criteres — 2026-12-05 (question de l’auteur : ce qui fait « premium » ; référence : motogadget / Kellermann)
À intégrer (coût ~nul) : montée douce de chaque segment (quelques ms, dans les 200 ms R148 — vérifier la zone grise), toutes les LED d'un seul lot,
PWM ≥ 20 kHz (pas de scintillement caméra), anodisation dure type III noir mat, jeux 0,1-0,2 mm et lentille affleurante (tolérances au plan),
logo laser discret, notice illustrée + kit complet (platines alu ≥ 4 mm, visserie noire). Levier n°1 : l'intensité lumineuse (décision à venir).

## MT07.optique.direction — 2026-12-05 (choix de l’auteur)
**Choix :** (a) **Capsule Fine inchangée + 12 « perles »** : LED OSRAM Synios P2720 PC-ambre (KY DMLQ31.FY, LCSC C17591985),
lentille claire à micro-optiques (Fresnel + petite lentille par LED), fumé léger possible (T ≥ 0,56). Cible 108-123 cd avant, ~2,9 W par éclat.

## MT07.v3.mise-en-oeuvre — 2026-12-05
Carte v3 : 12 × P2720 (empreinte clignotant:LED_OSRAM_Synios_P2720), VLED 6,8 V (R1 78,7 k), 65 mA (R3 287 Ω), pilote tourné 90° (corps |Z| ≤ 2,2),
cuivre de masse à 0,2 mm des bords + vernis ouvert sous les rails du capot. Programme : PWM 19,5 kHz, protection 85 → 105 °C, blanc 55 %.
Boîtier v3 : capot époxy, joint de lentille 0,25-0,4 mm, rondelle rigide. Lentille v3 à micro-optiques (étude optique).

## MT07.optique.lentille-v3 — 2026-12-05 (étude simulations/optique/lens_v3.md)
Lentille v3 (12 lentilles asphériques + 6 bandes de position) : ambre avant et arrière passent toute la grille R148 (avant à 75 % PWM à 94 mA, pire cas).
Perles ±15 %. Fumé limité à T ≈ 0,63-0,76 (au lieu de 0,56). Rouge arrière juste ; blanc avant à 100 % PWM → trop de chaleur en position.
**Décision :** R3 = 221 Ω (≈ 85 mA, ≤ 99,5 mA) au lieu de 287 ; position : recherche de LED blanc/rouge plus efficaces (même empreinte P2720 si possible).

## MT07.position.leds — 2026-12-05 23:20 (décision technique)
Les feux de position avec les LED G6SP coûtaient ~3 W en continu → LED de position en **SYNIOS P2720** (même empreinte que l'ambre) :
blanc **KW DMLS31.SG** (C2842552, stock faible 16 → à sécuriser), rouge **KR DMLS31.23-5K8L** (C2899701), câblées en **3 paires série** (OUT6-8).
Lentille **arrière** spécifique avec bande rouge plus haute (étude optique). Pas de calibrage lampe par lampe.

## MT07.optique.gel — 2026-12-05 23:30 (étude lens_v3.md « gel » )
Valeurs gelées du programme : AVANT ambre 82 % / blanc 87 % ; ARRIÈRE ambre 96 % / rouge 82 % (85 mA crête).
Lentille arrière dédiée (lens_v3_rear, bande rouge 1,85 mm) + nervure arrière. Rouge arrière : lot **-5L7L** (C50094142, 73 en stock) obligatoire.
Position ~1,4-1,5 W par lampe (au lieu de 0,8 visé) : accepté, la protection thermique (85 °C) couvre le pire cas soleil ; à mesurer au prototype.
Ambre arrière presque sans marge (×1,25 au pire point à 100 %).

## MT07.v3.2.carte-finale — 2026-12-05 23:25
Carte v3.2 routée à 100 % (Freerouting 2.6 + 2 liaisons finies au petit routeur A* hardware/pcb/mini_route.py) : DRC 0, 0 non connecté, parité schéma 0.
SEG1 déplacé sur OUT12 (patte 6 non routable) : programme SEG_OUT = {0,12,2,3,4,5}, tests OK.
Collision carte 3D KiCad (24 solides) ↔ 8 pièces du boîtier : 0,00000 mm³ (hardware/boitier/collision_carte.py ; décalée de 0,6 mm → collision détectée).

## MT07.thermique.v3 — 2026-12-05 (simulations/thermique/rapport_v3.md)
Toutes les limites tiennent, avec ou sans protection : abaisseur 103-108 °C (125), pilote ≤ 104, LED ≤ 99, ATtiny ≤ 93, boîtier ≤ 92.
Essai photométrique R148 30 min : LED 77 °C → 90 cd tenus à chaud avec 82 % PWM. Position : 1,9 W électrique par lampe (pas 1,4).
Lentille 89-91 °C au soleil : **PMMA haute température (ou PC stabilisé UV)** recommandé pour la série.

## MT07.relecture-finale — 2026-12-05 23:45 (relecture complète en lecture seule)
- **BLOQUANT corrigé :** la LED rouge KR DMLS31.23 a la cathode sur la petite pastille (inverse du blanc et de l'ambre) → **carte ARRIÈRE dédiée**
  (empreinte clignotant:LED_OSRAM_Synios_P2720_KR, projet hardware/pcb/arriere/, scripts VARIANT=arriere). Même schéma, mêmes sorties, même programme.
- LED blanche commandée = KW **DMLQ31**.SG (moins forte que la DMLS simulée) → **blanc à 100 %** (POS_PCT avant). Position avant ~2,2 W.
- Carte < 10 mm : **panneau** obligatoire chez JLC, attaches sur les petits côtés seulement.
- Pastilles J/TP hors nomenclature ; BOM générique supprimée ; docs (interface, risques, README) mis à jour.

## MT07.elec.v3.3 — 2026-12-05 23:55 (simulations/electrique/rapport_v3.md)
- **VLED 6,8 V insuffisant** pour les P2720 (paire jusqu'à 7,0 V à froid) → **R1 = 100 k (VLED 8,4 V)**, marge ≥ +0,16 V de −30 à +100 °C.
- Pour ne pas brûler la tension en trop dans le pilote en mode position : **10 Ω 0603 en série par paire** (R7-R9, face avant entre les rangées). Même pièce avant/arrière.
- Courant nominal réel 90,5 mA (82-99,5). Abaisseur 613 mA max en éclat (2 % au-dessus de 600 mA, comme avant) : surveillé, accepté.
- Avertissement d'encombrement (courtyard) R7-R9 / LED accepté : pastilles et corps à ≥ 0,24 mm, vérifié.

## MT07.cartes-finales — 2026-12-06 00:00
**Cartes AVANT et ARRIÈRE routées à 100 %** : DRC 0 erreur, 0 non connecté, parité schéma 0 (les deux).
Avant : paires de position permutées sur OUT6-8 (POS1, POS0, POS2) pour le routage — sans effet sur le programme (allumées ensemble).
Fabrication : panneau KiKit 1 carte + cadre 5 mm, attaches à trous (mouse bites) sur les petits côtés seulement, repères et trous d'outillage ;
Gerbers + BOM + CPL JLC par `kikit fab jlcpcb` → hardware/pcb/fab/avant/ et hardware/pcb/fab/arriere/ (`./hardware/pcb/fab.sh avant|arriere`).

## MT07.livraison — 2026-12-06 00:10
Collision carte 3D réelle ↔ boîtier : 0,00000 mm³ (avant et arrière) après encoches du peigne au-dessus de R7-R9.
Livrables : index.html (3D + simulations + fichiers), hardware/pcb/fab/avant|arriere/, hardware/boitier/out/, firmware/ (tests OK).
