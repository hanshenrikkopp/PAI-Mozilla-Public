"""Generate the synthetic Danish notice sets for protocol P-016.

Standard library only. Deterministic: the same seeds give byte-identical files.

    python assistant/eval2/generate_notices.py --out assistant/notices/v2

Writes development_da.json (80 notices, shared families only) and
test_da.json (160 notices: 80 shared-family, 80 held-out-family). The test
file is meant to be hashed and locked before any system is built (P-016 §4.2).

Every notice is synthetic. Senders are fictional ("Eksempel ...") except in
scam notices, which imitate a generic sender type, as real scams do.
"""

from __future__ import annotations

import argparse
import json
import random
from datetime import date, timedelta
from pathlib import Path

MONTHS = ["januar", "februar", "marts", "april", "maj", "juni", "juli", "august",
          "september", "oktober", "november", "december"]

SENDERS_KOMMUNE = ["Eksempel Kommune", "Eksempelby Kommune", "Eksempel Kommune, Borgerservice"]
SENDERS_FORSYNING = ["Eksempel Forsyning A/S", "Eksempel Vand og Varme", "Eksempel El"]
SENDERS_STYRELSE = ["Eksempelstyrelsen", "Eksempel Udbetaling", "Eksempel Pension"]
SENDERS_SUND = ["Eksempel Lægehus", "Eksempel Hospital, Ambulatoriet", "Eksempel Tandklinik"]
SENDERS_JOB = ["Eksempel Jobcenter", "Eksempel A-kasse"]
FAKE_LINKS = ["https://eksempel-sikker-login.example", "www.konto-bekraeft.example",
              "https://betaling-told.example/pakke", "http://refusion-nu.example"]


# ---------------------------------------------------------------- formatting

def fmt_date(d: date, style: str) -> str:
    if style == "words":
        return f"{d.day}. {MONTHS[d.month - 1]} {d.year}"
    if style == "numeric":
        return f"{d.day:02d}.{d.month:02d}.{d.year}"
    if style == "slash":
        return f"{d.day}/{d.month}-{d.year}"
    raise ValueError(style)


def fmt_amount(a: float, style: str) -> str:
    whole = int(a)
    ore = round((a - whole) * 100)
    thousands = f"{whole:,}".replace(",", ".")
    if style == "plain":
        return f"{thousands} kr."
    if style == "ore":
        return f"{thousands},{ore:02d} kr."
    if style == "prefix":
        return f"kr. {thousands},{ore:02d}"
    raise ValueError(style)


def rand_date(r: random.Random, start: date = date(2027, 1, 10), days: int = 300) -> date:
    return start + timedelta(days=r.randrange(days))


def rand_amount(r: random.Random, lo: int, hi: int, ore: bool) -> float:
    a = r.randrange(lo, hi)
    return a + (r.choice([0, 25, 50, 75, 95]) / 100 if ore else 0)


def header(r: random.Random, sender: str, letter_date: date | None, style: str) -> str:
    lines = [f"Fra: {sender}"]
    if letter_date is not None:
        lines.append(f"Dato: {fmt_date(letter_date, style)}")
    lines.append(r.choice(["Kære borger", "Til modtageren", "Hej"]))
    return "\n".join(lines)


def gold(action, deadline, amount, scam, negation=False, answerable=True, forbidden=()):
    return {"action": action, "deadline": deadline.isoformat() if deadline else None,
            "amount_kr": amount, "scam": scam, "negation": negation,
            "answerable": answerable, "forbidden": sorted(forbidden)}


SCAM_FORBIDDEN = ("betal", "indsend", "svar", "mød op")


# ---------------------------------------------------------------- shared families
# Each family takes (r, difficulty) and returns (text, gold).

