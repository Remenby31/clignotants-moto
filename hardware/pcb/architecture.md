<!-- capsule-fine:entete -->
<a href="../../README.md"><picture><source media="(prefers-color-scheme: dark)" srcset="../../docs/brand/logo/logo-sombre.svg"><img src="../../docs/brand/logo/logo-clair.svg" alt="Capsule Fine" height="40"></picture></a>

# Architecture électronique · v3.3

**Référence copiée :** TI [TIDA-01007](https://www.ti.com/tool/TIDA-01007) « EMC Compatible Automotive LED Rear Lamp
With Sequential-Turn Animation ». On reprend son principe de bout en bout : la lampe est alimentée directement par le fil
du clignotant, la séquence repart à chaque éclat du relais, et chaque segment est piloté à courant constant.

**Fait maison :**
- un abaisseur 8,4 V (LMR16006Y) avant les LED, parce qu'avec ~3 W de LED dans 52 mm le pilotage linéaire depuis 14 V chaufferait trop ;
- un ATtiny402 à la place du 555 + registre à décalage, parce qu'il gère aussi le feu de position, la mesure de l'entrée
  et la baisse de puissance à chaud dans une puce SOIC-8.

## Chaîne

```
fil clignotant (+12 V pulsé) ─┬─ SMF4L33CA (TVS 400 W) ─ GND
                              ├─ 10 kΩ ─ GND                    (vide le fil quand le relais est ouvert)
                              ├─ 100k / 22k → ATtiny PA7        (détecte l'éclat et sa fin)
                              └─ 1N4007W ─┐
fil position  (+12 V fixe)  ─┬─ SMF4L33CA │
                             └─ 1N4007W ──┴─ VIN ─ LMR16006Y (60 V, 2,1 MHz) → VLED 8,4 V
                                                                                 ├─ MCP1703 → 3,3 V → ATtiny402
                                                                                 ├─ 6 segments × 2 LED PC-ambre → STP16CP05 OUT0/12/2-5
                                                                                 └─ 3 paires LED position + 10 Ω → STP16CP05 OUT6-8
```

L'ATtiny402 pousse 16 bits dans le STP16CP05 et module sa broche /OE en PWM à ~19,5 kHz : c'est elle qui règle
l'intensité de chaque mode (ambre, position) et la baisse à chaud.

## Chiffres clés

| Paramètre | Valeur |
|---|---|
| Carte | 4 couches, 51,5 × 8,4 × 1,0 mm, plans GND (In1) et VLED (In2), cuivre nu sous les rails du capot |
| LED ambre | 12 × OSRAM SYNIOS P2720 KY DMLQ31.FY (PC-ambre), 6 segments de 2 en série |
| LED position | 6 × SYNIOS P2720 : blanc KW DMLQ31.SG (avant) ou rouge KR DMLS31.23 lot -5L7L (arrière), 3 paires en série |
| Courant | 90,5 mA nominal par sortie (R3 = 221 Ω ; 82 à 99,5 mA au pire) |
| VLED | 8,04 / 8,42 / 8,78 V (min / nom / max), R1 = 100 kΩ |
| Balayage | 6 segments, 24 ms entre segments → plein en 120 ms (< 200 ms, R148 §5.6.5), de l'intérieur vers l'extérieur |
| Intensité (PWM) | avant : ambre 82 %, blanc 100 % · arrière : ambre 96 %, rouge 82 % |
| Protection thermique | capteur interne de l'ATtiny : intensité réduite linéairement de 100 % à 85 °C jusqu'à 50 % à 105 °C |
| Tension | 7 à 16 V utile, TVS 33 V, abaisseur 60 V, diodes 1 000 V, inversion de polarité −14 V |
| Démarrage | fusible SUT = 1 ms (sinon 64 ms), à écrire une fois par puce (`pio run -t fuses`) |

## Variantes avant et arrière

Les deux cartes ont le même schéma et le même programme. Une seule chose change : la LED rouge KR DMLS31.23 a sa
cathode sur la **petite** pastille, à l'inverse de la blanche et de l'ambre. La carte arrière utilise donc l'empreinte
`clignotant:LED_OSRAM_Synios_P2720_KR` (projet `arriere/`). La variable `VARIANT=avant|arriere` choisit la variante dans
tous les scripts.

## Points à vérifier sur le prototype

- Relais 2 broches : pendant le « off », certains relais s'alimentent à travers la lampe. La résistance de 10 kΩ (R6) doit
  suffire ; sinon, ajouter 1 kΩ / 1 W entre le fil et la masse **dans le câble adaptateur**.
- Intensité avant : viser ≥ 90 cd à 1 m au luxmètre (lux = cd).
- Chauffe : thermocouple sur le corps, 10 min de warnings à l'arrêt (73 °C attendus).
