from dataclasses import replace
from math import log10
from pathlib import Path
import unittest
from unittest.mock import patch

import cartographers as c
import external
import stress


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = c.load()

    def test_targets_excluded(self):
        self.assertEqual(set(c.TARGETS),set(external.OBS))
        changed = {k:(v if v.category=="evaluated" else replace(v,seconds=1e50))
                   for k,v in self.data.items()}
        for (key,a),(other,b) in zip(c.forecasts(self.data),c.forecasts(changed)):
            self.assertEqual(key,other)
            self.assertNotEqual(a["nubase"],b["nubase"])
            for m in c.MODELS:
                self.assertEqual(a[m],b[m])

    def test_units(self):
        self.assertAlmostEqual(external.OBS[103,161].seconds,17640)
        self.assertAlmostEqual(external.OBS[110,166].seconds,.15/1000)
        self.assertEqual(sum(o.kind=="isotope" for o in external.OBS.values()),2)

    def test_ridge_stationarity(self):
        data = {k:log10(v.seconds) for k,v in self.data.items() if v.category=="evaluated"}
        for m in c.MODELS:
            f = c.fit(data,m)
            residual = {k:y-f(k) for k,y in data.items()}
            self.assertAlmostEqual(sum(residual.values()),0,places=8)
            # At the ridge optimum X^T residual = beta for lambda=1.
            columns = list(zip(*(c.features(*k,m) for k in data)))
            beta = [sum(a*b for a,b in zip(col,residual.values())) for col in columns]
            for key in c.TARGETS:
                ref = next(iter(data))
                delta = sum(b*(x-y) for b,x,y in zip(beta,c.features(*key,m),c.features(*ref,m)))
                self.assertAlmostEqual(f(key)-f(ref),delta,places=8)

    def test_cutoffs(self):
        fits = []
        def spy(train, model):
            fits.append(max(n for z,n in train))
            return c.fit(train,model)
        with patch.object(stress,"fit",spy):
            rows = list(stress.replay(self.data))
        self.assertEqual(len(rows),40)
        self.assertEqual(fits,[n-gap for _,n,gap,_,_ in rows for m in c.MODELS])

    def test_outputs(self):
        for name, module in [("EXTERNAL.md",external),("REPLAY.md",stress)]:
            self.assertEqual(Path(__file__).with_name(name).read_text(encoding="utf8"),
                             module.report(self.data))
