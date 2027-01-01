import io
import subprocess
import sys
import unittest
from pathlib import Path

from timecard import audit

HERE = Path(__file__).resolve().parent


def fixture(name):
    return (HERE / "examples" / f"{name}.csv").read_text(encoding="utf-8")


class TestCard(unittest.TestCase):
    def test_totals(self):
        for name, minutes in [("night", 885), ("lunch", 2365), ("midnight", 810)]:
            with self.subTest(card=name):
                self.assertEqual(audit(io.StringIO(fixture(name))), minutes)

    def test_mutations(self):
        data = fixture("midnight")
        for before, after in [
            ("Wednesday", "Thursday"), ("22:00", "24:00"), ("06:00", "22:00"),
            ("Yes", "No"), ("23:45", "23:44"), ("00:15", ""),
            ("23:45,00:15", "06:00,06:30"), ("450", "449"),
            ("7.50", "7.49"), ("810", "811"), ("13.50", "13.51"),
            ("Unpaid minutes", "Unpaid hours"), ("30,450", "-1,450")
        ]:
            with self.subTest(before=before, after=after), self.assertRaises(ValueError):
                audit(io.StringIO(data.replace(before, after, 1)))

    def test_truncation_and_extra_rows(self):
        data = fixture("night")
        for invalid in ["", data.split("Total")[0], data + data, data.replace(",45,", ",481,")]:
            with self.assertRaises(ValueError):
                audit(io.StringIO(invalid))

    def test_rate_uses_minutes(self):
        result = subprocess.run([sys.executable, str(HERE / "timecard.py"),
                                 str(HERE / "examples/lunch.csv"), "--rate", "20"],
                                capture_output=True, text=True, check=True)
        self.assertIn("788.33", result.stdout)


if __name__ == "__main__":
    unittest.main()
