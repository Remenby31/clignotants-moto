<!-- capsule-fine:entete -->
<a href="../../README.md"><picture><source media="(prefers-color-scheme: dark)" srcset="../../docs/brand/logo/logo-sombre.svg"><img src="../../docs/brand/logo/logo-clair.svg" alt="Capsule Fine" height="40"></picture></a>

# Étude mécanique · Capsule Fine v2.1 sur MT-07 : vibrations, efforts, collages, carte, étanchéité

*2026-12-05. Boîtier : instantané CAO v2.1 (`cad_snapshot/`, copié de `hardware/boitier/out` à 21:39). Tout est reproductible
avec les scripts de ce dossier (voir la fin).*

*Notation : **[C]** calculé ici ; **[E]** estimé (hypothèse + source) ; **[P]** à confirmer seulement sur prototype.*

## TL;DR

1. **Tel que dessiné, le capot collé au silicone ne porte rien, et c'est le vrai point faible** ❌.
   - Le silicone 7091 est trop mou pour faire travailler ensemble le capot et le corps. Le corps est donc une demi-coque ouverte, accrochée à la bague par un demi-anneau.
   - **En éléments finis 3D** : 1re fréquence propre **391 Hz** même sur une platine infiniment raide, et **365 Hz sur une platine alu 5 mm**. C'est à peine au-dessus de l'ordre 2 au limiteur (349 Hz).
   - **Sous 50 N vertical au bout**, le départ de la coque monte à **330 MPa** (99e percentile). La limite élastique est 276 MPa : **la coque se plie**, avec 3 mm de flèche.
   - **Avec le capot collé à l'époxy structurale** (alu sur alu, donc pas d'écart de dilatation) : **1 046 Hz** sur platine raide, **730 Hz sur alu 5 mm**, coque à **77 MPa**. La marge passe à 3,6.
2. **La tige et la bague en alu tiennent largement.** Lampe mobile 12,0 g. Contrainte vibratoire au pied de tige : 1,8 MPa sous 10 g et 8 MPa en résonance, pour 40 MPa admissibles. **Marge ≥ 5** ✅. **La platine compte autant que la lampe** : avec une platine imprimée en PETG/PLA, f1 tombe à **≈ 170 Hz**, en plein dans l'ordre 2 à 5 000 tr/min ❌.
3. **La rondelle caoutchouc ne convient pas** ⚠️. Elle supporte 59 MPa à 4 N·m : elle s'écrase et la précharge se relâche. Sous 50 N, les 3 mm de filet de la bague voient alors **230 à 420 MPa** de pression sur les flancs. Il faut **une rondelle rigide, un serrage de 3 à 4 N·m** (pas les 8 N·m de Kellermann) et **une tige A2-70**. L'arrachement du filet a alors une marge de 3,3.
4. **Le collage de la lentille ne tient pas en l'état** ❌. Avec 0,05 mm de jeu, la dilatation PMMA/alu entre −20 et +100 °C cisaille le cordon de **183 %** (252 % en résine 8001). Un silicone en cyclique ne supporte que ±25 à 50 %. Il faut **0,25 à 0,4 mm de cordon par flanc et 0,3 mm de jeu au bout arrondi** : on descend alors à 39 % puis 25 %.
5. **Étanchéité : on peut fermer la lampe sans évent**, si chaque lampe passe un test de fuite. Le joint du capot est continu (150 mm², 1,2 mm de large) et il n'y a que 2,4 cm³ d'air. Monter au sec, et **immobiliser les fils à 3 mm au plus des pastilles** : un fil libre de 15 mm résonne à 250 Hz.

| # | Point | Verdict | Chiffre clé |
|---|---|---|---|
| 1 | Vibrations | ⚠️ tel que dessiné · ✅ capot époxy + platine alu ≥ 4 mm · ❌ platine imprimée | f1 : 365 Hz (7091) → 729-789 Hz (époxy) ; σ tige 8 MPa en résonance pour 40 admissibles |
| 2 | Serrage, arrachement, 50 N, choc | ❌ coque sous 50 N vertical (capot 7091) · ⚠️ rondelle caoutchouc, tige A2-50 | coque 328 → 77 MPa (époxy) ; arrachement 8,3 kN pour 2,5 kN à 4 N·m ; tige 151 MPa |
| 3 | Collages | ❌ lentille (cordon trop mince) · ⚠️ capot au 7091 (non porteur, charge permanente) | γ 183 % pour 25-50 % admissibles ; capot : 0,33 MPa permanents au pire |
| 4 | Carte, soudures, fils | ✅ carte · ⚠️ fils à immobiliser | carte > 14 kHz, Steinberg marge > 30 ; fil libre de 15 mm : 250 Hz |
| 5 | Étanchéité, buée | ⚠️ boîtier fermé faisable, à tester pièce par pièce | ΔP fermé −150..+280 hPa ; une lampe qui fuit subit −186 hPa à chaque averse |

