"""Check the embedded tables and optionally compare a fresh replay export."""
import csv
import io
import json
from pathlib import Path
import sys
import zipfile

html = (Path(__file__).parent / "docs/index.html").read_text(encoding="utf-8")
data = json.loads(html.split('id="evidence">')[1].split("</script>")[0])
calls, rows, probe = data["calls"], data["models"], data["probe"]


def check(ok, message):
    if not ok:
        raise ValueError(message)


check(sum(calls) == 100296 and len(set(r[0] for r in rows)) == len(rows) == 17, "matrix")
for name, *scores in rows:
    check(len(scores) == 8, name)
    pooled = sum(n * a for n, a in zip(calls, scores)) / sum(calls)
    macro = sum(scores[:4]) / 4
    # Inputs and reported means are independently rounded to two decimals.
    check(abs(pooled - scores[4]) <= .01001 and abs(macro - scores[5]) <= .01001, name)
check(all(r[7] > 0 for r in rows) and sum(r[8] < 0 for r in rows) == 11, "policy signs")
plancraft = {r[0]: r[1] for r in rows}
for model, delta in (("JEPA", 2.75), ("MLP", -4.04)):
    check(round(plancraft["Boosted "+model] - plancraft["Single "+model], 2) == delta, model)
check(len(probe) == 12 and probe[0][:4] == probe[6][:4], "study")
for start in (0, 6):
    for unit, total in (("Query", 4816), ("Future", 1104)):
        check(sum(int(r[2]) for r in probe[start:start+6] if r[1] == unit) == total, unit)
for r in probe:
    check(len(r) == 11, r)
    pca, jepa, delta, low, high = map(float, r[6:])
    check(low <= delta <= high and abs(jepa-pca-delta) <= .011, r)
check([round(float(r[7])*int(r[2])/100) for r in probe[-2:]] == [273, 2], "load")
print("Aggregate checks passed for 17 answerers, 100296 calls and 1104 futures.")

def read_csv(name):
    with (Path(__file__).parent / "data" / name).open(encoding="utf-8") as f:
        return list(csv.reader(f))[1:]


check([[r[0], *map(float, r[1:])] for r in read_csv("accuracy.csv")] == rows, "accuracy export")
check([["true" if i < 6 else "forecast", *r] for i, r in enumerate(probe)]
      == read_csv("forecasts.csv"), "forecast export")
print("Both CSV files match the interactive explorer.")
for family in ("Single", "Boosted"):
    for i, domain in enumerate(data["domains"], 1):
        best = max((r for r in rows if r[0].startswith(family)), key=lambda r: r[i])
        print(f"{domain:13} {best[0]:22} {best[i]:.2f}%")
print("Policy sign reversals:", sum(r[7]*r[8] < 0 for r in rows))
print("Incomplete futures account for", 273-2*4, "of 273 correct load answers.")

if len(sys.argv) > 1:
    from collections import Counter
    with zipfile.ZipFile(sys.argv[1]) as z:
        raw = list(csv.DictReader(io.StringIO(z.read("matched_backup_by_setting.csv").decode())))
    keys = ("dataset", "model", "prompt", "budget", "policy", "gate")
    check(len({tuple(r[k] for k in keys) for r in raw}) == len(raw), "duplicate setting")
    families = ["extra_trees", "ridge", "neural_mlp", "pca_mlp", "jepa"]
    names = ["original", *families, *["single_"+f for f in families],
             *["boost_"+f for f in families], "boost_mixed"]
    counts = Counter()
    for r in raw:
        ds, policy = r["dataset"], r["policy"]
        check(ds in data["domains"] and policy in ("direct", "frequency")
              and r["gate"] == "fallback_allowed", "unexpected setting")
        n = int(r["calls"])
        counts[ds, policy, "calls"] += n
        for key in names:
            hits = int(r[key])
            check(0 <= hits <= n, key)
            counts[ds, policy, key] += hits

    def rates(key, policies):
        def get(ds, col):
            return sum(counts[ds, p, col] for p in policies)
        totals = [get(ds, "calls") for ds in data["domains"]]
        hits = [get(ds, key) for ds in data["domains"]]
        if len(policies) == 2:
            check(totals == calls, "call counts")
        pct = [100*h/n for h, n in zip(hits, totals)]
        return [*pct, 100*sum(hits)/sum(totals), sum(pct)/4]

    for key, (name, *expected) in zip(names, rows):
        actual = rates(key, ["direct", "frequency"])
        direct, freq = rates(key, ["direct"]), rates(key, ["frequency"])
        actual.extend([direct[i]-freq[i] for i in (4, 5)])
        for i, (a, b) in enumerate(zip(actual, expected)):
            check(abs(a-b) <= .00501, (name, i, a, b))
    print("All named domain scores, means and policy differences match the setting archive.")