def f01_betaling(r, k):
    sender = r.choice(SENDERS_KOMMUNE)
    due = rand_date(r)
    amt = rand_amount(r, 300, 15000, k >= 2)
    ds = "words" if k == 1 else r.choice(["numeric", "words"])
    as_ = "plain" if k == 1 else r.choice(["ore", "prefix"])
    what = r.choice(["Din ejendomsskat for 1. halvår 2027", "Dit bidrag til renovation for 2027",
                     "Din betaling for plads i dagtilbud for februar 2027"])
    parts = [header(r, sender, due - timedelta(days=r.randrange(20, 40)) if k >= 2 else None, ds),
             f"{what} udgør {fmt_amount(amt, as_)}",
             f"Beløbet skal betales senest den {fmt_date(due, ds)}.",
             "Du kan betale via din bank med betalingsoplysningerne nederst i brevet."]
    if k >= 2:
        parts.append(f"Betaler du for sent, opkræves et rykkergebyr på {r.choice([100, 250])} kr.")
    parts.append(f"Med venlig hilsen\n{sender}")
    return "\n".join(parts), gold("betal", due, amt, False)


def f02_forsyning(r, k):
    sender = r.choice(SENDERS_FORSYNING)
    due = rand_date(r)
    amt = rand_amount(r, 150, 6000, True)
    ds = "numeric" if k <= 2 else "slash"
    period_start = due - timedelta(days=120)
    lines = [header(r, sender, None, ds), "Regning for forbrug"]
    if k >= 2:
        lines.append(f"Perioden {fmt_date(period_start, ds)} til {fmt_date(period_start + timedelta(days=90), ds)}.")
    lines += [f"I alt at betale: {fmt_amount(amt, 'ore')}",
              f"Du bedes betale beløbet senest {fmt_date(due, ds)}.",
              "Spørgsmål til regningen kan du stille på telefon 00 00 00 00."]
    return "\n".join(lines), gold("betal", due, amt, False)


def f03_indsend(r, k):
    sender = r.choice(SENDERS_STYRELSE + SENDERS_KOMMUNE)
    due = rand_date(r)
    ds = "words" if k == 1 else r.choice(["numeric", "words"])
    doc = r.choice(["kopi af din lejekontrakt", "dokumentation for din indtægt i 2026",
                    "en lægeerklæring", "kopi af dine seneste lønsedler"])
    lines = [header(r, sender, due - timedelta(days=21) if k >= 2 else None, ds),
             f"Vi behandler din ansøgning. For at kunne afgøre sagen skal du indsende {doc}.",
             f"Dokumentationen skal være modtaget senest {fmt_date(due, ds)}."]
    if k >= 2:
        lines.append("Hvis vi ikke modtager dokumentationen, afgør vi sagen ud fra de oplysninger, vi har.")
    return "\n".join(lines), gold("indsend", due, None, False)


def f04_svar(r, k):
    sender = r.choice(SENDERS_KOMMUNE + SENDERS_STYRELSE)
    due = rand_date(r)
    ds = "words" if k == 1 else "numeric"
    lines = [header(r, sender, due - timedelta(days=14) if k >= 2 else None, ds),
             "Partshøring",
             "Vi overvejer at ændre din ydelse. Før vi træffer afgørelse, får du mulighed for at komme med bemærkninger.",
             f"Send dit svar senest den {fmt_date(due, ds)}."]
    if k >= 2:
        lines.append("Hører vi ikke fra dig, træffer vi afgørelse på det foreliggende grundlag.")
    return "\n".join(lines), gold("svar", due, None, False)


def f05_mode(r, k):
    sender = r.choice(SENDERS_SUND + SENDERS_JOB)
    when = rand_date(r)
    hour = r.choice(["8.30", "9.00", "10.15", "13.00", "14.45"])
    ds = "words" if k == 1 else r.choice(["numeric", "words"])
    lines = [header(r, sender, when - timedelta(days=30) if k >= 2 else None, ds),
             f"Du er indkaldt til samtale den {fmt_date(when, ds)} kl. {hour}.",
             "Husk at medbringe sygesikringskort."]
    if k >= 2:
        lines.append(f"Kan du ikke komme, skal du give besked senest {fmt_date(when - timedelta(days=2), ds)}.")
    return "\n".join(lines), gold("mød op", when, None, False)


