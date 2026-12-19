"""P-014 step 1: download aggregates from the public WSPR database.

Raw files go to a folder outside the repository (default /tmp/p014_raw),
because the database's licence terms have not been checked. Call signs stay
in those raw files and are never written into the repository.
Standard library only.
"""
import hashlib, json, os, sys, time, urllib.parse, urllib.request

URL = "https://db1.wspr.live/"
BANDS = [3, 5, 7, 10, 1]            # 80 m, 60 m, 40 m, 30 m, 160 m (secondary)
LAT = (54.5, 57.8)
LON = (8.0, 15.2)
MONTHS = [(2025, 12)] + [(2026, m) for m in range(1, 12)]   # Dec 2025 .. Nov 2026

def in_r(prefix):
    return (f"{prefix}_lat BETWEEN {LAT[0]} AND {LAT[1]} AND "
            f"{prefix}_lon BETWEEN {LON[0]} AND {LON[1]}")

def month_bounds(y, m):
    ny, nm = (y + 1, 1) if m == 12 else (y, m + 1)
    return f"{y:04d}-{m:02d}-01 00:00:00", f"{ny:04d}-{nm:02d}-01 00:00:00"

def queries(band, y, m):
    t0, t1 = month_bounds(y, m)
    w = f"band = {band} AND time >= '{t0}' AND time < '{t1}'"
    return {
        "tx": (f"SELECT toUnixTimestamp(toStartOfHour(time)) AS h, tx_sign, "
               f"any(tx_lat), any(tx_lon) FROM wspr.rx WHERE {w} AND {in_r('tx')} "
               f"GROUP BY h, tx_sign FORMAT TSV"),
        "rx": (f"SELECT toUnixTimestamp(toStartOfHour(time)) AS h, rx_sign, "
               f"any(rx_lat), any(rx_lon) FROM wspr.rx WHERE {w} AND {in_r('rx')} "
               f"GROUP BY h, rx_sign FORMAT TSV"),
        "spots": (f"SELECT toUnixTimestamp(toStartOfHour(time)) AS h, tx_sign, rx_sign, snr "
                  f"FROM wspr.rx WHERE {w} AND {in_r('tx')} AND {in_r('rx')} FORMAT TSV"),
    }

def get(q, tries=5):
    url = URL + "?" + urllib.parse.urlencode({"query": q})
    for i in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=300) as r:
                return r.read()
        except Exception as e:          # network errors: retry with backoff
            if i == tries - 1:
                raise
            print("retry", i + 1, type(e).__name__, file=sys.stderr)
            time.sleep(5 * 2 ** i)

def main(out="/tmp/p014_raw"):
    os.makedirs(out, exist_ok=True)
    manifest = {"source": URL + " table wspr.rx", "downloaded_utc": None, "files": {}, "queries": {}}
    for band in BANDS:
        for y, m in MONTHS:
            for kind, q in queries(band, y, m).items():
                name = f"b{band}_{y}{m:02d}_{kind}.tsv"
                path = os.path.join(out, name)
                if not os.path.exists(path):
                    data = get(q)
                    with open(path, "wb") as f:
                        f.write(data)
                    time.sleep(0.5)
                data = open(path, "rb").read()
                manifest["files"][name] = {"rows": data.count(b"\n"),
                                           "sha256": hashlib.sha256(data).hexdigest()}
                manifest["queries"][name] = q
                print(name, manifest["files"][name]["rows"], flush=True)
    manifest["downloaded_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    with open(os.path.join(out, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=1, sort_keys=True)

if __name__ == "__main__":
    main(*sys.argv[1:])
