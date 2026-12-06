// Faux Arduino pour tester main.cpp sur l'ordinateur : temps simulé, entrée clignotant simulée,
// registre à décalage STP16CP05 et broche /OE modélisés.
#pragma once
#include <cstdint>
#include <functional>
enum { PIN_PA1 = 1, PIN_PA2, PIN_PA3, PIN_PA6 = 6, PIN_PA7 };
enum { LOW = 0, HIGH = 1, OUTPUT = 1, INPUT = 0 };
enum { VDD = 0, INTERNAL1V1 = 1, ADC_TEMPERATURE = 99 };
constexpr uint8_t TCB_CNTMODE_PWM8_gc = 0x07, TCB_CCMPEN_bm = 0x10, TCB_CLKSEL_CLKDIV2_gc = 0x02, TCB_CLKSEL_CLKDIV1_gc = 0x00, TCB_ENABLE_bm = 0x01;
struct TCB_t { uint8_t CTRLA = 0, CTRLB = 0, CCMPL = 0, CCMPH = 0; };
struct SIGROW_t { int8_t TEMPSENSE1 = 0; uint8_t TEMPSENSE0 = 0; };
extern TCB_t TCB0; extern SIGROW_t SIGROW;
namespace sim {
  extern double t_us;                      // temps simulé
  extern std::function<double(double)> vin_turn;   // tension du fil clignotant (V) en fonction du temps (s)
  extern double tempC;
  extern int ref;
  extern uint16_t shift, latch; extern int oe;
  void edge(uint8_t pin, uint8_t v);
}
inline unsigned long millis() { return (unsigned long)(sim::t_us / 1000); }
inline void delay(unsigned long ms) { sim::t_us += ms * 1000.0; }
inline void delayMicroseconds(unsigned us) { sim::t_us += us; }
inline void pinMode(uint8_t, uint8_t) {}
inline void digitalWriteFast(uint8_t p, uint8_t v) { sim::edge(p, v); }
inline void analogReference(int r) { sim::ref = r; }
inline int analogRead(int ch) {
  sim::t_us += 20;
  if (ch == ADC_TEMPERATURE) {              // modèle : K = ((adc - off) * gain + 128) >> 8, avec gain 128, off 0 → adc = 2 K
    return (int)((sim::tempC + 273) * 2);
  }
  double v = sim::vin_turn(sim::t_us / 1e6) * 22.0 / 122.0;   // pont 100k / 22k
  int a = (int)(v / 3.3 * 1023); return a > 1023 ? 1023 : (a < 0 ? 0 : a);
}
