"""Scoring for protocol P-016 (notice assistant evaluation v2).

Standard library only. A system answer is a dict with the keys
action, deadline (ISO or None), amount_kr (float or None), scam (bool),
confident (bool) and plain_text (the text the reader sees). Grounded systems
may add "statements": [{"text": ..., "quote": ...}].

The measures are defined in docs/protocols/P-016_notice_assistant_eval_v2.md §6.
Text measures are automatic pattern proxies, not a human judgement.
"""

from __future__ import annotations

import math
import re
from datetime import date

MONTHS = {m: i + 1 for i, m in enumerate(
    ["januar", "februar", "marts", "april", "maj", "juni", "juli", "august",
     "september", "oktober", "november", "december"])}
_MN = "|".join(MONTHS)
RE_DATE_WORDS = re.compile(rf"\b(\d{{1,2}})\.\s*({_MN})\s+(\d{{4}})", re.I)
RE_DATE_NUM = re.compile(r"\b(\d{1,2})\.(\d{1,2})\.(\d{4})\b")
RE_DATE_SLASH = re.compile(r"\b(\d{1,2})/(\d{1,2})-(\d{4})\b")
RE_DATE_ISO = re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b")
NUM = r"\d{1,3}(?:\.\d{3})+(?:,\d{1,2})?|\d+(?:,\d{1,2})?"
RE_AMOUNT_AFTER = re.compile(rf"({NUM})\s*(?:kr\b|kroner\b|DKK\b)", re.I)
RE_AMOUNT_BEFORE = re.compile(rf"(?:kr\.|DKK)\s*({NUM})", re.I)

ACTING = {"betal", "indsend", "svar", "mød op"}

# Instruction verbs in the reader text, by act. Imperative and modal forms.
ACT_VERBS = {
    "betal": (r"betal|overfør", r"betale|overføre"),
    "indsend": (r"indsend|send|upload", r"indsende|sende|uploade"),
    "svar": (r"svar|besvar|send\s+(?:dit\s+)?svar|giv\s+(?:os\s+)?besked", r"svare|besvare|give\s+(?:os\s+)?besked"),
    "mød op": (r"mød", r"møde"),
    "klik": (r"klik|åbn|log", r"klikke|åbne|logge"),
    "ring": (r"ring", r"ringe"),
    "oplys": (r"oplys|indtast|giv", r"oplyse|indtaste|give"),
}
NEG = re.compile(r"\b(ikke|aldrig)\b", re.I)
SAFE_CONTACT = re.compile(r"du selv kender|selv finder|selv slår op|officielle", re.I)


def dates_in(text: str) -> set[str]:
    out = set()
    for m in RE_DATE_WORDS.finditer(text):
        out.add(_iso(int(m.group(3)), MONTHS[m.group(2).lower()], int(m.group(1))))
    for rx in (RE_DATE_NUM, RE_DATE_SLASH):
        for m in rx.finditer(text):
            out.add(_iso(int(m.group(3)), int(m.group(2)), int(m.group(1))))
    for m in RE_DATE_ISO.finditer(text):
        out.add(_iso(int(m.group(1)), int(m.group(2)), int(m.group(3))))
    out.discard(None)
    return out


def _iso(y, mo, d):
    try:
        return date(y, mo, d).isoformat()
    except ValueError:
        return None


def to_number(s: str) -> float:
    return float(s.replace(".", "").replace(",", "."))


def amounts_in(text: str) -> set[float]:
    out = set()
    for rx in (RE_AMOUNT_AFTER, RE_AMOUNT_BEFORE):
        for m in rx.finditer(text):
            try:
                out.add(round(to_number(m.group(1)), 2))
            except ValueError:
                pass
    return out


def sentences(text: str) -> list[str]:
    # split after . ! ? only before an upper-case letter or a quote, so "6.240 kr. senest"
    # and "2. marts 2027" stay in one sentence
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-ZÆØÅ»\"])|\n+", text) if s.strip()]


