import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from renamebatch.cli import main
from renamebatch.model import BatchOptions, apply_plan, build_plan, format_plan, validate_plan


class RenameBatchTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def touch(self, name, text='x'):
        path = self.root / name
        path.write_text(text, encoding='utf-8')
        return path

    def test_build_plan_preserves_suffix_and_order(self):
        self.touch('b.jpg')
        self.touch('a.txt')
        options = BatchOptions(directory=self.root, prefix='trip-', start=4)
        plans = build_plan(options)
        self.assertEqual([plan.target.name for plan in plans], ['trip-004.txt', 'trip-005.jpg'])
        self.assertEqual([plan.number for plan in plans], [4, 5])

    def test_apply_plan_renames_files(self):
        source = self.touch('a.txt', 'hello')
        options = BatchOptions(directory=self.root, prefix='trip-', start=1, dry_run=False)
        plans = build_plan(options)
        apply_plan(plans)
        target = self.root / 'trip-001.txt'
        self.assertFalse(source.exists())
        self.assertEqual(target.read_text(encoding='utf-8'), 'hello')

    def test_validate_plan_reports_existing_target(self):
        self.touch('a.txt')
        self.touch('trip-001.txt')
        options = BatchOptions(directory=self.root, prefix='trip-', start=1)
        errors = validate_plan(build_plan(options))
        self.assertTrue(any('target exists' in error for error in errors))

    def test_cli_defaults_to_dry_run(self):
        self.touch('a.txt')
        out = io.StringIO()
        with redirect_stdout(out):
            code = main([str(self.root), '--prefix', 'trip-', '--start', '1'])
        self.assertEqual(code, 0)
        self.assertTrue((self.root / 'a.txt').exists())
        self.assertIn('Dry run: 1 file(s)', out.getvalue())

    def test_cli_apply_renames_files(self):
        self.touch('a.txt')
        out = io.StringIO()
        with redirect_stdout(out):
            code = main([str(self.root), '--prefix', 'trip-', '--start', '1', '--apply'])
        self.assertEqual(code, 0)
        self.assertTrue((self.root / 'trip-001.txt').exists())
        self.assertIn('Applied 1 file(s)', out.getvalue())

    def test_cli_rejects_missing_directory(self):
        err = io.StringIO()
        with redirect_stderr(err):
            code = main([str(self.root / 'missing'), '--prefix', 'trip-'])
        self.assertEqual(code, 2)
        self.assertIn('directory does not exist', err.getvalue())

    def test_format_plan_mentions_dry_run(self):
        self.touch('a.txt')
        options = BatchOptions(directory=self.root, prefix='trip-', start=1)
        text = format_plan(build_plan(options), dry_run=True)
        self.assertIn('Would rename', text)
        self.assertIn('Dry run: 1 file(s)', text)


if __name__ == '__main__':
    unittest.main()
