<!-- capsule-fine:entete -->
<a href="../README.md"><picture><source media="(prefers-color-scheme: dark)" srcset="../docs/brand/logo/logo-sombre.svg"><img src="../docs/brand/logo/logo-clair.svg" alt="Capsule Fine" height="40"></picture></a>

# Programmer une carte (une fois par carte, ~1 min)

Matériel : un adaptateur USB-série en **logique 3,3 V** (CH340 ou CP2102, ~5 €) et une résistance de 470 Ω.

Câblage « SerialUPDI » : TX de l'adaptateur → résistance 470 Ω → pastille **UPDI** (TP1) ; RX de l'adaptateur → directement sur **UPDI** ;
GND → pastille **GND** (TP3) ; 3,3 V de l'adaptateur → pastille **3V3** (TP2).

```
cd firmware
pio run -e avant -t fuses --upload-port /dev/cu.usbserial-XXXX           # (arriere pour une carte arrière)   # démarrage rapide (1 ms) + brown-out : une fois PAR CARTE (avant et arrière)
pio run -e avant -t upload --upload-port /dev/cu.usbserial-XXXX           # carte AVANT (blanc)
pio run -e arriere -t upload --upload-port /dev/cu.usbserial-XXXX   # carte ARRIÈRE (rouge)
```
Test : 12 V sur la pastille « position » → blanc (ou rouge) fixe. 12 V sur « clignotant » → les 6 segments ambre balayent ; le blanc revient 1 s après le dernier éclat.
