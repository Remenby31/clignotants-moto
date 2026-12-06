<!-- capsule-fine:entete -->
<a href="../README.md"><picture><source media="(prefers-color-scheme: dark)" srcset="../docs/brand/logo/logo-sombre.svg"><img src="../docs/brand/logo/logo-clair.svg" alt="Capsule Fine" height="40"></picture></a>

# Contrat PCB ↔ boîtier · v3 « Capsule Fine » (2026-12-05)

Repère lampe : X le long (0 = face de la bague côté moto, +X vers l'extérieur), Y vers l'avant (face éclairée), Z haut. mm.
Plan de référence : design/plan_fine.py (cotes) → design/plan-fine.html.

## Extérieur
- Corps : gélule de section constante 13 (Y) × 11 (Z), rayon unique R 5,5 (méplats de 2 mm dessus/dessous), longueur 60 de x = 0
  au bout du dôme (dôme R 5,5 centré x = 54,5). Alu 6061 anodisé noir mat (microbillé).
- Bague : x −3 → 0, même section que le corps, noire, séparée du corps par une rainure nette.
- Tige M8 × 1,25 creuse (alésage Ø 4, 3 fils), noire, sort dans l'axe côté x < −3. Rondelle caoutchouc noire.
- Lentille : bande |Z| ≤ 2,2 sur la face avant, de x = 4 (bout intérieur arrondi R 2,2) jusqu'au dôme qu'elle contourne
  (moitié avant seulement : Y > 0, le blanc avant ne doit pas se voir de derrière). Fumée brillante.
- Joint du capot arrière : sur la ligne de tangence méplat / arrondi arrière (Y = −1), sur toute la longueur.
- Paroi ≥ 1,2.

## Carte
- PCB 51,5 (X) × 8,4 (Z) × 1,0 (Y), 4 couches. Bord côté moto à x = 3,0, bord extérieur à x = 54,5. Centré en Z (−4,2 → +4,2).
- Face LED (avant) à Y = 0 ; composants arrière jusqu'à Y = −3,2 (2,2 mm au-dessus de la face arrière).
- Correspondance KiCad : x_KiCad = 100 + (X − 3) ; y_KiCad = 100 + (4,2 + Z) (y KiCad vers le bas = Z vers le haut, face LED = F.Cu).
- LED ambre : 12 × OSRAM SYNIOS P2720 KY DMLQ31.FY (2,0 X × 2,75 Z × 0,6), centres X = 5,0 + 4,3·i (i = 0..11), Z = +1,5.
- LED position : 6 × SYNIOS P2720 (blanc KW DMLQ31.SG avant / rouge KR DMLS31.23 arrière, polarité inversée → carte arrière dédiée), non tournées, centres X = 5,0 + (2k + 0,5)·4,3 (k = 0..5), Z = −2,5.
- Face avant, entre les rangées (Z ≈ −0,5) : 3 résistances 0603 (R7-R9) à X 7,15 / 24,35 / 41,55, hauteur 0,5 → encoches du peigne jusqu'à Y 0,65.
- Segments : 6 cases de 2 LED ambre + 1 LED position ; cloisons du peigne entre cases à X = 5,0 + (2k − 0,5)·4,3 (k = 1..5).
- Fils : 3 pastilles face arrière à X ≈ 4-8 : +12 V clignotant, +12 V position, masse.
- Optique : face LED → surface extérieure de la lentille ≥ 4,3 mm (pas des LED).
- Chaleur : ~2,9 W pendant l'éclat, ~2 W en continu en position → cuivre à nu sous les rails (|Z| 3,85-4,2), gel 0,1 mm aux bords, pâte sur la marche avant.
- Carte livrée en panneau : attaches uniquement sur les petits côtés (x = 3 et 54,5) ; ébavurer avant montage.
