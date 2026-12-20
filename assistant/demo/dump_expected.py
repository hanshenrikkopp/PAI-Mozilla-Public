"""Write the Python S1/S4r outputs for every P-016 and P-001 notice, for the JS parity test."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "eval2"))
import systems  # noqa: E402
items = []
for f in ["notices/v2/development_da.json", "notices/v2/test_da.json",
          "notices/notices_da.json", "notices/challenge_da.json"]:
    p = HERE.parent / f
    if not p.exists():
        continue
    data = json.loads(p.read_text())
    for n in (data["notices"] if isinstance(data, dict) else data):
        t = n["text"]
        items.append({"id": n.get("id"), "file": f, "text": t, "s1": systems.s1(t),
                      "s4r": {k: v for k, v in systems.s4r(t).items()}})
out = HERE / "parity_expected.json"
out.write_text(json.dumps(items, ensure_ascii=False, indent=0))
print(len(items), "notices")
