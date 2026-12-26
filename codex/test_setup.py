import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

HERE = Path(__file__).resolve().parent


class Setup(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.root = self.home / "custom"
        self.env = dict(HOME=temp.name, CODEX_HOME=str(self.root), PATH=os.environ["PATH"],
                        LANG="C.UTF-8")

    def run_setup(self, ok=True):
        proc = subprocess.run(["bash", HERE / "setup.sh"], cwd=self.home,
                              env=self.env, capture_output=True, text=True)
        self.assertEqual(proc.returncode == 0, ok, proc.stderr)
        return proc.stdout

    def test_paste(self):
        del self.env["CODEX_HOME"]
        self.assertIn("신규 6개", self.run_setup())
        self.assertIn("신규 0개", self.run_setup())
        self.assertEqual((self.home / ".codex/config.toml").read_text(),
                         'model = "gpt-6.3-astra"\nmodel_reasoning_effort = "low"\n')
        self.assertFalse((self.home / ".claude").exists())

    def test_preserve(self):
        self.root.mkdir()
        path = self.root / "AGENTS.md"
        path.write_text("local")
        self.run_setup(False)
        self.assertEqual(path.read_text(), "local")
        self.assertFalse((self.root / "config.toml").exists())

    def test_link(self):
        self.root.symlink_to(self.home)
        self.run_setup(False)
        self.assertFalse((self.home / "config.toml").exists())

    def test_override(self):
        self.root.mkdir()
        (self.root / "AGENTS.override.md").touch()
        self.run_setup(False)

    @unittest.skipUnless(shutil.which("codex"), "Codex CLI 필요")
    def test_codex(self):
        self.run_setup()
        for effort in ("low", "medium"):
            command = ["codex"]
            if effort == "medium":
                command += ["-c", 'model_reasoning_effort="medium"']
            probe = subprocess.run(command + ["debug", "prompt-input", "probe"],
                                   env=self.env, cwd=self.home, capture_output=True,
                                   timeout=20, check=True)
            prompt = str(json.loads(probe.stdout))
            self.assertIn("Codex 작업 원칙", prompt)
            self.assertIn("설계 대안 선택 전", prompt)


if __name__ == "__main__":
    unittest.main()
