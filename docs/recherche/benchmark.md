<!-- capsule-fine:entete -->
<a href="../../README.md"><picture><source media="(prefers-color-scheme: dark)" srcset="../brand/logo/logo-sombre.svg"><img src="../brand/logo/logo-clair.svg" alt="Capsule Fine" height="40"></picture></a>

# Benchmark : clignotants moto minimalistes à lumière uniforme (DIY MT-07)

Recherche web du 2026-12-05. Les numéros `[n]` renvoient aux sources en bas de page.
« n.d. » veut dire que je n'ai pas trouvé l'info publiée, pas qu'elle n'existe pas.
La colonne « uniformité » est **mon estimation** à partir de la techno décrite par le fabricant, pas une mesure.

## TL;DR

- Aucune grande marque ne publie ses données de façon complète. L'indice IP et la catégorie E (11/11a/12) manquent presque partout, et les poids varient d'une boutique à l'autre.
- Les plus discrets sont le **Kellermann Atto DF** (14 × 10 mm, 13 g, ~100 € pièce) et le **Highsider Proton Two** (Ø 11 mm × 16 mm). Mais ce sont des **points lumineux** : une LED derrière une lentille, pas une barre de lumière.
- Le plus proche de ton idée, c'est le **motogadget mo.blaze pin** : la lumière d'une LED traverse un corps transparent qui s'allume en entier. Les utilisateurs le trouvent pourtant très directionnel, donc pas parfaitement homogène.
- Le seul produit vendu explicitement comme « light guide », c'est le **Highsider Falcon** : une LED de 3 W cachée et une barre guide de 45 mm.
- Pour une animation séquentielle homologuée, **Rizoma Vision**, **Koso GW-0x/Z4** et **Daytona D-Light Ray** existent, mais leurs LED se voient (5 à 7 points).
- Pour une lumière sans points, la règle est simple : **distance LED → diffuseur ≥ pas entre LED** (rapport 1:1). Avec des LED tous les 3–4 mm, il suffit donc de 4–5 mm de PMMA opale.
- Attention : un **guide de lumière éclairé par la tranche mélange la lumière**. Il tue l'effet séquentiel. Pour un séquentiel, il faut un éclairage direct segmenté (cloisons) sous un diffuseur. Le fondu doux marche avec les deux.
- Côté composants (stock LCSC vu via un miroir) : LED **OSRAM LY E67F / LY G6SP** jaune ~590 nm (AEC-Q102 = la norme auto pour LED, pas Q101), drivers **TPS92612-Q1 / TPS92630-Q1 / TPS929120-Q1**, ou Infineon **BCR402U** pas cher, et MCU **CH32V003** ou **PY32F002A** à ~0,20–0,30 $.
- Côté loi : un clignotant DIY n'est pas homologué. Le séquentiel est cadré par R148, avec une montée finie en **200 ms** et une surface ≥ 1,7:1 en largeur/hauteur, mais je n'ai pas pu confirmer noir sur blanc qu'il est autorisé sur moto (catégories 11/12).

---

## Partie A — Benchmark commercial

### A.1 Tableau

Prix TTC en euros, pièce ou paire selon la mention. Uniformité : P = point unique, L = LED visibles, G = guide/corps lumineux.

