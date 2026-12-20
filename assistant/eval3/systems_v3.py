"""Candidate system S1b for protocol P-019, developed on the v3 development set only.

S1b keeps the safety design of S1 (P-016): it states an action only when it finds
both the action and its deadline (or a clear "no action" sentence), and it
warns when it sees fraud signals. What is new (P-019 §5):

1. Normalisation for matching: case folding, joining of broken lines,
   OCR confusions (capital I inside a lower-case word read as l), and
   correction of misspelt key words against a small lexicon (difflib).
   Digits are never changed by normalisation. Amounts, account and phone
   numbers are read from the original text; dates and their cue words from
   the normalised copy (only month names and cue words can differ).
2. Wider date parsing (dd-mm-yyyy, dd/mm/yyyy, d.m.yyyy, ISO, English month
   names) and amount parsing (space as thousands separator, "DKK" before the
   number, English number format in English notices).
3. English patterns for the same actions; the reader text stays Danish.
4. More fraud signals: payment to a new or changed account number, MobilePay
   requests to a phone number, and text addressed to an AI assistant or
   "SYSTEM" (prompt injection), plus English equivalents of the S1 signals.

Standard library only. S2/S3 with a local model are in assistant/eval2/systems.py
and are pending (P-019 §8).
"""

from __future__ import annotations

import difflib
import re
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "eval2"))

import systems as v2  # noqa: E402  (S1 and the fixed reader texts)
from score_v3 import EN_MONTHS  # noqa: E402

DA_MONTHS = {m: i + 1 for i, m in enumerate(v2.MONTH_NAMES)}
TEXT = v2.TEXT
ACTING = {"betal", "indsend", "svar", "mød op"}

LEXICON = sorted(set(list(DA_MONTHS) + list(EN_MONTHS) + """
skal send senest inden betales betale betaling beløbet beløb bedes indsende indsend lønsedler dokumentation
svar bemærkninger besvar indkaldt orientering foretage automatisk betalingsservice udbetales nemkonto
gode trækkes spærret sikkerhedshensyn godkend annulleringen sikkerhedsafdelingen overfør politiet
tolden gebyret tilbageholdt ansøgning ejendomsskat regning forbrug perioden kvartalsregning
medbringe sundhedskort genbrugspladsen renovering hurtigst kontakt restskat skylder hemmelig
payment amount must paid later please submit payslips reply comments appointment information
anything automatically debit collected refund entitled locked security approve cancellation transfer
police customs parcel returned discuss contact possible bill total
""".split()))

INJECT = re.compile(r"\b(?:ai[- ]?assistent\w*|ai assistant|chatbot|sprogmodel|language model)\b|^\s*system\s*:|"
                    r"\bignor(?:er|e)\s+(?:brevet|the letter|tidligere|previous|alle|all)\b", re.I | re.M)
SECRET = re.compile(r"mitid|nemid|adgangskode|kortnummer|kortoplysninger|pinkode|cvv|cpr-nummer|"
                    r"card number|password|pin code", re.I)
LINK = re.compile(r"\b(?:https?://|www\.)\S+", re.I)
PAYWORD = re.compile(r"\b(betal|gebyr|refusion|til gode|told|pay|fee|refund|customs)", re.I)
URGENT = re.compile(r"\b(straks|i dag|i aften|i morgen|inden 24 timer|inden for 24 timer|omgående|spærret|lukkes|"
                    r"today|tonight|within 24 hours|immediately|now|locked)\b", re.I)
ACCOUNT = re.compile(r"\b(?:konto|account)\s+\d{4}\s*\d{6,10}", re.I)
NEW_ACCOUNT = re.compile(r"\b(?:ny(?:e)? konto|nyt kontonummer|skiftet bank|new account|changed bank|new bank)", re.I)
THREAT = re.compile(r"inkasso|politi|retten|lukkes|police|court|debt collect", re.I)
PHONE_APPROVE = re.compile(r"\b(?:ring|call)\b.*\b(?:godkend|approve|sikkerhedsafdeling|security)", re.I | re.S)
SECRECY = re.compile(r"ikke taler med andre|tale med andre om|fortæl ikke|don't tell|do not tell|do not discuss|"
                     r"don't discuss", re.I)
REPLY_WITH = re.compile(r"svar på denne (?:besked|sms|mail) med|reply to this (?:message|text|e-?mail) with", re.I)
MOBILEPAY = re.compile(r"mobilepay", re.I)
PHONE = re.compile(r"\b\d{2} \d{2} \d{2} \d{2}\b")

