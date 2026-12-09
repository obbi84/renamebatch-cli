import tempfile
import unittest
from pathlib import Path

from renamebatch.model import BatchOptions, build_plan


class RecursivePlanTest(unittest.TestCase):
    def test_nested_files_are_included(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            nested = root / 'nested'
            nested.mkdir()
            (root / 'top.txt').write_text('top', encoding='utf-8')
            (nested / 'deep.jpg').write_text('deep', encoding='utf-8')
            options = BatchOptions(directory=root, prefix='trip-', start=1, recursive=True)
            plans = build_plan(options)
            self.assertEqual([plan.target.name for plan in plans], ['trip-001.jpg', 'trip-002.txt'])


if __name__ == '__main__':
    unittest.main()
