"""Offline regression checks for Git, command shims and review profiles."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from build import install
from codex import opus_review
from diagnostics import doctor


class Windows(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="windows checks ")
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)

    def test_skill_line_endings(self):
        repo = self.home / "upstream"
        repo.mkdir()
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update(HOME=str(self.home), USERPROFILE=str(self.home))

        def git(*args):
            return subprocess.run(["git", *args], cwd=repo, env=env, check=True,
                                  capture_output=True, timeout=5).stdout.strip().decode()

        git("init", "-q")
        git("config", "uploadpack.allowAnySHA1InWant", "true")
        git("config", "--global", "protocol.https.allow", "never")
        git("config", "--global", f"url.{repo.as_posix()}.insteadOf",
            "https://github.com/backnotprop/pstack.git")
        (repo / "LICENSE").write_bytes(b"fixture\n")
        flag = b"disable-model-invocation: true"
        policy = {("pstack", "auto"): "invocable", ("pstack", "manual"): "user-only"}
        for _, name in policy:
            folder = repo / "skills" / name
            folder.mkdir(parents=True)
            (folder / "SKILL.md").write_bytes(
                b"---\nname: " + name.encode() + b"\n" + flag + b"\n---\nBody\n")
        git("-c", "core.autocrlf=false", "add", ".")
        git("-c", "user.name=Fixture", "-c", "user.email=test@example.invalid",
            "commit", "-qm", "fixture")
        pin = git("rev-parse", "HEAD")
        files = {}
        with patch.dict(os.environ, env, clear=True):
            for mode in ("false", "true"):
                git("config", "--global", "core.autocrlf", mode)
                files[mode] = install.skill_files("backnotprop/pstack", pin, policy, {})
                for name, count in (("auto", 0), ("manual", 1)):
                    with self.subTest(autocrlf=mode, skill=name):
                        data = files[mode][f".agents/skills/{name}/SKILL.md"]
                        self.assertEqual(data.splitlines().count(flag), count)
        self.assertEqual(files["false"], files["true"])

    def test_missing_command(self):
        with patch.dict(os.environ, PATH=str(self.home)):
            self.assertEqual(doctor.cli("opencode"), "missing")

    @unittest.skipUnless(sys.platform == "win32", "Windows command shim")
    def test_cmd_version(self):
        (self.home / "opencode.cmd").write_bytes(b"@echo opencode v2.4.3\r\n")
        with patch.dict(os.environ, PATH=str(self.home), PATHEXT=".EXE;.CMD"):
            self.assertEqual(doctor.cli("opencode"), "2.4.3")

    def test_review_profiles(self):
        reply = json.dumps({"is_error": False, "subtype": "success", "result": "ok",
                            "modelUsage": {"claude-opus-5-6": {"outputTokens": 1}}})
        for platform in ("win32", "linux"):
            for bound in (False, True):
                with self.subTest(platform=platform, bound=bound):
                    self.check_profile(platform, bound, reply)

    def check_profile(self, platform, bound, reply):
        profile = str(self.home)
        parent = dict(USERPROFILE=profile, HOME=str(self.home / "other"),
                      SystemRoot=os.environ.get("SystemRoot", r"C:\Windows"),
                      APPDATA=profile, LOCALAPPDATA=profile, TEMP=profile,
                      ANTHROPIC_BASE_URL="unused", CLAUDE_CONFIG_DIR="unused")
        if bound:
            parent["CLAUDE_CODE_OAUTH_TOKEN"] = "fixture"
        cli = self.home / "pinned"
        with (patch.dict(os.environ, parent, clear=True), patch.object(sys, "platform", platform),
              patch.object(opus_review, "checked_cli", return_value=cli),
              patch.object(subprocess, "run") as run, patch("sys.stdout")):
            run.return_value = subprocess.CompletedProcess([], 0, reply.encode(), b"")
            error = opus_review.review("review this")
        if platform == "linux" and not bound:
            run.assert_not_called()
            self.assertEqual(error, "실행 환경에 Claude 인증 연결 없음")
            return
        self.assertIsNone(error)
        run.assert_called_once()
        self.assertEqual(Path(run.call_args.args[0][0]), cli)
        env = run.call_args.kwargs["env"]
        if not bound:
            self.assertFalse(any(k.upper().startswith("ANTHROPIC_") for k in env))
            self.assertNotIn("CLAUDE_CONFIG_DIR", env)
            self.assertNotIn("CLAUDE_CODE_OAUTH_TOKEN", env)
            self.assertEqual(env.get("HOME"), profile)
            self.assertEqual(env.get("USERPROFILE"), profile)
        else:
            self.assertEqual(env.get("CLAUDE_CODE_OAUTH_TOKEN"), "fixture")
            self.assertNotEqual(env.get("HOME"), profile)
        temporary = ["HOME"] if bound else []
        if platform == "win32":
            if bound:
                temporary.append("USERPROFILE")
            temporary.extend(["APPDATA", "LOCALAPPDATA", "TEMP"])
        for key in temporary:
            self.assertIn(key, env)
            path = Path(env[key])
            self.assertTrue(path.is_absolute())
            self.assertNotEqual(path, self.home)
            self.assertFalse(path.exists(), key)
