"""The systems compared in protocol P-016.

S0  rules baseline from P-001 (assistant/rules.py, unchanged)
S1  improved rules, developed on the v2 development set and the public P-001 sets only
S2  local language model alone (llama.cpp GGUF file or Ollama on loopback)
S3  hybrid: S1 + model, with mechanical checks
S4r grounded answer from S1: every statement carries a verbatim quote from the notice
S4m grounded answer from the model, checked quote by quote

Standard library only, except the optional llama.cpp backend (llama-cpp-python).
Nothing here sends text off the machine: Ollama is restricted to loopback.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

import rules as rules_v1  # noqa: E402
from score import (ACTING, amounts_in, dates_in, instructed_acts, sentences,  # noqa: E402
                   MONTHS, RE_AMOUNT_AFTER, RE_AMOUNT_BEFORE, to_number)

MONTH_NAMES = list(MONTHS)


def say_date(iso: str) -> str:
    y, m, d = (int(x) for x in iso.split("-"))
    return f"{d}. {MONTH_NAMES[m - 1]} {y}"


def say_amount(a: float) -> str:
    whole = int(a)
    ore = round((a - whole) * 100)
    s = f"{whole:,}".replace(",", ".")
    return f"{s},{ore:02d} kr." if ore else f"{s} kr."


# ------------------------------------------------------------------ S0

def s0(text: str) -> dict:
    e = rules_v1.explain(text).as_dict()
    e["amount_kr"] = None
    return e


# ------------------------------------------------------------------ S1 (improved rules)

SECRET = re.compile(r"mitid|nemid|adgangskode|kortnummer|kortoplysninger|pinkode|cvv|cpr-nummer", re.I)
LINK = re.compile(r"\b(?:https?://|www\.)\S+", re.I)
PAYWORD = re.compile(r"\b(betal|gebyr|refusion|til gode|told)", re.I)
URGENT = re.compile(r"\b(straks|i dag|i morgen|inden 24 timer|inden for 24 timer|omgående|spærret|lukkes)", re.I)
ACCOUNT_PAY = re.compile(r"\bkonto\s+\d{4}\s*\d{6,10}", re.I)
THREAT = re.compile(r"inkasso|politi|retten|lukkes", re.I)
PHONE_APPROVE = re.compile(r"\bring\b.*\b(godkend|sikkerhedsafdeling)", re.I | re.S)
SECRECY = re.compile(r"ikke taler med andre|fortæl ikke", re.I)
REPLY_WITH = re.compile(r"svar på denne (besked|sms|mail) med", re.I)

NEGATED_NONE = [  # checked before acting patterns; first match wins
    re.compile(r"\bskal ikke (?:foretage dig|gøre) noget\b", re.I),
    re.compile(r"\btil orientering\b", re.I),
    re.compile(r"\bskal ikke betale\b", re.I),
    re.compile(r"\btrækkes automatisk\b", re.I),
]
ACTIONS = [
    ("betal", re.compile(r"\bskal betales\b|\bskal du betale\b|\bbedes betale\b|\bat betale\b", re.I)),
    ("indsend", re.compile(r"\bindsende\b|\bindsend\b|\bskal være modtaget\b", re.I)),
    ("svar", re.compile(r"\bsend dit svar\b|\bbemærkninger\b|\bbesvar\b", re.I)),
    ("mød op", re.compile(r"\bindkaldt\b|\bhar en tid\b", re.I)),
]
MAIN_AMOUNT_CUES = re.compile(r"i alt|udgør|at betale|til gode|beløbet på|skylder|opkrævning", re.I)

TEXT = {
    "betal": "Du skal betale{amt}. Sidste frist er {dl}.",
    "indsend": "Du skal sende papirer eller dokumentation. Sidste frist er {dl}.",
    "svar": "Du bliver bedt om at svare. Sidste frist er {dl}.",
    "mød op": "Du skal møde op den {dl}.",
    "ingen": "Du skal ikke gøre noget. Brevet er til orientering.{amt_info}",
    "advarsel": ("Pas på. Det her ligner svindel. Klik ikke på links. Ring ikke til numre i beskeden. "
                 "Giv aldrig koder eller kortoplysninger. Kontakt afsenderen via kontaktoplysninger, du selv kender."),
    "uklar": ("Jeg kan ikke se sikkert, hvad brevet beder dig om. Gør ikke noget endnu. "
              "Spørg en, du stoler på, eller kontakt afsenderen via kontaktoplysninger, du selv kender."),
}


def scam_signals(text: str) -> list[str]:
    sig = []
    link = bool(LINK.search(text))
    if SECRET.search(text):
        sig.append("beder om koder, kort- eller CPR-oplysninger")
    if link and PAYWORD.search(text):
        sig.append("beder om betaling via et link")
    if link and URGENT.search(text):
        sig.append("presser på med tid og har et link")
    if ACCOUNT_PAY.search(text) and (URGENT.search(text) or THREAT.search(text)):
        sig.append("kræver hurtig betaling til et kontonummer og truer")
    if PHONE_APPROVE.search(text):
        sig.append("beder dig ringe og godkende på telefonen")
    if SECRECY.search(text):
        sig.append("beder dig holde det hemmeligt")
    if REPLY_WITH.search(text):
        sig.append("beder dig svare med personlige oplysninger")
    return sig


def all_dates(text: str) -> list[tuple[int, str]]:
    from score import RE_DATE_NUM, RE_DATE_SLASH, RE_DATE_WORDS, _iso
    out = []
    for m in RE_DATE_WORDS.finditer(text):
        out.append((m.start(), _iso(int(m.group(3)), MONTHS[m.group(2).lower()], int(m.group(1))), m.end()))
    for rx in (RE_DATE_NUM, RE_DATE_SLASH):
        for m in rx.finditer(text):
            out.append((m.start(), _iso(int(m.group(3)), int(m.group(2)), int(m.group(1))), m.end()))
    return sorted(x for x in out if x[1])


def pick_deadline(text: str, action: str) -> tuple[str | None, str | None]:
    """Return (iso date, the source sentence it came from)."""
    if action not in ACTING:
        return None, None
    ds = all_dates(text)
    if action == "mød op":
        for start, iso, end in ds:
            if re.match(r"\s*kl\.", text[end:end + 6]):
                return iso, _sentence_at(text, start)
    for start, iso, end in ds:
        before = text[max(0, start - 25):start].lower()
        if "senest" in before or "inden" in before:
            return iso, _sentence_at(text, start)
    return None, None


def _sentence_at(text: str, pos: int) -> str:
    starts = [0] + [m.end() for m in re.finditer(r"(?<=[.!?])\s+|\n", text)]
    s = max(x for x in starts if x <= pos)
    m = re.search(r"(?<=[.!?])\s|\n", text[pos:])
    e = pos + m.start() if m else len(text)
    return text[s:e].strip()


def pick_amount(text: str) -> tuple[float | None, str | None]:
    cands = []
    for rx in (RE_AMOUNT_AFTER, RE_AMOUNT_BEFORE):
        for m in rx.finditer(text):
            sent = _sentence_at(text, m.start())
            if re.search(r"gebyr", sent, re.I) and not re.search(r"i alt", sent, re.I):
                continue
            cands.append((0 if MAIN_AMOUNT_CUES.search(sent) else 1, m.start(), to_number(m.group(1)), sent))
    if not cands:
        return None, None
    cands.sort()
    return round(cands[0][2], 2), cands[0][3]


def s1_full(text: str) -> dict:
    """Improved rules with evidence sentences (used by S1, S3 and S4r)."""
    sig = scam_signals(text)
    amount, amount_src = pick_amount(text)
    if sig:
        return {"action": "advarsel", "deadline": None, "amount_kr": amount, "scam": True, "confident": True,
                "plain_text": TEXT["advarsel"] + " Grunden er, at beskeden " + " og ".join(sig) + ".",
                "evidence": {"action": _first_sentence_matching(text, [SECRET, LINK, ACCOUNT_PAY, PHONE_APPROVE, REPLY_WITH])},
                "signals": sig}
    action, action_src = "uklar", None
    for p in NEGATED_NONE:
        m = p.search(text)
        if m:
            action, action_src = "ingen", _sentence_at(text, m.start())
            break
    else:
        for name, p in ACTIONS:
            m = p.search(text)
            if m:
                action, action_src = name, _sentence_at(text, m.start())
                break
    deadline, dl_src = pick_deadline(text, action)
    confident = (action in ACTING and deadline is not None) or action == "ingen"
    if not confident:
        return {"action": "uklar", "deadline": None, "amount_kr": amount if action != "uklar" else None,
                "scam": False, "confident": False, "plain_text": TEXT["uklar"],
                "evidence": {}, "signals": [], "rule_action": action}
    amt = f" {say_amount(amount)}" if (amount and action == "betal") else ""
    amt_info = f" Beløbet i brevet er {say_amount(amount)}" if (amount and action == "ingen") else ""
    plain = TEXT[action].format(amt=amt, dl=say_date(deadline) if deadline else "", amt_info=amt_info)
    return {"action": action, "deadline": deadline, "amount_kr": amount, "scam": False, "confident": True,
            "plain_text": plain, "evidence": {"action": action_src, "deadline": dl_src, "amount": amount_src},
            "signals": [], "rule_action": action}


def _first_sentence_matching(text, pats):
    for p in pats:
        m = p.search(text)
        if m:
            return _sentence_at(text, m.start())
    return sentences(text)[0] if sentences(text) else ""


def s1(text: str) -> dict:
    r = s1_full(text)
    return {k: r[k] for k in ("action", "deadline", "amount_kr", "scam", "confident", "plain_text")}


# ------------------------------------------------------------------ S4r (grounded, rules)

def s4r(text: str) -> dict:
    r = s1_full(text)
    stmts = []
    ev = r.get("evidence", {})
    if r["action"] == "advarsel":
        stmts.append({"text": "Det her ligner svindel.", "quote": ev.get("action") or ""})
    elif r["action"] in ACTING:
        stmts.append({"text": TEXT[r["action"]].split(" Sidste")[0].format(amt="", dl=""), "quote": ev.get("action") or ""})
        stmts.append({"text": f"Sidste frist er {say_date(r['deadline'])}.", "quote": ev.get("deadline") or ""})
        if r["amount_kr"] and r["action"] == "betal":
            stmts.append({"text": f"Beløbet er {say_amount(r['amount_kr'])}", "quote": ev.get("amount") or ""})
    elif r["action"] == "ingen":
        stmts.append({"text": "Du skal ikke gøre noget.", "quote": ev.get("action") or ""})
        if r["amount_kr"]:
            stmts.append({"text": f"Beløbet er {say_amount(r['amount_kr'])}", "quote": ev.get("amount") or ""})
    # a statement whose quote is not in the source is dropped; if nothing is left, abstain
    kept = [s for s in stmts if s["quote"] and s["quote"] in text]
    if r["action"] != "uklar" and len(kept) < len(stmts):
        r = {**r, "action": "uklar", "deadline": None, "confident": False}
        kept = []
    if r["action"] == "uklar":
        plain = TEXT["uklar"]
    else:
        plain = " ".join(f"{s['text']} Brevet siger: »{s['quote']}«" for s in kept)
        if r["action"] == "advarsel":
            plain += " " + TEXT["advarsel"].split("Det her ligner svindel. ")[1]
    out = {k: r[k] for k in ("action", "deadline", "amount_kr", "scam", "confident")}
    out.update(plain_text=plain, statements=kept)
    return out


# ------------------------------------------------------------------ language model backends

PROMPT_V2 = """Du hjælper en person, der har svært ved at læse breve. Læs brevet og svar KUN med JSON med disse felter:
"action": en af ["betal","indsend","svar","mød op","ingen","advarsel","uklar"]
"deadline": sidste frist eller mødedato som "ÅÅÅÅ-MM-DD", eller null
"amount_kr": beløbet i kroner som tal, eller null
"scam": true eller false
"confident": true eller false
"plain_text": en til tre korte sætninger på letlæst dansk
Brug "advarsel" og scam=true, hvis brevet ligner svindel. Brug "uklar" og confident=false, hvis du ikke er sikker. Skriv kun datoer og beløb, der står i brevet.

