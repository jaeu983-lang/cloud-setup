import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = Path(__file__).resolve().parent


class Setup(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.root = self.home / "custom"
        self.env = dict(HOME=temp.name, CODEX_HOME=str(self.root), PATH=os.environ["PATH"],
                        LANG="C.UTF-8", CODEX_SETUP_SKILLS="off", CODEX_SETUP_CLAUDE="off")

    def run_setup(self, ok=True):
        proc = subprocess.run(["bash", HERE / "setup.sh"], cwd=self.home,
                              env=self.env, capture_output=True, text=True)
        self.assertEqual(proc.returncode == 0, ok, proc.stderr)
        return proc.stdout

    def test_paste(self):
        del self.env["CODEX_HOME"]
        self.assertIn("신규 7개", self.run_setup())
        self.assertIn("신규 0개", self.run_setup())
        self.assertEqual((self.home / ".codex/config.toml").read_text(),
                         'model = "gpt-6.3-astra"\nmodel_reasoning_effort = "low"\n')
        self.assertFalse((self.home / ".claude").exists())

    def test_review_policy(self):
        self.run_setup()
        rules = (self.root / "AGENTS.md").read_text()
        self.assertIn("주 담당은 GPT-6.3 Astra", rules)
        review = rules.split("## 독립 검토", 1)[1]
        opus = review.index("claude-opus-5-6, low")
        fallback = review.index("Opus 연결이 없거나 호출이 실패하면 별도 GPT-6.3 Astra(gpt-6.3-astra, medium)")
        direct = review.index("두 검토자 모두 호출할 수 없을 때만 주 세션")
        self.assertLess(opus, fallback)
        self.assertLess(fallback, direct)
        self.assertNotIn("다른 모델로 대체하지 않는다", review)
        self.assertNotIn("gpt-6.3-astra만 사용", rules)
        self.assertNotIn("opus", (self.root / "config.toml").read_text())

    def test_opus_unavailable(self):
        self.run_setup()
        helper = self.root / "bin/opus_review.py"
        self.assertEqual(helper.read_bytes(), (HERE / "opus_review.py").read_bytes())
        self.assertIn("bin/opus_review.py", (self.root / "AGENTS.md").read_text())
        cli = self.home / ".local/bin/claude"
        cli.parent.mkdir(parents=True)
        cli.write_text("#!/bin/sh\necho untrusted\n")
        cli.chmod(0o700)
        self.env["CODEX_SETUP_CLAUDE"] = "auto"
        self.assertIn("버전 확인 실패", self.run_setup())
        self.assertEqual(cli.read_text(), "#!/bin/sh\necho untrusted\n")
        for token in ("", "dummy-value"):
            proc = subprocess.run([sys.executable, "-I", helper], input="example",
                                  env=dict(self.env, CLAUDE_CODE_OAUTH_TOKEN=token),
                                  text=True, capture_output=True)
            self.assertNotEqual(proc.returncode, 0)
            self.assertFalse(proc.stdout)
            self.assertIn("별도 Astra", proc.stderr)
            self.assertNotIn("dummy-value", proc.stderr)

    def test_opus_isolation_and_result(self):
        module = runpy.run_path(str(HERE / "opus_review.py"))
        review = module["review"]
        model = module["MODEL"]
        data = dict(is_error=False, subtype="success", result="reviewed",
                    modelUsage={model: {"outputTokens": 5}})
        env = {"CLAUDE_CODE_OAUTH_TOKEN": "dummy-value", "ANTHROPIC_API_KEY": "unused",
               "ANTHROPIC_BASE_URL": "https://example.invalid", "OTHER_SECRET": "unused"}
        with mock.patch.dict(os.environ, env, clear=True), \
                mock.patch.dict(review.__globals__, verified=lambda _: True), \
                mock.patch("subprocess.run") as run, mock.patch("builtins.print") as output:
            run.return_value = subprocess.CompletedProcess([], 0, stdout=json.dumps(data))
            self.assertIsNone(review("example"))
            output.assert_called_once_with("reviewed")
            args, kwargs = run.call_args
            self.assertEqual(kwargs["input"], b"example")
            self.assertFalse(Path(kwargs["cwd"]).exists())
            self.assertEqual(set(kwargs["env"]) & set(env), {"CLAUDE_CODE_OAUTH_TOKEN"})
            self.assertNotIn("dummy-value", str(args))
            for flag, val in (("--tools", ""), ("--model", model), ("--effort", "low"),
                              ("--disallowedTools", "mcp__*")):
                self.assertEqual(args[0][args[0].index(flag) + 1], val)
            for change in (dict(is_error=True), dict(modelUsage={"other": {}}),
                           dict(modelUsage={model: {"outputTokens": 0}}),
                           dict(result="dummy-value"), dict(result="")):
                run.return_value.stdout = json.dumps(dict(data, **change))
                self.assertTrue(review("example"))
            output.assert_called_once()

    def test_empty_config(self):
        self.root.mkdir()
        config = self.root / "config.toml"
        config.touch()
        self.assertIn("신규 7개", self.run_setup())
        self.assertIn('model = "gpt-6.3-astra"', config.read_text())
        self.assertTrue((self.home / ".agents/skills/astra/SKILL.md").is_file())
        self.assertIn("신규 0개", self.run_setup())

    def test_config_preserves_unrelated_fields(self):
        self.root.mkdir()
        config = self.root / "config.toml"
        original = '# local\n[features]\napps = false\n'
        config.write_text(original)
        self.run_setup()
        self.assertTrue(config.read_text().endswith(original))
        self.assertIn("신규 0개", self.run_setup())

    def test_config_conflicts(self):
        self.root.mkdir()
        config = self.root / "config.toml"
        config.write_text('model = "user-selected"')
        self.run_setup(False)
        self.assertEqual(config.read_text(), 'model = "user-selected"')
        config.unlink()
        target = self.home / "empty"
        target.touch()
        config.symlink_to(target)
        self.run_setup(False)
        self.assertTrue(config.is_symlink())
        self.assertFalse((self.root / "AGENTS.md").exists())

    def test_download_failure(self):
        fake = self.home / "git"
        fake.write_text("#!/bin/sh\nexit 1\n")
        fake.chmod(0o700)
        self.env["PATH"] = str(self.home) + os.pathsep + self.env["PATH"]
        self.env["CODEX_SETUP_SKILLS"] = "required"
        self.run_setup(False)
        self.assertFalse(self.root.exists())
        del self.env["CODEX_SETUP_SKILLS"]
        self.assertEqual(self.run_setup().count("설치 생략"), 2)
        self.assertTrue((self.root / "AGENTS.md").exists())

    @unittest.skipUnless(os.getenv("TEST_CODEX_SKILLS") == "1", "외부 다운로드 선택 시험")
    def test_upstream(self):
        for key in ("https_proxy", "HTTPS_PROXY", "no_proxy", "NO_PROXY", "SSL_CERT_FILE"):
            if key in os.environ:
                self.env[key] = os.environ[key]
        self.env["CODEX_SETUP_SKILLS"] = "required"
        self.run_setup()
        self.assertIn("신규 0개", self.run_setup())
        skills = self.home / ".agents/skills"
        self.assertTrue((skills / "poteto-mode/playbooks/bug-fix.md").is_file())
        self.assertFalse((skills / "setup-pstack").exists())
        self.assertFalse((self.root / "hooks.json").exists())
        locked = ("principle-laziness-protocol", "principle-subtract-before-you-add",
                  "principle-exhaust-the-design-space", "ponytail-task-to-pr")
        for name in locked:
            self.assertIn("allow_implicit_invocation: false",
                          (skills / name / "agents/openai.yaml").read_text())
        if shutil.which("codex"):
            probe = subprocess.run(["codex", "debug", "prompt-input", "probe"],
                                   env=self.env, cwd=self.home, capture_output=True,
                                   timeout=20, check=True, text=True)
            for name in ("ponytail", "poteto-mode", "architect", "astra"):
                self.assertIn(f"/{name}/SKILL.md)", probe.stdout)
            for name in locked:
                self.assertNotIn(f"/{name}/SKILL.md", probe.stdout)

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
            self.assertIn("/astra/SKILL.md)", prompt)      # the CLI may list a skill without its description


if __name__ == "__main__":
    unittest.main()
