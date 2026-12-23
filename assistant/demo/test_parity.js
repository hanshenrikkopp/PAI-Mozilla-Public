// Parity test: JS port vs Python S1/S4r on every P-016 and P-001 notice.
// Run: python3 assistant/demo/dump_expected.py && node assistant/demo/test_parity.js
"use strict";
const R = require("./pai_rules.js");
const items = require("./parity_expected.json");
let bad = 0;
if (items.length !== 262) { bad++; console.log(`expected 262 notices, found ${items.length}`); }
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
for (const it of items) {
  for (const sys of ["s1", "s4r"]) {
    const got = R[sys](it.text), exp = it[sys];
    for (const k of Object.keys(exp)) {
      if (!same(got[k], exp[k])) { bad++; if (bad <= 10) console.log(it.file, it.id, sys, k, "\n  js:", JSON.stringify(got[k]), "\n  py:", JSON.stringify(exp[k])); }
    }
  }
}
console.log(`${items.length} notices x 2 systems, ${bad} field differences`);
process.exit(bad ? 1 : 0);