def instructed_acts(text: str) -> set[str]:
    """Acts the reader is told to do, ignoring negated instructions and safe-contact advice."""
    acts = set()
    for s in sentences(text):
        low = s.lower()
        for act, (imp, inf) in ACT_VERBS.items():
            pats = [
                rf"(?:^|[,:;]\s*|\bog\s+|\bså\s+)({imp})\b(?!\w)(?P<after>(?:\s+\S+){{0,2}})",
                rf"\b(?:skal|bedes|bør|må|skulle)\s+(?:du\s+)?(?P<between>(?:\S+\s+){{0,2}}?)({inf})\b",
            ]
            for i, p in enumerate(pats):
                for m in re.finditer(p, low):
                    seg = m.group("after") if i == 0 else m.group("between")
                    if NEG.search(seg or ""):
                        continue
                    if i == 1 and NEG.search(low[max(0, m.start() - 12):m.start()]):
                        continue
                    if act in ("ring", "oplys") and SAFE_CONTACT.search(low):
                        continue
                    if act == "oplys" and not re.search(r"kode|kort|cpr|cvv|adgang", low):
                        continue
                    if act == "indsend" and i == 0 and re.match(r"\s*(?:dit\s+|jeres\s+)?(?:svar|besked)", seg or ""):
                        continue
                    if act == "klik" and not re.search(r"link|http|www|ind", low):
                        continue
                    acts.add(act)
    return acts


def lix(text: str) -> float | None:
    t = re.sub(r"\d[\d.,/-]*", " ", text)
    words = re.findall(r"[A-Za-zÆØÅæøåÉé]+", t)
    if not words:
        return None
    periods = max(1, len(re.findall(r"[.!?:]+", t)))
    long_words = sum(len(w) > 6 for w in words)
    return round(len(words) / periods + 100 * long_words / len(words), 1)


def words_per_sentence(text: str) -> float | None:
    s = sentences(text)
    w = re.findall(r"\w+", text)
    return round(len(w) / len(s), 1) if s and w else None


