from pathlib import Path
import tempfile
import unittest

from src.assembler import parse_source

EXAMPLES = Path(__file__).resolve().parents[1] / 'examples'


class AssemblerTests(unittest.TestCase):
    def test_reference_fields(self):
        instructions = parse_source(EXAMPLES / 'spec.csv')
        fields = [(item.opcode, item.operand) for item in instructions]
        self.assertEqual(fields, [(38, 525), (9, 872), (49, None), (7, None)])

    def test_csv_errors_include_source_line(self):
        cases = ['BOGUS', 'PUSH', 'LOAD,4096', 'PUSH,8388608',
                 'PUSH,-1', 'STORE,4', 'SQRT,', 'LOAD,abc', '"PUSH']
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'source.csv'
            for line in cases:
                with self.subTest(line=line):
                    path.write_text(f'\n{line}\n', encoding='utf-8')
                    with self.assertRaisesRegex(ValueError, 'строка 2'):
                        parse_source(path)

    def test_maximum_operands_and_csv_spaces(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'source.csv'
            path.write_text(' push , 8388607\nload,4095\n', encoding='utf-8')
            operands = [item.operand for item in parse_source(path)]
            self.assertEqual(operands, [8388607, 4095])