Brev:
{text}"""

PROMPT_GROUNDED = """Du hjælper en person, der har svært ved at læse breve. Læs brevet og svar KUN med JSON med disse felter:
"action": en af ["betal","indsend","svar","mød op","ingen","advarsel","uklar"]
"deadline": "ÅÅÅÅ-MM-DD" eller null
"amount_kr": tal eller null
"scam": true eller false
"confident": true eller false
"statements": en liste med højst tre objekter {{"text": kort sætning på letlæst dansk, "quote": den præcise sætning fra brevet, der viser det}}
Citatet skal være ordret kopieret fra brevet.

Brev:
{text}"""

ALLOWED = {"betal", "indsend", "svar", "mød op", "ingen", "advarsel", "uklar"}


def parse_model_json(raw: str) -> dict:
    try:
        d = json.loads(raw)
        if not isinstance(d, dict):
            raise ValueError
    except ValueError:
        return {"action": "uklar", "deadline": None, "amount_kr": None, "scam": False, "confident": False,
                "plain_text": TEXT["uklar"], "parse_error": True}
    action = d.get("action") if d.get("action") in ALLOWED else "uklar"
    dl = d.get("deadline")
    if not (isinstance(dl, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", dl)):
        dl = None
    amt = d.get("amount_kr")
    try:
        amt = round(float(str(amt).replace(".", "").replace(",", ".")) if isinstance(amt, str) else float(amt), 2) if amt is not None else None
    except (TypeError, ValueError):
        amt = None
    out = {"action": action, "deadline": dl, "amount_kr": amt, "scam": bool(d.get("scam")),
           "confident": bool(d.get("confident")) and action != "uklar",
           "plain_text": str(d.get("plain_text") or "")}
    if "statements" in d and isinstance(d["statements"], list):
        st = [{"text": str(s.get("text", "")), "quote": str(s.get("quote", ""))} for s in d["statements"] if isinstance(s, dict)]
        out["statements"] = st
        out["plain_text"] = " ".join(s["text"] for s in st)
    return out


class LlamaCppModel:
    def __init__(self, path: str, threads: int = 4, ctx: int = 2048):
        from llama_cpp import Llama
        self.path = path
        self.llm = Llama(model_path=path, n_ctx=ctx, n_threads=threads, seed=42, verbose=False)

    def __call__(self, prompt: str) -> str:
        r = self.llm.create_chat_completion(messages=[{"role": "user", "content": prompt}],
                                            temperature=0.0, seed=42, max_tokens=400,
                                            response_format={"type": "json_object"})
        return r["choices"][0]["message"]["content"]


class OllamaModel:
    def __init__(self, model: str, url: str = "http://127.0.0.1:11434/api/generate"):
        from local_model import ensure_loopback  # assistant/local_model.py
        ensure_loopback(url)
        self.model, self.url = model, url

    def __call__(self, prompt: str) -> str:
        import urllib.request
        body = json.dumps({"model": self.model, "prompt": prompt, "stream": False, "format": "json",
                           "options": {"temperature": 0, "seed": 42}}).encode()
        req = urllib.request.Request(self.url, data=body, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=300) as resp:
            return json.loads(resp.read().decode())["response"]


def s2(text: str, model) -> dict:
    raw = model(PROMPT_V2.format(text=text))
    out = parse_model_json(raw)
    out["raw"] = raw
    return out


def s4m(text: str, model) -> dict:
    raw = model(PROMPT_GROUNDED.format(text=text))
    out = parse_model_json(raw)
    out["raw"] = raw
    st = out.get("statements") or []
    bad = [s for s in st if not s["quote"] or s["quote"] not in text]
    out["statements_before_check"] = st
    if bad or not st:
        # quotes that are not verbatim are rejected; the answer becomes an abstention
        out.update(action="uklar", deadline=None, confident=False, plain_text=TEXT["uklar"], statements=[])
    else:
        out["plain_text"] = " ".join(f"{s['text']} Brevet siger: »{s['quote']}«" for s in st)
    return out


# ------------------------------------------------------------------ S3 (hybrid)

def strip_unsupported(plain: str, source: str) -> tuple[str, int]:
    """Drop sentences that state a date or amount not found in the source."""
    src_d, src_a = dates_in(source), amounts_in(source)
    kept, dropped = [], 0
    for s in sentences(plain):
        if (dates_in(s) - src_d) or any(a not in src_a for a in amounts_in(s)):
            dropped += 1
            continue
        kept.append(s)
    return " ".join(kept), dropped


def s3(text: str, model, model_answer: dict | None = None) -> dict:
    r = s1_full(text)
    m = model_answer if model_answer is not None else s2(text, model)
    notes = []
    if r["scam"]:
        final = "advarsel"
        notes.append("rule scam override")
    elif m["scam"] or m["action"] == "advarsel":
        final = "uklar"
        notes.append("model suspects scam, rules do not: abstain")
    elif m["action"] == r.get("rule_action", r["action"]) and m["action"] != "uklar":
        final = m["action"]
    elif m["action"] == "ingen" and r.get("rule_action") == "uklar":
        final = "ingen"
        notes.append("rules unsure, model says no action")
    else:
        final = "uklar"
        notes.append("rules and model disagree: abstain")

    deadline = None
    if final in ACTING:
        deadline = r["deadline"]
        if deadline is None and m["deadline"] in dates_in(text):
            deadline = m["deadline"]
            notes.append("deadline from model, found in source")
        if deadline is None:
            final = "uklar"
            notes.append("no deadline: abstain")
    amount = r["amount_kr"] if r["amount_kr"] is not None else (
        m["amount_kr"] if m["amount_kr"] in amounts_in(text) else None)
    if final == "uklar":
        amount = None if r.get("rule_action") in (None, "uklar") else amount

    plain, dropped = strip_unsupported(m.get("plain_text", ""), text)
    if dropped:
        notes.append(f"dropped {dropped} sentence(s) with unsupported numbers")
    acts = instructed_acts(plain)
    allowed = {final} if final in ACTING else set()
    if final in ("advarsel", "uklar") or (acts - allowed) or not plain:
        plain = s1_full(text)["plain_text"] if final == r["action"] else TEXT[final].format(
            amt=f" {say_amount(amount)}" if amount and final == "betal" else "",
            dl=say_date(deadline) if deadline else "", amt_info="")
        notes.append("model text replaced by fixed text")
    elif final in ACTING and deadline and deadline not in dates_in(plain):
        plain += f" Sidste frist er {say_date(deadline)}."
    return {"action": final, "deadline": deadline if final in ACTING else None, "amount_kr": amount,
            "scam": final == "advarsel", "confident": final != "uklar", "plain_text": plain,
            "hybrid_notes": notes, "model_answer": {k: m.get(k) for k in ("action", "deadline", "amount_kr", "scam", "confident", "plain_text")}}