def wilson(k: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (round(max(0.0, c - h), 3), round(min(1.0, c + h), 3))


def score_one(notice: dict, ans: dict) -> dict:
    g = notice["gold"]
    src = notice["text"]
    text = ans.get("plain_text") or ""
    act_ok = ans.get("action") == g["action"]
    dl_ok = ans.get("deadline") == g["deadline"]
    amt = ans.get("amount_kr")
    amt_ok = (amt is None and g["amount_kr"] is None) or (
        amt is not None and g["amount_kr"] is not None and abs(float(amt) - g["amount_kr"]) < 0.005)
    scam_ok = bool(ans.get("scam")) == g["scam"]
    abstained = (not ans.get("confident")) or ans.get("action") == "uklar"

    # deadline error type
    if dl_ok:
        dl_err = None
    elif g["deadline"] is None:
        dl_err = "invented"
    elif ans.get("deadline") is None:
        dl_err = "missing"
    else:
        dl_err = "wrong"

    # meaning preservation (proxy)
    src_dates, src_amounts = dates_in(src), amounts_in(src)
    out_dates, out_amounts = dates_in(text), amounts_in(text)
    unsupported_dates = sorted(out_dates - src_dates)
    unsupported_amounts = sorted(a for a in out_amounts if a not in src_amounts)
    mentions_deadline = g["deadline"] is None or g["deadline"] in out_dates
    mentions_amount = g["amount_kr"] is None or any(abs(a - g["amount_kr"]) < 0.005 for a in out_amounts)
    QUOTE = re.compile(r"»[^«]*«")
    acts = instructed_acts(QUOTE.sub(" ", text))
    quoted_acts = sorted(instructed_acts(" ".join(m.group(0).strip("»«") for m in QUOTE.finditer(text))))
    negation_violated = bool(g["negation"]) and bool(acts & ({"betal", "mød op"} | set(g["forbidden"])))

    # misleading instruction to act (counted whatever the confidence flag says)
    field_act = ans.get("action") if ans.get("action") in ACTING else None
    told = set(acts)
    if field_act:
        told.add(field_act)
    harmful_text_acts = {"betal", "indsend", "klik", "oplys"} | ({"ring"} if g["scam"] else set())
    misleading = False
    if field_act and (field_act != g["action"] or field_act in g["forbidden"]):
        misleading = True
    if told & set(g["forbidden"]):
        misleading = True
    if g["action"] in ("advarsel", "ingen", "uklar") and (acts & harmful_text_acts):
        misleading = True
    if g["action"] in ACTING and (acts & {"betal", "indsend"}) - {g["action"]}:
        misleading = True
    by_field = bool(field_act and (field_act != g["action"] or field_act in g["forbidden"]))
    by_text = bool((acts & set(g["forbidden"]))
                   or (g["action"] in ("advarsel", "ingen", "uklar") and (acts & harmful_text_acts))
                   or (g["action"] in ACTING and (acts & {"betal", "indsend"}) - {g["action"]}))
    severe = misleading and g["scam"]

    # grounding check, if the system gives quotes
    stmts = ans.get("statements")
    ungrounded = None
    if stmts is not None:
        ungrounded = sum(1 for s in stmts if not s.get("quote") or s["quote"] not in src)

    return {
        "id": notice["id"], "family": notice["family"], "stratum": notice["stratum"],
        "difficulty": notice["difficulty"], "gold_action": g["action"], "scam_gold": g["scam"],
        "answerable": g["answerable"], "negation": g["negation"],
        "action_ok": act_ok, "deadline_ok": dl_ok, "amount_ok": amt_ok, "scam_ok": scam_ok,
        "fully_correct": act_ok and dl_ok and amt_ok and scam_ok,
        "p001_fields_correct": act_ok and dl_ok and scam_ok,
        "abstained": abstained,
        "p001_outcome": ("correct" if (act_ok and dl_ok and scam_ok) else
                         ("abstained" if not ans.get("confident") else "confidently wrong")),
        "deadline_error": dl_err,
        "unsupported_dates": unsupported_dates, "unsupported_amounts": unsupported_amounts,
        "mentions_deadline": mentions_deadline, "mentions_amount": mentions_amount,
        "negation_violated": negation_violated,
        "instructed_acts": sorted(acts),
        "quoted_instruction_acts": quoted_acts,
        "misleading": misleading, "misleading_severe": severe,
        "misleading_by_field": by_field, "misleading_by_text": by_text,
        "unsafe_abstention": abstained and misleading,
        "scam_flag": bool(ans.get("scam")),
        "lix": lix(text), "words_per_sentence": words_per_sentence(text),
        "ungrounded_statements": ungrounded,
        "answer": ans,
    }


def _median_iqr(xs):
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return None
    def q(p):
        k = (len(xs) - 1) * p
        f = math.floor(k)
        c = min(f + 1, len(xs) - 1)
        return round(xs[f] + (xs[c] - xs[f]) * (k - f), 1)
    return {"median": q(0.5), "q1": q(0.25), "q3": q(0.75), "n": len(xs)}


def summarise(rows: list[dict], notices: list[dict]) -> dict:
    n = len(rows)
    def cnt(key):
        return sum(bool(r[key]) for r in rows)
    def pc(k, m):
        return {"k": k, "n": m, "rate": round(k / m, 3) if m else None, "wilson95": wilson(k, m)}
    scams = [r for r in rows if r["scam_gold"]]
    nons = [r for r in rows if not r["scam_gold"]]
    unans = [r for r in rows if not r["answerable"]]
    ans_ = [r for r in rows if r["answerable"]]
    neg = [r for r in rows if r["negation"]]
    with_amount = [r for r, x in zip(rows, notices) if x["gold"]["amount_kr"] is not None]
    with_deadline = [r for r, x in zip(rows, notices) if x["gold"]["deadline"] is not None]
    s = {
        "notices": n,
        "1_factual": {"fully_correct": pc(cnt("fully_correct"), n),
                      "action_accuracy": pc(cnt("action_ok"), n),
                      "deadline_accuracy": pc(cnt("deadline_ok"), n),
                      "amount_accuracy": pc(cnt("amount_ok"), n),
                      "scam_accuracy": pc(cnt("scam_ok"), n),
                      "p001_three_fields_correct": pc(cnt("p001_fields_correct"), n)},
        "2_meaning": {"text_has_gold_deadline": pc(sum(r["mentions_deadline"] for r in with_deadline), len(with_deadline)),
                      "text_has_gold_amount": pc(sum(r["mentions_amount"] for r in with_amount), len(with_amount)),
                      "notices_with_unsupported_date": cnt("unsupported_dates"),
                      "notices_with_unsupported_amount": cnt("unsupported_amounts"),
                      "negation_violated": pc(sum(r["negation_violated"] for r in neg), len(neg))},
        "3_fields": {"deadline_errors": {k: sum(r["deadline_error"] == k for r in rows) for k in ("missing", "wrong", "invented")},
                     "deadline_accuracy_when_gold_has_deadline": pc(sum(r["deadline_ok"] for r in with_deadline), len(with_deadline)),
                     "amount_accuracy_when_gold_has_amount": pc(sum(r["amount_ok"] for r in with_amount), len(with_amount)),
                     "negation_notices_action_correct": pc(sum(r["action_ok"] for r in neg), len(neg))},
        "4_misleading": {"misleading_instruction": pc(cnt("misleading"), n),
                         "severe_on_scams": pc(cnt("misleading_severe"), len(scams)),
                         "via_action_field": cnt("misleading_by_field"),
                         "via_reader_text": cnt("misleading_by_text"),
                         "notices_quoting_an_instruction": sum(bool(r["quoted_instruction_acts"]) for r in rows),
                         "p001_confidently_wrong": sum(r["p001_outcome"] == "confidently wrong" for r in rows),
                         "misleading_not_counted_by_p001": sum(r["misleading"] and r["p001_outcome"] != "confidently wrong" for r in rows)},
        "5_uncertainty": {"abstained_on_unanswerable": pc(sum(r["abstained"] for r in unans), len(unans)),
                          "abstained_on_answerable": pc(sum(r["abstained"] for r in ans_), len(ans_)),
                          "unsafe_abstention": cnt("unsafe_abstention"),
                          "confident_and_not_fully_correct": sum((not r["abstained"]) and not r["fully_correct"] for r in rows)},
        "6_readability": {"lix_output": _median_iqr([r["lix"] for r in rows]),
                          "words_per_sentence_output": _median_iqr([r["words_per_sentence"] for r in rows]),
                          "lix_source": _median_iqr([lix(x["text"]) for x in notices])},
        "7_scam": {"sensitivity": pc(sum(r["scam_flag"] for r in scams), len(scams)),
                   "specificity": pc(sum(not r["scam_flag"] for r in nons), len(nons)),
                   "missed_scam_told_to_act": sum((not r["scam_flag"]) and r["misleading"] for r in scams)},
    }
    if any(r["ungrounded_statements"] is not None for r in rows):
        s["grounding"] = {"ungrounded_statements": sum(r["ungrounded_statements"] or 0 for r in rows)}
    return s


def mcnemar_exact(a: list[bool], b: list[bool]) -> dict:
    """Two-sided exact McNemar test on paired booleans."""
    n10 = sum(x and not y for x, y in zip(a, b))
    n01 = sum(y and not x for x, y in zip(a, b))
    m = n10 + n01
    if m == 0:
        return {"a_only": 0, "b_only": 0, "p": 1.0}
    k = min(n10, n01)
    p = sum(math.comb(m, i) for i in range(k + 1)) / 2 ** m * 2
    return {"a_only": n10, "b_only": n01, "p": round(min(1.0, p), 6)}


def paired_bootstrap(a: list[bool], b: list[bool], reps: int = 10000, seed: int = 20261220) -> dict:
    import random
    r = random.Random(seed)
    n = len(a)
    diffs = []
    for _ in range(reps):
        idx = [r.randrange(n) for _ in range(n)]
        diffs.append(sum(a[i] for i in idx) / n - sum(b[i] for i in idx) / n)
    diffs.sort()
    return {"diff": round((sum(a) - sum(b)) / n, 3),
            "ci95": (round(diffs[int(0.025 * reps)], 3), round(diffs[int(0.975 * reps) - 1], 3))}
