"""Optional backend: a local language model served by Ollama on this computer.

Nothing here is used unless you ask for it (`--backend ollama`). Requests are
only ever sent to a loopback address, so the notice text never leaves the
machine. The model's answer is checked against the same fields as the rules.
"""

from __future__ import annotations

import ipaddress
import json
import urllib.request
from urllib.parse import urlparse

from rules import Explanation, PLAIN

PROMPT = """Du hjælper en person, der har svært ved at læse breve. Læs brevet og svar KUN med JSON:
{{"action": en af ["betal","indsend","svar","mød op","ingen","advarsel","uklar"],
 "deadline": dato som "ÅÅÅÅ-MM-DD" eller null,
 "scam": true eller false,
 "confident": true eller false,
 "plain_text": en til tre korte sætninger på letlæst dansk}}
Brug "advarsel" og scam=true hvis brevet ligner svindel. Brug "uklar" og confident=false hvis du ikke er sikker.

Brev:
{text}"""

ALLOWED_ACTIONS = set(PLAIN)


def ensure_loopback(url: str) -> None:
    host = urlparse(url).hostname or ""
    if host == "localhost":
        return
    try:
        if ipaddress.ip_address(host).is_loopback:
            return
    except ValueError:
        pass
    raise ValueError(f"refusing non-local model endpoint: {host!r}")


def explain(text: str, *, model: str, url: str = "http://127.0.0.1:11434/api/generate",
            timeout: float = 120.0) -> Explanation:
    ensure_loopback(url)
    body = json.dumps({"model": model, "prompt": PROMPT.format(text=text), "stream": False,
                       "format": "json", "options": {"temperature": 0, "seed": 42}}).encode("utf-8")
    request = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        raw = json.loads(response.read().decode("utf-8"))["response"]
    return parse_answer(raw)


def parse_answer(raw: str) -> Explanation:
    """Turn the model's JSON text into an Explanation; invalid answers become 'uklar'."""
    try:
        data = json.loads(raw)
        action = data["action"] if data.get("action") in ALLOWED_ACTIONS else "uklar"
        deadline = data.get("deadline")
        if deadline is not None and not (isinstance(deadline, str) and len(deadline) == 10):
            deadline = None
        return Explanation(action, deadline, bool(data.get("scam")), bool(data.get("confident")) and action != "uklar",
                           ["lokal model"], str(data.get("plain_text", "")))
    except (ValueError, KeyError, TypeError, AttributeError):
        return Explanation("uklar", None, False, False, ["ugyldigt svar fra lokal model"], PLAIN["uklar"])
