"""Variante de carte : AVANT (LED de position blanches) ou ARRIÈRE (rouges, polarité inversée sur le boîtier P2720 rouge).
Choisie par la variable d'environnement VARIANT=avant|arriere (défaut : avant)."""
import os
from pathlib import Path
VARIANT = os.environ.get("VARIANT", "avant")
assert VARIANT in ("avant", "arriere"), VARIANT
HERE = Path(__file__).parent
KDIR = HERE / VARIANT
PROJECT = f"clignotant_{VARIANT}"
LIB = HERE / "lib" / "clignotant.pretty"   # empreintes communes aux deux variantes
PCB = KDIR / f"{PROJECT}.kicad_pcb"