| Produit | Taille (mm) | Poids | Boîtier | IP | E-mark | Puissance | Uniformité | Séq. | Prix | Résistance/relais |
|---|---|---|---|---|---|---|---|---|---|---|
| Kellermann **Atto DF** 156.200 (3-en-1, arrière) | 14 long × Ø10 [1] | 13 g [1] | métal [2], alu billet [3] | n.d. (protéger la sortie câble des projections [4]) | « ECE-tested for rear » [2], E13 selon un revendeur [3] | 1/1/1 W [1] | P : lentilles + réflecteurs « EXtranz » [2] | non | 99,95 €/pièce (chrome 109,95) [1] | électronique peut-être requise pour la fréquence [2] |
| Kellermann **Rhombus Dark** 148.100 | H 23, M8 [6] ; ~80×21×25 (Micro Rhombus Dark) [7] | n.d. | métal [5] | n.d. | avant + arrière [5] | 3 W [6][7] | L : HighPower LED, verre fumé [5] | non | 69,95 €/pièce [5] | idem [5] |
| Kellermann **micro 1000 DF Dark** 143.100 | 72×18×16 [9] | n.d. (76 g emballé [9]) | métal [8] | n.d. | arrière [8], E13 [9] | 1 W [9] | L : HighPower LED [8] | non | 99,95 €/pièce [8] | idem [8] |
| motogadget **mo.blaze pin** | L 19,5 (38,5 avec filetage), Ø16 [10] | ~12 g [10] | alu CNC + corps verre [10] | n.d. | avant + arrière ECE [10] | ~3 W [10] | G : « TranzLight » → corps transparent lumineux [10], mais très directionnel [13][14] | non | 43,99 €/pièce [10] | résistance ou relais mo.flash/mo.relay+ [10] |
| motogadget **mo.blaze disc** (embout guidon) | Ø35 × 20 visibles [11] | ~50 g [11] | alu + lentille plastique [11] | **IP69** [11] | avant seulement [11] | 7 W, 3 LED [11] | G (collimateur + disque) [11] | non | 99 €/pièce [11] | résistance éventuelle [11] |
| motogadget **mo.blaze cone** | Ø35 × 40 visibles [12] | ~50 g [12] | alu + verre/plastique [12] | **IP69** [12] | avant seulement [12] | 7 W [12] | G [12] | non | 99 €/pièce [12] | idem [12] |
| Highsider **Proton Two** 204-540 | Ø11 × 12 × 16, M8 [15][16] | 15–20 g [16][17] | alu [16] | n.d. | avant + arrière [18] | 3,8 W [17] | P : 1–2 LED derrière lentille fumée [16] | non | ~96–134 €/paire [18] | relais ou résistances possibles [17] |
| Highsider **Apollo Classic** | Ø22 × 39 × 21,5 [19] | ~35 g [19] | alu [19] | IP65 (version position) [19] | avant + arrière (clignotant seul) [19] | n.d. | L/P | non | n.d. | n.d. |
| Highsider **Akron-X** | Ø40 × 45 [20] | n.d. | alu [20] | n.d. | avant + arrière [20] | n.d. | L : 2 SMD + réflecteur fumé [20] | non | 79,95 €/paire [20] | n.d. |
| Highsider **CONERO** 204-033 | 45 × 13–15 [21] | ~27 g (version 3-en-1) [21] | alu noir [21] | n.d. | avant + arrière [21] | n.d. (une fiche annonce 7,1 W, peu fiable [21]) | quasi-ligne : LED **COB** [21] | non | n.d. | n.d. |
| Highsider **Falcon** 204-02 *(hors liste, ajouté)* | 45 × 13 [22] | n.d. | métal [22] | n.d. | E [22] | 3 W [22] | **G : LED cachée + rail guide de lumière** [22] | non | n.d. | boîtier électronique fourni obligatoire, relais conseillé [22] |
| Rizoma **Corsa** TS110 | n.d. | n.d. | alu anodisé [23] | n.d. | E [23] | 1,4 W [23] | L : SMD [23] | non | 160 €/paire [23] | souvent non, résistances au besoin [23] |
| Rizoma **Vision** TS130 *(séquentiel)* | 60 × 16 × 14,5 [24b] | n.d. | alu anodisé [24] | n.d. | E [24] | 3,4 W [24] | L : 5 LED / 5 secteurs [24] | **oui** [24] | 185 €/paire [24] | idem [24] |
| Rizoma **Veloce** | c'est un **rétroviseur** à clignotant (Veloce L), pas un clignotant seul [25] | — | — | — | — | — | — | — | — | kit câble spécifique [25] |
| Denali **T3 Switchback M8** | 74 × 29 × 13 (pod T3) [27] | ~36 g (0,08 lb) [27] | n.d. | IP67 (pod) [27] | E (DRL + clignotant) [27] | ~6,6 W (0,55 A, calcul) [27] | L : 6 LED / 2 rangées [27] | non | 219,99 $/paire [27c] | résistances obligatoires sur moto à ampoules [27] |
| Koso **GW-02** | 70 × 20 × 16 [28] | n.d. | n.d. | n.d. | **E24\*50R00** (R50) [28] | n.d. | L : 5 LED [28] | **oui** [28] | 88,54 €/paire [28] | n.d. |
| Koso **Z4 / Electro / GW-01** | GW-01 : 70 × 15 × 15 [28] | n.d. | n.d. | n.d. | E [28] | n.d. | L | **oui** [28] | 39–74 € [28] | n.d. |
| Daytona **D-Light** | 70 × 20 × 15 [29] | n.d. | métal [29] | n.d. | avant + arrière [29] | n.d. | L | non | 69 €/paire [29] | n.d. |
| Daytona **D-Light Ray** | 56 × 23 × 16,5 [29b] | n.d. | n.d. | n.d. | avant + arrière [29b] | n.d. | L | **oui** (de l'intérieur vers l'extérieur) [29b] | n.d. | n.d. |