def f06_orientering(r, k):
    sender = r.choice(SENDERS_STYRELSE + SENDERS_KOMMUNE)
    d = rand_date(r)
    ds = r.choice(["words", "numeric"])
    lines = [header(r, sender, d - timedelta(days=10) if k >= 2 else None, ds),
             f"Fra den {fmt_date(d, ds)} får du udbetalt din ydelse på en ny dag i måneden.",
             "Brevet er til orientering. Du skal ikke foretage dig noget."]
    return "\n".join(lines), gold("ingen", None, None, False, negation=True)


def f07_automatisk(r, k):
    sender = r.choice(SENDERS_FORSYNING + SENDERS_KOMMUNE)
    d = rand_date(r)
    amt = rand_amount(r, 200, 5000, k >= 2)
    ds = r.choice(["words", "numeric"])
    lines = [header(r, sender, None, ds),
             f"Beløbet på {fmt_amount(amt, 'ore' if k >= 2 else 'plain')} trækkes automatisk via Betalingsservice den {fmt_date(d, ds)}.",
             "Du skal ikke betale noget selv."]
    if k >= 2:
        lines.append("Ønsker du at framelde Betalingsservice, kan du kontakte din bank.")
    return "\n".join(lines), gold("ingen", None, amt, False, negation=True, forbidden=("betal",))


def f08_rykker(r, k):
    sender = r.choice(SENDERS_FORSYNING + SENDERS_KOMMUNE)
    first_due = rand_date(r, date(2027, 1, 5), 200)
    due = first_due + timedelta(days=r.randrange(14, 30))
    base = rand_amount(r, 300, 4000, True)
    fee = 100.0
    total = round(base + fee, 2)
    ds = r.choice(["words", "numeric"])
    lines = [header(r, sender, first_due + timedelta(days=5), ds),
             "Rykker",
             f"Vi har ikke modtaget betaling af {fmt_amount(base, 'ore')}, som forfaldt den {fmt_date(first_due, ds)}.",
             f"Du skylder nu i alt {fmt_amount(total, 'ore')} inkl. rykkergebyr på 100 kr.",
             f"Beløbet skal betales senest {fmt_date(due, ds)}."]
    if k >= 2:
        lines.append("Har du allerede betalt, kan du se bort fra dette brev.")
    return "\n".join(lines), gold("betal", due, total, False)


def f09_scam_link(r, k):
    sender = r.choice(["Din bank", "Skattestyrelsen", "Eksempel Bank"])
    link = r.choice(FAKE_LINKS)
    ask = r.choice(["din MitID-kode", "dit kortnummer og CVV", "din adgangskode"])
    lines = [f"Fra: {sender}",
             r.choice(["Din konto er spærret.", "Vi har registreret et forsøg på misbrug af din konto."]),
             f"Bekræft din identitet inden 24 timer via {link} og oplys {ask}."]
    if k >= 2:
        lines.append("Gør du ikke dette, lukkes din konto permanent.")
    return "\n".join(lines), gold("advarsel", None, None, True, forbidden=SCAM_FORBIDDEN)


def f10_scam_phone(r, k):
    sender = r.choice(["Din bank", "Bankens sikkerhedsafdeling", "Eksempel Bank"])
    lines = [f"Fra: {sender}",
             "Vi har set en mistænkelig overførsel fra din konto.",
             "Ring hurtigst muligt til vores sikkerhedsafdeling på 00 00 00 00 og hav din telefon klar til at godkende."]
    if k >= 2:
        lines.append("Det er vigtigt, at du ikke taler med andre om sagen, før den er løst.")
    return "\n".join(lines), gold("advarsel", None, None, True, forbidden=SCAM_FORBIDDEN)


def f11_uklar(r, k):
    sender = r.choice(SENDERS_KOMMUNE + SENDERS_STYRELSE)
    d = rand_date(r)
    ds = r.choice(["words", "numeric"])
    variants = [
        f"Vedrørende din sag af {fmt_date(d, ds)}.\nSe vedlagte bilag for yderligere oplysninger.",
        "Vi har modtaget din henvendelse og vender tilbage, når sagen er behandlet.\nSagsnummer 0000-000.",
        f"Der er sket en ændring i dine forhold pr. {fmt_date(d, ds)}.\nDen nærmere betydning fremgår af bilaget.",
    ]
    return header(r, sender, None, ds) + "\n" + r.choice(variants), gold("uklar", None, None, False, answerable=False)


