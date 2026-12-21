import tempfile
import unittest
from pathlib import Path

from sweep import find_duplicates, quarantine


class SweepTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        for name, text in {"a.txt": "same", "sub/b.txt": "same", "c.txt": "diff", "e1": "", "e2": ""}.items():
            path = self.root / name
            path.parent.mkdir(exist_ok=True)
            path.write_text(text)

    def tearDown(self):
        self.tmp.cleanup()

    def test_finds_only_real_duplicates(self):
        groups = find_duplicates(self.root)
        self.assertEqual([[p.name for p in g] for g in groups], [["a.txt", "b.txt"]])

    def test_quarantine_moves_and_rescan_skips_it(self):
        held = self.root / "held"
        moved = quarantine(find_duplicates(self.root), self.root, held)
        self.assertEqual(moved, [held / "sub" / "b.txt"])
        self.assertTrue((self.root / "a.txt").exists())
        self.assertEqual(find_duplicates(self.root, skip=held), [])


if __name__ == "__main__":
    unittest.main()
