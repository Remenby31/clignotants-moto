<!-- capsule-fine:entete -->
<a href="../../README.md"><picture><source media="(prefers-color-scheme: dark)" srcset="../../docs/brand/logo/logo-sombre.svg"><img src="../../docs/brand/logo/logo-clair.svg" alt="Capsule Fine" height="40"></picture></a>

# Re-vérification thermique v3 (P2720, VLED 6,8 V, 85 mA, améliorations appliquées) · 2026-12-05
## TL;DR
1. ✅ **Toutes les limites sont tenues, avec ou sans baisse du firmware.** Le composant le plus chaud est maintenant l'**abaisseur : 103-108 °C** (limite 125). Il passe devant le pilote (98-104 °C, limite 150) et les LED (96-99 °C, limite 125).
2. ✅ **Essai R148 (30 min, 23 °C)** : Tj ambre max **77 °C (moyenne 75)**, donc **sous les 85 °C** supposés par l'optique. La marge ×1,2 du bin faible à chaud est conservée (+2 % de flux par rapport à 85 °C). La baisse ne se déclenche pas : l'ATtiny lit 71 °C pour un seuil à 85.
3. ⚠️ **Cas b (warnings au soleil)** : avec la baisse 85 → 105, le PWM finit à **86 % à l'avant** et **79 % à l'arrière**. Il reste **71 % / 65 %** de la lumière ambre à froid au même PWM. Ici Tj ≈ 93-99 °C, au-dessus des 85 °C de l'optique, mais ce n'est pas une condition d'homologation.
4. ⚠️ **Position 1 h au soleil** : LED 97 °C ; la baisse ramène le PWM à 83 % de la consigne (−17 %). Le bilan électrique donne **1,94 W à l'avant et 1,83 W à l'arrière**, plus que les 1,4-1,5 W annoncés : 1,4-1,5 W, c'est la puissance des LED seules, et le pilote, l'abaisseur et les diodes ajoutent ≈ 0,6 W.
## Hypothèses nouvelles
- Données du coordinateur : 12 PC-ambre en 6 sorties de 2 LED en série, 85 mA, VLED 6,8 V ; position en 3 paires série.
- Estimations **[E]** :
  - VF ambre 2,85 V ;
  - VF blanc 2,95 V, rouge 2,15 V ;
  - rendement lumineux PC-ambre 25 %, blanc 35 %, rouge 25 % ;
  - **RthJS des P2720 : 10 K/W**. Passer à 25 K/W ne change le cas b que de +1 à 2 K : la chaleur par LED est faible, ≈ 0,15 W ;
  - **baisse de flux PC-ambre : −0,25 %/K** par rapport à 25 °C, à confirmer sur la courbe OSRAM.
- Interface carte → alu : 2,1 K/W (variante R6 de `coupe2d.py`). Capot en époxy équivalent à 7091 sur 0,03 mm. Baisse du firmware de 85 à 105 °C.
## Bilan (W, chaleur restée dans la lampe)
| | Éclat (on) | Moyenne clignotant | Position |
|---|---|---|---|
| Avant | 3,28 (LED 1,79, pilote 0,48, abaisseur + diodes + self 0,67) | 1,68 | 1,71 (pilote 0,22) |
| Arrière (ambre 96 %) | 3,83 | 1,96 | 1,72 (pilote 0,55 : chute 2,5 V sur les paires rouges) |
## Résultats (modèle C, différences finies ; modèle A à ±3 K entre parenthèses)
| Cas | LED max (moy.) | Pilote | Abaisseur | ATtiny | Boîtier / lentille | PWM fin (× consigne) | Lumière restante* |
|---|---|---|---|---|---|---|---|
| (b) avant, avec baisse | 96 (93) (A 95) | 98 | 103 | 91 | 89 / 89 | 86 % | 71 % |
| (b) avant, **sans** baisse | 99 (96) (A 98) | 102 | 108 | 93 | 92 / 91 | 100 % | 82 % |
| (b) arrière, avec baisse | 99 (96) (A 97) | 101 | 107 | 93 | 92 / 91 | 79 % | 65 % |
| (c) avant, position 1 h | 97 | 97 | 101 | 92 | 90 / 90 | 83 % | ≈ 68 % (blanc, ordre de grandeur) |
| (c) arrière, position 1 h | 97 | 104 | 100 | 92 | 91 / 90 | 82 % | ≈ 67 % |
| **(e) R148 30 min, avant** | **77 (75)** (A 76) | 80 | 86 | 71 | 69 / 69 | 100 % | **88 %** |
\* Lumière restante = PWM de fin × (1 − 0,25 %/K × (Tj − 25)), rapportée à la sortie à froid au même PWM nominal (82 % à l'avant).
## Marges et remarques
- **Marges :**
  - LED : ≥ 26 K ;
  - pilote : ≥ 46 K ;
  - **abaisseur : ≥ 17 K**, la plus petite. Son RθJB de 25 K/W est estimé : le mesurer au thermocouple sur U1 ;
  - ATtiny : ≥ 32 K ;
  - colle et époxy : ≥ 58 K (boîtier au plus 92 °C).
- **Lentille : 89-91 °C en cas b et c**. C'est encore au bord du PMMA standard (HDT ≈ 90-100 °C) : la recommandation PMMA haute température ou PC UV reste valable.
- **Réserve de seuil à l'essai R148** : 14 K avant 85 °C à l'ATtiny, ce qui couvre l'erreur du capteur interne (±10 °C au pire).
- **À mesurer sur prototype** : boîtier à X 48 (prévu ≈ 69 °C à 30 min pour l'essai R148, avant), U1 et U4 (thermocouple passé par la tige), lecture de l'ATtiny par UPDI. Calcul : `v3.py front|rear` (modèles A et C réutilisés), figures `out/v3_carte_b_*.png`.
