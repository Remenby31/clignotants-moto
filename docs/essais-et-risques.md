<!-- capsule-fine:entete -->
<a href="../README.md"><picture><source media="(prefers-color-scheme: dark)" srcset="brand/logo/logo-sombre.svg"><img src="brand/logo/logo-clair.svg" alt="Capsule Fine" height="40"></picture></a>

# Points d'attention et essais · clignotants Capsule Fine (2026-12-05)

Classés du plus risqué au moins risqué. « Fait » = déjà traité dans la conception ; « Essai » = à vérifier sur le prototype.

| # | Sujet | Le risque | Fait | Essai sur prototype |
|---|---|---|---|---|
| 1 | **Luminosité vs fumé** | Ambre avant < 90 cd → peu visible de jour, non conforme | LED PC-ambre P2720 + lentille à micro-optiques : grille R148 passée en simulation (×1,2 au pire cas, à chaud) ; fumé limité à T ≥ 0,70-0,81 | Luxmètre à 1 m dans l'axe (lux = cd), puis à 20° intérieur / 80° extérieur ; teinter la lentille couche par couche |
| 2 | **Chaleur** | ~2,9 W par éclat + ~2 W en continu en position ; warnings au soleil → pièce la plus chaude 108 °C (limite 125) en simulation | Cuivre à nu sous les rails, gel, baisse auto dès 85 °C | Thermocouple sur le dessus à X ≈ 48 : 73 °C à 10 min attendus (simulations/thermique/rapport_v3.md) |
| 3 | **Eau et buée** | Pluie, **nettoyeur haute pression**, condensation dedans (buée sous la lentille) | Capot à l'époxy, lentille au silicone (jeu 0,25 mm), étanche sans évent, montage au sec | Test d'étanchéité dans l'eau à 60 °C pour chaque lampe ; frigo → pièce chaude (buée) ; secours : évent Gore |
| 4 | **Électricité de la moto** | Pics de tension, inversion, relais LED qui s'alimente à travers la lampe (lueur au repos), parasites radio | Écrêteurs 33 V, diodes 100 V, abaisseur 60 V, mesure d'entrée | Alim labo 9-16 V ; essai avec le **vrai relais** ; écouter la radio/intercom près des clignotants |
| 5 | **Vibrations** | Bicylindre qui vibre : soudures des fils qui cassent, tige qui se dévisse, résonance de la tige | Tige collée (Loctite), carte plaquée par le capot | Fils bloqués à la colle souple ; contrôle après 100 km et 500 km ; serrage 4 N·m maxi |
| 6 | **Couleurs** | PC-ambre proche du bord « blanc » du gabarit ; blanc avant visible de derrière ; rouge arrière trop fort (max 17 cd) | Bout du dôme masqué ; rouge 82 % avec le lot -5L7L (4,4-15 cd en simulation) | Contrôler la teinte de la bobine livrée ; luxmètre sur le rouge ; regarder l'avant depuis l'arrière |
| 7 | **Soleil et UV** | Lentille en résine qui jaunit en quelques mois ; « effet fantôme » (le soleil fait croire qu'il est allumé) | Résine = prototype seulement ; fumé = moins de fantôme | Série : lentille en **PMMA** (stable aux UV) ; photo en plein soleil allumé / éteint |
| 8 | **Aspect « perles »** | 12 perles (±15 % en simulation) : plus marquées si la lentille est mal polie | Lentilles par LED à 5,7 mm, peigne + nervure blancs | Photo de près allumé ; vidéo au ralenti (240 i/s) du balayage |
| 9 | **Polarité et rotation des LED** | LED rouge à polarité inversée ; LED tournée par JLC | Carte arrière dédiée avec empreinte inversée (fait) | Aperçu JLC avant de payer : la petite pastille de chaque LED doit être côté bord y = 100 |
| 9b | **Fabrication** | Composant posé à l'envers chez JLC (rotation), lots de LED de teintes différentes entre les 4 clignotants | Références vérifiées, DRC/ERC à 0 | Contrôler l'aperçu 3D JLC avant de payer ; commander toutes les LED d'un seul lot |
| 10 | **Branchement position** | Trouver un fil +12 V « position » propre sur la MT-07 2018 sans abîmer le faisceau | — | Repérer le fil de veilleuse / feu arrière au schéma Yamaha ; prise en dérivation sans coupe (câble adaptateur) |
| 11 | **Loi, CT, assurance** | Pas de marquage E : amende, contre-visite CT possible, indemnité réduite si accident | Expliqué (docs/recherche/legal.md) | Garder les clignotants d'origine pour le CT / la revente ; déclarer à l'assureur si usage route |

## Le banc d'essai minimal (≈ 60 € si vous n'avez rien)
Alimentation de labo réglable 0-30 V (~35 €), multimètre avec thermocouple (~20 €), appli luxmètre, ralenti du téléphone,
un bac d'eau, et le relais LED de la moto.
