import io
import random
import unittest
from contextlib import redirect_stdout
from fractions import Fraction
from math import comb
from pathlib import Path

from keno_odds import distribution, hit_probability, load, parse, paytable_return
from keno_odds.cli import main
from keno_odds.paytable import _simple_yaml

ROOT = Path(__file__).resolve().parent.parent


class Odds(unittest.TestCase):
    def test_every_distribution_sums_to_one(self):
        for spots in range(1, 21):
            self.assertEqual(sum(distribution(spots).values()), 1)

    def test_known_values(self):
        self.assertEqual(hit_probability(1, 1), Fraction(1, 4))
        self.assertEqual(hit_probability(4, 4), Fraction(969, 316316))
        self.assertEqual(hit_probability(5, 5), Fraction(51, 79079))
        self.assertEqual(hit_probability(10, 10), Fraction(17, 151499090))
        self.assertEqual(comb(80, 20), 3535316142212174320)

    def test_mean_catch_is_a_quarter_of_spots(self):
        for spots in range(1, 16):
            mean = sum(h * p for h, p in distribution(spots).items())
            self.assertEqual(mean, Fraction(spots, 4))

    def test_impossible_catches_are_zero(self):
        self.assertEqual(hit_probability(4, 5), 0)
        self.assertEqual(hit_probability(4, -1), 0)
        # 15 spots on a 20-of-30 board: at least 5 must be caught
        self.assertEqual(hit_probability(15, 4, pool=30, drawn=20), 0)

    def test_other_board(self):
        self.assertEqual(sum(distribution(5, pool=70, drawn=20).values()), 1)
        self.assertEqual(hit_probability(1, 1, pool=70, drawn=20), Fraction(2, 7))

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            hit_probability(0, 0)
        with self.assertRaises(ValueError):
            hit_probability(81, 1)
        with self.assertRaises(ValueError):
            hit_probability(4, 1, pool=80, drawn=0)

    def test_simulation_agrees(self):
        rng = random.Random(2026)
        ticket = set(range(1, 5))
        trials = 200_000
        counts = [0] * 5
        for _ in range(trials):
            counts[len(ticket.intersection(rng.sample(range(1, 81), 20)))] += 1
        for h, p in distribution(4).items():
            sd = (float(p) * (1 - float(p)) / trials) ** 0.5
            self.assertLess(abs(counts[h] / trials - float(p)), 5 * sd + 1e-9)


class Return(unittest.TestCase):
    def test_one_spot(self):
        self.assertEqual(paytable_return(1, {1: 3}).expected_return, Fraction(3, 4))
        self.assertEqual(paytable_return(1, {1: 4}).house_edge, 0)

    def test_sample_files(self):
        expected = {
            "1-spot.yaml": "0.750000",
            "4-spot.yaml": "0.735214",
            "6-spot.yaml": "0.680263",
            "10-spot.yaml": "0.520945",
            "fair-1-spot.json": "1.000000",
        }
        for name, ret in expected.items():
            t = load(ROOT / "paytables" / name)
            r = paytable_return(t.spots, t.pays, t.pool, t.drawn)
            self.assertEqual(f"{float(r.expected_return):.6f}", ret, name)

    def test_decimal_pays_stay_exact(self):
        r = paytable_return(1, {1: 3.2})
        self.assertEqual(r.expected_return, Fraction(4, 5))

    def test_paytable_out_of_range(self):
        with self.assertRaises(ValueError):
            paytable_return(4, {5: 10})


class Files(unittest.TestCase):
    def test_builtin_reader_matches_yaml(self):
        for path in (ROOT / "paytables").glob("*.yaml"):
            text = path.read_text()
            data = _simple_yaml(text)
            self.assertEqual(int(data["spots"]), parse(text).spots)
            self.assertEqual({int(k): float(v) for k, v in data["pays"].items()},
                             {k: float(v) for k, v in parse(text).pays.items()})

    def test_missing_keys(self):
        with self.assertRaises(ValueError):
            parse("name: x\n")

    def test_cli(self):
        out = io.StringIO()
        with redirect_stdout(out):
            main(["return", str(ROOT / "paytables" / "4-spot.yaml")])
        self.assertIn("expected return  73.5214%", out.getvalue())
        out = io.StringIO()
        with redirect_stdout(out):
            main(["odds", "10"])
        self.assertIn("17/151499090", out.getvalue())


if __name__ == "__main__":
    unittest.main()
