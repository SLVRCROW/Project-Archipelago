import unittest
from collections import Counter
from landscape import SITES, frontier, load


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = load()

    def test_window(self):
        self.assertEqual(Counter(v.category for v in self.rows.values()),
                         dict(evaluated=176, estimate=80, approx=2))
        self.assertFalse(set(SITES).intersection(self.rows))
        self.assertEqual([frontier(self.rows,z) for z,n in SITES], [176,None,None])

    def test_columns(self):
        self.assertEqual(self.rows[114,176].name,"290Fl")
        self.assertEqual(self.rows[114,176].uncertainty,"60")
        self.assertEqual(self.rows[114,177].category,"estimate")
        self.assertEqual(self.rows[114,174].category,"evaluated")
        self.assertAlmostEqual(self.rows[114,174].seconds,.653)
        self.assertNotIn((102,146),self.rows)
        self.assertAlmostEqual(self.rows[116,177].seconds,.07)  # ground state, not isomer
        self.assertAlmostEqual(self.rows[118,176].seconds,.0007)


if __name__ == "__main__":
    unittest.main()
