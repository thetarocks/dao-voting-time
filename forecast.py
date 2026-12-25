"""Run python3 forecast.py in the repository root. Uses only aggregate inputs.
Reconstruct the 75% checkpoint after excluding exact within-DAO window matches.
All gaps and errors are in percentage points. Positive gain favours history.
"""
import csv
import json
from collections import Counter
from statistics import mean, median

def read(name):
    with open(name, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def write(name, rows):
    with open(name, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

with open("cross_dao_manifest.json") as f:
    manifest = {p["id"]: p for p in json.load(f)}
data = []
def add(pid, dao, times, raw, adjusted):
    data.append(dict(pid=pid, dao=dao, start=int(times["start"]), end=int(times["end"]),
                     raw=float(raw), adjusted=float(adjusted)))

for r in read("results.csv"):
    if int(r["drop_rank"]) == 0 and float(r["cutoff"]) == .75:
        p = manifest[r["proposal"]]
        assert p["dao"] == r["dao"]
        add(p["id"], p["dao"], p, r["gap_pp"], r["adjusted_pp"])
initial = {r["proposal"]:r for r in read("gitcoin_gaps.csv") if float(r["cutoff"]) == .75}
for r in read("external.csv"):
    g = initial[r["pid"]]
    assert (r["start"],r["end"]) == (g["start"],g["end"])
    add(r["pid"], "Gitcoin", r, g["gap"], r["contrib"])
for r in read("extension.csv"):
    add(r["pid"], "Gitcoin", r, r["gap"], r["contrib"])
assert len(data) == len({r["pid"] for r in data}) == 146
def window(r):
    return r["dao"], r["start"], r["end"]
counts = Counter(map(window, data))
unique = [r for r in data if counts[window(r)] == 1]
assert len(unique) == 129
targets = []
for r in sorted(unique,key=window):
    past = [h for h in unique if h["dao"] == r["dao"] and h["end"] < r["start"]]
    if len(past) < 5:
        continue
    result = dict(r, prior=len(past))
    for k in ("raw", "adjusted"):
        prediction = median(h[k] for h in past)
        result[k+"_forecast"] = prediction
        result[k+"_gain"] = abs(r[k])-abs(r[k]-prediction)
    targets.append(result)
assert Counter(r["dao"] for r in targets) == dict(Aave=25, Arbitrum=11, ENS=15, Uniswap=24, Gitcoin=27)
summary = []
for dao in sorted({r["dao"] for r in targets}):
    group = [r for r in targets if r["dao"] == dao]
    for k in ("raw","adjusted"):
        gains = [r[k+"_gain"] for r in group]
        # Drop one scored target at a time, holding all fitted predictions fixed.
        omitted = [(sum(gains)-v)/(len(gains)-1) for v in gains]
        summary.append(dict(dao=dao, gap=k, n=len(group), zero_mae=mean(abs(r[k]) for r in group),
                            history_mae=mean(abs(r[k]-r[k+"_forecast"]) for r in group),
                            gain=mean(gains), improved=sum(v>0 for v in gains),
                            omit_min=min(omitted), omit_max=max(omitted)))
write("forecast_targets.csv", targets)
write("forecast_summary.csv", summary)
