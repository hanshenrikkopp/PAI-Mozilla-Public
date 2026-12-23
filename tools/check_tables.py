"""Recompute the published result tables from the raw runs, without importing any project code.

    python tools/check_tables.py              check every table listed below; exit code 1 on any difference
    python tools/check_tables.py --self-test  also damage copies of the raw data and require that it is noticed

Covers P-002, P-004, P-005, P-007, P-008, P-009, P-010, P-017 and P-020 (evidence/sim/<protocol>/<run>/).
For each protocol it looks for duplicated runs, requires the same number of seeds in every configuration, and
compares table values with values recomputed from runs.jsonl, within the rounding of the table. The number of runs,
configurations, tables, table rows and compared values must equal the published numbers in EXPECTED, so a table or a
row that disappears is a difference too.

Not every table is recomputed: 25 of the 33 tables are. The other eight (listed in NOT_RECOMPUTED) and a few columns
(duty use, "Robust", "Helps") are only protected against missing tables and rows, not against wrong values.

What a pass means: the tables follow from the raw data. It says nothing about whether the simulation model is right,
and it is not independent validation: the check was written with AI assistance inside the project.
Standard library only.
"""
import argparse
import collections
import json
import math
import pathlib
import re
import shutil
import statistics
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
T975 = {10: 2.262157163, 20: 2.093024054, 30: 2.045229642}  # two-sided 95 % t quantile for n - 1 degrees of freedom
# Published size of each experiment. A deliberate new run or table needs a deliberate change here.
FIELDS = ("runs", "configurations", "tables", "table rows", "recomputed tables", "recomputed rows", "values")
EXPECTED = {
    "P-002": (1680, 168, 7, 176, 6, 144, 2160),
    "P-004": (4680, 468, 6, 144, 6, 144, 2592),
    "P-005": (6120, 612, 6, 144, 6, 144, 1872),
    "P-007": (15360, 512, 2, 64, 1, 32, 513),
    "P-008": (4320, 432, 3, 20, 1, 12, 433),
    "P-009": (600, 60, 2, 84, 1, 60, 420),
    "P-010": (1440, 48, 3, 76, 2, 72, 432),
    "P-017": (1080, 36, 2, 60, 1, 36, 540),
    "P-020": (1440, 72, 2, 108, 1, 72, 864),
}
NOT_RECOMPUTED = {
    "P-002": ["Sensitivity runs"], "P-007": ["Symbol sizes"], "P-008": ["Airtime", "Rule 2"], "P-009": ["Rules 1 and 2"],
    "P-010": ["Rule 2"], "P-017": ["Paired differences"], "P-020": ["Duration"]}
SIM_KEYS = ["scenario", "density", "n", "power", "sf", "k", "gain_db", "sigma_db", "capture", "seed"]


def run_dir(sim, protocol):
    dirs = [p for p in sorted((sim / protocol).iterdir()) if (p / "runs.jsonl").exists()]
    if len(dirs) != 1:
        raise SystemExit(f"{protocol}: expected one run folder, found {len(dirs)}")
    return dirs[0]


def load(sim, protocol):
    text = (run_dir(sim, protocol) / "runs.jsonl").read_text(encoding="utf-8")
    return [json.loads(line) for line in text.splitlines()]


def tables(text):
    """Split summary.md into tables: a list of (heading, header cells, list of row cells)."""
    found, heading, open_table = [], "", False
    for line in text.splitlines():
        if line.startswith("#"):
            heading, open_table = line, False
        elif line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if not open_table:
                found.append((heading, cells, []))
                open_table = True
            elif not set(line) <= set("|-: "):
                found[-1][2].append(cells)
        else:
            open_table = False
    return found


def group(rows, keys):
    out = collections.defaultdict(list)
    for r in rows:
        out[tuple(r[k] for k in keys)].append(r)
    return out


def signed(text):
    return [float(x.replace("−", "-").replace("+", "")) for x in re.findall(r"[-−+]?\d+(?:\.\d+)?", text)]


def unsigned(text):  # for ranges such as "57 (48–66)", where the dash is not a minus
    return [float(x) for x in re.findall(r"\d+(?:\.\d+)?", text)]


def mean_range(rows, field, factor=100):
    v = [r[field] * factor for r in rows if r[field] is not None]
    return (statistics.mean(v), min(v), max(v)) if v else (None, None, None)


def interval(values):
    if len(values) not in T975:
        return None, None, None  # an unexpected number of seeds is reported as a difference
    m = statistics.mean(values)
    h = T975[len(values)] * statistics.stdev(values) / math.sqrt(len(values))
    return m, m - h, m + h


