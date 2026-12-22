"""Exploratory replay: old endpoints, pooled training only up to each neutron cutoff."""
from math import log10
from pathlib import Path
from statistics import mean, median
from navigator import benchmark
from cartographers import MODELS, fit, load


def replay(points):
    masks, scores = benchmark(points)
    for row in masks:
        if row["status"] != "eligible":
            continue
        z, n, gap = row["Z"], row["N"], row["gap"]
        train = {k:log10(p.seconds) for k,p in points.items()
                 if p.category=="evaluated" and k[1] <= n-gap}
        actual = log10(points[z,n].seconds)
        values = {r["model"]:r["predicted_log10_s"] for r in scores
                  if (r["Z"],r["N"],r["gap"]) == (z,n,gap) and r["model"]=="last"}
        for model in MODELS:
            values[model] = fit(train,model)((z,n))
        yield z,n,gap,len(train),{m:abs(v-actual) for m,v in values.items()}


def report(points):
    rows = list(replay(points))
    text = ["# Exploratory replay · Expedition 002 targets", "",
            "Pooled models see other elements but no N above the cutoff. Last uses its own series.",
            "", "|Gap|Model|Mean absolute dex|Median absolute dex|Within 10×|","|---|---|---:|---:|---:|"]
    for gap in (2,8):
        for model in ("last",)+MODELS:
            e = [v[model] for _,_,g,_,v in rows if g==gap]
            text.append(f"|{gap}|{model}|{mean(e):.4f}|{median(e):.4f}|"
                        f"{sum(x<=1 for x in e)}/{len(e)}|")
    text += ["","## Individual absolute errors in dex","",
             "|Z|N|Gap|Pooled rows|Last|Coordinates|Bulk pair|Shell|","|---|---|---|---|---|---|---|---|"]
    for z,n,gap,count,errors in rows:
        text.append(f"|{z}|{n}|{gap}|{count}|"+"|".join(f"{v:.4f}" for v in errors.values())+"|")
    return "\n".join(text)+"\n"


if __name__ == "__main__":
    Path(__file__).with_name("REPLAY.md").write_text(report(load()),encoding="utf8",newline="\n")