Notes :
- **Kellermann Bullet 1000** (Ø39, hors liste) : technologie « HPT – Homogenous Projection Technology » qui fait un anneau de lumière homogène [30]. C'est la seule marque qui revendique explicitement l'homogénéité.
- **Catégories E** : R50 fixe sur l'axe, en min/max cd : **11 = 90/1000**, **11a = 175/1000**, **11b = 250/1200**, **11c = 400/1200** (à moins de 20 mm du phare), **12 (arrière) = 50/500** [31]. Aucun fabricant ci-dessus ne publie la sous-catégorie sur sa fiche.
- **Résistance/relais** : tous ces clignotants consomment 1 à 7 W contre 10–21 W pour une ampoule. Sur une moto équipée d'origine en ampoules, il faut une résistance de charge ou un relais LED indépendant de la charge [10][17][27]. À vérifier selon le millésime de ta MT-07 (non recherché ici).

### A.2 Les 2–3 meilleures références « ultra sobre + lumière uniforme »

1. **motogadget mo.blaze pin**. C'est le concept le plus proche du tien : une seule LED puissante injecte la lumière dans un **corps transparent qui devient la source**. Éteint, il est quasi invisible [10]. Il est petit (Ø16, 12 g) et pas cher (44 €). Limite : les retours d'utilisateurs disent qu'il est très directionnel, qu'il faut l'orienter et que le culot est sombre [13][14]. Le corps n'est donc pas parfaitement uniforme.
2. **Highsider Falcon**. C'est le seul vendu explicitement comme « Light Guide » : la LED de 3 W est cachée et la lumière suit un rail guide avant de sortir en face avant [22]. C'est la référence pour une **barre fine uniforme**, la forme qui se prête le mieux à un DIY animé.
3. **Kellermann Atto DF**, comme référence de **sobriété absolue**. Il est 3-en-1 dans 14 × 10 mm et 13 g [1], mais c'est un point lumineux. Comme référence d'**homogénéité**, Kellermann revendique la HPT sur la Bullet 1000 [30].
- Pour l'animation séquentielle, la **Rizoma Vision** (5 secteurs, 3,4 W, 185 €/paire [24]) montre l'état de l'art, mais elle reste en « points visibles ».

---

## Partie B — Comment obtenir une lumière uniforme

### B.1 Les deux architectures

| | Éclairage par la tranche (guide de lumière) | Éclairage direct + diffuseur |
|---|---|---|
| Principe | Le PMMA guide la lumière par réflexion totale. Des particules diffusantes ou des motifs la font sortir par la face [34] | Rangée de LED derrière un diffuseur opale à distance ≥ pas [38][39] |
| Épaisseur | Très fine (feuille de 4 mm, jonc Ø8) [34] | Plus épaisse (≈ pas LED + épaisseur du diffuseur) |
| Séquentiel | **Mauvais** : la lumière se mélange le long du guide (ma déduction du principe [34]) | **Bon** si chaque segment est cloisonné |
| Fondu doux | Oui | Oui |

### B.2 Matières diffusantes et guides (données fabricant)

