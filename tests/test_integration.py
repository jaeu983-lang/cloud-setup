"""Offline checks for shared rules, failure handling and installer recovery."""
import io
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import Mock, patch

from build import generate, install


class Shared(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="setup pair ")
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.cl = self.home / ".claude"
        self.cx = self.home / "custom"
        self.env = dict(HOME=temp.name, USERPROFILE=temp.name, PATH=os.environ["PATH"],
                        CODEX_HOME=str(self.cx), CLAUDE_SETUP_TOOLS="off", CLAUDE_SETUP_SKILLS="off",
                        CODEX_SETUP_SKILLS="off", CODEX_SETUP_CLAUDE="off", LANG="C.UTF-8")
        if os.name == "nt":
            self.env["SystemRoot"] = os.environ["SystemRoot"]

    def setup_bundle(self, agent="claude", target="cloud", success=True):
        cmd = ["bash"] if target == "cloud" else [sys.executable, "-X", "utf8", "-I"]
        file = generate.ROOT / generate.TARGETS[agent, target]
        p = subprocess.run([*cmd, file], cwd=self.home, env=self.env, capture_output=True, timeout=30)
        self.assertEqual(p.returncode == 0, success, p.stderr)
        return p.stdout.decode()

    def doctor(self, root):
        with patch.dict(os.environ, self.env, clear=True):
            return runpy.run_path(str(root / "bin/doctor.py"))

    def test_minimal_global_rules(self):
        for agent, target in generate.TARGETS:
            files = generate.files(agent, target)
            entry = files["AGENTS.md" if agent == "codex" else "CLAUDE.md"]
            for phrase in ("사소함", "복잡함", "WORKFLOW.md", "REPORTING.md", "재위임", "검토 시점",
                           "미등록 pstack·Pocock", "Y:", "비밀", "401", "독립 검토"):
                self.assertIn(phrase, entry)
            for phrase in ("@~/.claude/", "## Ideas and forks", "FIRST tool call", "## Reporting"):
                self.assertNotIn(phrase, entry)
            if agent == "claude":
                self.assertIn("opus-reviewer", entry)
                self.assertNotIn("codex_login", files["bin/session_start.sh"])
            else:
                self.assertIn("별도 GPT-6.3 Astra", entry)

    def test_policy_inventory(self):
        skills = json.loads(generate.read("common/skill-lock.json"))["skills"]
        rows = [r.split("\t") for r in generate.read("common/skills-policy.tsv").splitlines()[1:]]
        self.assertEqual({r[0] for r in rows if r[1] == "pstack"},
                         {k for k, v in skills.items() if v["source"] == "backnotprop/pstack"})
        self.assertEqual({r[0] for r in rows if r[1] == "ponytail"},
                         set(generate.CATALOG["ponytail_skills"]))

    def test_new_skill_requires_opt_in(self):
        archive = io.BytesIO()
        with tarfile.open(fileobj=archive, mode="w") as tf:
            skill = b"---\nname: unseen\n---\n"
            item = tarfile.TarInfo("skills/unseen/SKILL.md")
            item.size = len(skill)
            tf.addfile(item, io.BytesIO(skill))
        with patch("subprocess.run", return_value=Mock(stdout=archive.getvalue())):
            result = install.skill_files("backnotprop/pstack", "test", {}, {})
        self.assertIn(b"disable-model-invocation: true", result[".agents/skills/unseen/SKILL.md"])
        self.assertIn(b"allow_implicit_invocation: false", result[".agents/skills/unseen/agents/openai.yaml"])

    def test_pc_required_fails_before_writes(self):
        for mode in ("required", "typo"):
            self.env["CLAUDE_SETUP_TOOLS"] = mode
            self.setup_bundle(target="windows", success=False)
            self.assertFalse(self.cl.exists())

    def test_custom_pc_ownership(self):
        (self.cl / "bin").mkdir(parents=True)
        (self.cl / "bin/session_start.sh").write_text("echo local")
        self.setup_bundle(target="windows")
        doctor = self.doctor(self.cl)
        with patch.dict(doctor["report"].__globals__, plugin=lambda: "missing", cli=lambda _: "missing"), \
                patch("sys.stdout", new_callable=io.StringIO) as output:
            self.assertEqual(doctor["report"](), 0)
            self.assertIn("user-managed", output.getvalue())
            self.assertIn("skills=1/61", output.getvalue())
            self.assertIn("Optional skills", output.getvalue())

    def test_doctor_detects_missing_hook_and_rule(self):
        self.setup_bundle()
        report = self.doctor(self.cl)["report"]
        cfg = self.cl / "settings.json"
        with patch.dict(report.__globals__, plugin=lambda: "enabled", cli=lambda _: "test"), patch("builtins.print"):
            self.assertEqual(report(), 0)
            original = cfg.read_bytes()
            cfg.write_text(json.dumps(dict(json.loads(original), hooks={})))
            self.assertEqual(report(), 1)
            for event in ("SessionStart", "UserPromptSubmit"):      # the mode hook alone is missing
                data = json.loads(original)
                data["hooks"][event] = [g for g in data["hooks"][event] if "mode.py" not in str(g)]
                cfg.write_text(json.dumps(data))
                self.assertEqual(report(), 1)
            cfg.write_bytes(original)
            cfg.write_text(original.decode().replace("resume|compact", "startup"))
            self.assertNotEqual(cfg.read_bytes(), original)
            self.assertEqual(report(), 1)
            cfg.write_bytes(original)
            (self.cl / "WORKFLOW.md").unlink()
            self.assertEqual(report(), 1)

    def test_compatibility(self):
        self.setup_bundle()
        cli = self.doctor(self.cl)["cli"]
        with patch("shutil.which", return_value="codex"), patch.dict(cli.__globals__,
                run=Mock(side_effect=["codex 0.100.0", "--no-subagents"])):
            self.assertEqual(cli("codex"), "incompatible")

    def test_ponytail_registration_failure_and_retry(self):
        self.setup_bundle()
        with patch.dict(os.environ, self.env, clear=True):
            module = runpy.run_path(str(self.cl / "bin/tools.py"))
        ponytail = module["ponytail"]
        doctor = module["doctor"]
        fake = Mock(side_effect=["[]", "", None, json.dumps([{"name": "ponytail", "source": "directory",
                       "installLocation": str(module["source"])}]), ""])
        status = Mock(side_effect=["missing", "missing", "enabled", "enabled", "disabled"])
        with patch.dict(doctor, plugin=status), patch.dict(ponytail.__globals__, run=fake, checkout=lambda: True):
            self.assertFalse(ponytail())
            self.assertTrue(ponytail())
            flag = self.cl / ".ponytail-band"
            self.assertEqual(flag.read_text().strip(), "off")
            flag.unlink()
            self.assertTrue(ponytail())
            self.assertTrue(flag.exists())
            self.assertFalse(ponytail())
            self.assertEqual(sum("add" in c.args for c in fake.call_args_list), 1)
            self.assertEqual(sum("install" in c.args for c in fake.call_args_list), 2)

    def test_enabled_but_wrong_version_and_disabled(self):
        self.setup_bundle()
        doctor = self.doctor(self.cl)
        plugin = doctor["plugin"]
        existing = [{"id": doctor["PLUGIN"], "enabled": True, "scope": "user", "version": "0.1"}]
        with patch.dict(plugin.__globals__, run=lambda *args: json.dumps(existing)):
            self.assertEqual(plugin(), "version-mismatch")
            existing[0]["enabled"] = False
            self.assertEqual(plugin(), "disabled")
            existing.clear()
            settings = self.cl / "settings.json"
            cfg = json.loads(settings.read_text(encoding="utf-8"))
            cfg["enabledPlugins"] = {doctor["PLUGIN"]: False}
            settings.write_text(json.dumps(cfg))
            self.assertEqual(plugin(), "disabled")

    def test_optional_and_required_tools(self):
        self.env["PATH"] = str(self.home) + os.pathsep + self.env["PATH"]
        for name in ("claude", "codex", "npm"):
            path = self.home / name
            path.write_text("#!/bin/sh\nexit 1\n")
            path.chmod(0o700)
        self.env["CLAUDE_SETUP_TOOLS"] = "auto"
        self.assertIn("경고", self.setup_bundle())
        self.env["CLAUDE_SETUP_TOOLS"] = "required"
        self.setup_bundle(success=False)
        self.assertTrue((self.cl / "CLAUDE.md").is_file())


if __name__ == "__main__":
    unittest.main()
