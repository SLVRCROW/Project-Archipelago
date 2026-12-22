import csv
from dataclasses import replace
from math import log10
from pathlib import Path
from statistics import median
import unittest

from landscape import load
from navigator import benchmark, predict, tables


class NavigatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.points = load()
        cls.masks, cls.scores = benchmark(cls.points)

    def test_nonuniform_spacing(self):
        values = predict([(2, 1), (6, 3), (8, 4)], 12)
        self.assertEqual(values, dict(last=4, median=3, ols=6, last_two=6))

    def test_masking(self):
        for row in self.masks:
            if row["status"] != "eligible":
                continue
            gap, z, n = row["gap"], row["Z"], row["N"]
            def predictions(scores):
                return [r["predicted_log10_s"] for r in scores
                        if (r["gap"], r["Z"], r["N"]) == (gap, z, n)]
            changed = {k: v if (k[0] == z and (n-k[1]) % 2 == 0 and k[1] <= n-gap
                                and v.category == "evaluated")
                       else replace(v, seconds=1e90) for k,v in self.points.items()}
            self.assertEqual(predictions(self.scores), predictions(benchmark(changed)[1]))

    def test_independent_scores(self):
        # Enumerate targets directly, then use a separate closed-form regression.
        expected = {}
        for (z,n), point in self.points.items():
            series = {j: log10(v.seconds) for (i,j),v in self.points.items()
                      if i == z and j%2 == n%2 and v.category == "evaluated"}
            if not series or n != max(series):
                continue
            for gap in (2,8):
                x = sorted(k for k in series if k <= n-gap)
                if len(x)<2 or x[-1] != n-gap:
                    continue
                y = [series[j] for j in x]
                slope = (len(x)*sum(a*b for a,b in zip(x,y))-sum(x)*sum(y)) / (
                    len(x)*sum(a*a for a in x)-sum(x)**2)
                vals = dict(last=y[-1], median=median(y),
                            ols=(sum(y)+slope*(len(x)*n-sum(x)))/len(x),
                            last_two=y[-1]+gap*(y[-1]-y[-2])/(x[-1]-x[-2]))
                for model, value in vals.items():
                    expected[gap,z,n,model] = (value, abs(value-series[n]))
        self.assertEqual(len(expected), 160)
        for r in self.scores:
            value, error = expected.pop((r["gap"],r["Z"],r["N"],r["model"]))
            self.assertAlmostEqual(value,r["predicted_log10_s"],places=9)
            self.assertAlmostEqual(error,r["abs_dex"],places=9)
        self.assertFalse(expected)

    def test_published_outputs(self):
        root = Path(__file__).resolve().parent
        self.assertEqual((root/"SCORES.md").read_text(encoding="utf8"),tables(self.scores))
        for filename, rows in [("scores.csv",self.scores),("masks.csv",self.masks)]:
            with (root/filename).open(newline="",encoding="utf8") as f:
                actual = list(csv.DictReader(f))
            self.assertEqual(len(actual),len(rows))
            for saved, row in zip(actual, rows):
                for k,v in row.items():
                    if isinstance(v,float):
                        self.assertAlmostEqual(float(saved[k]), v, places=10)
                    else:
                        self.assertEqual(saved[k], str(v))