- **PLEXIGLAS LED (edge-lit)**, Röhm/Polyvantis [34] :
  - Particules diffusantes intégrées, cristallin éteint, 70 à 97 % de la lumière ressort par la surface.
  - Grade **0E010 SM** : entrée par une tranche jusqu'à **150 mm**, par deux tranches jusqu'à 300 mm, épaisseur 4 mm. Les **joncs** existent en Ø8/20/40 mais à partir du grade L (0E011 L).
  - Conseils : **polir toutes les tranches**, couvrir les tranches sans LED d'un matériau blanc réfléchissant, coller les LED au plus près de la tranche, rayon de cintrage ≥ 6 × l'épaisseur. Coller, laminer ou imprimer sur la surface dégrade l'uniformité.
  - Réflecteur arrière conseillé : PLEXIGLAS WH01. Diffuseur conseillé : Satinice 0D010 DF.
- **PLEXIGLAS Satinice** [35] (transmission à 3 mm, DIN 5036) :
  - **0D010 DF** (billes dans la masse) : 83 %.
  - **WD300 DF** : 21 %, demi-angle 56° (très diffusant).
  - WH02 : 44 %. WH10 : 70 %. 0M033/0F00 (satiné en surface seulement) : 92 %.
  - Pour masquer des points, préférer les grades **DF** (diffusion dans la masse) ou WH/WD, plutôt que le seul satiné de surface.
- **PLEXIGLAS Softlight** (ex-Satinice df2x, granulés à injecter, df21/df23…) : c'est pour l'injection, pas pour le hobbyiste [36].
- **Covestro** [37] :
  - Makrolon **LED5102/5202/5302** : ~90 % de transmission, < 0,5 % de voile à 2 mm. Pour faire des guides.
  - Makrolon **DQ5122/5142/5162** : diffuseurs optimisés pour des demi-angles d'environ 19°, 43° et 56°.
  - **Makrolon LD** : plaque diffusante. Aucune valeur chiffrée dans la fiche trouvée.
- **Silicone optique Dow MS-1002** : ~94 % de transmission, indice 1,42, ne jaunit pas, mais il se moule par injection ou compression, donc c'est **industriel** [42]. Pour un hobbyiste, il faut regarder les gels optiques à cuisson ambiante (Dowsil) [42]. Leur disponibilité et leur prix n'ont pas été vérifiés.

### B.3 Règle pas LED / distance diffuseur

- Luminit : distance ≥ pas, environ 1:1 pour des SMD à 110° [38].
- Custom-Display : profondeur/pas ≥ 1:1, ou **1,2:1** avec un diffuseur peu voilé [39].
- Hexatron : ≥ 0,5:1 avec un diffuseur fort [40].
- Instructables : environ 2:1 pour un résultat parfait, avec une 2e couche de diffusion [41].
- **Application** : des LED 1206 ou PLCC tous les **3–4 mm**, avec 4–5 mm d'air ou de PMMA clair, puis 1–2 mm d'opale (type WD300 DF), donnent une bande sans points dans une épaisseur totale d'environ 8–10 mm. C'est mon calcul à partir de la règle 1:1, **à prototyper**.
- Astuce : un séparateur noir ou blanc entre segments (cloisons de 0,5–1 mm) garde la netteté du séquentiel, et le diffuseur adoucit les transitions.

### B.4 Fabrication réaliste (JLC / PCBWay)

| Méthode | Ce que dit le fournisseur | Verdict pour toi |
|---|---|---|
| **JLC3DP résine 8001** (SLA) | Deux finitions : « transparente » (ponçage + vernis par défaut, bulles possibles) ou « translucide » (supports retirés seulement). Paroi ≥ 0,8 mm [43] | La finition **translucide brute** est déjà un diffuseur bon marché. Pour un rendu maîtrisé : polir puis microbiller pour un dépoli régulier [44]. Risque de jaunissement aux UV [43] |
| **JLCCNC PMMA** | Dès 1 pièce, finitions usinée, polie (vapeur, légère teinte bleue), microbillage. **Taille mini de pièce plastique 30 × 20 × 8 mm** [45] | OK pour un guide ou un diffuseur de 30–60 mm. Les pièces plus petites sont refusées |
| **Découpe laser acrylique + dépoli** | Pas recherché ici (aucune source) | Le PMMA coulé se polit mieux que l'extrudé [45]. Tranches polies côté LED [34] |
| **PCBWay CNC PMMA** | Rien de trouvé sur leurs finitions PMMA | À demander au devis |

---

## Partie C — Composants (LCSC / JLCPCB)

