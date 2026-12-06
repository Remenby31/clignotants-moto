<!-- capsule-fine:entete -->
<a href="../../README.md"><picture><source media="(prefers-color-scheme: dark)" srcset="../../docs/brand/logo/logo-sombre.svg"><img src="../../docs/brand/logo/logo-clair.svg" alt="Capsule Fine" height="40"></picture></a>

# Électrique v3 · LED SYNIOS P2720, R3 221 Ω, VLED 6,8 V (2026-12-05)

**TL;DR.** ❌ **6,8 V ne suffit pas** : une paire KY DMLQ31.FY monte à 7,0 V à −30 °C (groupe 8G) ; au pire 50 % des segments sortent de régulation à 25 °C, et cette LED à phosphore n'éclaire pas plus à froid (flux ×1,03 à −40 °C). ✅ **R1 = 100 kΩ (C25741, basic, même pièce que R4)** : VLED 8,04 / 8,42 / 8,78 V (min / nom / max), marge sur le coude ≥ +0,16 V de −30 à +100 °C (blanc ≥ +0,24 V, rouge ≥ 3,5 V). ⚠️ Prix : pilote jusqu'à 2,2 W en éclat (PWM 100 %) et 1,4 W en continu en position rouge ; abaisseur 613 mA au pire (558 typ.) pour 600 mA, comme avant. Courant LED : 20 V/221 Ω = **90,5 mA nominal** (82-99,5), pas 85 mA.

Script `pire_cas_v3.py` (Monte-Carlo 200 000 tirages par R1) → `out/pire_cas_v3_table.txt`, `fig/v3_marge.png`.
**Lu [calc]** : KY v1.12, courbe IF(VF) 2,92 V @300 mA → 2,765 V @85 mA (−0,155 V), donc groupes 8E-8G = 2,60-3,35 V à 85 mA ; ΔVF(Tj) +0,13 V à −30 °C, −0,125 V à 100 °C. KR DMLS31.23 : 2,15-2,75 V @700 mA → ~1,53-2,13 V @85 mA.
**Estimé [est]** : KW DMLQ31.SG = même puce bleue que KY (−0,19 V de 350 à 85 mA, même ΔVF(T)) ; coude STP16CP05 0,745 V typ. @85 mA (tableau 10) ×0,9-1,25, +17 % à chaud ; Tj LED = carte + 5 K ; VLED ±0,5 %.

**1. Marge au pire, paire ambre** (VO min / marge min sur le coude, en V)

| R1 | VLED min-max | −30 °C | 25 °C | 100 °C |
|---|---|---|---|---|
| 78,7 k (actuel) | 6,49-7,09 | −0,42 / −1,43 ❌ | −0,18 / −1,18 ❌ | 0,06 / −1,07 ❌ |
| 97,6 k (C5126124) | 7,87-8,60 | 0,96 / −0,04 ⚠️ | 1,21 / +0,21 | 1,44 / +0,32 |
| **100 k (C25741)** | **8,04-8,78** | **1,14 / +0,16 ✅** | 1,39 / +0,39 | 1,64 / +0,51 |

Commander seulement les groupes 8E-8F ferait gagner 0,5 V, mais C17591985 est livrée en 8E-8G.

**2. Dissipation, R1 100 k, PWM appliqué** (max / médiane)
- Pilote : éclat avant 82 % **1,80 / 1,21 W** ; éclat arrière 96 % **2,11 / 1,42 W** (pendant 50 % du temps) ; position blanche 87-100 % 1,12 W max ; **position rouge 82 % : 1,42 W en continu**.
- Les paires rouges ne prennent que ~3,7 V sur 8,4 V. Option : 22 Ω 0805 en série par paire rouge (carte arrière) : −0,55 W dans le pilote, marge +0,3 V à −30 °C.
- LMR16006 : 0,35-0,41 W en éclat sous 14,4 V (0,32 W à 6,8 V), 0,15 W en position. Entrée carte : 5,4 W crête en éclat (0,375 A sous 14,4 V), 2,7 W en position.

**3. Abaisseur** : éclat 6 × 99,5 + 15 = **613 mA max**, 558 typ. (+2 % sur 0,6 A ; limite typ. 1,2 A) ; position 314 mA. ⚠️ acceptable.

**4. Ce qui change par rapport au rapport v1.**
- ✅ Déjà dans `parts.py` : D1/D4 en 1N4007W (fuite du fil en l'air réglée), R6 10 kΩ, TVS SMF4L33CA 400 W (impulsion 1 −100 V ≈ ×1,8 à 85 °C [est]), R3 221 Ω.
- ❌ Encore ouvert : **SHDN (broche 4) toujours reliée directement à VIN** ; mettre 100 kΩ en série.
- ⚠️ Nouveau : avec 8,4 V, l'abaisseur décroche sous ~9,8 V sur le fil (contre ~7,5 V) : ambre un peu moins fort entre 9,4 et 9,8 V.
- Inchangé : toutes les impulsions (VIN ≤ 55 V), MCP1703 (8,8 V max pour 16 V, 77 mW), C4/C5 25 V, la 1 kΩ dans le câble à décider après mesure sur la moto.
