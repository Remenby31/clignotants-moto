// Clignotant « Capsule Fine » MT-07 · v3 — clignotant séquentiel + feu de position (3 fils).
//  - Fil position (+12 V permanent) : 3 paires de LED blanches (avant) / rouges (arrière) allumées en continu.
//  - Fil clignotant (+12 V pulsé par le relais) : la position s'éteint de ce côté, l'ambre balaye
//    de l'intérieur vers l'extérieur (UN R148 §5.6.5 : < 200 ms, chaque segment reste allumé jusqu'à la fin de l'éclat).
//    La position revient 1 s après le dernier éclat.
//  - Protection thermique : au-delà de 85 °C (capteur interne), l'intensité baisse jusqu'à 50 % à 105 °C (étude simulations/thermique).
// Pilote STP16CP05 : OUT0-5 = segments ambre (0 = côté moto), OUT6-8 = 3 paires de LED position. /OE en PWM (TCB0, ~20 kHz : pas de scintillement, même en vidéo).
#include <Arduino.h>

constexpr uint8_t PIN_SDI = PIN_PA1, PIN_CLK = PIN_PA2, PIN_LE = PIN_PA3;
constexpr uint8_t PIN_OE = PIN_PA6;       // actif bas ; sortie WO de TCB0
constexpr uint8_t PIN_VSENSE = PIN_PA7;   // entrée clignotant / 5,55 (100k / 22k)

#ifndef AMBER_PCT
#define AMBER_PCT 82    // avant 82 %, arrière 96 % (env lame_arriere) — simulations/optique/lens_v3.md, gel
#endif
#ifndef POS_PCT
#define POS_PCT 100     // position : blanc avant 100 % (LED KW DMLQ31.SG), rouge arrière 82 % (lot -5L7L)
#endif

constexpr uint8_t  SEGMENTS = 6;
constexpr uint16_t STEP_MS = 24;          // 6 segments : plein en 5 × 24 = 120 ms
constexpr uint16_t VIN_OFF_ADC = 391;     // < 7 V : éclat fini   (10 bits, réf. VDD 3,3 V, pont 22/122)
constexpr uint16_t VIN_ON_ADC  = 503;     // > 9 V : éclat        (hystérésis)
constexpr uint16_t POS_BACK_MS = 1000;    // la position revient 1 s après le dernier éclat
constexpr uint16_t POS_MASK = 0x7 << 6;   // OUT6-8 : 3 paires de LED de position

static void shift16(uint16_t bits) {      // OUT15 d'abord
  for (int8_t i = 15; i >= 0; --i) {
    digitalWriteFast(PIN_SDI, (bits >> i) & 1);
    digitalWriteFast(PIN_CLK, HIGH); digitalWriteFast(PIN_CLK, LOW);
  }
  digitalWriteFast(PIN_LE, HIGH); digitalWriteFast(PIN_LE, LOW);
}

// Intensité globale par PWM sur /OE (0-255). /OE actif bas : la part « haute » éteint.
static void level(uint8_t on) {
  if (on == 0) { TCB0.CTRLB = 0; digitalWriteFast(PIN_OE, HIGH); return; }
  if (on == 255) { TCB0.CTRLB = 0; digitalWriteFast(PIN_OE, LOW); return; }
  TCB0.CCMPL = 255; TCB0.CCMPH = 255 - on;
  TCB0.CTRLB = TCB_CNTMODE_PWM8_gc | TCB_CCMPEN_bm;
}

static uint16_t vin() {                    // référence VDD ; on jette la 1re conversion (source 18 kΩ)
  analogReference(VDD); analogRead(PIN_VSENSE); return analogRead(PIN_VSENSE);
}

static int16_t temperatureC() {           // capteur interne (DS40002318 §30.3.2.6)
  analogReference(INTERNAL1V1); delayMicroseconds(50);
  analogRead(ADC_TEMPERATURE);
  int32_t adc = analogRead(ADC_TEMPERATURE);
  int8_t off = SIGROW.TEMPSENSE1; uint8_t gain = SIGROW.TEMPSENSE0;
  int32_t k = ((adc - off) * gain + 0x80) >> 8;   // kelvins
  return (int16_t)(k - 273);
}

static uint8_t derate(uint8_t pct) {      // % → 0-255, réduit au-delà de 85 °C
  int16_t t = temperatureC();
  uint16_t lv = pct * 255u / 100u;
  if (t > 85) { int16_t cut = (t - 85) * 50 / 20; if (cut > 50) cut = 50; lv = lv * (100 - cut) / 100; }
  return lv;
}

// Sortie du pilote pour chaque segment (0 = côté moto). Le segment 1 est câblé sur OUT12 (routage de la carte).
constexpr uint8_t SEG_OUT[SEGMENTS] = {0, 12, 2, 3, 4, 5};

static void sweep() {                     // appelé au début de chaque éclat
  shift16(0); level(derate(AMBER_PCT));
  uint16_t bits = 0;
  for (uint8_t k = 1; k <= SEGMENTS; ++k) {
    bits |= 1u << SEG_OUT[k - 1];
    shift16(bits);
    if (k < SEGMENTS) delay(STEP_MS);
  }
}

static bool turning = false;              // un éclat est en cours
static uint32_t lastFlash = 0;            // fin du dernier éclat
static bool posOn = false;

void setup() {
  digitalWriteFast(PIN_OE, HIGH); pinMode(PIN_OE, OUTPUT);      // sorties coupées avant tout
  pinMode(PIN_SDI, OUTPUT); pinMode(PIN_CLK, OUTPUT); pinMode(PIN_LE, OUTPUT);
  digitalWriteFast(PIN_CLK, LOW); digitalWriteFast(PIN_LE, LOW);
  TCB0.CTRLA = TCB_CLKSEL_CLKDIV1_gc | TCB_ENABLE_bm;           // 5 MHz / 256 ≈ 19,5 kHz en PWM 8 bits
  shift16(0);
  if (vin() > VIN_ON_ADC) { turning = true; sweep(); }           // carte réveillée par un éclat
  else lastFlash = millis() - POS_BACK_MS;                        // réveillée par le fil position
}

void loop() {
  uint16_t v = vin();
  if (!turning && v > VIN_ON_ADC) {                              // début d'éclat
    turning = true; posOn = false; sweep();
  } else if (turning && v < VIN_OFF_ADC) {                       // fin d'éclat
    turning = false; lastFlash = millis(); shift16(0); level(0);
  }
  if (!turning && !posOn && millis() - lastFlash >= POS_BACK_MS) { // plus de clignotant : position
    shift16(POS_MASK); level(derate(POS_PCT)); posOn = true;
  }
  static uint32_t lastT = 0;                                     // réajuste l'intensité selon la chaleur
  if (millis() - lastT > 2000) { lastT = millis(); level(derate(turning ? AMBER_PCT : (posOn ? POS_PCT : 0))); }
}