**Correction sur la norme** : les LED auto sont qualifiées **AEC-Q102** (créée en 2017). Avant, elles l'étaient en AEC-Q101, qui vise les semi-conducteurs discrets [55]. Les vieilles fiches OSRAM peuvent encore citer Q101.
**Codes couleur OSRAM** : chez OSRAM, « **LY** » = jaune ≈ 590 nm, c'est la bonne couleur pour un clignotant. « **LA** » = « amber » = **617 nm**, trop orange [49].

Les numéros LCSC, le stock et les prix ($, à l'unité) viennent du miroir public de la base JLCPCB `jlcsearch.tscircuit.com` [46], consulté le 2026-12-05. **Vérifie sur lcsc.com avant de commander** : le site officiel bloque les requêtes automatiques.

### C.1 LED jaune/ambre auto

| Réf. | LCSC | Boîtier | Courant | Iv | λ dom. | Qualif. |
|---|---|---|---|---|---|---|
| OSRAM **LY E67F**-ABCA-35-3B5A-50-R18-Z (Power TOPLED) | C2830608 | PLCC-4 | 50 mA | ~2,5 cd | 593–594 nm | famille Power TOPLED.01 AEC-Q102 [47][49] |
| OSRAM LY E67F-BADA-46-3B5A-50-R18 | C6981257 (stock ~3,6k) | PLCC-4 | 50 mA | n.d. | ~590 | idem |
| OSRAM **LY G6SP**-CBEB-36-3B5A-140-R18-Z (Advanced Power TOPLED) | C2830610 | PLCC-6 | 140 mA | 4,5 cd | 590–594 nm | AEC-Q102 [48] |
| OSRAM LY G6SP.02-8D7E-36-G3R3-140-R18 | C17608532 | PLCC-6 | 140 mA | ~10 cd / 28,5 lm (variante 8D8E chez Farnell) | 590 nm | AEC-Q102 [48] |
| OSRAM **LY T67F**-U1AA-36-1-20-R18-Z (TOPLED) | C2830544 | PLCC-2 | 20 mA | 0,93 cd | 590–597 nm | TOPLED AEC-Q102 [50] |
| OSRAM LY T67K-J2L1 (sous les 10 mcd, voyant seulement) | C2830545 | PLCC-2 | 20 mA | 9,8 mcd | 590 | « side marker & turn indicator » [50] |
| OSRAM Synios P2720 **KY DMLS31.23** | non trouvé | 2720 | — | — | — | **discontinué** [51] |
| Lumileds LUXEON **FX2-L PC Amber** | non trouvé sur LCSC | céramique | ~1 A | 210–280 lm | PC-amber | AEC-Q102, prévu pour clignotants AV/AR [52]. Surdimensionné |
| Nichia **NCSA131D/F** (CSP ambre) | non trouvé | 1,8 × 1,45 | — | — | n.d. | AEC-Q102, « not for new design » [53] |
| Everlight 67-31EP3-UY0500H-…-AM | non trouvé | PLCC-3 | 50 mA (70 max) | 12 cd | 590–594 nm | AEC-Q**101**, usage intérieur [54] |

**Ordre de grandeur** : la catégorie 12 (arrière) demande au moins 50 cd dans l'axe [31]. Une LY E67F donne environ 2,5 cd à nu, donc il en faut ~20 à nu. Avec 10–12 LY G6SP (4,5–10 cd), on y arrive avec de la marge pour les pertes du diffuseur (Satinice DF : 17–79 % de pertes [35]). C'est une estimation : la distribution angulaire réglementaire n'est pas calculée.

### C.2 Drivers LED (12 V moto, linéaires)

| Réf. | LCSC | Canaux / courant | Remarque |
|---|---|---|---|
| TI **TPS92612-Q1** (QDBVRQ1) | C702355 | 1 × 150 mA, 4,5–40 V, SOT-23-5 | Le plus simple. Famille : 92611 = 300 mA (C702354), 92610 = 450 mA, 92613 = 600 mA [56] |
| TI **TPS92630-Q1** | C485540 | 3 × 150 mA, détection LED ouverte, en court-circuit ou une seule LED en court-circuit, repli thermique | Bien pour 3 segments [56] |
| TI **TPS929120-Q1** (A) | C2879336 (stock faible) | **12 canaux**, courant 8 bits + PWM 12 bits, bus FlexWire (UART) | Taillé pour les animations auto. ~5,6 $ [56] |
| TI TPS92830-Q1 | non trouvé sur LCSC | 3 canaux, MOSFET externes | Pour du fort courant, inutile ici [56] |
| Infineon **BCR401U / BCR402U** | C152631 / C80397 | 1 × 10–65 mA, 40 V, AEC-Q101 | Une pièce par segment, la PWM du MCU passe par le pied GND (transistor) [58] |
| Diodes **BCR421UW6Q** / BCR420UW6Q | C154739 / C531174 | 1 × jusqu'à 350 mA, 40 V, suffixe Q = auto | Équivalent Diodes [46] |
| onsemi **NSV45020AT1G** | C604352 | régulateur de courant 2 pattes 20 mA, 45 V, AEC-Q101 | Ultra simple. La version non-auto NSI45020AT1G (C128367) est très stockée [59] |
| Infineon TLD1314EL | C454922 (stock faible) | 3 × 120 mA, 40 V | LITIX Basic [46] |
| Diodes **AL5958Q** | C51892857 (stock 10) | matrice 48 canaux, **VOUT 5 V max** | Driver d'afficheur, inadapté en direct sur 12 V [57] |
| NXP | — | — | Je n'ai pas trouvé de driver linéaire NXP simple pertinent |

### C.3 MCU pour l'animation

| MCU | LCSC | Boîtier | Prix (1 pc) | Notes |
|---|---|---|---|---|
| **CH32V003J4M6** / F4P6 | C5346354 / C5187096 | SOP-8 / TSSOP-20 | ~0,23 / 0,29 $ | RISC-V 48 MHz, 16 Ko flash, 2 Ko RAM, -40/+85 °C, debug 1 fil WCH [60] |
| **PY32F002AL15S6TU** / AF15P6TU | C5292060 / C5292059 | SOP-8 / TSSOP-20 | ~0,20 / 0,21 $ | Cortex-M0+ 24 MHz, 20 Ko flash, 3 Ko RAM, 1,7–5,5 V, -40/+85 °C, SWD [61] |
| **ATtiny202-SSNR** | C2052951 | SOIC-8 | ~0,92 $ | variante -SSFR (C616039) en -40/+125 °C selon la nomenclature Microchip (à vérifier) |
| **ATtiny412-SSNR** | C1337190 | SOIC-8 | ~0,81 $ | 4 Ko, même famille tinyAVR-1 |
| **ATtiny1616-MNR** / **-MZ-VAO** | C507118 / C5227641 | QFN-20 | ~1,0 / 2,5 $ | VAO = version automobile qualifiée |

### C.4 Contraintes de conception à retenir

- Si l'électronique est alimentée par le fil de clignotant lui-même, chaque cycle redémarre de zéro. Le MCU doit être prêt en quelques ms et l'animation doit **finir en ≤ 200 ms** après le début de la phase ON [32].
- R148 sur le séquentiel [32] :
  - un seul signal, sans interruption ni oscillation verticale ;
  - chaque source reste allumée jusqu'à la fin de la phase ON ;
  - parties adjacentes à ≤ 50 mm ;
  - surface éclairante ≥ 1,7:1 en largeur/hauteur.
- Ces conditions sont écrites pour les catégories voitures 1/1a/1b/2a/2b. R53 a été amendé pour accepter des sources « séquentiellement activées » sur moto [33], et le Koso GW-02 séquentiel porte un numéro R50 [28]. **Je n'ai pas trouvé le paragraphe exact** qui l'autorise pour les catégories 11/12.
- Fréquence de clignotement réglementaire sur l'installation : 60–120 cycles/min [17].

---

## Sources

1. https://www.kellermann-online.com/media/ba/da/30/1605797021/KE_AttoDF_Produktu%CC%88bersicht_EN_180725.pdf
2. https://www.kellermann-online.com/en/atto-df/156.200
3. https://www.wwag.com/en/kellermann-atto-df-turn-signals-with-taillight-and-stoplight-function
4. https://www.kellermann-online.com/media/7a/23/37/1705913593/Installation_AttoDF.pdf
5. https://www.kellermann-online.com/en/rhombus-dark/148.100
6. https://www.arhcustom.com/product/kellermann-micro-rhombus-dark-led-turn-signal-fl-rr-in-black-finish-sold-singly-148-100
7. https://www.wwag.com/en/kellermann-micro-rhombus-dark-turn-signals
8. https://www.kellermann-online.com/en/micro-1000-df-dark/143.100
9. https://www.wwag.com/en/kellermann-micro-1000-dark-df-turn-signals-with-taillight-and-stoplight-function
10. https://www.motogadget.com/en/products/mo-blaze-pin
11. https://www.motogadget.com/en/products/mo-blaze-disc
12. https://www.motogadget.com/en/products/mo-blaze-cone
13. https://www.triumphrat.net/threads/motogadget-m-blaze-pin.840338/
14. https://britishcustoms.com/products/motogadget-mo-blaze-pin-led-turn-signal
15. https://highsider.de/en/products/highsider-proton-two-led-blinker
16. https://www.bikermart.co.uk/Highsider-PROTON-Two-LED-Indicator-Stop-Tail-Light-Combined-Pair-E~Marked
17. https://www.polo-motorrad.com/highsider-led-indicator-pair-proton-two-m8-%C3%B812mm-black--tinted-glass-black-5734961020001260.html
18. https://www.ks-parts.de/Highsider-Proton-Two-LED-Blinker-204-540/204-540 · https://www.motorradland.net/highsider---proton-two-led-
19. https://www.polo-motorrad.com/highsider-led-alu-backlight%2Findicator-pair-apollo-classic-black-black-5710961029001470.html · https://cafe4racer.eu/en/3in1-rear-light/683-highsider-led-indicator-front-position-light-apollo-classic-chrome-4054783225200.html
20. https://www.louis.de/artikel/akron-x-led-blinker-e-geprueft-paar-in-schwarz-oder-rot/10049790
21. https://www.highsider-germany.de/en/product/204-033-led-indicator-conero-542225/ · https://www.webike.sg/ms/products/25053281.html · https://www.polo-motorrad.com/highsider-led-alu-backlight%2Findicator-pair-m8-conero-black-black-5710771029001440.html
22. https://www.highsider-germany.de/en/product/204-02-led-turn-signal-falcon-543709/ · https://cafe4racer.eu/en/universal-indicators-for-motorcycles/1014-highsider-led-indicator-falcon-4054783181964.html
23. https://www.rizoma.com/en/negozio/turn-signals/TS110/corsa-ts110/
24. https://www.rizoma.com/en/negozio/turn-signals/FR130/vision/ · [24b] https://www.advrider.com/new-rizoma-vision-sequential-turn-signals-add-safety/
25. https://www.revzilla.com/motorcycle/rizoma-veloce-l-turn-signal-mirror
27. https://denalielectronics.com/collections/led-turn-signals/products/t3-modular-switchback-signal-pods-front · https://denalielectronics.com/products/t3-switchback-m8-turn-signals-front · [27c] https://www.accessoryinternational.com/product/denali-dnl-t3-10000-t3-m8-led-turn-signals-front.html
28. https://kosoeurope.com/en/collections/led-turn-signals-1 · https://b2b.kosoeurope.com/en/products/lighting/led-turn-signals/led-turn-signals/2041/gw-02-indicator-e-mark-approved · https://kosoeurope.com/en/products/gw-01-lauflicht-blinker-e-gepruft
29. https://www.kedo.com/daytona-led-indicator-d-light-chrome-plated-metal-housing-approx-70x20x15mm-smoke-glass-e-approved-m8-thread-1-pair.html · [29b] https://www.officine08.com/p76233_led-winkers-sequence-light-daytona-d-light-ray-black-matt-pair.html
30. https://www.kellermann-online.com/en/lights/product-series/bullet-1000/
31. https://unece.org/sites/default/files/2023-09/R050r4e%20.pdf
32. https://unece.org/sites/default/files/2021-05/R148e.pdf · https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=OJ%3AL%3A2021%3A347%3AFULL
33. https://unece.org/fileadmin/DAM/trans/main/wp29/wp29regs/2018/R053r4e.pdf · https://globalautoregs.com/modifications?rule_id=64
34. https://www.polyvantis.com/files/plexiglas-content/pdf/technische-informationen/212-15-EN-PLEXIGLAS-LED-edge-lighting.pdf
35. https://www.plexiglas.de/files/plexiglas-content/pdf/technische-informationen/211-11-EN-PLEXIGLAS-Satinice.pdf
36. https://www.plexiglas-polymers.com/en/plexiglas-softlight
37. https://solutions.covestro.com/-/media/covestro/solution-center/brochures/pdf/led_lighting_portfolio-2024.pdf · https://www.covestro.com/press/higher-transmission-and-luminous-efficacy/ · https://www.professionalplastics.com/professionalplastics/content/downloads/MakrolonLD_Data.pdf
38. https://luminitco.com/resources/faqs-for-light-shaping-diffusers/
39. https://www.custom-display.com/acrylic-light-diffusing-sheet-guide-for-led-displays-custom-display/
40. https://hexatrontech.com/information-hub/edge-lit-vs-direct-lit-led-panels/
41. https://www.instructables.com/Diffusing-LEDs-Right/
42. https://www.ledil.com/wp-content/uploads/2021/09/Datasheet-Dow-MS-1002.pdf · https://www.dow.com/documents/11/11-3915-01-moldable-optical-silicones-presentation.pdf
43. https://jlc3dp.com/help/article/photosensitive-8001-resin · https://x.com/JLC3DP/status/1986614582752723143 · https://jlc3dp.com/blog/clear-3d-printing-guide
44. https://facfox.com/docs/kb/post-processing-for-sla-printed-parts
45. https://jlccnc.com/blog/acrylic-and-pmma-cnc-machining · https://jlccnc.com/capabilities/cnc-machining-service · https://jlccnc.com/help/article/PMMA-(Acrylic)-CNC-Machining
46. https://jlcsearch.tscircuit.com/components/list.json?search=LY%20E67F (même URL avec chaque référence)
47. https://ams-osram.com/products/leds/color-leds/osram-power-topled-ly-e6sf-01
48. https://uk.farnell.com/ams-osram-group/ly-g6sp-02-8d8e-36-g3r3-140-r18/led-hb-aec-q102-yellow-10cd-590nm/dp/3889186
49. https://www.mouser.com/en/new/ams-osram/ams-osram-power-topled-01-leds/
50. https://ams-osram.com/products/leds/color-leds/osram-topled-ly-t67k · https://ams-osram.com/products/leds/color-leds/osram-topled-ly-t67f-01
51. https://look.ams-osram.com/m/48bb04874a16904d/original/KY-DMLS31-23.pdf
52. https://lumileds.com/wp-content/uploads/DS327-LUXEON-FX2-L-Plus-PC-Amber-datasheet.pdf
53. https://led-ld.nichia.co.jp/en/product/led_product_data.html?type=NCSA131D&kbn=0
54. https://everlightamericas.com/automotive-leds/2848/67-31ep3-uy0500h-8294dbfb1727-bt-am.html
55. http://www.aecouncil.com/Documents/AEC-Q102_Rev_A.pdf · https://cosolvic.com/blog/aec-q100-q101-q102-q104-q200-automotive-qualification-comparison/
56. https://www.ti.com/product/TPS92612-Q1 · https://www.ti.com/product/TPS92630-Q1 · https://www.ti.com/product/TPS92830-Q1 · https://www.ti.com/product/TPS929120-Q1
57. https://www.diodes.com/part/view/AL5958Q
58. https://www.infineon.com/part/BCR402U · https://www.infineon.com/assets/row/public/documents/24/49/infineon-bcr401u-datasheet-en.pdf
59. https://www.digikey.com/en/products/detail/on-semiconductor/NSV45020AT1G/5258029
60. https://www.wch-ic.com/products/CH32V003.html
61. https://www.puyasemi.com/download_path/%E6%95%B0%E6%8D%AE%E6%89%8B%E5%86%8C/MCU%20%E5%BE%AE%E5%A4%84%E7%90%86%E5%99%A8/PY32F002A_Datasheet_V0.2.pdf

Images (`img/`) : 13 produits téléchargés. Highsider Akron-X et CONERO, Koso et Daytona D-Light Ray n'ont pas été récupérés (403 ou page introuvable). `daytona-d-light.jpg` n'est qu'une vignette de 265 px.
