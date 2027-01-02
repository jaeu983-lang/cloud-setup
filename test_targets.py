"""Run every generated bundle offline. Windows payloads run under the host Python."""
import io
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest import mock

from build import generate, install


class Targets(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="install test ")
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.env = dict(HOME=tmp.name, USERPROFILE=tmp.name, CODEX_HOME=str(self.home / "custom"),
                        PATH=os.environ["PATH"], LANG="C.UTF-8", CLAUDE_SETUP_TOOLS="off",
                        CLAUDE_SETUP_SKILLS="off", CODEX_SETUP_SKILLS="off", CODEX_SETUP_CLAUDE="off")
        if os.name == "nt":
            self.env["SystemRoot"] = os.environ["SystemRoot"]

    def run_bundle(self, agent, platform, ok=True):
        path = generate.ROOT / generate.TARGETS[agent, platform]
        cmd = ["bash"] if platform == "cloud" else [sys.executable, "-X", "utf8", "-I"]
        p = subprocess.run([*cmd, path], env=self.env, cwd=self.home, capture_output=True, timeout=20)
        self.assertEqual(p.returncode == 0, ok, p.stderr.decode(errors="replace"))
        return p.stdout.decode()

    def test_rebuild(self):
        for (agent, platform), name in generate.TARGETS.items():
            data = (generate.ROOT / name).read_bytes()
            self.assertLessEqual(len(data), 65536)
            self.assertEqual(data, generate.build(agent, platform).encode())

    def check_pair(self, platform):
        claude = self.home / ".claude"
        claude.mkdir()
        settings = claude / "settings.json"
        hook = {"type": "command", "command": "echo user"}
        config = {"theme": "dark", "statusLine": hook, "model": "old",
                  "hooks": {"SessionStart": [{"hooks": [hook]}], "UserPromptSubmit": [{"hooks": [hook]}]},
                  "modelSettings": {"claude-opus-5-6": {"extra": 1}}}
        settings.write_text(json.dumps(config))
        for agent in ("claude", "codex"):
            root = claude if agent == "claude" else self.home / "custom"
            prefix = "" if agent == "claude" else "rules/"
            old = root / prefix / "user-guide-writing.md"
            old.parent.mkdir(parents=True, exist_ok=True)
            # Fixed bytes, recorded as installed, so later wording changes do not break the test.
            old.write_bytes(b"old")
            (root / ".cloud-setup-manifest.json").write_text(json.dumps(
                {prefix + "user-guide-writing.md": hashlib.sha256(b"old").hexdigest()}))
            self.run_bundle(agent, platform)
            self.assertFalse(old.exists())
            self.assertEqual(old.with_suffix(".md.bak").read_bytes(), b"old")
            self.assertTrue((old.parent / "guide-writing.md").is_file())
            old.write_bytes(b"edited")
            output = self.run_bundle(agent, platform)
            self.assertIn("신규 0개, 갱신 0개", output)
            self.assertIn("사용자 수정본 보존", output)
            self.assertEqual(old.read_bytes(), b"edited")
        data = json.loads(settings.read_text(encoding="utf-8"))
        self.assertEqual(data["model"], "claude-opus-5-6")
        self.assertEqual(data["modelSettings"][data["model"]], {"effortLevel": "low", "extra": 1})
        self.assertEqual(data["theme"], "dark")
        self.assertEqual(data["statusLine"], hook)
        self.assertEqual(len(data["hooks"]["SessionStart"]), 4 if platform == "cloud" else 3)
        self.assertEqual(len(data["hooks"]["UserPromptSubmit"]), 2)
        for event in ("SessionStart", "UserPromptSubmit"):
            self.assertIn({"hooks": [hook]}, data["hooks"][event])      # the user's own hook stays
        self.assertTrue((claude / "bin/session_start.sh").exists())
        self.assertEqual((claude / "ponytail-statusline.ps1").exists(), platform == "windows")
        self.assertIn("astra_high: design diagnose review build", (claude / "MODELS.md").read_text())
        reviewer = (claude / "agents/opus-reviewer.md").read_text()
        self.assertIn("model: claude-opus-5-6\neffort: low\ntools: Read, Grep, Glob", reviewer)
        self.assertIn("opus-reviewer", (claude / "skills/astra/SKILL.md").read_text())
        rules = (self.home / "custom/AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("별도 GPT-6.3 Astra(gpt-6.3-astra, high)", rules)
        self.assertNotIn("opus-reviewer", rules)
        self.assertNotIn("astra.sh", (self.home / ".agents/skills/astra/SKILL.md").read_text(encoding="utf-8"))
        self.assertFalse((self.home / "custom/auth.json").exists())

    def test_cloud_pair(self):
        self.check_pair("cloud")

    def test_windows_pair(self):
        self.check_pair("windows")

    def test_claude_cloud_intake(self):
        title = "### 작업 분류와 스킬 자동 선택"
        self.assertNotIn(title, generate.files("claude", "windows")["CLAUDE.md"])
        data = generate.files("claude", "cloud")
        table = [r.split("|") for r in data["CLAUDE.md"].split(title)[1].splitlines() if r.startswith("| ")]
        pocock = generate.CATALOG["pocock_skills"]
        named = {(n.split(":")[0] if ":" in n else "mattpocock-skills" if n in pocock else "pstack", n.split(":")[-1])
                 for r in table[1:] for n in re.findall("`([^`]+)`", r[3])}
        policy = [r.split("\t") for r in data["skills-policy.tsv"].splitlines()]
        self.assertGreater(len(named), 4)
        self.assertLessEqual(named, {(r[1], r[0]) for r in policy if r[2] == "invocable"})

    def test_lead_modes(self):
        for platform in ("cloud", "windows"):
            for agent, entry, default, first in (("claude", "CLAUDE.md", "클로드", "`astra`"),
                                                 ("codex", "AGENTS.md", "코덱스", "Opus")):
                with self.subTest(agent=agent, platform=platform):
                    text = generate.files(agent, platform)[entry].split("주도 모드\n", 1)[1]
                    self.assertIn(f"말이 없으면 {default} 주도다", text)
                    rows = [[c.strip() for c in r.split("|")[1:-1]] for r in text.splitlines() if r.startswith("| ")]
                    self.assertTrue(rows[0][1].startswith(default))
                    review = next(r for r in rows if r[0].startswith("설계 반론"))
                    second = "`opus-reviewer`" if agent == "claude" else "Astra"
                    if agent == "claude":
                        self.assertIn("Sonnet이면 코덱스 주도로 시작한다", text)
                        self.assertIn("cause-finding `diagnose` follows 주도 모드",
                                      generate.files(agent, platform)["skills/astra/SKILL.md"])
                        self.assertIn("또 실패하거나 Astra를 쓸 수 없으면 클로드 주도로 바꾼다고 위 형식으로", text)
                    else:
                        self.assertIn("Opus 상태와 관계없이 먼저 맡긴다", text)
                        self.assertIn("클로드 주도에서는 2를 먼저 하고, 실패했을 때만 1을 한다", text)
                    for cell, order in ((review[1], (first, second)), (review[2], (second, first))):
                        self.assertLess(cell.index(order[0]), cell.index("실패하면"))
                        self.assertGreater(cell.index(order[1]), cell.index("실패하면"))

    def test_mode_hook(self):
        self.run_bundle("claude", "cloud")
        hooks = json.loads((self.home / ".claude/settings.json").read_text())["hooks"]
        command = hooks["UserPromptSubmit"][0]["hooks"][0]["command"]
        self.assertEqual(hooks["SessionStart"][-1], {"matcher": "resume|compact", "hooks": hooks["UserPromptSubmit"][0]["hooks"]})
        log = self.home / "대화.jsonl"

        def run(*entries, ascii=False):
            log.write_text("broken 주도\n" + "".join(json.dumps(e, ensure_ascii=ascii) + "\n" for e in entries), encoding="utf-8")
            data = json.dumps(dict(transcript_path=str(log), prompt="계속"), ensure_ascii=False).encode()
            p = subprocess.run(["bash", "-c", command], env=self.env, input=data, capture_output=True, timeout=10)
            self.assertEqual((p.returncode, p.stderr), (0, b""))
            return p.stdout.decode()

        def say(text, **extra):
            return dict(type="assistant", message=dict(content=[dict(type="text", text=text)]), **extra)
        codex, claude = say("시작합니다.\n\n모드: 코덱스 주도\n"), say("**모드: 클로드 주도**")
        user = dict(type="user", message=dict(content="모드: 클로드 주도"))
        self.assertEqual(run(), "")
        self.assertIn("코덱스 주도다", run(codex))
        self.assertIn("코덱스 주도다", run(codex, ascii=True))
        self.assertIn("클로드 주도다", run(codex, claude))
        for other in (user, say("예: 모드: 클로드 주도라고 씁니다"), say("> 모드: 클로드 주도"), say("* 모드: 클로드 주도"), say("모드: 클로드 주도", isSidechain=True)):
            self.assertIn("코덱스 주도다", run(codex, other))
        for bad in (b"", b"{}", b'{"transcript_path": "/none"}'):
            p = subprocess.run(["bash", "-c", command], env=self.env, input=bad, capture_output=True, timeout=10)
            self.assertEqual((p.returncode, p.stdout, p.stderr), (0, b"", b""))

    def test_upgrade_and_conflict(self):
        files = {"one.md": b"v1\n", "two.md": b"original"}
        root = self.home / "test"
        apply = lambda: install.apply(files, root, self.home, {}, "windows")
        apply()
        first = root / "one.md"
        first.write_bytes(b"\xef\xbb\xbfv1\r\n")
        files["one.md"] = b"v2\n"
        apply()
        self.assertEqual(first.read_bytes(), files["one.md"])
        files["one.md"] = b"v3\n"
        (root / "two.md").write_bytes(b"edited")
        with self.assertRaises(SystemExit):
            apply()
        self.assertEqual(first.read_bytes(), b"v2\n")
        self.assertEqual((root / "two.md").read_bytes(), b"edited")

    def test_config_version_change(self):
        path = self.home / "config.toml"
        other = b'# custom\n[profiles.work]\nmodel = "user"\n'
        path.write_bytes(other)
        for effort in ("low", "medium"):
            header = f'model = "astra"\nmodel_reasoning_effort = "{effort}"\n'.encode()
            install.apply({"config.toml": header}, self.home, self.home, {}, "cloud")
            self.assertEqual(path.read_bytes(), header + other)
        path.write_bytes(path.read_bytes().replace(b"medium", b"high"))
        with self.assertRaises(SystemExit):
            install.apply({"config.toml": header}, self.home, self.home, {}, "cloud")

    def test_skill_download_retries(self):
        name, body = "skills/how/reference.md", b"text"
        archive = io.BytesIO()
        with tarfile.open(fileobj=archive, mode="w") as tree:
            item = tarfile.TarInfo(name)
            item.size = len(body)
            tree.addfile(item, io.BytesIO(body))
        failed, late = subprocess.CalledProcessError(128, "git"), subprocess.TimeoutExpired("git", 60)
        for failures, error, tries in ((2, failed, 3), (3, failed, 3), (1, late, 1)):
            fetches = []

            def run(args, **_):
                if "fetch" in args:
                    fetches.append(args)
                    if len(fetches) <= failures:
                        raise error
                return subprocess.CompletedProcess(args, 0, archive.getvalue())
            with self.subTest(failures=failures, error=error), mock.patch.object(install.subprocess, "run", run), mock.patch("time.sleep"):
                if failures < tries:
                    self.assertEqual(install.skill_files("backnotprop/pstack", "pin", {}, {}), {".agents/" + name: body})
                else:
                    with self.assertRaises(type(error)):
                        install.skill_files("backnotprop/pstack", "pin", {}, {})
                self.assertEqual(len(fetches), tries)

    def test_rollback(self):
        path = self.home / "first"
        path.write_bytes(b"old")
        legacy = {"first": [install.digest(b"old")]}
        write = install.replace

        def fail_last(path, old, data):
            if path.name == "last":
                raise OSError("disk full")
            write(path, old, data)

        with mock.patch.object(install, "replace", fail_last), self.assertRaises(OSError):
            install.apply(dict(first=b"new", created=b"new", last=b"x"),
                          self.home, self.home, legacy, "cloud")
        self.assertEqual(path.read_bytes(), b"old")
        self.assertFalse((self.home / "created").exists())
        self.assertFalse((self.home / ".cloud-setup-manifest.json").exists())

    @unittest.skipUnless(os.name == "posix", "legacy Linux links")
    def test_legacy_link(self):
        root = self.home / ".claude"
        target = self.home / ".agents/skills/architect"
        target.mkdir(parents=True)
        (target / "SKILL.md").write_bytes(b"preserved")
        link = root / "skills/architect"
        link.parent.mkdir(parents=True)
        link.symlink_to(target)
        files = {"skills/architect/SKILL.md": b"new", "skills/architect/sub/file": b"new"}
        self.assertEqual(install.preserve_legacy_links(files, root, self.home), {})
        self.assertEqual((target / "SKILL.md").read_bytes(), b"preserved")
        link.unlink()
        link.symlink_to(self.home)
        with self.assertRaises(SystemExit):
            install.apply(install.preserve_legacy_links(files, root, self.home), root, self.home, {}, "cloud")

    def test_no_recursive_review(self):
        self.run_bundle("claude", "cloud")
        self.run_bundle("codex", "cloud")
        self.env["CLOUD_SETUP_REVIEWER"] = "1"
        for cmd in (["bash", self.home / ".claude/bin/astra.sh", "review"],
                    [sys.executable, "-I", self.home / "custom/bin/opus_review.py"]):
            p = subprocess.run(cmd, env=self.env, input=b"brief", capture_output=True)
            self.assertNotEqual(p.returncode, 0)
            self.assertTrue(b"Nested review" in p.stdout or "중첩 검토".encode() in p.stderr)


if __name__ == "__main__":
    unittest.main()