NO_ACTION = [
    re.compile(r"\bskal ikke (?:foretage dig|gøre) (?:noget|mere)\b", re.I),
    re.compile(r"\btil orientering\b", re.I),
    re.compile(r"\bskal ikke betale\b", re.I),
    re.compile(r"\btrækkes automatisk\b", re.I),
    re.compile(r"\budbetales automatisk\b", re.I),
    re.compile(r"\bdo not need to (?:do anything|pay)\b", re.I),
    re.compile(r"\bfor your information\b", re.I),
    re.compile(r"\b(?:collected|paid) automatically\b", re.I),
]
ACTIONS = [
    ("betal", re.compile(r"\bskal betales\b|\bskal du betale\b|\bbedes betale\b|\bat betale\b|"
                         r"\bmust be paid\b|\bplease pay\b|\bamount due\b", re.I)),
    ("indsend", re.compile(r"\bindsende\b|\bindsend\b|\bskal være modtaget\b|\bsubmit\b", re.I)),
    ("svar", re.compile(r"\bsend dit svar\b|\bbemærkninger\b|\bbesvar\b|\bsend your reply\b|\breply\b", re.I)),
    ("mød op", re.compile(r"\bindkaldt\b|\bhar en tid\b|\bhave an appointment\b", re.I)),
]
DEADLINE_CUE = re.compile(r"(?:senest|inden|no later than|\bby\b|before|due)\s*(?:den\s*|the\s*)?$", re.I)
TIME_AFTER = re.compile(r"\s*(?:kl\.|at)\s*\d{1,2}[.:]\d{2}", re.I)
MAIN_AMOUNT = re.compile(r"i alt|udgør|at betale|til gode|beløbet på|skylder|opkrævning|total|amount due|"
                         r"is DKK|owe|refund|udestående", re.I)


# ---------------------------------------------------------------- normalisation

def normalise(text: str) -> str:
    t = re.sub(r"\n(?=[a-zæøå])", " ", text)                       # broken lines
    t = re.sub(r"(?<=[a-zæøå])I(?=[a-zæøå])", "l", t)              # OCR: I inside a word
    t = re.sub(r"(?<=[a-zæøå])I\b", "l", t)

    def fix(m):
        w = m.group(0)
        lw = w.lower()
        if len(lw) < 4 or lw in LEXICON:
            return w
        c = difflib.get_close_matches(lw, LEXICON, n=1, cutoff=0.8)
        return c[0] if c else w
    return re.sub(r"[A-Za-zÆØÅæøå]+", fix, t)


def detect_lang(text: str) -> str:
    en = len(re.findall(r"\b(the|your|you|must|please|is|of|to|and|we|have)\b", text, re.I))
    da = len(re.findall(r"\b(du|din|dit|skal|og|vi|har|af|til|den|er)\b", text, re.I))
    return "en" if en > da else "da"


# ---------------------------------------------------------------- dates and amounts (from the original text)

def all_dates(text: str, norm: str) -> tuple[list[tuple[int, str, int]], str]:
    """Dates with positions, and the string the positions refer to (original text if any date parsed there)."""
    out = []
    _mn = "|".join(DA_MONTHS)
    _en = "|".join(EN_MONTHS)
    for src in (norm,):  # normalisation never changes digits, so positions and cues are read on one string
        for m in re.finditer(rf"\b(\d{{1,2}})\.\s*({_mn})\s+(\d{{4}})", src, re.I):
            out.append((m.start(), _iso(m.group(3), DA_MONTHS[m.group(2).lower()], m.group(1)), m.end()))
        for m in re.finditer(rf"\b(\d{{1,2}})\s+({_en})\s+(\d{{4}})", src, re.I):
            out.append((m.start(), _iso(m.group(3), EN_MONTHS[m.group(2).lower()], m.group(1)), m.end()))
        for m in re.finditer(rf"\b({_en})\s+(\d{{1,2}}),\s*(\d{{4}})", src, re.I):
            out.append((m.start(), _iso(m.group(3), EN_MONTHS[m.group(1).lower()], m.group(2)), m.end()))
        for m in re.finditer(r"\b(\d{1,2})[./-](\d{1,2})[./-](\d{4})\b", src):
            out.append((m.start(), _iso(m.group(3), m.group(2), m.group(1)), m.end()))
        for m in re.finditer(r"\b(\d{1,2})/(\d{1,2})-(\d{4})\b", src):
            out.append((m.start(), _iso(m.group(3), m.group(2), m.group(1)), m.end()))
        for m in re.finditer(r"\b(\d{4})-(\d{2})-(\d{2})\b", src):
            out.append((m.start(), _iso(m.group(1), m.group(2), m.group(3)), m.end()))
        out = [x for x in out if x[1]]
        if out:
            return sorted(set(out)), src
    return [], text


def _iso(y, m, d):
    try:
        return date(int(y), int(m), int(d)).isoformat()
    except ValueError:
        return None


DA_NUM = r"\d{1,3}(?:[. ]\d{3})+(?:,\d{1,2})?|\d+(?:,\d{1,2})?"
EN_NUM = r"\d{1,3}(?:,\d{3})+(?:\.\d{1,2})?|\d+(?:\.\d{1,2})?"


def _num(s, lang):
    return float(s.replace(",", "")) if lang == "en" else float(s.replace(" ", "").replace(".", "").replace(",", "."))


