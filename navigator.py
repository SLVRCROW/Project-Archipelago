"""Expedition 002. Run with Python 3.11+ from the repository root."""
from collections import defaultdict
import csv
from math import log10
from pathlib import Path
from statistics import mean, median, linear_regression

from landscape import load

MODELS = ("last", "median", "ols", "last_two")
GAPS = (2, 8)


def predict(train, target):
    """Only (N, log10 seconds) pairs and target N can reach the four rules."""
    x, y = zip(*train)
    m, b = linear_regression(x, y)
    slope = (y[-1] - y[-2]) / (x[-1] - x[-2])
    return dict(last=y[-1], median=median(y), ols=m*target+b,
                last_two=y[-1]+slope*(target-x[-1]))


def benchmark(points):
    groups = defaultdict(list)
    for (z, n), pt in points.items():
        if pt.category == "evaluated":
            groups[z, n % 2].append(n)
    masks, scores = [], []
    for gap in GAPS:
        for (z, parity), ns in sorted(groups.items()):
            target = max(ns)
            cutoff = target-gap
            seen = sorted(n for n in ns if n <= cutoff)
            status = ("missing cutoff" if cutoff not in seen else
                      "too few" if len(seen) < 2 else "eligible")
            masks.append(dict(gap=gap, Z=z, N=target, status=status,
                              train_N=" ".join(map(str, seen))))
            if status != "eligible":
                continue
            pred = predict([(n, log10(points[z,n].seconds)) for n in seen], target)
            actual = log10(points[z,target].seconds)
            for name, value in pred.items():
                scores.append(dict(gap=gap, Z=z, N=target, model=name,
                                   actual_log10_s=actual, predicted_log10_s=value,
                                   abs_dex=abs(value-actual)))
    return masks, scores


def summarize(rows):
    errors = {m: {(r["Z"], r["N"]): r["abs_dex"] for r in rows if r["model"] == m}
              for m in MODELS}
    base = errors["last"]
    if not base or any(e.keys() != base.keys() for e in errors.values()):
        raise ValueError("Missing or unmatched endpoints")
    result = {}
    for m, e in errors.items():
        values = list(e.values())
        wins = sum(v < base[k]-1e-10 for k,v in e.items())
        losses = sum(v > base[k]+1e-10 for k,v in e.items())
        result[m] = (mean(values), median(values), sum(v <= 1 for v in values),
                     wins, len(base)-wins-losses, losses)
    return result


def tables(scores):
    common = set.intersection(*({(r["Z"],r["N"]) for r in scores if r["gap"] == gap}
                                for gap in GAPS))
    out = ["# Blind Navigator · computed scores", "",
           "Errors in dex. Counts compare each model against last. Lower errors are better."]
    for gap in GAPS:
        rows = [r for r in scores if r["gap"] == gap]
        elements = sorted({r["Z"] for r in rows})
        for title, subset in (("All", rows), ("Matched", [
                r for r in rows if (r["Z"], r["N"]) in common])):
            count = len(subset)//len(MODELS)
            out += ["", f"## {title} · gap {gap} · {count} endpoints", "",
                    "|Rule|Mean absolute|Median absolute|Within 10×|W/T/L|",
                    "|---|---:|---:|---:|---:|"]
            for m, (avg, mid, hits, w, t, l) in summarize(subset).items():
                out.append(f"|{m}|{avg:.4f}|{mid:.4f}|{hits}/{count}|{w}/{t}/{l}|")
        out += ["", "### Mean absolute error after omitting each element (all endpoints)", "",
                "|Omitted Z|"+"|".join(MODELS)+"|", "|---|"+"---:|"*len(MODELS)]
        for z in elements:
            stats = summarize([r for r in rows if r["Z"] != z])
            out.append(f"|{z}|"+"|".join(f"{stats[m][0]:.4f}" for m in MODELS)+"|")
    return "\n".join(out)+"\n"


def write(folder):
    masks, scores = benchmark(load())
    for filename, records in (("masks.csv", masks), ("scores.csv", scores)):
        with (folder/filename).open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(records[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(records)
    (folder/"SCORES.md").write_text(tables(scores), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    write(Path(__file__).resolve().parent)