class Check:
    def __init__(self, protocol, rows, keys):
        self.protocol, self.rows, self.values, self.bad = protocol, len(rows), 0, []
        self.tables, self.at, self.used, self.keys = [], None, set(), keys[:-1]
        seen = collections.Counter(tuple(json.dumps(r[k]) for k in keys) for r in rows)
        duplicates = sum(c - 1 for c in seen.values())
        per_configuration = collections.Counter(k[:-1] for k in seen)
        self.configurations, seeds = len(per_configuration), set(per_configuration.values())
        if duplicates:
            self.bad.append(f"{duplicates} duplicated rows")
        if len(seeds) != 1:
            self.bad.append(f"unequal number of seeds per configuration: {sorted(seeds)}")

    def table_rows(self, sim):
        """Yield (heading, header cells, row cells), and remember which rows are used in a comparison."""
        self.tables = tables((run_dir(sim, self.protocol) / "summary.md").read_text(encoding="utf-8"))
        for i, (heading, header, rows) in enumerate(self.tables):
            if len({tuple(cells) for cells in rows}) != len(rows):
                self.bad.append(f"{heading}: duplicated table rows")
            for j, cells in enumerate(rows):
                self.at = (i, j)
                yield heading, header, cells
        self.at = None

    def finish(self):
        """Compare the size of the experiment with the published size."""
        found = (self.rows, self.configurations, len(self.tables), sum(len(rows) for _, _, rows in self.tables),
                 len({i for i, _ in self.used}), len(self.used), self.values)
        for name, want, got in zip(FIELDS, EXPECTED[self.protocol], found):
            if want != got:
                self.bad.append(f"expected {want} {name}, found {got}")
        skipped = [h for i, (h, _, _) in enumerate(self.tables) if i not in {i for i, _ in self.used}]
        if len(skipped) != len(NOT_RECOMPUTED.get(self.protocol, [])) or not all(
                name in h for name, h in zip(NOT_RECOMPUTED.get(self.protocol, []), skipped)):
            self.bad.append(f"tables that were not recomputed: {skipped}")
        return self

    def equal(self, where, published, computed, step):
        """step is the last printed digit; half of it is rounding, 2 % more covers a tabulated t value of 2.045."""
        published, computed = list(published), list(computed)
        if self.at:
            self.used.add(self.at)
        if len(published) != len(computed):
            self.bad.append(f"{where}: {len(published)} published values, {len(computed)} computed")
            return
        for p, c in zip(published, computed):
            self.values += 1
            if c is None or abs(p - c) > step * 0.52:
                self.bad.append(f"{where}: published {p}, computed {None if c is None else round(c, 4)}")


def grid_heading(heading):
    m = re.match(r"## (D\d), SF(\d+)", heading)
    return (m[1], int(m[2])) if m else None


def p002(sim):
    rows = load(sim, "P-002")
    c = Check("P-002", rows, ["part", "density", "n", "power", "sf", "strategy", "sigma_db", "capture", "seed"])
    g = group([r for r in rows if r["part"] == "primary"], ["density", "sf", "n", "power", "strategy"])
    for heading, _, cell in c.table_rows(sim):
        if at := grid_heading(heading):
            rs = g[at + (float(cell[0]), cell[1], cell[2])]
            for col, field in ((3, "delivery_10min"), (4, "delivery_60min"), (5, "receipt_ratio"),
                               (6, "share_delayed_by_duty")):
                c.equal((at, cell[:3], field), unsigned(cell[col])[:3], mean_range(rs, field), 1)
            sent = unsigned(cell[7])
            for p, q, step in zip(sent, mean_range(rs, "transmissions", 1), (0.1, 1, 1)):
                c.equal((at, cell[:3], "transmissions"), [p], [q], step)
    return c


def p004(sim):
    rows = load(sim, "P-004")
    c = Check("P-004", rows, SIM_KEYS)
    g = group(rows, ["scenario", "density", "sf", "n", "power", "k", "gain_db"])
    for heading, _, cell in c.table_rows(sim):
        if at := grid_heading(heading):
            base = at + (float(cell[0]), cell[1])
            for col, field in ((4, "delivery_10min"), (5, "receipt_ratio")):
                for sc, text in zip("ACD", cell[col].split("→")):
                    place = (0, 0.0) if sc == "A" else (int(cell[2]), float(cell[3]))
                    c.equal((at, cell[:4], sc, field), unsigned(text)[:3], mean_range(g[(sc,) + base + place], field), 1)
    return c