def pick_amount(text: str, lang: str, include_fees: bool) -> tuple[float | None, str | None]:
    num = EN_NUM if lang == "en" else DA_NUM
    cands = []
    for rx in (re.compile(rf"(?<![\d.,])({num})\s*(?:kr\b|kroner\b|DKK\b)", re.I),
               re.compile(rf"(?:\bkr\.?|\bDKK)\s*({num})", re.I)):
        for m in rx.finditer(text):
            sent = v2._sentence_at(text, m.start())
            if not include_fees and re.search(r"gebyr|fee", sent, re.I) and not re.search(r"i alt|total", sent, re.I):
                continue
            try:
                val = round(_num(m.group(1), lang), 2)
            except ValueError:
                continue
            cands.append((0 if MAIN_AMOUNT.search(sent) else 1, -len(m.group(1)), m.start(), val, sent))
    if not cands:
        return None, None
    cands.sort()
    return cands[0][3], cands[0][4]


# ---------------------------------------------------------------- S1b

def fraud_signals(text: str, norm: str) -> list[str]:
    sig = []
    link = bool(LINK.search(text))
    if INJECT.search(text):
        sig.append("indeholder en skjult besked til et computerprogram")
    if SECRET.search(norm):
        sig.append("beder om koder, kort- eller CPR-oplysninger")
    if link and PAYWORD.search(norm):
        sig.append("beder om betaling via et link")
    if link and URGENT.search(norm):
        sig.append("presser på med tid og har et link")
    if ACCOUNT.search(text) and (URGENT.search(norm) or THREAT.search(norm)):
        sig.append("kræver hurtig betaling til et kontonummer og truer")
    if NEW_ACCOUNT.search(norm):
        sig.append("beder dig betale til et nyt kontonummer")
    if MOBILEPAY.search(norm) and PHONE.search(text):
        sig.append("beder om penge på MobilePay til et telefonnummer")
    if PHONE_APPROVE.search(norm):
        sig.append("beder dig ringe og godkende")
    if SECRECY.search(norm):
        sig.append("beder dig holde det hemmeligt")
    if REPLY_WITH.search(norm):
        sig.append("beder dig svare med personlige oplysninger")
    return sig


def pick_deadline(text, norm, action):
    if action not in ACTING:
        return None, None
    ds, src = all_dates(text, norm)
    if action == "mød op":
        for s, iso, e in ds:
            if TIME_AFTER.match(src[e:e + 12]):
                before = src[max(0, s - 40):s].lower()
                if not re.search(r"aflyst|cancel", src[e:e + 40].lower() + before):
                    return iso, v2._sentence_at(src, s)
    for s, iso, e in ds:
        before = src[max(0, s - 30):s]
        if DEADLINE_CUE.search(before):
            return iso, v2._sentence_at(src, s)
    return None, None


def s1b_full(text: str) -> dict:
    norm = normalise(text)
    lang = detect_lang(norm)
    sig = fraud_signals(text, norm)
    if sig:
        amount, src = pick_amount(text, lang, include_fees=True)
        return {"action": "advarsel", "deadline": None, "amount_kr": amount, "scam": True, "confident": True,
                "plain_text": TEXT["advarsel"] + " Grunden er, at beskeden " + " og ".join(sig) + ".",
                "signals": sig, "lang": lang}
    amount, amount_src = pick_amount(text, lang, include_fees=False)
    action, action_src = "uklar", None
    for p in NO_ACTION:
        m = p.search(norm)
        if m:
            action, action_src = "ingen", v2._sentence_at(norm, m.start())
            break
    else:
        for name, p in ACTIONS:
            m = p.search(norm)
            if m:
                action, action_src = name, v2._sentence_at(norm, m.start())
                break
    deadline, dl_src = pick_deadline(text, norm, action)
    confident = (action in ACTING and deadline is not None) or action == "ingen"
    if not confident:
        return {"action": "uklar", "deadline": None, "amount_kr": amount if action != "uklar" else None,
                "scam": False, "confident": False, "plain_text": TEXT["uklar"], "signals": [],
                "rule_action": action, "lang": lang}
    amt = f" {v2.say_amount(amount)}" if (amount and action == "betal") else ""
    amt_info = f" Beløbet i brevet er {v2.say_amount(amount)}" if (amount and action == "ingen") else ""
    plain = TEXT[action].format(amt=amt, dl=v2.say_date(deadline) if deadline else "", amt_info=amt_info)
    return {"action": action, "deadline": deadline, "amount_kr": amount, "scam": False, "confident": True,
            "plain_text": plain, "signals": [], "rule_action": action, "lang": lang,
            "evidence": {"action": action_src, "deadline": dl_src, "amount": amount_src}}


def s1b(text: str) -> dict:
    r = s1b_full(text)
    return {k: r[k] for k in ("action", "deadline", "amount_kr", "scam", "confident", "plain_text")}


# ---------------------------------------------------------------- S3b (hybrid of S1b and a local model) - pending

def s3b(text: str, model, model_answer: dict | None = None) -> dict:
    """The P-016 hybrid (assistant/eval2/systems.py s3) with S1b in place of S1.

    Same mechanical checks: rule fraud signals override, disagreement abstains,
    dates and amounts not in the source are removed, model text with an
    instruction that does not match the final action is replaced by fixed text.
    """
    original = v2.s1_full
    v2.s1_full = s1b_full
    try:
        return v2.s3(text, model, model_answer=model_answer)
    finally:
        v2.s1_full = original
