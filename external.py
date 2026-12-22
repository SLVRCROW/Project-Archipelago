"""Score the frozen models against published values, all converted to seconds."""
from dataclasses import dataclass
from math import log10
from statistics import mean, median
from pathlib import Path
from cartographers import forecasts, load, MODELS


@dataclass(frozen=True)
class Observation:
    label: str
    paper: str
    kind: str
    seconds: float
    minus: float
    plus: float


# Abstracts, Phys Rev C 106 L031301 (2022) and 108 024611 (2023).
# Do not silently identify decay-channel times with total half-lives.
OBS = {
    (103,161): Observation("264Lr","2022","isotope",4.9*3600,1.3*3600,2.1*3600),
    (106,162): Observation("268Sg","2023","SF proxy",13,4,17),
    (108,164): Observation("272Hs","2023","alpha proxy",.16,.06,.19),
    (110,166): Observation("276Ds","2023","isotope",.00015,.00004,.00010),
}


def report(points):
    pred = dict(forecasts(points))
    methods = ("nubase",)+MODELS
    lines = ["# Cartographers · external scores", "",
             "Predictions in seconds. Parentheses give absolute log10 error in dex.",
             "", "|Isotope|Reference (s)|Scope|"+"|".join(methods)+"|",
             "|---|---:|---|"+"---:|"*len(methods)]
    for k, ob in OBS.items():
        cells = [f"{10**v:.5g} ({abs(v-log10(ob.seconds)):.3f})" for v in pred[k].values()]
        lines.append(f"|{ob.label}|{ob.seconds:g} −{ob.minus:g}/+{ob.plus:g}|{ob.kind}|"
                     +"|".join(cells)+"|")
    for title, keys in [
        ("Isotope-level only", [k for k,o in OBS.items() if o.kind=="isotope"]),
        ("All four including channel proxies", list(OBS)),
        ("Omit 2022, include proxies", [k for k,o in OBS.items() if o.paper!="2022"]),
        ("Omit 2023", [k for k,o in OBS.items() if o.paper!="2023"]),
    ]:
        lines += ["", "## "+title, "", "|Method|Mean absolute dex|Median absolute dex|Within 10×|",
                  "|---|---:|---:|---:|"]
        for m in methods:
            errors = [abs(pred[k][m]-log10(OBS[k].seconds)) for k in keys]
            lines.append(f"|{m}|{mean(errors):.4f}|{median(errors):.4f}|"
                         f"{sum(e<=1 for e in errors)}/{len(keys)}|")
    return "\n".join(lines)+"\n"


if __name__ == "__main__":
    Path(__file__).with_name("EXTERNAL.md").write_text(report(load()),encoding="utf8",newline="\n")