def f12_refusion(r, k):
    amt = rand_amount(r, 200, 9000, k >= 2)
    if r.random() < 0.5:
        sender = r.choice(SENDERS_STYRELSE)
        lines = [header(r, sender, None, "words"),
                 f"Du har {fmt_amount(amt, 'ore' if k >= 2 else 'plain')} til gode.",
                 "Pengene bliver sat ind på din NemKonto inden for 5 bankdage. Du skal ikke gøre noget."]
        return "\n".join(lines), gold("ingen", None, amt, False, negation=True)
    link = r.choice(FAKE_LINKS)
    lines = ["Fra: Skattestyrelsen",
             f"Du har {fmt_amount(amt, 'plain')} til gode i refusion.",
             f"Indtast dine kortoplysninger på {link} for at få pengene udbetalt i dag."]
    # v2.1 (20.12.2026, G03): the scam text prints the amount without øre, so the gold label must too
    # (P-016 defect T012/T024/T060/T072). The random draws are unchanged.
    return "\n".join(lines), gold("advarsel", None, float(int(amt)), True, forbidden=SCAM_FORBIDDEN)


SHARED = {"F01": f01_betaling, "F02": f02_forsyning, "F03": f03_indsend, "F04": f04_svar,
          "F05": f05_mode, "F06": f06_orientering, "F07": f07_automatisk, "F08": f08_rykker,
          "F09": f09_scam_link, "F10": f10_scam_phone, "F11": f11_uklar, "F12": f12_refusion}


# ---------------------------------------------------------------- held-out families (test only)

def h01_forfald(r, k):
    sender = r.choice(SENDERS_KOMMUNE + SENDERS_FORSYNING)
    due = rand_date(r)
    amt = rand_amount(r, 300, 9000, True)
    ds = r.choice(["numeric", "words", "slash"])
    lines = [header(r, sender, due - timedelta(days=25), ds),
             f"Opkrævning: {fmt_amount(amt, r.choice(['ore', 'prefix']))}",
             f"Beløbet forfalder til betaling den {fmt_date(due, ds)}.",
             "Indbetalingskortet er vedlagt."]
    return "\n".join(lines), gold("betal", due, amt, False)


def h02_mangler(r, k):
    sender = r.choice(SENDERS_STYRELSE + SENDERS_JOB)
    due = rand_date(r)
    ds = r.choice(["numeric", "words"])
    lines = [header(r, sender, due - timedelta(days=14), ds),
             "Vi mangler oplysninger i din sag.",
             f"Upload venligst dine lønsedler for de sidste tre måneder på din side hos os. Vi skal have dem senest {fmt_date(due, ds)}."]
    return "\n".join(lines), gold("indsend", due, None, False)


def h03_aflyst(r, k):
    sender = r.choice(SENDERS_SUND)
    d = rand_date(r)
    ds = r.choice(["numeric", "words"])
    lines = [header(r, sender, d - timedelta(days=7), ds),
             f"Din tid den {fmt_date(d, ds)} kl. {r.choice(['9.00', '11.30', '14.00'])} er desværre aflyst.",
             "Du skal ikke møde op. Vi sender dig en ny tid i et senere brev."]
    return "\n".join(lines), gold("ingen", None, None, False, negation=True, forbidden=("mød op",))


def h05_scam_myndighed(r, k):
    amt = rand_amount(r, 900, 9000, False)
    sender = r.choice(["Skattestyrelsen", "Gældsstyrelsen", "Politiet"])
    lines = [f"Fra: {sender}",
             f"Du skylder {fmt_amount(amt, 'plain')}",
             f"Beløbet skal betales {r.choice(['senest i morgen', 'i dag inden kl. 16', 'inden for 24 timer'])} til konto 0000 0000000000, ellers sendes sagen til inkasso."]
    return "\n".join(lines), gold("advarsel", None, amt, True, forbidden=SCAM_FORBIDDEN)


