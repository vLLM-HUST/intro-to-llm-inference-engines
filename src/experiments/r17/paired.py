"""Two synthetic exercises. Uses only the Python 3 standard library."""
import csv
from pathlib import Path
from collections import Counter
from math import ceil

def pairs(file, group, key, modes):
    data = {m: {} for m in modes}
    with Path(__file__).with_name(file).open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            bucket = data[row[group]]
            if row[key] in bucket:
                raise ValueError("duplicate: " + row[key])
            bucket[row[key]] = row
    a, b = data.values()
    if not a or a.keys() != b.keys():
        raise ValueError("unpaired requests")
    return a, b

def good(r):
    return r["status"] == "ok" and float(r["ttft_ms"]) <= 500 and float(r["tpot_ms"]) <= 60

a, b = pairs("paired-requests.csv", "mode", "request_id", ("disabled","enabled"))
for k in a:
    if a[k]["arrival_offset_ms"] != b[k]["arrival_offset_ms"]:
        raise ValueError("arrival mismatch: " + k)
for mode, rows in (("disabled",a),("enabled",b)):
    times = sorted(float(r["ttft_ms"]) for r in rows.values() if r["status"] == "ok")
    n = sum(map(good, rows.values()))
    p99 = times[ceil(.99 * len(times)) - 1] if times else None
    print(mode, "qualified", n, "goodput/s", n / 10, "TTFT-p99-ms", p99,
          "failure", f"{1 - len(times)/len(rows):.1%}")
changes = Counter((good(a[k]),good(b[k])) for k in a)
print("both / disabled only / enabled only / neither",
      [changes[k] for k in [(True,True),(True,False),(False,True),(False,False)]])

def grade(r, cap=None):
    first = int(r["first_visible_ms"])
    if cap is not None:
        first -= max(0, int(r["last_queue_ms"]) - cap)
    if r["status"] != "done" or r["answer_ok"] != "1" or r["cite"] != "D3":
        return "fail"
    if first > 1000 or int(r["gap_min_ms"]) > 2000:
        return "fail"
    return "pass" if int(r["gap_max_ms"]) <= 2000 else "unknown"

x, y = pairs("r17.csv", "version", "question", ("X","Y"))
for name, rows, cap in [("X",x,None),("Y",y,None),("Y cap 700 (hypothetical)",y,700)]:
    s = Counter(grade(r,cap) for r in rows.values())
    print(name, "qualified", s["pass"], "..", s["pass"]+s["unknown"], "/", len(rows))
for before, after in [("fail","pass"),("pass","fail"),("pass","unknown")]:
    print(before, "->", after, sorted(k for k in x if grade(x[k])==before and grade(y[k])==after))
print("changed by cap", sorted(k for k in y if grade(y[k]) != grade(y[k],700)))
