"""Génère concept.html (page autonome : STL embarqués en base64, three.js via CDN)."""
import base64, json
from pathlib import Path

ROOT = Path(__file__).parent.parent
OUT = Path(__file__).parent / "out"
stl = {p.stem: base64.b64encode(p.read_bytes()).decode() for p in sorted(OUT.glob("*.stl"))}
html = (Path(__file__).parent / "page_template.html").read_text()
(ROOT / "concept.html").write_text(html.replace("__STL_DATA__", json.dumps(stl)))
print("concept.html", round((ROOT / "concept.html").stat().st_size / 1e6, 2), "Mo")
