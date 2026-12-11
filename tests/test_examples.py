import csv
from pathlib import Path
import tempfile
import unittest

from src.cli import main

EXAMPLES = Path(__file__).resolve().parents[1] / 'examples'
FIRST_ADDRESS, LAST_ADDRESS = 128, 134


class VectorTests(unittest.TestCase):
    def test_three_vectors_are_updated_in_place(self):
        cases = {
            'vector-squares': [1, 2, 3, 4, 5, 6, 7],
            'vector-mixed': [9, 0, 3, 10, 4, 4, 2],
            'vector-fractions': [
                1.4142135623730951, 1.7320508075688772, 2.23606797749979,
                2.6457513110645907, 3.1622776601683795, 3.3166247903554,
                3.605551275463989,
            ],
        }
        with tempfile.TemporaryDirectory() as directory:
            for name, expected in cases.items():
                with self.subTest(name=name):
                    self.check_vector(Path(directory), name, expected)

    def check_vector(self, directory, name, expected):
        binary = directory / f'{name}.bin'
        dump = directory / f'{name}.csv'
        source = EXAMPLES / f'{name}.csv'
        bounds = f'{FIRST_ADDRESS - 1}:{LAST_ADDRESS + 1}'
        self.assertEqual(main(['assemble', str(source), str(binary)]), 0)
        self.assertEqual(main(['run', str(binary), str(dump),
                               '--range', bounds]), 0)
        with dump.open(encoding='utf-8', newline='') as stream:
            rows = list(csv.DictReader(stream))
        addresses = [int(row['address']) for row in rows]
        self.assertEqual(addresses, list(range(FIRST_ADDRESS - 1,
                                             LAST_ADDRESS + 2)))
        values = [float(row['value']) for row in rows]
        for actual, wanted in zip(values, [0, *expected, 0]):
            self.assertAlmostEqual(actual, wanted)