---

## 0. Données d'entrée

**Masses [C]** (`common.py`, à partir des STL v2.1)

| Pièce | Masse (g) |
|---|---|
| Corps alu | 3,74 |
| Capot alu | 3,12 |
| Lentille PMMA | 0,74 |
| Peigne | 0,37 |
| Tige, partie mobile | 1,66 |
| Carte FR4 | 0,82 |
| 18 LED [E] | 0,63 |
| Composants arrière et soudure [E] | 0,55 |
| Colle [E] | 0,20 |
| Fils [E] | 0,13 |

- **Ce qui bouge sur la platine : 12,0 g.** CdG à x = 23,4 mm de la face de la bague, inertie 4 660 g·mm².
- Avec la tige entière : 16,6 g.
- Tige M8 × 1,25 creusée Ø4, au fond de filet : I = 73 mm⁴, W = 22,7 mm³, section en traction 24 mm².

**Excitation [E]**
- **Moteur CP2 270° à un arbre d'équilibrage** (manuel d'atelier 2014).
  - Ralenti 1 250-1 450 tr/min (manuel 2018-20). Zone rouge à 10 000 tr/min. Limiteur vers 10 475 tr/min (forum fz07.org).
  - **Ordres 1 et 2 : 20 à 333 Hz** (349 Hz au limiteur). L'ordre 2 vient du couple secondaire libre du calage 270° et de la combustion. Les ordres 0,5 et 1,5 viennent des allumages irréguliers. L'ordre 4 monte jusqu'à 667 Hz.
  - Route : 5 à 50 Hz.
