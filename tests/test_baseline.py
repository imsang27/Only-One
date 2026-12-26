import sys
import unittest
from fractions import Fraction
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from one_learning.discover import run  # noqa: E402
from one_learning.numbers import Diff, Frac, n_add, n_mul, n_pow, show  # noqa: E402

bars = lambda n: "1" * n


class Numbers(unittest.TestCase):
    """직접 만든 수를 파이썬의 정수, 분수와 견주어 본다."""

    def test_naturals(self):
        for a, b in product(range(1, 6), repeat=2):
            self.assertEqual(len(n_add(bars(a), bars(b))), a + b)
            self.assertEqual(len(n_mul(bars(a), bars(b))), a * b)
            self.assertEqual(len(n_pow(bars(a), bars(b))), a ** b)

    def test_differences(self):
        ds = [(Diff(bars(a), bars(b)), a - b) for a, b in product(range(1, 6), repeat=2)]
        for (x, i), (y, j) in product(ds, repeat=2):
            self.assertEqual(int(show(x + y)), i + j)
            self.assertEqual(int(show(x * y)), i * j)
            self.assertEqual(x == y, i == j)
            if x == y:
                self.assertEqual(hash(x), hash(y))

    def test_fractions(self):
        d = lambda n: Diff(bars(max(n, 0) + 1), bars(max(-n, 0) + 1))
        fs = [(Frac(d(a), d(b)), Fraction(a, b)) for a in range(-2, 3) for b in (-2, -1, 1, 3)]
        for (x, p), (y, q) in product(fs, repeat=2):
            self.assertEqual(x == y, p == q)
            for got, want in ((x + y, p + q), (x * y, p * q)):
                self.assertEqual(Fraction(show(got)), want)

    def test_zero_bottom_rejected(self):
        with self.assertRaises(ValueError):
            Frac(Diff.of("1"), Diff("11", "11"))


class Discovery(unittest.TestCase):
    def test_steps(self):
        minus, ratio, zero, root = run(4)
        self.assertTrue(minus.accepted)
        self.assertEqual(minus.created, ["0", "-1", "-2", "-3"])
        self.assertTrue(ratio.accepted)
        self.assertIn("1/2", ratio.created)
        self.assertFalse(zero.accepted)
        self.assertFalse(root.accepted)
        gaps = [t["p² - 2q²"] for t in root.extra["가까워지는 분수"]]
        self.assertEqual(gaps, ["-1", "1", "-1", "1", "-1"])


if __name__ == "__main__":
    unittest.main()
