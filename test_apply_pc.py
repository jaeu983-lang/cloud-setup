"""python -X utf8 test_apply_pc.py"""
import tempfile
import unittest
from pathlib import Path

import apply_pc


class Apply(unittest.TestCase):
    def test_only_untouched_files_are_replaced(self):
        first = apply_pc.git("log", "--format=%H", "--diff-filter=A", "--", "pc/MODELS.md").decode().split()[-1]
        old = apply_pc.git("show", f"{first}:pc/MODELS.md").replace(b"\n", b"\r\n")      # an older version, as Windows may hold it
        new = lambda name: apply_pc.git("show", f"HEAD:pc/{name}")
        with tempfile.TemporaryDirectory() as home:
            home = Path(home)
            (home / "MODELS.md").write_bytes(old)
            (home / "briefs.md").write_bytes(b"my own edit")
            (home / "settings.json").write_bytes(b"{}")
            (home / "bin").mkdir()
            (home / "bin/astra.sh").write_bytes(new("bin/astra.sh").replace(b"\n", b"\r\n"))
            plan = apply_pc.apply(home, check=True)
            self.assertEqual((home / "MODELS.md").read_bytes(), old)
            self.assertFalse((home / "CLAUDE.md").exists())

            self.assertEqual(apply_pc.apply(home), plan)
            self.assertEqual((home / "MODELS.md").read_bytes(), new("MODELS.md"))
            self.assertEqual((home / "bin/astra.sh").read_bytes(), new("bin/astra.sh"))
            self.assertEqual((home / "briefs.md").read_bytes(), b"my own edit")
            self.assertEqual((home / "settings.json").read_bytes(), b"{}")
            self.assertEqual([p.read_bytes() for p in home.glob("backups/*/MODELS.md")], [old])

            again = apply_pc.apply(home)
            self.assertTrue(again.pop("briefs.md").startswith("남겨"))
            self.assertEqual(set(again.values()), {"같음"})


if __name__ == "__main__":
    unittest.main()