- **Niveaux vibratoires**
  - **ISO 16750-3 exclut les motos** (champ d'application, éd. 2023).
  - **AIS-010** (Inde, feux de deux-roues) : sinus de 1,5 mm crête-à-crête, de 10 à 55 Hz, soit **9,1 g à 55 Hz** [C].
  - Mesure sur cadre (Hooper *et al.*, J. Power Sources 557, 2023, moto électrique, route seule) : **1,5 g rms vertical** entre 5 et 200 Hz. Un bicylindre thermique y ajoute ses ordres moteur.
  - B&K a mesuré 27 motos : plus de 2,5 à 5 m/s² pondérés au guidon.
  - **Niveaux retenus** : **10 g sinus quasi statique**, et **3 g sinus en résonance**.
- **Matériaux** (`common.py`)
  - 6061-T6 : Rp 276 MPa, cisaillement ultime 207 MPa, fatigue 96,5 MPa à 5·10⁸ cycles (moins après anodisation).
  - Inox A2-70 : Rp 450 MPa. A2-50 : Rp 210 MPa (ISO 3506-1 ; la DIN 976 ne fixe pas la classe).
  - Dow 7091 : 2,5 MPa, 680 %, Shore A 32, soit E ≈ 1,2 MPa (relation de Gent). Pas de valeur de cisaillement de recouvrement publiée.
  - Loctite 638 : 29 MPa sur acier, 28 sur inox, 17 sur alu (fiche Henkel 2024).

## 1. Vibrations

### 1.1 Deux modèles
**[C] Modèle 1D (`vibration.py`)** : une chaîne de ressorts et de poutres en série.
- Platine en porte-à-faux, 20 × 20 mm, raideur k_p = E·w·t³/(12·L).
- Tige inox.
- Liaison filetée modélisée comme une goupille de 4,2 mm sur fondation élastique, β = 0,25 / 0,5 / 1. C'est la grosse incertitude.
- Lampe supposée **rigide**.

Raideurs en rotation obtenues :

| Élément | Raideur (N·m/rad) |
|---|---|
| Filet | 106 / 213 / 425 |
| Tige | 3 300 |
| Platine alu 5 mm | 719 |
| Platine alu 3 mm | 155 |
| Platine tôle acier 2 mm | 107 |
| Platine PETG 5 mm | 21 |

**[C] Modèle 3D (`fea3d.py`)** : éléments finis voxels de 0,4 mm, 110 000 à 180 000 ddl.
- Pièces modélisées : corps, capot, tige, et une couche « filet » de module réduit.
- La masse de la lentille, du peigne et de la carte est répartie sur l'alu.
- Encastrement à la face de l'écrou. La platine est ajoutée en série (Dunkerley), voir `synthese.py`.
- Trois variantes :
  - **capot non porteur** : cordon 7091. Le silicone a G ≈ 0,4 MPa sur 0,05 mm, donc le paramètre d'action composite vaut ≈ 0,03 : le capot ne travaille pas avec le corps ;
  - **capot collé rigide** (époxy) ;
  - **capot époxy + rondelle rigide**.

### 1.2 Fréquences propres

| Modèle (platine infiniment raide) | Vertical | Avant-arrière | Suivants |
|---|---|---|---|
| 1D, lampe rigide, β 0,5 | 643 Hz | | |
| 3D **capot 7091 (tel que dessiné)** | **391 Hz** | 677 Hz | 1 154 Hz |
| 3D capot époxy, rondelle caoutchouc | 1 046 Hz | 1 403 Hz | 3,7 kHz |
| 3D capot époxy, rondelle rigide | 1 254 Hz | 2 118 Hz | 4,8 kHz |

![f1](fig/f1_synthese.png)

**Avec la platine en série** (3D + Dunkerley ; le 1D lampe rigide entre parenthèses)

| Platine | Capot 7091 | Capot époxy | Époxy + rondelle rigide |
|---|---|---|---|
| alu 5 mm | **365 Hz** | 729 Hz (1D : 541) | **789 Hz** (1D : 1 013) |
| alu 3 mm | 307 Hz | 446 Hz (1D : 393) | 459 Hz |
| tôle acier 2 mm | 286 Hz | 389 Hz | 397 Hz |
| PETG imprimé 5 mm | **158 Hz** | 171 Hz | 171 Hz |

![Campbell](fig/campbell.png)

*Campbell et sensibilité à la raideur de la platine, modèle 1D (lampe rigide). Le 1D surestime f1 quand le capot ne porte pas : il faut lire le tableau 3D ci-dessus.*

**Ce qu'on en tire**
- **Route (5-50 Hz)** : toujours très en dessous de f1. La réponse est quasi statique ✅.
- **Cible** : f1 > √2 × 333 ≈ **470 Hz**. On ne l'atteint qu'avec **capot époxy + platine alu 5 mm (730-790 Hz)** ✅.
- **Alu 3 mm ou tôle 2 mm, capot époxy (390-460 Hz)** : f1 est juste au-dessus de l'ordre 2 et croise l'ordre 3 vers 8 000 tr/min ⚠️. Acceptable si les contraintes restent faibles (§ 1.3).
- **Capot 7091 (286-365 Hz)** : l'ordre 2 croise f1 entre 8 600 tr/min et le limiteur. Une partie de l'excitation de pleine charge passe donc en résonance ⚠️.
- **Platine imprimée (≈ 160-170 Hz)** : résonance avec **l'ordre 2 à 5 000 tr/min**, régime de croisière, et avec l'ordre 1 à 10 000 tr/min ❌. La lampe y voit 12 fois l'accélération de son support (figure FRF). Les fils, les soudures, le serrage et la netteté du clignotement en souffrent. **Platines Printables à proscrire.**
- **Support moto inconnu** : le cache de radiateur en plastique ajoute une souplesse en série, ce qui baisse encore f1 **[P]**. Mesure à faire : tapoter le bout de la lampe montée, enregistrer avec l'appli phyphox, lire le pic FFT.

### 1.3 Contraintes dynamiques et fatigue [C]
![FRF](fig/frf_tige.png)

- **Pied de tige** (fond de filet)
  - 0,18 MPa par g en quasi statique, soit **1,8 MPa sous 10 g**.
  - **8 MPa en résonance** : ζ = 3 %, Q ≈ 11, avec 3 g de base.
  - Admissible : **40 MPa d'amplitude** [E]. VDI 2230 donne σ_ASV = 54 MPa pour un filet acier roulé M8 ; on retire 25 % pour l'inox (Kf 3-4, Shigley).
  - **Marge ≥ 5**, même sur platine imprimée ✅.
- **Bague et coque** : on extrapole le cas 3D sous 50 N.
  - Capot 7091 : **≈ 0,3 MPa par g** au départ de la coque, soit 3 MPa sous 10 g et ≈ 11 MPa en résonance (36 g). Pics locaux ×1,4.
  - Fatigue de l'alu anodisé : 50-95 MPa. **Marge ≥ 4** ✅.
  - Capot époxy : 4 fois moins.

**Verdict 1** : ⚠️ tel que dessiné. Ce n'est pas une casse en vibration : la marge sur les contraintes est ≥ 4. Le problème est que f1 frôle l'ordre 2 et qu'une platine imprimée le ferait tomber en plein dedans.
✅ avec **capot époxy + platine alu ≥ 4-5 mm**.
❌ avec une platine imprimée.

## 2. Statique et abus

![Marges](fig/marges_statique.png)

### Serrage [C/E]
- On prend F = T/(K·d) avec K = 0,20 (0,15 lubrifié, 0,30 inox sur inox sec).
- **4 N·m (NOTES.md) → 2,5 kN**, plage 1,7 à 3,3 kN.
- **8 N·m → 5 kN.** C'est la valeur Kellermann, prévue pour une tige acier. Motogadget limite ses filets alu creux à 4 N·m.
- **Toute la précharge passe par les 3 mm de filet alu de la bague** : chemin écrou → platine → rondelle → bague.

### Arrachement et traction [C]
- **Filet de la bague** (aire de cisaillement FED-STD-H28 × 207 MPa) :
  - **8,3 kN** pour 3 mm moins le demi-pas d'entrée ;
  - **12,7 kN** en comptant le filet partiel.
  - **Marge 3,3 à 4 N·m, 1,65 à 8 N·m.**
- **Tige creuse en traction** :
  - Rp atteint à 10,8 kN en A2-70 ;
  - mais à **5,0 kN en A2-50** : elle plastifie si on serre à 8 N·m ❌.
- **Paroi de la bague** (1,2 mm en fond de rainure) : la poussée radiale des filets à 60° donne 83 MPa à 4 N·m (marge 3,3) et 166 MPa à 8 N·m. **Pas de fissuration au couple recommandé** ✅.

### Rondelle caoutchouc Ø11/8,2 × 1,5 (42 mm²)
- **59 MPa à 2,5 kN.** Elle est écrasée et flue. On ne « sent » plus le couple, puis la précharge chute avec la déformation rémanente.
- C'est pour ça qu'il faut revérifier le serrage après 100 km et 500 km (`docs/essais-et-risques.md`) ⚠️.

### Loctite 638 [C/E]
- **Capacité de la liaison tige/bague : 6,6 N·m** avec activateur (alu à 17 MPa, 95 mm² de flancs + 12 mm² de gorge).
- **Sans activateur : ≈ 3,3 N·m [E].** L'alu anodisé et l'inox sont des surfaces « inactives » pour une colle anaérobie.
- **Couple transmis au serrage** : l'écrou entraîne la tige par le frottement du filet, environ 45 % du couple.
  - 4 N·m de serrage → **1,8 N·m** sur la liaison : marge 1,8.
  - 8 N·m de serrage → 3,6 N·m : marge 0,9 ❌.
- **Le sens compte** : en serrant, la tige a tendance à se **visser plus loin dans la lampe, vers les fils**.

### 50 N au bout de la lampe (main, sangle) : moment de 3,4 N·m à l'écrou

**Tige** [C]
- **151 MPa** au fond de filet : **marge 3,0 en A2-70, 1,4 en A2-50**.
- Le 3D donne 86 MPa (99e percentile) avec un pic à 313 MPa au bord de l'encastrement. Ce pic est une singularité du modèle.

**Filets de la bague**, si la rondelle est molle et que tout le moment passe par eux
- Pression sur flancs : **230 MPa** sur 4,1 mm d'engagement, **420 MPa** sur 3 mm.
- En 3D : pic de 260-280 MPa à l'entrée du taraudage.
- **Le 1er filet peut plastifier localement** ⚠️.
- Avec une **rondelle rigide**, la face de la bague ne décolle qu'au-delà de **2,1 N·m** (précharge 1 kN) ou **5,3 N·m** (2,5 kN). Le moment passe alors par la face et le filet ne le voit presque plus ✅.

**Coque** (3D, `fea_50N_*.png`)

| Zone, σ VM au 99e percentile (max) | Capot 7091 : Y | Capot 7091 : Z (vertical) | Capot époxy : Y | Capot époxy : Z |
|---|---|---|---|---|
| col x 0..1,2 (demi-anneau, rainure) | 234 (359) | 130 (155) | 32 (37) | 45 (47) |
| **départ de coque x 1,2..6** | 150 (188) | **328 (460)** | 40 (57) | 77 (114) |
| coque x 6..40 | 119 (144) | **238 (353)** | 35 (46) | 45 (78) |
| bague filetée x −3..0 | 146 (448) | 101 (363) | 85 (261) | 97 (280) |
| flèche au bout | 1,1 mm | **3,1 mm** | 0,23 mm | 0,41 mm |

- **Capot 7091 (tel que dessiné)** : sous 50 N vertical, la demi-coque ouverte se tord autour de sa ligne de flexion et dépasse Rp = 276 MPa. **Elle se plie** ❌.
- **Capot collé à l'époxy** : section fermée, **77 MPa, soit une marge de 3,6** ✅.
- Le plan de joint époxy voit des pics de 8 à 25 MPa. Ce sont des singularités des voxels ; la moyenne est bien plus faible. Une époxy sur alu sablé tient 20 à 30 MPa en cisaillement **[P]**.
- **Autre solution** : faire commencer le capot à x ≈ 5 au lieu de 0, pour que la bague pleine porte le départ de la coque. Elle n'est **pas calculée** et elle change l'usinage.

![FEA 50 N, capot 7091](fig/fea_50N_capot_non_porteur.png)
![FEA 50 N, capot époxy](fig/fea_50N_base.png)

**Platine**
- PETG 5 mm : 41 MPa pour ≈ 50 MPa de limite, marge 1,2 ❌.
- Alu 4 mm : 64 MPa, marge 4,3 ✅.

### Choc [C]
- **La tige plie** à **226 N au bout en A2-70**, **105 N en A2-50**.
- L'effort de basculement sur le filet (5,3 kN) reste sous l'arrachement (8,3 kN). **La tige sert de fusible, c'est ce qu'on veut.** Avec le capot 7091, la coque plierait **avant** la tige, dès ≈ 40 N vertical (328 MPa à 50 N).
- **Chute de la lampe seule d'1 m sur le dôme** (0,16 J) : marque de 0,1 mm, Ø2,2 mm. C'est cosmétique. Si elle tombe sur la lentille, elle peut s'ébrécher **[P]**.

**Verdict 2** : ❌ tel que dessiné (coque sous 50 N vertical). ⚠️ rondelle caoutchouc et classe de tige non spécifiée.
✅ avec **capot époxy, rondelle rigide, tige A2-70 et 3-4 N·m**. Marges alors : arrachement 3,3, tige 3,0, coque 3,6, bague 3,3.

## 3. Joints collés (Dow 7091)

**Surfaces collées mesurées sur la CAO [C]** (`collage.py`)
- **Capot/corps : 150 mm²** (face Y = −1, 1,2 mm de large).
- **Lentille/corps : 165 mm²** : flancs 156 mm² (1,35 mm de haut, jusqu'à 4,8 mm dans le dôme), siège du dôme 5 mm², bout arrondi 4 mm².
- Gorge tige/capot : 12 mm².

**Efforts [C]**
- **Vibrations** : lentille 0,4 kPa, capot 2 kPa sous 10 g. En résonance (×12) : 5 et 24 kPa. **Marge > 100** sur 2,5 MPa ✅.
- **Précharge du pad**, permanente [E] : 2 bandes de 36 mm² au total, écrasées de 40 %, à 0,15-0,7 MPa (pads mous, bandes étroites). Cela fait **5 à 25 N**, soit **0,04 à 0,17 MPa** sur le cordon du capot.
- **Pression interne** (§ 5) : jusqu'à +50 kPa (100 °C sur un col à 2 000 m). Cela ajoute 0,09 à 0,17 MPa sur le capot et 0,04 à 0,07 MPa sur la lentille.
- **Capot au 7091 : jusqu'à 0,33 MPa permanents** au pire. Marge 7,5 sur la rupture, mais :
  - le vitrage structurel n'admet que **0,007 MPa en charge permanente** (ASTM C1401 / ETAG 002), à cause du fluage ;
  - **et le 7091 ne rend pas le capot porteur** (§ 1-2) ⚠️.
  - Ces deux points disparaissent avec une époxy (alu sur alu : aucun écart de dilatation).

**Dilatation lentille/alu [C]**
- La lentille est collée à 20 °C et monte à 100 °C. Le calcul thermique en cours (`simulations/thermique`) donne 87-106 °C pour la lentille au pire.
- Écart de dilatation : Δα = 46 ppm/K en PMMA, 61 ppm/K en résine 8001 (85 ppm/K supposé, pas de fiche).
- Le silicone ne retient pas la lentille : sa longueur de transfert d'effort (30-105 mm) dépasse la demi-lentille. **Elle se dilate librement et c'est le cordon qui encaisse le glissement.**
- Après 0,05 mm, elle bute dans le bout arrondi (x = 4). Toute la dilatation part alors vers le dôme.

| Cordon de flanc / jeu en bout | PMMA +100 °C | Résine +100 °C | PMMA −20 °C |
|---|---|---|---|
| **0,05 / 0,05 (CAO v2.1)** | **183 %** | **252 %** | 88 % |
| 0,25 / 0,05 | 54 % | 76 % | 20 % |
| 0,25 / 0,30 | **39 %** | 52 % | 20 % |
| 0,40 / 0,30 | **25 %** | 33 % | 13 % |

![Collage](fig/collage_thermique.png)

- **Ce qu'un silicone tient en cyclique** : les mastics sont classés ±25 %, les meilleurs silicones ±50 % (ISO 11600, ASTM C719). Les 680 % de la fiche sont une rupture en une seule traction. Sur des milliers de cycles (soleil, éclats, nuits), 180-250 % mène au décollement, puis à l'entrée d'eau.
- **0,05 mm est aussi trop mince pour remplir** avec une pâte chargée comme le 7091 : il restera des manques.
- **Sans problème** :
  - capot/corps (alu/alu) ;
  - carte/alu (31 µm, la carte glisse sur le pad) ;
  - peigne (+0,25 mm de dilatation pour 1,15 mm de jeu).
- **À vérifier [P]** :
  - Le 7091 réticule en neutre (oxime d'après mon souvenir, non vérifié). Certains silicones à oxime font fissurer le PMMA et le PC sous contrainte : essai sur une chute de lentille.
  - Adhérence sur la résine 8001 : essai de pelage.

**Verdict 3** : ❌ lentille telle que dessinée.
⚠️ capot au 7091 : non porteur et sous charge permanente. **Le capot doit passer à l'époxy.**
✅ vibrations.

## 4. Carte et soudures

**Fréquences de la carte [C]** (`pcb_fils.py`)
- La carte est **pincée sur ses deux bords longs** : pad à l'arrière, épaulement alu et cloisons du peigne à l'avant. Les appuis sont alignés en Z, donc pas de flexion due à la précharge.
- La précharge du pad (5-25 N) vaut **2 à 10 fois** l'inertie de la carte à 120 g (2,4 N) : elle ne décolle pas de ses appuis.
- Plaque FR4 de 2,0 g : **14,6 kHz** appuyée sur 4 bords, 17 kHz sur 2 bords, 28 kHz par case de peigne.
- **Si le pad perd sa précharge**, la carte ne tient plus que par le pad : **680 à 1 230 Hz**, dans la zone des ordres 3-4 ⚠️. Encore une raison de ne pas laisser fluer le capot.

**Steinberg** (flèche admissible pour 2·10⁷ cycles)
- Cas majorant volontairement absurde : 120 g d'entrée, carte en résonance à 17 kHz avec Q = 131. La carte fléchit de 0,013 mm.
- Admissibles : L1 0,73 mm, HTSSOP-24 0,41 mm, SOIC-8 0,52 mm, LED 0,78 mm.
- **Marges > 30** ✅. L'inertie de L1 sur ses soudures (0,14 N) est négligeable.
- Le risque réel pour les soudures est le cyclage thermique, qui relève de `simulations/thermique`.

**Fils AWG 26 silicone [C]** (EI ≈ 27 N·mm², 2,6 mg/mm)
- Fréquence d'un fil libre en porte-à-faux :

| Longueur libre | 1re fréquence propre |
|---|---|
| 8 mm | 885 Hz |
| 15 mm | 252 Hz |
| 25 mm | 91 Hz |

- Au-delà d'environ 9 mm libres, on tombe dans les ordres moteur.
- À 15 mm et 120 g, les brins voient ≈ 120 MPa au ras de la soudure. Le cuivre tient 60-100 MPa en fatigue : **ça casse** ❌ si on laisse les fils libres.
- La CAO les guide (0,05 mm de jeu) mais ne les bloque pas.

![Fils](fig/fils.png)

**Recommandations fils**
- Un point de 7091 à **3 mm au plus** de chaque pastille.
- Un deuxième point à l'entrée de la tige.
- Alésage Ø4 chanfreiné et ébavuré aux deux bouts.
- Bouchon de 7091 d'au moins 5 mm, fils écartés pour que le silicone passe entre eux.
- Gaine thermo à colle sur la sortie de tige.
- Collier sur la platine à 30-50 mm de la tige.

**Verdict 4** : ✅ carte et composants (marge > 30). ⚠️ fils, à immobiliser.

## 5. Étanchéité (IP67, nettoyeur haute pression) et buée

![Étanchéité](fig/etancheite.png)

**Plan de joint du capot [C]**
- **Un seul morceau de 150 mm², 1,2 mm de large partout.** Une érosion de 1,1 mm le laisse d'un seul tenant ; une de 1,2 mm le découpe partout.
- Il a une **forme en U ouverte côté bague** : le trou M8 traverse le plan de joint sur |Z| < 3,9. C'est la tige qui ferme le U. Les fuites possibles passent :
  - par le **filet plein de 3 mm sur 360°, rempli de 638**. C'est le vrai joint, d'où l'activateur ;
  - par le filet partiel et la gorge Ø8,1 (jeu 0,065 mm, rempli de 7091) ;
  - par **l'alésage Ø4 de la tige** (bouchon de 7091).
- **Point faible : le bouchon de l'alésage.** Le silicone colle mal sur une gaine silicone. De plus, l'eau peut remonter **dans les brins** depuis un connecteur non étanche. Il faut une thermo à colle en sortie et une jonction étanche côté faisceau.
- **Lentille** : 1,35 mm de chemin sur les flancs. Il n'est fiable qu'avec un cordon de 0,25-0,4 mm (§ 3). Prendre du 7091 **noir**.
- **Nettoyeur haute pression** : un cordon continu tient la pression d'impact (≤ 0,5 MPa à 30 cm). Ne jamais viser à moins de 30 cm la lentille ou la sortie de tige.

**Air et pression [C]**
- Air libre : **2,4 cm³**, dont 1,0 côté optique et 1,4 côté composants.
- **Boîtier fermé** à 20 °C et 50 % d'humidité :

| Situation | Pression intérieure |
|---|---|
| −20 °C | −147 hPa |
| 80 °C | +207 hPa |
| 100 °C | +277 hPa |
| 100 °C sur un col à 2 000 m | +495 hPa |

- **Une lampe qui fuit un peu** s'équilibre à 80 °C. Une averse la refroidit à 15 °C plus vite qu'elle ne respire : **−186 hPa, soit 1,9 m d'eau.** C'est pire que l'IP67 (1 m), et ça recommence à chaque sortie. **Une lampe « presque étanche » pompe l'eau et la garde.**
- **Évent ePTFE** (Gore VE80205 Ø2/Ø5, 0,31 mm d'épaisseur, IP67, ≈ 3 €) : équilibre en 0,1 à 1 s.

**Buée [C]**

| Cas | Eau dans la lampe | Point de rosée | g/m² si tout se dépose sur la lentille |
|---|---|---|---|
| Fermé au sec (20 °C, 30 %) | 12 µg | **+1,9 °C** | 0,05 |
| Fermé à l'air ambiant (20 °C, 50 %) | 20 µg | +9 °C | 0,08 |
| Évent, été humide (30 °C, 80 %), air renouvelé | 57 µg | 26 °C | 0,22 (buée visible possible) |

**Recommandation : boîtier fermé, sans évent**
- Le volume d'air est minuscule. Fermé au sec, son point de rosée est inférieur à 2 °C.
- Il n'existe **aucun méplat extérieur de Ø5 mm ou plus** pour coller un évent (le plus petit fait Ø5, et aucun n'est classé IP69K).
- Les liaisons encaissent ±0,5 bar.
- Les mini-clignotants du commerce sont fermés ou surmoulés.

**Conditions pour que ça marche**
- **Monter au sec et chaud** : pièces à 40-50 °C au moment de fermer, ou une nuit dans un sac avec du dessiccant.
- **Tester chaque lampe** : 10 min dans de l'eau à ≈ 60 °C (l'air intérieur monte d'environ 13 % en pression, une fuite fait des bulles). Autre méthode : sous l'eau dans un bocal mis à −0,3 bar.

**Plan B** si de la buée apparaît sur prototype : coller un évent VE80205 à l'intérieur du capot, sur le fond plat de la poche à composants (Y = −3,4, 7,3 mm de large).
- Il faut un lamage Ø6 × 0,4 mm à un X sans composant, à réserver dans le PCB.
- Et un trou Ø1,5 mm qui débouche vers l'arrière de la lampe.

**Verdict 5** : ⚠️ faisable avec la conception actuelle, mais tout repose sur la qualité de montage, d'où le test de fuite systématique. Le cordon de lentille doit être épaissi.

## 6. Modifications de conception (effet prévu)

| # | Changement | Effet prévu [C] | Coût / impact |
|---|---|---|---|
| **1** | **Coller le capot à l'époxy structurale** (alu/alu : aucun écart de dilatation) au lieu du 7091. Époxy tenue à chaud, Tg ≥ 120 °C (la coque atteint 87-107 °C selon `simulations/thermique`), par exemple de la famille Araldite 2014 (à vérifier sur la fiche). Garder le 7091 pour la lentille. | Section fermée. **f1 sur platine raide 391 → 1 046 Hz** ; alu 5 mm 365 → 729 Hz. **Coque sous 50 N vertical : 328 → 77 MPa** (marge 1,2 → 3,6). Plus de fluage du capot. Joint étanche. | Colle à 15-30 € ; capot non démontable (il ne l'est déjà pas) |
| 2 | **Platine alu ≥ 4-5 mm** (ou tôle acier ≥ 2 mm), porte-à-faux ≤ 20 mm. **Jamais imprimée.** | Imprimée : ≈ 170 Hz, en résonance avec l'ordre 2. Alu 5 mm : 730-790 Hz | Achat |
| 3 | **Rondelle rigide** (inox ou alu 1 mm, Ø13/8,4) à la place du caoutchouc Ø11 × 1,5. Si on veut une garniture : EPDM 0,5 mm **plus** la rondelle rigide. | Précharge stable. f1 +8 % en 3D (1 046 → 1 254 Hz), jusqu'à +90 % en 1D. Sous 50 N, le moment passe par la face (décolle à 5,3 N·m) et non plus par le filet (230-420 MPa → ≈ 0) | 0,1 € |
| 4 | **Couple de l'écrou : 3-4 N·m** dans la notice (pas 8) | Arrachement marge 3,3 (au lieu de 1,65) ; bague 3,3 ; 638 de 1,8 à 3,7 | — |
| 5 | **Tige A2-70 (ou A4-70)**, vérifier le marquage | 50 N : marge 3,0 au lieu de 1,4 ; la tige plie à 226 N au lieu de 105 N | — |
| 6 | **638 + activateur** (Loctite SF 7649), 24 h avant serrage, lampe tenue à la main. **Épargner le M8 à l'anodisation ou le repasser au taraud.** | Capacité 3,3 → 6,6 N·m ; la tige ne peut pas se visser vers les fils | ≈ 15 € |
| 7 | **Lentille : 0,25 mm de cordon par flanc (mieux 0,4) et 0,3 mm au bout arrondi.** Soit lentille de 3,9 dans une fente de 4,4 (bande un peu plus étroite, à valider en optique), soit fente de 4,9 pour une lentille de 4,3 (impact sur le style). 7091 noir. | Cisaillement 183 % → 39 % (0,25) → 25 % (0,4). Remplissage sans manque, donc étanche | Cote CAO |
| 8 | **Moins de précharge du pad** : écrasement 25 % au lieu de 40 % (rails Y −1,3 → −1,38) ou pad plus mou | Charge permanente 0,17 → < 0,05 MPa ; ménage le joint du capot même collé à l'époxy | À arbitrer avec la thermique |
| 9 | **Fils immobilisés** (point de colle à 3 mm au plus des pastilles + entrée de tige), alésage chanfreiné, bouchon de 5 mm ou plus, thermo à colle, collier sur la platine | Longueur libre ≤ 8 mm, donc f > 885 Hz. Brins : 120 → < 35 MPa | 10 min |
| 10 | **Montage sec et chaud + test de fuite à 60 °C** sur chaque lampe ; jonction étanche côté faisceau | Pas de pompage (−186 hPa) ; point de rosée < 2 °C | 5 min par lampe |
| 11 | (option) Bague allongée de 3 à 5 mm, ou capot qui commence à x ≈ 5 (bague pleine sous le départ de la coque) | Arrachement +67 % ; raideur du filet ×4,6. **Non calculé en 3D** | Change le style / l'usinage |

## 7. Ce que seul le prototype peut confirmer [P]

1. **f1 réel sur la moto** : tapoter la lampe et mesurer avec phyphox. Viser **plus de 470 Hz**.
2. **Essai de couple** jusqu'à 8 N·m sur la première bague.
3. **Raideur de la coque** : 50 N au bout (une masse de 5 kg), mesurer la flèche. Avec le capot époxy, le calcul prévoit ≈ 0,4 mm, qui doit disparaître au retrait de la charge.
4. **Cyclage thermique de la lentille** : 50 cycles −20 / +90 °C, puis immersion.
5. **Fluage du capot** : une semaine à 85 °C, mesurer la marche au comparateur. Surtout si on garde le 7091.
6. **Test de fuite**, puis jet de Kärcher à 30 cm.
7. **Sur la route** : contrôler serrage et fils à 100 km et 500 km, avec un trait de peinture sur l'écrou.
8. **Compatibilité** 7091/PMMA (fissuration) et adhérence sur la résine 8001.

## Limites

- **Raideur du filet (β) et support moto** : estimés, d'où des fourchettes de fréquences.
- **Capot au 7091** : modélisé comme non porteur. C'est la borne basse. La réalité est un peu au-dessus, car le cordon tient la forme de la section en Y ; mais l'action composite calculée vaut ≈ 0,03, donc très peu.
- **Voxels de 0,4 mm** (3 dans l'épaisseur de paroi) : les modes globaux sont bons, mais les pics en marches d'escalier sont exagérés. On lit le 99e percentile. Le volume voxelisé varie de ±1 % d'une exécution à l'autre (tests de rayons de trimesh).
- **R&G IA0019BK** : matière et épaisseur non publiées. Elle est donnée pour MT-07 2021-24, **alors que la moto est une 2018 : vérifier la référence.** 4 platines types ont été traitées à la place.
- **Introuvable** : niveau vibratoire mesuré sur cadre de bicylindre thermique, cisaillement du 7091, dilatation de la résine 8001.

## Fichiers

| Script | Rôle | Sorties |
|---|---|---|
| `common.py` | Matériaux, géométrie, masses à partir des STL | — |
| `vibration.py` | Modèle 1D, Campbell, réponse en fréquence, fatigue | `fig/campbell.png`, `fig/frf_tige.png`, `out_vibration.json` |
| `fea3d.py` | Éléments finis 3D voxels, 3 variantes (2 à 4 min CPU chacune) | `fig/fea_50N_*.png`, `out_fea3d.json`, `fea3d.log` |
| `synthese.py` | 3D + platines (Dunkerley) | `fig/f1_synthese.png` |
| `statique.py` | Serrage, arrachement, 638, 50 N, choc | `fig/marges_statique.png`, `out_statique.json` |
| `collage.py` | Surfaces, efforts, dilatation | `fig/collage_thermique.png`, `out_collage.json` |
| `pcb_fils.py` | Carte, Steinberg, fils | `fig/fils.png`, `out_pcb_fils.json` |
| `etancheite.py` | Joint, volumes, pression, buée | `fig/etancheite.png`, `out_etancheite.json` |

Lancer : `.venv/bin/python simulations/mecanique/<script>.py`. Ordre : `vibration` → `fea3d` → `synthese`, les autres sont indépendants. J'ai ajouté scikit-fem, pyamg, trimesh et shapely au `.venv` avec `uv pip`.
