// Tests du programme sur l'ordinateur (scénarios moto). Compile main.cpp tel quel avec le faux Arduino.
#include "Arduino.h"
#include <cstdio>
#include <vector>
#include <string>
TCB_t TCB0; SIGROW_t SIGROW;
namespace sim {
  double t_us = 0; std::function<double(double)> vin_turn; double tempC = 25; int ref = 0;
  uint16_t shift = 0, latch = 0; int oe = 1; uint8_t sdi = 0, clk = 0, le = 0;
  void edge(uint8_t p, uint8_t v) {
    if (p == PIN_PA1) sdi = v;
    if (p == PIN_PA2) { if (v && !clk) shift = (uint16_t)((shift << 1) | sdi); clk = v; }
    if (p == PIN_PA3) { if (v && !le) latch = shift; le = v; }
    if (p == PIN_PA6) oe = v;
  }
}
#include "../src/main.cpp"

using namespace sim;
// Intensité effective (0..1) : /OE bas en continu, ou PWM TCB0
static double enable() {
  if (TCB0.CTRLB & TCB_CCMPEN_bm) return (255 - TCB0.CCMPH) / 255.0;
  return oe ? 0.0 : 1.0;
}
static int amberCount() { int n = 0; for (int k = 0; k < 6; ++k) if (latch & (1 << SEG_OUT[k])) n++; return enable() > 0 ? n : 0; }
static bool amberPrefix() { bool off = false; for (int k = 0; k < 6; ++k) { bool on = latch & (1 << SEG_OUT[k]); if (on && off) return false; if (!on) off = true; } return true; }   // segments allumés = 0..k (de l'intérieur)
static bool posOnNow() { uint16_t amb = 0; for (int k = 0; k < 6; ++k) amb |= 1 << SEG_OUT[k]; return enable() > 0 && (latch & POS_MASK) == POS_MASK && (latch & amb) == 0; }

static int fails = 0;
static void check(bool ok, const std::string& what) { printf("  %s %s\n", ok ? "OK " : "ÉCHEC", what.c_str()); if (!ok) fails++; }

// Relais : 90 éclats/min, 333 ms allumé / 333 ms éteint, à partir de t0 pendant n éclats
static std::function<double(double)> flasher(double t0, int n, double v = 14.0) {
  return [=](double t) { if (t < t0) return 0.0; double p = (t - t0) / 0.6667; if (p >= n) return 0.0; return (p - (int)p) < 0.5 ? v : 0.0; };
}
static void runUntil(double t_s) { while (t_us < t_s * 1e6) loop(); }
// Remise à zéro comme un vrai redémarrage du micro-contrôleur (variables globales à zéro)
static void powerOn() { t_us = 0; latch = shift = 0; TCB0 = TCB_t(); oe = 1; turning = false; posOn = false; lastFlash = 0; setup(); }

int main() {
  printf("Scénario 1 : contact mis (fil position seul) → feu de position\n");
  vin_turn = [](double) { return 0.0; }; powerOn(); runUntil(0.05);
  check(posOnNow(), "position allumée dès le démarrage");
  check(enable() > 0.95, "intensité position = 100 % (" + std::to_string(enable()) + ")");

  printf("Scénario 2 : clignotant 5 éclats avec position allumée\n");
  vin_turn = flasher(1.0, 5); runUntil(1.0);
  double tFull = -1; bool prefixOK = true, posOff = true; int prev = 0; bool monotone = true;
  while (t_us < 1.33e6) { loop(); int n = amberCount(); if (n < prev && t_us < 1.33e6) monotone = false; prev = n;
    if (!amberPrefix()) prefixOK = false; if ((latch & POS_MASK) && n) posOff = false;
    if (n == 6 && tFull < 0) tFull = t_us / 1e3 - 1000; }
  check(tFull > 0 && tFull <= 200, "6 segments allumés en " + std::to_string((int)tFull) + " ms (≤ 200 ms, R148)");
  check(prefixOK, "allumage de l'intérieur vers l'extérieur, sans trou");
  check(monotone, "aucun segment ne s'éteint pendant l'éclat");
  check(posOff, "position éteinte pendant le clignotement");
  runUntil(1.45); check(amberCount() == 0 && !posOnNow(), "tout éteint pendant la phase « off » du relais");
  runUntil(1.0 + 5 * 0.6667 - 0.2); check(!posOnNow(), "position toujours éteinte entre deux éclats");
  double tEnd = 1.0 + 4 * 0.6667 + 0.3333;   // fin du dernier éclat
  runUntil(tEnd + 0.9); check(!posOnNow(), "position encore éteinte 0,9 s après le dernier éclat");
  runUntil(tEnd + 1.1); check(posOnNow(), "position revenue 1 s après le dernier éclat");

  printf("Scénario 3 : clignotant seul, sans fil position (carte éteinte entre les éclats)\n");
  bool allOK = true;
  for (int i = 0; i < 3; ++i) {   // chaque éclat = mise sous tension = setup()
    vin_turn = [](double t) { return t < 0.3333 ? 14.0 : 0.0; };
    powerOn(); double tf = t_us / 1e3;
    if (!(amberCount() == 6 && tf <= 200)) allOK = false;
  }
  check(allOK, "à chaque éclat : balayage complet en ≤ 200 ms après le réveil (hors démarrage 1 ms + abaisseur)");

  printf("Scénario 4 : tension basse (moteur arrêté, 11,5 V) et haute (15 V)\n");
  for (double v : {11.5, 15.0}) {
    vin_turn = [](double) { return 0.0; }; powerOn(); runUntil(0.05);
    vin_turn = flasher(0.1, 2, v); runUntil(0.3); check(amberCount() == 6, "clignotant détecté à " + std::to_string(v).substr(0, 4) + " V");
  }

  printf("Scénario 5 : chaleur (puce à 100 °C)\n");
  SIGROW.TEMPSENSE0 = 128; SIGROW.TEMPSENSE1 = 0;
  tempC = 25; vin_turn = [](double) { return 0.0; }; powerOn(); runUntil(0.1);
  double e25 = enable(); tempC = 100; runUntil(2.5); double e110 = enable();
  check(e110 < e25 * 0.75 && e110 > e25 * 0.55, "intensité réduite à " + std::to_string((int)(100 * e110 / e25)) + " % à 100 °C (attendu ~62 %)");
  tempC = 25;

  printf("\n%s (%d échec%s)\n", fails ? "ÉCHEC" : "TOUS LES TESTS PASSENT", fails, fails > 1 ? "s" : "");
  return fails ? 1 : 0;
}
