import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from wordfreq.cli import main


class CliTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def write(self, name, text):
        path = self.dir / name
        path.write_text(text, encoding='utf-8')
        return str(path)

    def run_cli(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_prints_table_for_single_file(self):
        path = self.write('notes.txt', 'env env path\n')
        code, out, _ = self.run_cli([path, '--top', '2'])
        self.assertEqual(code, 0)
        self.assertEqual(out.splitlines()[0].split(), ['word', 'count', 'share'])

    def test_json_output_shape(self):
        path = self.write('notes.txt', 'env env path\n')
        code, out, _ = self.run_cli([path, '--json', '--top', '1'])
        payload = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual(payload['tokens'], 3)
        self.assertEqual(payload['words'], 2)
        self.assertEqual(payload['top'], [{'word': 'env', 'count': 2}])

    def test_glob_reads_matching_files(self):
        self.write('a.txt', 'env\n')
        self.write('b.txt', 'env audit\n')
        code, out, _ = self.run_cli([str(self.dir / '*.txt'), '--json'])
        payload = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual(payload['files'], 2)

    def test_missing_file_exits_two(self):
        code, _, err = self.run_cli([str(self.dir / 'missing.txt')])
        self.assertEqual(code, 2)
        self.assertIn('no readable input files', err)

    def test_bad_top_is_rejected(self):
        path = self.write('notes.txt', 'env\n')
        with self.assertRaises(SystemExit) as ctx:
            self.run_cli([path, '--top', '0'])
        self.assertEqual(ctx.exception.code, 2)

    def test_version_flag_exits_zero(self):
        with self.assertRaises(SystemExit) as ctx:
            self.run_cli(['--version'])
        self.assertEqual(ctx.exception.code, 0)
