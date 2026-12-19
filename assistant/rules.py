"""Offline rule-based baseline for explaining a notice in plain Danish.

Standard library only. No network access, no AI model. The point of this
baseline is to be a transparent comparator: any local AI model must do better
than these simple rules to justify its cost and risk (research question R1).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, asdict
from datetime import date

MONTHS = {
    "januar": 1, "februar": 2, "marts": 3, "april": 4, "maj": 5, "juni": 6,
    "juli": 7, "august": 8, "september": 9, "oktober": 10, "november": 11, "december": 12,
}
_MONTH_NAMES = "|".join(MONTHS)
DATE_WORDS = re.compile(rf"\b(\d{{1,2}})\.\s*({_MONTH_NAMES})\s+(\d{{4}})", re.IGNORECASE)
DATE_NUMERIC = re.compile(r"\b(\d{1,2})\.(\d{1,2})\.(\d{4})\b")
DATE_SHORT = re.compile(r"\b(\d{1,2})/(\d{1,2})-(\d{4})\b")
LINK = re.compile(r"\b(?:https?://|www\.)\S+", re.IGNORECASE)

SECRET_REQUEST = re.compile(r"mitid-kode|nemid|adgangskode|kortnummer|kortoplysninger|pinkode|cvv", re.IGNORECASE)
PAYMENT = re.compile(r"\b(betal|gebyr|refusion|til gode)", re.IGNORECASE)
URGENCY = re.compile(r"\b(straks|i dag|inden 24 timer|omgående|spærret)", re.IGNORECASE)

ACTIONS = [  # checked in this order; first match wins
    ("betal", re.compile(r"\bskal betales\b|\bskal du betale\b|\bbedes betale\b", re.IGNORECASE)),
    ("indsend", re.compile(r"\bindsende\b|\bindsend\b|\bskal være modtaget\b", re.IGNORECASE)),
    ("svar", re.compile(r"\bsend dit svar\b|\bbemærkninger\b|\bbesvar\b", re.IGNORECASE)),
    ("mød op", re.compile(r"\bindkaldt\b|\bhar en tid\b|\bmøde\b", re.IGNORECASE)),
    ("ingen", re.compile(r"\bskal ikke (?:foretage dig|gøre) noget\b|\btil orientering\b", re.IGNORECASE)),
]

PLAIN = {
    "betal": "Du skal betale et beløb.",
    "indsend": "Du skal sende papirer eller dokumentation.",
    "svar": "Du bliver bedt om at svare.",
    "mød op": "Du har en aftale, hvor du skal være til stede.",
    "ingen": "Brevet er til orientering. Du skal ikke gøre noget.",
    "advarsel": "Pas på. Det her ligner svindel.",
    "uklar": "Jeg kan ikke se sikkert, hvad brevet beder dig om.",
}


@dataclass
class Explanation:
    action: str
    deadline: str | None
    scam: bool
    confident: bool
    reasons: list[str]
    plain_text: str

    def as_dict(self) -> dict:
        return asdict(self)


def _dates(text: str) -> list[tuple[int, date]]:
    found = []
    for m in DATE_WORDS.finditer(text):
        found.append((m.start(), date(int(m.group(3)), MONTHS[m.group(2).lower()], int(m.group(1)))))
    for pattern in (DATE_NUMERIC, DATE_SHORT):
        for m in pattern.finditer(text):
            try:
                found.append((m.start(), date(int(m.group(3)), int(m.group(2)), int(m.group(1)))))
            except ValueError:
                continue
    return sorted(found)


def _pick_deadline(text: str, action: str) -> date | None:
    dates = _dates(text)
    if not dates or action in ("ingen", "advarsel", "uklar"):
        return None
    if action == "mød op":
        for pos, d in dates:
            if "kl." in text[pos:pos + 30]:
                return d
    for pos, d in dates:
        before = text[max(0, pos - 25):pos].lower()
        if "senest" in before or "inden" in before:
            return d
    return None


def explain(text: str) -> Explanation:
    reasons: list[str] = []
    has_link = bool(LINK.search(text))
    if SECRET_REQUEST.search(text):
        reasons.append("beder om koder eller kortoplysninger")
    if has_link and PAYMENT.search(text):
        reasons.append("beder om betaling via et link")
    if has_link and URGENCY.search(text):
        reasons.append("presser på med tid og har et link")
    if reasons:
        return Explanation("advarsel", None, True, True, reasons,
                           PLAIN["advarsel"] + " Brevet " + " og ".join(reasons) + ". "
                           "Klik ikke på linket, og giv aldrig koder eller kortoplysninger. "
                           "Kontakt afsenderen via kontaktoplysninger, du selv kender.")

    action = next((name for name, pattern in ACTIONS if pattern.search(text)), "uklar")
    deadline = _pick_deadline(text, action)
    confident = action != "uklar" and (deadline is not None or action == "ingen")
    plain = PLAIN[action]
    if deadline:
        plain += f" Datoen er {deadline.day}. {list(MONTHS)[deadline.month - 1]} {deadline.year}."
    elif action not in ("ingen", "uklar"):
        plain += " Jeg kan ikke finde en sikker dato. Læs brevet igen eller spørg nogen, du stoler på."
    if not confident:
        plain += " Er du i tvivl, så kontakt afsenderen via kontaktoplysninger, du selv kender."
    return Explanation(action, deadline.isoformat() if deadline else None, False, confident,
                       [f"handling genkendt: {action}"], plain)
