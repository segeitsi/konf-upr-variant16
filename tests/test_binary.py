from pathlib import Path
import tempfile
import unittest

from src.cli import main

EXAMPLES = Path(__file__).resolve().parents[1] / 'examples'
SPEC_BYTES = bytes.fromhex('a606010000 09b4010000 3100000000 0700000000')


class BinaryTests(unittest.TestCase):
    def test_exact_spec_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / 'spec.bin'
            status = main(['assemble', str(EXAMPLES / 'spec.csv'), str(target)])
            self.assertEqual(status, 0)
            self.assertEqual(target.read_bytes(), SPEC_BYTES)
