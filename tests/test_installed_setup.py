import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]


def load(relative):
    spec = importlib.util.spec_from_file_location(Path(relative).stem, ROOT / relative)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


install = load("build/install.py")
mode = load("claude/bin/mode.py")
doctor = load("diagnostics/doctor.py")


class Skills(unittest.TestCase):
    def test_permissions(self):
        before = b"---\nname: example\n"
        after = b"description: example  \n---\nallowed-tools: Read Bash\n"
        for field in (b"allowed-tools: Read Write Edit Bash\n",
                      b'allowed-tools: "Read Bash"\n',
                      b"allowed-tools:\n  - Read\n  - Bash\n",
                      b"allowed-tools:\n- Read\n- Bash\n",
                      b'"allowed-tools": Bash\n', b"allowed-tools : Bash\n",
                      b"allowed-tools:\n  - Read\n\n  # more\n  - Bash\n"):
            for repo in ("K-Dense-AI/scientific-agent-skills", "backnotprop/pstack"):
                with self.subTest(repo=repo, field=field):
                    original = before + field + after
                    archive = io.BytesIO()
                    with tarfile.open(fileobj=archive, mode="w") as tree:
                        for name in ("SKILL.md", "notes.md"):
                            item = tarfile.TarInfo("skills/example/" + name)
                            item.size = len(original)
                            tree.addfile(item, io.BytesIO(original))

                    def git(args, **kwargs):
                        if "ls-tree" in args:
                            return Mock(stdout=b"100644 blob abc\tskills/example/SKILL.md\n")
                        return Mock(stdout=archive.getvalue())

                    policy = {(repo.split("/")[1], "example"): "invocable"}
                    with patch("subprocess.run", side_effect=git):
                        files = install.skill_files(repo, "pin", policy, {})
                    self.assertEqual(files[".agents/skills/example/notes.md"], original)
                    expected = original if repo == "backnotprop/pstack" else before + after
                    self.assertEqual(files[".agents/skills/example/SKILL.md"], expected)


def entry(*texts, escaped=False, role="assistant", side=False, kind="text"):
    parts = [{"type": kind, "text": text} for text in texts]
    return json.dumps({"type": role, "isSidechain": side, "message": {"content": parts}},
                      ensure_ascii=escaped).encode()


class Transcript(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=ROOT)
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "session.jsonl"

    def test_last_valid_line(self):
        a, b = "모드: 코덱스 주도", "모드: 클로드 주도"
        large = "x" * (3 * 1024**2)
        ignored = [entry(a, role="user"), entry(a, side=True), entry(a, kind="tool_use"),
                   entry("prefix " + a, a + " suffix"), entry(a)[:-1], entry(large)]
        self.path.write_bytes(b"\n".join(ignored))
        self.assertIsNone(mode.last_mode(self.path))
        hit = entry(a, large + "\n" + a + "\n**" + b + "**\nend", escaped=True)
        self.path.write_bytes(b"\n".join([entry(a), hit, *ignored]))
        self.assertEqual(mode.last_mode(self.path), "클로드")
        with self.path.open("ab") as stream:
            stream.write(b"\n" + entry(a))
        self.assertEqual(mode.last_mode(self.path), "코덱스")

    @unittest.skipUnless(Path("/proc/self/io").is_file(), "requires Linux read counters")
    def test_read_volume(self):
        def read_bytes():
            return int(Path("/proc/self/io").read_text().split("rchar: ")[1].split()[0])

        prefix = (entry("x" * 4096) + b"\n") * 2048
        self.path.write_bytes(prefix)
        start = read_bytes()
        self.assertIsNone(mode.last_mode(self.path))
        # Allow counter reads and small overlapping buffers beyond one pass.
        self.assertLessEqual(read_bytes() - start, len(prefix) * 1.1)
        with self.path.open("ab") as stream:
            stream.write(entry("모드: 클로드 주도"))
        start = read_bytes()
        self.assertEqual(mode.last_mode(self.path), "클로드")
        self.assertLess(read_bytes() - start, len(prefix) // 2)

    def test_hook_missing_transcript(self):
        result = subprocess.run([sys.executable, "-B", mode.__file__],
                                input=json.dumps({"transcript_path": str(self.path)}).encode(),
                                capture_output=True, timeout=10)
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, b"", b""))


class RemoteCLI(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=ROOT)
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        folder = self.home / ".claude/remote/ccd-cli"
        folder.mkdir(parents=True)
        for version, stamp in (("3.0.0", 100), ("2.0.0", 200), ("4.0.0", 300)):
            path = folder / version
            path.touch()
            path.chmod(0o644 if stamp == 300 else 0o755)
            os.utime(path, (stamp, stamp))
        (folder / "5.0.0").mkdir()
        self.latest = str(folder / "2.0.0")

    @patch("shutil.which", return_value=None)
    def test_lookup(self, which):
        self.assertEqual(doctor.find_cli("claude", self.home), self.latest)
        self.assertEqual(doctor.find_cli("codex", self.home), "codex")
        self.assertEqual(doctor.find_cli("claude", self.home / "empty"), "claude")
        which.return_value = str(self.home / "bin/claude")
        self.assertEqual(doctor.find_cli("claude", self.home), which.return_value)

    def test_remote_checks(self):
        with patch.object(doctor, "HOME", self.home), patch("shutil.which", return_value=None), \
                patch("subprocess.run", return_value=Mock(returncode=0, stdout=b"2.0.0")) as run:
            with self.subTest("plugin"):
                doctor.run("claude", "plugin", "list", "--json")
                self.assertEqual(run.call_args.args[0][0], self.latest)
            with self.subTest("version"):
                self.assertEqual(doctor.cli("claude"), "2.0.0")
                self.assertEqual(run.call_args.args[0][0], self.latest)
