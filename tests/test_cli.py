from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
USAGE_ERROR = 2


class ConverterTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        self.target = self.directory / 'result.xml'

    def invoke(self, source, options=None):
        if options is None:
            options = ['-o', str(self.target)]
        if isinstance(source, str):
            source = source.encode('utf-8')
        return subprocess.run(
            [sys.executable, '-B', '-m', 'src', *options],
            cwd=ROOT, input=source, capture_output=True, timeout=5,
            check=False,
        )

    def convert(self, source):
        result = self.invoke(source)
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        self.assertEqual(result.stdout, b'')
        root = ElementTree.parse(self.target).getroot()
        self.assertEqual(root.tag, 'config')
        return root

    def assert_rejected(self, source, message):
        self.target.write_bytes(b'previous result')
        result = self.invoke(source)
        self.assertEqual(result.returncode, USAGE_ERROR)
        self.assertIn(message, result.stderr.decode())
        self.assertEqual(self.target.read_bytes(), b'previous result')

    def test_scalars_and_xml_escaping(self):
        root = self.convert('12 "Русский текст <&>" "" "  "')
        self.assertEqual([item.tag for item in root],
                         ['number', 'string', 'string', 'string'])
        self.assertEqual([item.text for item in root],
                         ['12', 'Русский текст <&>', None, '  '])
        self.assertIn(b'&lt;&amp;&gt;', self.target.read_bytes())

    def test_nested_arrays_and_multiline_comment(self):
        root = self.convert('[1 |# ignored\n ] " #| [2 []] "|# text #|"]')
        outer = root.find('array')
        self.assertEqual(outer.findtext('number'), '1')
        self.assertEqual(outer.findtext('array/number'), '2')
        self.assertEqual(list(outer.find('array/array')), [])
        self.assertEqual(outer.findtext('string'), '|# text #|')

    def test_constants_of_each_type_and_nested_substitution(self):
        root = self.convert(
            'const Count = 2; const Word = "OK";\n'
            'const Group = [@{Count} [@{Word}]];\n'
            'const Alias = @{Group}; [@{Alias} @{Count}] @{Group}',
        )
        self.assertEqual([item.tag for item in root], ['array', 'array'])
        self.assertEqual(root.findtext('array/array/number'), '2')
        self.assertEqual(root.findtext('array/array/array/string'), 'OK')
        self.assertEqual(root[0][-1].text, '2')
        self.assertEqual(root[1].findtext('array/string'), 'OK')

    def test_empty_document_and_declarations_have_no_xml_values(self):
        for source in ('', '|# comment #| const Temp = 1;'):
            with self.subTest(source=source):
                self.assertEqual(list(self.convert(source)), [])

    def test_invalid_syntax_reports_position(self):
        for source in ('0', '01', '-1', '+2', '1.2', '[1, 2]', '[1',
                       '"unfinished', '|# unfinished', 'const A = 2',
                       'const A1 = 2;', 'constA = 2;', '@{A', '@{}'):
            with self.subTest(source=source):
                self.assert_rejected(source, 'строка 1, столбец')

    def test_unknown_constant_reports_its_location(self):
        self.assert_rejected('1\n[@{Missing}]', 'строка 2, столбец 2')
        self.assert_rejected('@{Future} const Future = 1;', 'Future')

    def test_duplicate_constant_rejected(self):
        self.assert_rejected('const A = 1;\nconst A = 2;', 'уже объявлена')

    def test_invalid_xml_character_rejected(self):
        self.assert_rejected('"a\x00b"', 'XML')

    def test_invalid_utf8_rejected(self):
        self.assert_rejected(b'"\xff"', 'UTF-8')

    def test_output_is_required(self):
        result = self.invoke('1', [])
        self.assertEqual(result.returncode, USAGE_ERROR)
        self.assertIn(b'--output', result.stderr)

    def test_long_output_option_and_output_failure(self):
        result = self.invoke('3', ['--output', str(self.target)])
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        self.assertEqual(ElementTree.parse(self.target).findtext('number'), '3')
        path = self.directory / 'missing' / 'out.xml'
        result = self.invoke('3', ['--output', str(path)])
        self.assertEqual(result.returncode, USAGE_ERROR)
        self.assertIn('записать', result.stderr.decode())
