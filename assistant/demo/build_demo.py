"""Build the single-file offline demonstrator: assistant/demo/pai_brevhjaelper_demo.html.
Inlines pai_rules.js and 11 synthetic development notices (D001-D011; never test-set notices).
    python assistant/demo/build_demo.py
"""
import hashlib, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
LABELS = {"F01": "Betaling af regning", "F02": "Forbrugsregning", "F03": "Send dokumentation", "F04": "Partshøring",
          "F05": "Indkaldelse", "F06": "Orientering om ydelse", "F07": "Betalingsservice", "F08": "Rykker",
          "F09": "Besked med link", "F10": "Besked om at ringe", "F11": "Uklart brev"}
dev = json.loads((HERE.parent / "notices/v2/development_da.json").read_text())
ns = dev["notices"] if isinstance(dev, dict) else dev
ex = [{"id": n["id"], "label": f"{n['id']}: {LABELS[n['family']]}", "text": n["text"]}
      for n in ns if n["id"] in {f"D{i:03d}" for i in range(1, 12)}]
html = (HERE / "template.html").read_text()
html = html.replace("/*__RULES__*/", (HERE / "pai_rules.js").read_text())
html = html.replace("/*__EXAMPLES__*/", json.dumps(ex, ensure_ascii=False).replace("</", "<\\/"))
out = HERE / "pai_brevhjaelper_demo.html"
out.write_text(html)
print(out.name, len(html), "bytes", hashlib.sha256(html.encode()).hexdigest()[:16])