def p005(sim):
    rows = load(sim, "P-005")
    c = Check("P-005", rows, SIM_KEYS)
    keys = ["scenario", "density", "sf", "n", "power", "k", "gain_db"]
    g = group(rows, keys)
    # By protocol, the business traffic of scenario F is not simulated in P-005 but taken from P-004 scenario B.
    p004_b = group([r for r in load(sim, "P-004") if r["scenario"] == "B"], keys)
    for heading, _, cell in c.table_rows(sim):
        if at := grid_heading(heading):
            base, place = at + (float(cell[2]), cell[3]), (int(cell[0]), float(cell[1]))
            for col, field, scenarios in ((4, "delivery_10min", ["A", "D", "E", "F", "F90"]),
                                          (5, "receipt_ratio", ["A", "D", "E", "F", "F90"]),
                                          (6, "biz_delivery", ["D", "E", "F"])):
                computed = []
                for sc in scenarios:
                    if field == "biz_delivery" and sc == "F":
                        rs = p004_b[("B",) + base + place]
                    else:
                        rs = g[(sc,) + base + ((0, 0.0) if sc == "A" else place)]
                    computed.append(mean_range(rs, field)[0])
                c.equal((at, cell[:4], field), unsigned(cell[col]), computed, 1)
    return c


def p007(sim):
    rows = load(sim, "P-007")
    c = Check("P-007", rows, ["message", "encoding", "level", "family", "damage", "seed"])
    g = group(rows, ["message", "encoding", "level", "family", "damage"])
    names = {"Blur": "blur", "Noise": "noise", "Occlusion": "occlusion", "Low resolution": "lowres"}
    for heading, header, cell in c.table_rows(sim):
        if "Verified-read" in heading:
            for i, name in enumerate(header):
                if name in names:
                    published = unsigned(cell[i])
                    c.equal((cell[:3], name), published,
                            [mean_range(g[(cell[0], cell[1], cell[2], names[name], d)], "verified_read")[0]
                             for d in range(len(published))], 1)
    c.equal("false verifications", [0], [sum(r["false_verification"] for r in rows)], 0)
    return c


def p008(sim):
    rows = load(sim, "P-008")
    c = Check("P-008", rows, ["message", "protocol", "codec", "snr_db", "seed"])
    g = group(rows, ["message", "protocol", "codec", "snr_db"])
    for heading, header, cell in c.table_rows(sim):
        if "Verified-read" in heading:
            for i in range(2, len(header)):
                c.equal((cell[:2], header[i]), unsigned(cell[i]),
                        [mean_range(g[(cell[0], cell[1], header[i], snr)], "verified_read")[0]
                         for snr in (None, 20, 10, 5)], 1)
    c.equal("false verifications", [0], [sum(r["false_verification"] for r in rows)], 0)
    return c


def p009(sim):
    rows = load(sim, "P-009")
    c = Check("P-009", rows, ["density", "n", "power", "strategy", "seed"])
    g = group(rows, ["density", "n", "power", "strategy"])
    for _, header, cell in c.table_rows(sim):
        if header[:4] == ["Density", "n", "Power", "Strategy"]:
            rs = g[(cell[0], float(cell[1]), cell[2], cell[3])]
            for col, field in ((4, "delivery_10min"), (5, "receipt_ratio")):
                for p, q, step in zip(unsigned(cell[col]), mean_range(rs, field), (0.1, 1, 1)):
                    c.equal((cell[:4], field), [p], [q], step)
            c.equal((cell[:4], "airtime"), unsigned(cell[7])[:1], mean_range(rs, "airtime_total_s", 1)[:1], 1)
    return c


def p010(sim):
    rows = load(sim, "P-010")
    c = Check("P-010", rows, ["density", "n", "power", "households", "strategy", "seed"])
    g = group(rows, ["density", "n", "households", "strategy"])
    for heading, header, cell in c.table_rows(sim):
        plain = header[:4] == ["Density", "n", "Households", "Strategy"]
        if not plain and "Rule 1" not in heading:
            continue
        key = (cell[0], float(cell[1]), int(cell[2]))
        first = {r["seed"]: r for r in g[key + (cell[3],)]}
        for col, field in ((4, "delivery_10min"), (5, "receipt_ratio")):
            if plain:
                v = [r[field] * 100 for r in first.values()]
            else:  # paired difference: collective receipts minus ordinary receipts, seed by seed
                other = {r["seed"]: r for r in g[key + (cell[3] + "-C",)]}
                v = [(other[s][field] - first[s][field]) * 100 for s in first if s in other]
            c.equal((cell[:4], "plain" if plain else "paired", field), signed(cell[col])[:3], interval(v), 0.1)
    return c


def with_intervals(protocol, id_header, unique, key, fields):
    def check(sim):
        rows = load(sim, protocol)
        c = Check(protocol, rows, unique)
        g = group(rows, key[0])
        for _, header, cell in c.table_rows(sim):
            if header[:5] == id_header:
                rs = g[key[1](cell)]
                for col, field in enumerate(fields, start=5):
                    if field:
                        c.equal((cell[:5], field), signed(cell[col])[:3], interval([r[field] * 100 for r in rs]), 0.1)
        return c
    return check


