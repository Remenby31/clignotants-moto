"""Nomenclature unique du clignotant (variante AVANT/ARRIÈRE : voir variant.py) : utilisée par gen_sch.py (schéma) et gen_pcb.py (carte)."""
# ---------------------------------------------------------------- nomenclature
# ref, lib_id, value, footprint, LCSC, {pin_number: net}, (x, y) en mm sur la feuille A3
LED_FP = "clignotant:LED_OSRAM_LY_G6SP"          # LED de position (blanc / rouge)
AMBER_FP = "clignotant:LED_OSRAM_Synios_P2720"   # LED ambre PC (décision MT07.optique.direction)
import os as _os
PARTS = [
    # Entrées (3 fils) et protections : clignotant pulsé, position permanente, masse
    ("J1", "Connector:TestPoint", "+12V clignotant", "TestPoint:TestPoint_Pad_1.5x1.5mm", "", {"1": "TURN_RAW"}, (30, 40)),
    ("J3", "Connector:TestPoint", "+12V position", "TestPoint:TestPoint_Pad_1.5x1.5mm", "", {"1": "POS_RAW"}, (30, 80)),
    ("J2", "Connector:TestPoint", "Masse", "TestPoint:TestPoint_Pad_1.5x1.5mm", "", {"1": "GND"}, (30, 60)),
    ("D2", "Device:D_TVS", "SMF4L33CA 400 W", "Diode_SMD:D_SOD-123F", "C1849725", {"1": "TURN_RAW", "2": "GND"}, (45, 50)),
    ("D5", "Device:D_TVS", "SMF4L33CA 400 W", "Diode_SMD:D_SOD-123F", "C1849725", {"1": "POS_RAW", "2": "GND"}, (45, 90)),
    ("D1", "Device:D", "1N4007W (fuite faible)", "Diode_SMD:D_SOD-123F", "C18199088", {"1": "VIN", "2": "TURN_RAW"}, (60, 40)),
    ("D4", "Device:D", "1N4007W", "Diode_SMD:D_SOD-123F", "C18199088", {"1": "VIN", "2": "POS_RAW"}, (60, 80)),
    ("C1", "Device:C", "2.2uF 100V X7R", "Capacitor_SMD:C_1206_3216Metric", "C577211", {"1": "VIN", "2": "GND"}, (80, 60)),
    ("C2", "Device:C", "100nF 100V X7R", "Capacitor_SMD:C_0603_1608Metric", "C88219", {"1": "VIN", "2": "GND"}, (90, 60)),
    # tire le fil clignotant à la masse quand le relais est ouvert (sinon la fuite de diode/relais garde l'ambre allumé)
    ("R6", "Device:R", "10k (rappel à la masse)", "Resistor_SMD:R_0603_1608Metric", "C25804", {"1": "TURN_RAW", "2": "GND"}, (50, 160)),
    ("R4", "Device:R", "100k 1%", "Resistor_SMD:R_0402_1005Metric", "C25741", {"1": "TURN_RAW", "2": "VSENSE"}, (50, 120)),
    ("R5", "Device:R", "22k 1%", "Resistor_SMD:R_0402_1005Metric", "C25768", {"1": "VSENSE", "2": "GND"}, (50, 140)),
    # Abaisseur 6,36 V pour les LED
    ("U1", "Regulator_Switching:LMR16006YQ", "LMR16006YDDCR", "Package_TO_SOT_SMD:SOT-23-6", "C290195",
     {"1": "CB", "2": "GND", "3": "FB", "4": "VIN", "5": "VIN", "6": "SW"}, (130, 50)),
    ("C3", "Device:C", "100nF", "Capacitor_SMD:C_0402_1005Metric", "C1525", {"1": "CB", "2": "SW"}, (160, 35)),
    ("D3", "Device:D_Schottky", "SS1060FL (roue libre)", "Diode_SMD:D_SOD-123F", "C182130", {"1": "SW", "2": "GND"}, (160, 75)),
    ("L1", "Device:L", "10uH FNR4018S (Isat 1,6 A)", "Inductor_SMD:L_Changjiang_FNR4018S", "C167808", {"1": "SW", "2": "VLED"}, (175, 50)),
    ("R1", "Device:R", "100k 1% (VLED 8,4 V)", "Resistor_SMD:R_0402_1005Metric", "C25741", {"1": "VLED", "2": "FB"}, (195, 50)),
    ("R2", "Device:R", "10k 1%", "Resistor_SMD:R_0402_1005Metric", "C25744", {"1": "FB", "2": "GND"}, (195, 70)),
    ("C4", "Device:C", "10uF 25V X7R", "Capacitor_SMD:C_0805_2012Metric", "C6119932", {"1": "VLED", "2": "GND"}, (210, 60)),
    ("C5", "Device:C", "10uF 25V X7R", "Capacitor_SMD:C_0805_2012Metric", "C6119932", {"1": "VLED", "2": "GND"}, (222, 60)),
    # 3,3 V logique
    ("U2", "Regulator_Linear:MCP1703Ax-330xxTT", "MCP1703AT-3302E/CB", "Package_TO_SOT_SMD:SOT-23", "C144183",
     {"1": "GND", "2": "3V3", "3": "VLED"}, (100, 120)),
    ("C7", "Device:C", "2.2uF 16V X7R", "Capacitor_SMD:C_0603_1608Metric", "C914769", {"1": "3V3", "2": "GND"}, (120, 140)),
    # Micro-contrôleur : balayage à chaque éclat, position quand le clignotant est au repos
    ("U3", "MCU_Microchip_ATtiny:ATtiny402-SS", "ATtiny402-SSFR", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", "C2053235",
     {"1": "3V3", "2": "OE", "3": "VSENSE", "4": "SDI", "5": "CLK", "6": "UPDI", "7": "LE", "8": "GND"}, (160, 130)),
    ("C8", "Device:C", "100nF", "Capacitor_SMD:C_0402_1005Metric", "C1525", {"1": "3V3", "2": "GND"}, (140, 155)),
    ("TP1", "Connector:TestPoint", "UPDI", "TestPoint:TestPoint_Pad_D1.0mm", "", {"1": "UPDI"}, (190, 115)),
    ("TP2", "Connector:TestPoint", "3V3", "TestPoint:TestPoint_Pad_D1.0mm", "", {"1": "3V3"}, (200, 115)),
    ("TP3", "Connector:TestPoint", "GND", "TestPoint:TestPoint_Pad_D1.0mm", "", {"1": "GND"}, (210, 115)),
    # Pilote 16 voies à courant constant : segments ambre sur OUT0, OUT12, OUT2-5 ; LED position en 3 paires sur OUT6-8
    ("U4", "Driver_LED:STP16CP05XT", "STP16CP05XTTR", "Package_SO:HTSSOP-24-1EP_4.4x7.8mm_P0.65mm_EP3.2x5mm", "C2969824",
     {"1": "GND", "2": "SDI", "3": "CLK", "4": "LE", "21": "OE", "22": None, "23": "REXT", "24": "3V3", "25": "GND",
      **{str(5 + k): f"SEG{k}" for k in range(6) if k != 1}, "6": None, **({"11": "POS1", "12": "POS0", "13": "POS2"} if _os.environ.get("VARIANT", "avant") == "avant" else {"11": "POS0", "12": "POS1", "13": "POS2"}), "14": None, "15": None, "16": None,   # paires de position : permutation libre (allumées ensemble) ; avant permuté pour le routage
      "17": "SEG1", "18": None, "19": None, "20": None}, (250, 150)),   # SEG1 sur OUT12 (patte 17) : la patte 6 n'avait pas de sortie routable
    ("R3", "Device:R", "221R 1% (≈ 85 mA, ≤ 99,5)", "Resistor_SMD:R_0402_1005Metric", "C5153957", {"1": "REXT", "2": "GND"}, (220, 185)),
    ("C9", "Device:C", "100nF", "Capacitor_SMD:C_0402_1005Metric", "C1525", {"1": "3V3", "2": "GND"}, (280, 185)),
]
# 12 LED ambre : segment k = LED 2k et 2k+1 en série, de VLED vers OUTk
for k in range(6):
    a, b = 2 * k, 2 * k + 1
    PARTS.append((f"D{10+a}", "Device:LED", "P2720 KY DMLQ31.FY (PC-ambre)", AMBER_FP, "C17591985",
                  {"2": "VLED", "1": f"SEG{k}_MID"}, (310, 25 + 22 * k)))
    PARTS.append((f"D{10+b}", "Device:LED", "P2720 KY DMLQ31.FY (PC-ambre)", AMBER_FP, "C17591985",
                  {"2": f"SEG{k}_MID", "1": f"SEG{k}"}, (340, 25 + 22 * k)))
