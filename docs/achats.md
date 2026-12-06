<!-- capsule-fine:entete -->
<a href="../README.md"><picture><source media="(prefers-color-scheme: dark)" srcset="brand/logo/logo-sombre.svg"><img src="brand/logo/logo-clair.svg" alt="Capsule Fine" height="40"></picture></a>

# Achats, coût et délais · 4 clignotants « Capsule Fine » v3 · estimation du 2026-12-05

Rien n'est commandé. Prix TTC indicatifs (paniers JLC à confirmer, frais de port, TVA import ~20 %).

## 1. JLCPCB (Chine) — 2 commandes d'assemblage (la seule différence : LED blanches devant, rouges derrière)
| Quoi | Fichiers | Qté | Prix estimé |
|---|---|---|---|
| Carte 4 couches 51,5 × 8,4 × 1,0 mm, vernis blanc | hardware/pcb/fab/avant\|arriere/*-gerbers.zip | 5 + 5 | ~2 × 12 € |
| Assemblage 2 faces, cartes AVANT | hardware/pcb/fab/avant/ (bom + pos) | 3 (2 + 1 de secours) | ~55-75 € |
| Assemblage 2 faces, cartes ARRIÈRE | hardware/pcb/fab/arriere/ (bom + pos) | 3 | ~55-75 € |
| Port DHL + TVA | | | ~30-40 € |
| **Sous-total cartes** | | | **~165-215 €** · 2-3 semaines |
| *Variante conseillée : une seule commande* | hardware/pcb/fab/combine/ (avant + arrière sur le même panneau) | 3 panneaux | *~40-60 € de moins (estimation, à confirmer au devis)* |

⚠️ Stock à réserver au moment de commander : LED blanche KW DMLQ31.SG (C2842552, **16 en stock** : 12 pour 2 cartes avant, 18 avec une de secours), LED rouge KR DMLS31.23 **lot -5L7L** (C50094142, 73 en stock, lot obligatoire), pilote STP16CP05XTTR (C2969824). Si la blanche manque : Mouser (même référence OSRAM), envoi chez JLC en « pièces fournies ».

## 2. Mécanique
| Quoi | Où | Prix estimé |
|---|---|---|
| Prototype : corps + capot en **nylon fritté MJF (PA12) noir** : solide, tient > 90 °C ; peignes en résine blanche | JLC3DP | ~30-45 € |
| Prototype : lentilles en résine claire 8001 (avant ×2, arrière ×2, +2 de secours), à polir | JLC3DP | ~15-25 € |
| Série : corps + capot alu 6061 usinés, anodisés noir mat (dur, type III) | JLCCNC | ~25-40 € la pièce → ~200-300 € les 8 |
| Série : lentilles PMMA usinées + polies | JLCCNC ou atelier local (pièce petite, peut être refusée) | ~15-30 € la pièce |

## 3. En France
| Quoi | Prix |
|---|---|
| Relais clignotant compatible LED (MT-07 2014-2020 : 2 broches) | ~15-25 € |
| 2 paires de câbles adaptateurs (HS-Motoparts 284073 / Kedo 40174) + prise position (dérivation sans coupe) | ~30-45 € |
| Platines de fixation avant **alu ≥ 4 mm** (pas imprimées : résonance) | ~20-35 € |
| Tige M8 × 1,25 inox **A2-70** (à percer Ø 4), écrous et **rondelles rigides noires** | ~15 € |
| Époxy structurale (3M DP490 ou Loctite EA 9497) + silicone Dow 7091 + Loctite 638 et activateur + gel thermique | ~60-80 € |

## 4. Outils (si vous n'avez rien)
Adaptateur USB-série + résistance 470 Ω (~8 €), fer à souder (~30 €), alimentation réglable 0-30 V (~35 €), multimètre avec thermocouple (~20 €).

## Total
- **Prototype complet : ~350-490 €** pour 4 clignotants, **hors outils** (~95 € de plus si vous n'avez rien).
- **Version alu « premium » : +200-300 €.**
- Pour comparer : Rizoma Vision ~185 € la paire (homologué, mais points de LED visibles).
