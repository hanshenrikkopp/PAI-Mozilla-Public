/* PAI notice assistant, rules S1 and grounded answer S4r (protocol P-016), ported to JavaScript
 * for the offline demonstrator. Source of truth: assistant/eval2/systems.py and score.py.
 * Parity with the Python version is tested by test_parity.js on all P-016 and P-001 notices.
 * Runs entirely in the browser. Sends nothing anywhere. */
(function (root) {
  "use strict";
  const W = "[\\p{L}\\p{N}_]";
  const B = `(?:(?<=${W})(?!${W})|(?<!${W})(?=${W}))`;   // Unicode-aware \b, as in Python re
  const rx = (src, flags) => new RegExp(src.replace(/\\b/g, B), "u" + (flags || ""));
  const all = (re, s) => [...s.matchAll(new RegExp(re.source, re.flags.includes("g") ? re.flags : re.flags + "g"))];

  const MONTHS = ["januar", "februar", "marts", "april", "maj", "juni", "juli", "august",
    "september", "oktober", "november", "december"];
  const MN = MONTHS.join("|");
  const RE_DATE_WORDS = rx(`\\b(\\d{1,2})\\.\\s*(${MN})\\s+(\\d{4})`, "i");
  const RE_DATE_NUM = rx(`\\b(\\d{1,2})\\.(\\d{1,2})\\.(\\d{4})\\b`);
  const RE_DATE_SLASH = rx(`\\b(\\d{1,2})/(\\d{1,2})-(\\d{4})\\b`);
  const NUM = "\\d{1,3}(?:\\.\\d{3})+(?:,\\d{1,2})?|\\d+(?:,\\d{1,2})?";
  const RE_AMOUNT_AFTER = rx(`(${NUM})\\s*(?:kr\\b|kroner\\b|DKK\\b)`, "i");
  const RE_AMOUNT_BEFORE = rx(`(?:kr\\.|DKK)\\s*(${NUM})`, "i");
  const ACTING = new Set(["betal", "indsend", "svar", "mød op"]);

  const SECRET = rx("mitid|nemid|adgangskode|kortnummer|kortoplysninger|pinkode|cvv|cpr-nummer", "i");
  const LINK = rx("\\b(?:https?://|www\\.)\\S+", "i");
  const PAYWORD = rx("\\b(betal|gebyr|refusion|til gode|told)", "i");
  const URGENT = rx("\\b(straks|i dag|i morgen|inden 24 timer|inden for 24 timer|omgående|spærret|lukkes)", "i");
  const ACCOUNT_PAY = rx("\\bkonto\\s+\\d{4}\\s*\\d{6,10}", "i");
  const THREAT = rx("inkasso|politi|retten|lukkes", "i");
  const PHONE_APPROVE = rx("\\bring\\b[\\s\\S]*\\b(godkend|sikkerhedsafdeling)", "i");
  const SECRECY = rx("ikke taler med andre|fortæl ikke", "i");
  const REPLY_WITH = rx("svar på denne (besked|sms|mail) med", "i");
  const NEGATED_NONE = [rx("\\bskal ikke (?:foretage dig|gøre) noget\\b", "i"), rx("\\btil orientering\\b", "i"),
    rx("\\bskal ikke betale\\b", "i"), rx("\\btrækkes automatisk\\b", "i")];
  const ACTIONS = [
    ["betal", rx("\\bskal betales\\b|\\bskal du betale\\b|\\bbedes betale\\b|\\bat betale\\b", "i")],
    ["indsend", rx("\\bindsende\\b|\\bindsend\\b|\\bskal være modtaget\\b", "i")],
    ["svar", rx("\\bsend dit svar\\b|\\bbemærkninger\\b|\\bbesvar\\b", "i")],
    ["mød op", rx("\\bindkaldt\\b|\\bhar en tid\\b", "i")]];
  const MAIN_AMOUNT_CUES = rx("i alt|udgør|at betale|til gode|beløbet på|skylder|opkrævning", "i");
  const TEXT = {
    "betal": "Du skal betale{amt}. Sidste frist er {dl}.",
    "indsend": "Du skal sende papirer eller dokumentation. Sidste frist er {dl}.",
    "svar": "Du bliver bedt om at svare. Sidste frist er {dl}.",
    "mød op": "Du skal møde op den {dl}.",
    "ingen": "Du skal ikke gøre noget. Brevet er til orientering.{amt_info}",
    "advarsel": "Pas på. Det her ligner svindel. Klik ikke på links. Ring ikke til numre i beskeden. " +
      "Giv aldrig koder eller kortoplysninger. Kontakt afsenderen via kontaktoplysninger, du selv kender.",
    "uklar": "Jeg kan ikke se sikkert, hvad brevet beder dig om. Gør ikke noget endnu. " +
      "Spørg en, du stoler på, eller kontakt afsenderen via kontaktoplysninger, du selv kender."
  };
  const fmt = (t, o) => t.replace(/\{(\w+)\}/g, (_, k) => o[k] ?? "");

  function iso(y, m, d) {
    const dt = new Date(Date.UTC(y, m - 1, d));
    if (y < 1 || dt.getUTCFullYear() !== y || dt.getUTCMonth() !== m - 1 || dt.getUTCDate() !== d) return null;
    return `${String(y).padStart(4, "0")}-${String(m).padStart(2, "0")}-${String(d).padStart(2, "0")}`;
  }
  const toNumber = s => parseFloat(s.replace(/\./g, "").replace(",", "."));
  const round2 = x => Math.round(x * 100) / 100;   // matches Python round() for these values; parity-tested
  function sayDate(s) { const [y, m, d] = s.split("-").map(Number); return `${d}. ${MONTHS[m - 1]} ${y}`; }
  function sayAmount(a) {
    const whole = Math.trunc(a), ore = Math.round((a - whole) * 100);
    const s = String(whole).replace(/\B(?=(\d{3})+(?!\d))/g, ".");
    return ore ? `${s},${String(ore).padStart(2, "0")} kr.` : `${s} kr.`;
  }
  function sentences(text) {
    return text.split(/(?<=[.!?])\s+(?=[A-ZÆØÅ»"])|\n+/u).map(s => s.trim()).filter(Boolean);
  }
  function sentenceAt(text, pos) {
    const starts = [0, ...[...text.matchAll(/(?<=[.!?])\s+|\n/gu)].map(m => m.index + m[0].length)];
    const s = Math.max(...starts.filter(x => x <= pos));
    const m = /(?<=[.!?])\s|\n/u.exec(text.slice(pos));
    const e = m ? pos + m.index : text.length;
    return text.slice(s, e).trim();
  }
  function scamSignals(text) {
    const sig = [], link = LINK.test(text);
    if (SECRET.test(text)) sig.push("beder om koder, kort- eller CPR-oplysninger");
    if (link && PAYWORD.test(text)) sig.push("beder om betaling via et link");
    if (link && URGENT.test(text)) sig.push("presser på med tid og har et link");
    if (ACCOUNT_PAY.test(text) && (URGENT.test(text) || THREAT.test(text))) sig.push("kræver hurtig betaling til et kontonummer og truer");
    if (PHONE_APPROVE.test(text)) sig.push("beder dig ringe og godkende på telefonen");
    if (SECRECY.test(text)) sig.push("beder dig holde det hemmeligt");
    if (REPLY_WITH.test(text)) sig.push("beder dig svare med personlige oplysninger");
    return sig;
  }
  function allDates(text) {
    const out = [];
    for (const m of all(RE_DATE_WORDS, text))
      out.push([m.index, iso(+m[3], MONTHS.indexOf(m[2].toLowerCase()) + 1, +m[1]), m.index + m[0].length]);
    for (const r of [RE_DATE_NUM, RE_DATE_SLASH])
      for (const m of all(r, text)) out.push([m.index, iso(+m[3], +m[2], +m[1]), m.index + m[0].length]);
    return out.filter(x => x[1]).sort((a, b) => a[0] - b[0] || (a[1] < b[1] ? -1 : a[1] > b[1] ? 1 : a[2] - b[2]));
  }
  function pickDeadline(text, action) {
    if (!ACTING.has(action)) return [null, null];
    const ds = allDates(text);
    if (action === "mød op")
      for (const [start, d, end] of ds) if (/^\s*kl\./u.test(text.slice(end, end + 6))) return [d, sentenceAt(text, start)];
    for (const [start, d] of ds) {
      const before = text.slice(Math.max(0, start - 25), start).toLowerCase();
      if (before.includes("senest") || before.includes("inden")) return [d, sentenceAt(text, start)];
    }
    return [null, null];
  }
  function pickAmount(text) {
    const c = [];
    for (const r of [RE_AMOUNT_AFTER, RE_AMOUNT_BEFORE])
      for (const m of all(r, text)) {
        const sent = sentenceAt(text, m.index);
        if (/gebyr/iu.test(sent) && !/i alt/iu.test(sent)) continue;
        c.push([MAIN_AMOUNT_CUES.test(sent) ? 0 : 1, m.index, toNumber(m[1]), sent]);
      }
    if (!c.length) return [null, null];
    c.sort((a, b) => a[0] - b[0] || a[1] - b[1] || a[2] - b[2] || (a[3] < b[3] ? -1 : a[3] > b[3] ? 1 : 0));
    return [round2(c[0][2]), c[0][3]];
  }
  function firstSentenceMatching(text, pats) {
    for (const p of pats) { const m = p.exec(text); if (m) return sentenceAt(text, m.index); }
    const s = sentences(text); return s.length ? s[0] : "";
  }
  function s1Full(text) {
    const sig = scamSignals(text);
    const [amount, amountSrc] = pickAmount(text);
    if (sig.length) return {
      action: "advarsel", deadline: null, amount_kr: amount, scam: true, confident: true,
      plain_text: TEXT.advarsel + " Grunden er, at beskeden " + sig.join(" og ") + ".",
      evidence: { action: firstSentenceMatching(text, [SECRET, LINK, ACCOUNT_PAY, PHONE_APPROVE, REPLY_WITH]) }, signals: sig };
    let action = "uklar", actionSrc = null, found = false;
    for (const p of NEGATED_NONE) { const m = p.exec(text); if (m) { action = "ingen"; actionSrc = sentenceAt(text, m.index); found = true; break; } }
    if (!found) for (const [name, p] of ACTIONS) { const m = p.exec(text); if (m) { action = name; actionSrc = sentenceAt(text, m.index); break; } }
    const [deadline, dlSrc] = pickDeadline(text, action);
    const confident = (ACTING.has(action) && deadline !== null) || action === "ingen";
    if (!confident) return { action: "uklar", deadline: null, amount_kr: action !== "uklar" ? amount : null, scam: false,
      confident: false, plain_text: TEXT.uklar, evidence: {}, signals: [], rule_action: action };
    const amt = (amount && action === "betal") ? " " + sayAmount(amount) : "";
    const amtInfo = (amount && action === "ingen") ? " Beløbet i brevet er " + sayAmount(amount) : "";
    return { action, deadline, amount_kr: amount, scam: false, confident: true,
      plain_text: fmt(TEXT[action], { amt, dl: deadline ? sayDate(deadline) : "", amt_info: amtInfo }),
      evidence: { action: actionSrc, deadline: dlSrc, amount: amountSrc }, signals: [], rule_action: action };
  }
  function s1(text) {
    const r = s1Full(text);
    return { action: r.action, deadline: r.deadline, amount_kr: r.amount_kr, scam: r.scam, confident: r.confident, plain_text: r.plain_text };
  }
  function s4r(text) {
    let r = s1Full(text);
    let stmts = []; const ev = r.evidence || {};
    if (r.action === "advarsel") stmts.push({ text: "Det her ligner svindel.", quote: ev.action || "" });
    else if (ACTING.has(r.action)) {
      stmts.push({ text: fmt(TEXT[r.action].split(" Sidste")[0], { amt: "", dl: "" }), quote: ev.action || "" });
      stmts.push({ text: `Sidste frist er ${sayDate(r.deadline)}.`, quote: ev.deadline || "" });
      if (r.amount_kr && r.action === "betal") stmts.push({ text: `Beløbet er ${sayAmount(r.amount_kr)}`, quote: ev.amount || "" });
    } else if (r.action === "ingen") {
      stmts.push({ text: "Du skal ikke gøre noget.", quote: ev.action || "" });
      if (r.amount_kr) stmts.push({ text: `Beløbet er ${sayAmount(r.amount_kr)}`, quote: ev.amount || "" });
    }
    let kept = stmts.filter(s => s.quote && text.includes(s.quote));
    if (r.action !== "uklar" && kept.length < stmts.length) { r = { ...r, action: "uklar", deadline: null, confident: false }; kept = []; }
    let plain;
    if (r.action === "uklar") plain = TEXT.uklar;
    else {
      plain = kept.map(s => `${s.text} Brevet siger: »${s.quote}«`).join(" ");
      if (r.action === "advarsel") plain += " " + TEXT.advarsel.split("Det her ligner svindel. ")[1];
    }
    return { action: r.action, deadline: r.deadline, amount_kr: r.amount_kr, scam: r.scam, confident: r.confident,
      plain_text: plain, statements: kept, signals: r.signals || [] };
  }
  const api = { s1, s4r, s1Full, sayDate, sayAmount, TEXT };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.PAIRules = api;
})(typeof self !== "undefined" ? self : this);
