"""Reproducible window on the 2020 ground-state half-life evaluation."""
from dataclasses import dataclass
import hashlib
from pathlib import Path
import urllib.request

URL = "https://www-nds.iaea.org/amdc/ame2020/nubase_4.mas20.txt"
SHA = "1585a5eea86c5e17e90307c7e6e786d060049c4039e392a261ff6db977df9859"
CACHE = Path(__file__).with_name("nubase.txt")
# Bender et al. (1999), abstract. These are shell hypotheses, not lifetime predictions.
SITES = ((114, 184), (120, 172), (126, 184))
SECONDS = {"us": 1e-6, "ms": .001, "s": 1, "m": 60, "h": 3600, "d": 86400}


@dataclass(frozen=True)
class Point:
    name: str
    seconds: float
    category: str
    raw: str
    uncertainty: str
    line: int


def parse(data):
    points = {}
    for number, row in enumerate(data.decode("utf-8").splitlines(), 1):
        if not row.strip() or row.startswith("#") or row[7] != "0":
            continue
        z = int(row[4:7])
        n = int(row[:3]) - z
        if not (100 <= z <= 128 and 142 <= n <= 190):
            continue
        value, unit = row[69:78].strip(), row[78:80].strip()
        if not value:  # No central value, e.g. 248No
            continue
        category = "estimate" if "#" in value else "approx" if "~" in value else "evaluated"
        seconds = float(value.strip("~#")) * SECONDS[unit]
        if seconds <= 0 or (z, n) in points:
            raise ValueError(f"Invalid or duplicate row {number}")
        points[z, n] = Point(row[11:16].strip(), seconds, category, value+" "+unit,
                             row[81:88].strip(), number)
    return points


def load():
    cached = CACHE.exists()
    if cached:
        data = CACHE.read_bytes()
    else:
        with urllib.request.urlopen(URL, timeout=25) as response:
            data = response.read()
    if hashlib.sha256(data).hexdigest() != SHA:
        raise ValueError("NUBASE file differs from pinned edition. Review before updating.")
    points = parse(data)
    if not cached:
        CACHE.write_bytes(data)
    return points


def frontier(points, z):
    return max((n for (p, n), v in points.items()
                if p == z and v.category == "evaluated"), default=None)


if __name__ == "__main__":
    from collections import Counter
    points = load()
    print(Counter(v.category for v in points.values()))
    for z, n in SITES:
        print((z, n), "last evaluated N at same Z:", frontier(points, z))
    for z in (110, 112, 114, 116, 118):
        seq = [(n, round(v.seconds, 8)) for (p, n), v in points.items()
               if p == z and n % 2 == 0 and v.category == "evaluated"]
        print(z, seq)
