"""python -X utf8 test_setup.py"""
import shutil, subprocess, unittest

import build_setup


class Setup(unittest.TestCase):
    def test_the_text_to_paste_is_what_its_sources_give(self):
        self.assertEqual(build_setup.OUT.read_text(encoding="utf-8"), build_setup.build())

    @unittest.skipUnless(shutil.which("bash"), "needs bash")
    def test_every_script_in_it_parses(self):
        texts = {"setup.sh": build_setup.build(), **{n: t for n, t in build_setup.files().items() if n.endswith(".sh")}}
        for name, text in texts.items():
            with self.subTest(name):
                r = subprocess.run(["bash", "-n"], input=text.encode(), capture_output=True)
                self.assertEqual(r.returncode, 0, r.stderr.decode())


if __name__ == "__main__":
    unittest.main()