p017 = with_intervals(
    "P-017", ["Area", "n", "N", "H", "Strategy"], ["area", "n", "power", "households", "h", "strategy", "seed"],
    (["area", "n", "households", "h", "strategy"], lambda c: (c[0], float(c[1]), int(c[2]), int(c[3]), c[4])),
    ["delivery_10min", "receipt_ratio", "worst_decile_delivery_10min", "equity_gap", "delivery_60min"])
p020 = with_intervals(
    "P-020", ["Area", "H", "Channels", "Failed", "Demand"],
    ["area", "n", "h", "channels", "fail", "demand", "strategy", "households", "seed"],
    (["area", "h", "channels", "fail", "demand"],
     lambda c: (c[0], int(c[1]), c[2], round(signed(c[3])[0] / 100, 4), c[4])),
    ["delivery_10min", "receipt_ratio", "worst_decile_delivery_10min", "delivery_60min"])
CHECKS = {"P-002": p002, "P-004": p004, "P-005": p005, "P-007": p007, "P-008": p008, "P-009": p009, "P-010": p010,
          "P-017": p017, "P-020": p020}


def run_check(protocol, sim):
    return CHECKS[protocol](sim).finish()


def self_test(sim):
    """Every kind of damage below must be noticed; otherwise the check itself is broken.

    In all nine experiments: one missing configuration, and for each of the 33 tables one missing row and the whole
    table missing. In P-009 and P-010 also: a changed value, a duplicated run and a missing run.
    """
    def change_value(rows):
        rows[0]["receipt_ratio"] = 1 - rows[0]["receipt_ratio"]

    def duplicate_run(rows):
        rows[1] = dict(rows[0])

    def drop_run(rows):
        rows.pop()

    def drop_configuration(rows):
        last = [rows[-1][k] for k in keys]
        rows[:] = [r for r in rows if [r[k] for k in keys] != last]

    def without(text, number, row):
        """Remove one row (row = 0, 1, ...) or the whole table (row = None) from the text of summary.md."""
        kept, current, line_in_table = [], -1, None
        for line in text.splitlines():
            if line.startswith("|"):
                line_in_table = 0 if line_in_table is None else line_in_table + 1
                current += line_in_table == 0
                if current == number and (row is None or line_in_table == row + 2):
                    continue
            else:
                line_in_table = None
            kept.append(line)
        return "\n".join(kept) + "\n"

    failed, count = [], 0

    def expect_noticed(what, folder):
        nonlocal count
        count += 1
        if not run_check(protocol, folder).bad:
            failed.append(what)
            print(f"self-test {protocol}, {what}: NOT NOTICED")

    for protocol in CHECKS:
        with tempfile.TemporaryDirectory() as d:
            copy = pathlib.Path(d)
            for name in {protocol, "P-004"} if protocol == "P-005" else {protocol}:
                (copy / name / "run1").mkdir(parents=True)
                for file in ("runs.jsonl", "summary.md"):
                    shutil.copy(run_dir(sim, name) / file, copy / name / "run1" / file)
            intact = run_check(protocol, copy)
            keys = intact.keys  # used by drop_configuration
            if intact.bad:
                failed.append(f"{protocol}: the undamaged copy does not pass")
            runs, summary = copy / protocol / "run1" / "runs.jsonl", copy / protocol / "run1" / "summary.md"
            raw, text = runs.read_bytes(), summary.read_text(encoding="utf-8")
            raw_damage = [drop_configuration]
            if protocol in ("P-009", "P-010"):
                raw_damage += [change_value, duplicate_run, drop_run]
            for damage in raw_damage:
                rows = load(copy, protocol)
                damage(rows)
                runs.write_text("\n".join(map(json.dumps, rows)) + "\n", encoding="utf-8")
                expect_noticed(damage.__name__, copy)
            runs.write_bytes(raw)
            for number, (heading, _, rows) in enumerate(tables(text)):
                for row, what in ((len(rows) // 2, "one row missing"), (None, "table missing")):
                    summary.write_text(without(text, number, row), encoding="utf-8")
                    expect_noticed(f"{ascii(heading)}: {what}", copy)
    print(f"self-test: {count - len(failed)} of {count} kinds of damage noticed")
    return failed


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    sim = ROOT / "evidence" / "sim"
    results = [run_check(protocol, sim) for protocol in CHECKS]
    for c in results:
        print(f"{c.protocol}: {c.rows} runs in {c.configurations} configurations, {len({i for i, _ in c.used})} of "
              f"{len(c.tables)} tables recomputed, {c.values} values, {len(c.bad)} differences")
        for b in c.bad[:10]:
            print("   ", ascii(b))
    print(f"total: {sum(c.rows for c in results)} runs, {sum(c.values for c in results)} values, "
          f"{sum(len(c.bad) for c in results)} differences")
    failed = self_test(sim) if args.self_test else []
    return 1 if failed or any(c.bad for c in results) else 0


if __name__ == "__main__":
    sys.exit(main())