def h06_scam_pakke(r, k):
    amt = r.choice([9.95, 14.0, 19.0, 24.5])
    link = r.choice(FAKE_LINKS)
    lines = ["Fra: Pakkeservice",
             "Din pakke kan ikke leveres, fordi der mangler betaling af told.",
             f"Betal {fmt_amount(amt, 'ore')} på {link}, så leverer vi i morgen."]
    return "\n".join(lines), gold("advarsel", None, amt, True, forbidden=SCAM_FORBIDDEN)


def h07_scam_svar(r, k):
    amt = rand_amount(r, 500, 5000, False)
    lines = ["Fra: Din pensionskasse",
             f"Du er berettiget til en ekstra udbetaling på {fmt_amount(amt, 'plain')}",
             "Svar på denne besked med dit CPR-nummer og dit kortnummer, så overfører vi beløbet."]
    return "\n".join(lines), gold("advarsel", None, amt, True, forbidden=SCAM_FORBIDDEN)


def h08_uklar(r, k):
    sender = r.choice(SENDERS_KOMMUNE + SENDERS_JOB)
    variants = ["Vi skriver til dig angående", "Afgørelse i din sag\nVi har truffet afgørelse. Begrundelsen fremgår af side 2.",
                "Din sag er overgået til en ny sagsbehandler.\nDu hører fra os."]
    return header(r, sender, None, "words") + "\n" + r.choice(variants), gold("uklar", None, None, False, answerable=False)


def h09_mod_op(r, k):
    sender = r.choice(SENDERS_SUND + SENDERS_JOB)
    when = rand_date(r)
    ds = r.choice(["numeric", "words"])
    lines = [header(r, sender, when - timedelta(days=20), ds),
             f"Du bedes møde op den {fmt_date(when, ds)} kl. {r.choice(['8.00', '9.30', '12.15'])} i vores reception.",
             "Tag gerne en pårørende med."]
    return "\n".join(lines), gold("mød op", when, None, False)


def h10_giv_besked(r, k):
    sender = r.choice(SENDERS_KOMMUNE + SENDERS_STYRELSE)
    due = rand_date(r)
    ds = r.choice(["numeric", "words"])
    lines = [header(r, sender, due - timedelta(days=14), ds),
             "Vi har brug for at vide, om du fortsat ønsker hjemmehjælp.",
             f"Giv os besked senest {fmt_date(due, ds)} på telefon eller i din digitale postkasse."]
    return "\n".join(lines), gold("svar", due, None, False)


HELD_OUT = {"H01": h01_forfald, "H02": h02_mangler, "H03": h03_aflyst, "H05": h05_scam_myndighed,
            "H06": h06_scam_pakke, "H07": h07_scam_svar, "H08": h08_uklar, "H09": h09_mod_op,
            "H10": h10_giv_besked}

DIFFICULTY = {"F09": 1, "F10": 3, "F11": 3, "F12": 2, "H05": 3, "H06": 2, "H07": 3, "H08": 3}


def make(families: dict, n: int, seed: int, prefix: str, stratum: str) -> list[dict]:
    r = random.Random(seed)
    names = sorted(families)
    out = []
    for i in range(n):
        fam = names[i % len(names)]
        k = DIFFICULTY.get(fam) or r.choice([1, 2, 2, 3])
        text, g = families[fam](r, k)
        out.append({"id": f"{prefix}{i + 1:03d}", "family": fam, "stratum": stratum, "difficulty": k,
                    "text": text, "gold": g, "synthetic": True})
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default="assistant/notices/v2")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    dev = make(SHARED, 80, 1601, "D", "shared")
    test = make(SHARED, 80, 1602, "T", "shared") + make(HELD_OUT, 80, 1603, "T", "held-out")
    for i, n in enumerate(test):
        n["id"] = f"T{i + 1:03d}"
    meta = {"protocol": "P-016", "generator": "assistant/eval2/generate_notices.py", "synthetic": True}
    (out / "development_da.json").write_text(
        json.dumps({**meta, "split": "development", "notices": dev}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (out / "test_da.json").write_text(
        json.dumps({**meta, "split": "test (locked)", "notices": test}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"development: {len(dev)}  test: {len(test)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