# 6 LED position SYNIOS P2720 (blanc avant / rouge arrière), en 3 paires série sur OUT6-8 (moitié de la chaleur pour la même lumière)
import os as _os
_REAR = _os.environ.get("VARIANT", "avant") == "arriere"
POS_VAL, POS_LCSC, POS_FP = (("KR DMLS31.23-5L7L (rouge 621 nm)", "C50094142", "clignotant:LED_OSRAM_Synios_P2720_KR") if _REAR
                             else ("KW DMLQ31.SG (blanc)", "C2842552", AMBER_FP))
for k in range(3):
    a, b = 30 + 2 * k, 31 + 2 * k
    PARTS.append((f"D{a}", "Device:LED", POS_VAL, POS_FP, POS_LCSC, {"2": "VLED", "1": f"POS{k}_MID"}, (375, 25 + 44 * k)))
    PARTS.append((f"D{b}", "Device:LED", POS_VAL, POS_FP, POS_LCSC, {"2": f"POS{k}_MID", "1": f"POS{k}_R"}, (375, 47 + 44 * k)))
    # 10 Ω en série par paire : prend une partie de la tension en trop (VLED 8,4 V) au lieu du pilote (simulations/electrique/rapport_v3.md)
    PARTS.append((f"R{7+k}", "Device:R", "10R 1%", "Resistor_SMD:R_0603_1608Metric", "C22859", {"1": f"POS{k}_R", "2": f"POS{k}"}, (400, 47 + 44 * k)))

# Drapeaux d'alimentation (ERC)
FLAGS = [("#FLG01", "VIN", (70, 25)), ("#FLG02", "GND", (20, 70)), ("#FLG03", "VLED", (222, 40)), ("#FLG04", "TURN_RAW", (40, 25)), ("#FLG05", "POS_RAW", (40, 100))]


