"""Selection and provider changes for the two Matt Pocock skill documents."""
import json
from pathlib import Path
import tempfile
import unittest

from build import generate, install


class Pocock(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        rows = generate.read("common/skills-policy.tsv").splitlines()[1:]
        self.policy = {(src, name): state for name, src, state, *_ in (s.split("\t") for s in rows)}

    def test_selection(self):
        get = lambda tool, file: b"---\nname: sample\n---\nbody\nBe creative. Refuse to give up.\n## Phase 5: fix\n- **Exploring alternative interfaces**"
        result = install.pocock_files(get, "pin", self.policy)
        self.assertEqual(set(result), {
            ".agents/skills/codebase-design/SKILL.md", ".agents/skills/codebase-design/DEEPENING.md",
            ".agents/skills/diagnosing-bugs/SKILL.md", "rules/licenses/mattpocock-skills"})
        self.assertEqual(self.policy["pstack", "tdd"], "invocable")
        self.assertEqual(self.policy["mattpocock-skills", "tdd"], "off")
        self.assertNotIn(b"Phase 5", result[".agents/skills/diagnosing-bugs/SKILL.md"])
        self.assertNotIn(b"Refuse to give up", result[".agents/skills/diagnosing-bugs/SKILL.md"])
        self.assertIn(b"\nbody\n", result[".agents/skills/diagnosing-bugs/SKILL.md"])
        self.assertNotIn(b"Exploring alternative", result[".agents/skills/codebase-design/SKILL.md"])

    def test_same_name_user_skill(self):
        root = self.home / ".claude"
        existing = root / "skills/codebase-design/SKILL.md"
        existing.parent.mkdir(parents=True)
        existing.write_text("user")
        extra = {"skills/codebase-design/SKILL.md": b"a", "skills/codebase-design/DEEPENING.md": b"b",
                 "skills/diagnosing-bugs/SKILL.md": b"c"}
        install.pocock_providers(extra, root, self.home, False)
        self.assertEqual(list(extra), ["skills/diagnosing-bugs/SKILL.md"])
        self.assertEqual(existing.read_text(), "user")

    def test_native_provider_first_and_later(self):
        for codex in (False, True):
            root = self.home / (".codex" if codex else ".claude")
            root.mkdir()
            if codex:
                (root / "config.toml").write_text('[plugins."mattpocock-skills@market"]\nenabled = true\n')
            else:
                (root / "settings.json").write_text(json.dumps(
                    {"enabledPlugins": {"mattpocock-skills@claude-plugins-official": True}}))
            key = (".agents/" if codex else "") + "skills/diagnosing-bugs/SKILL.md"
            original = b"---\nname: diagnosing-bugs\n---\n"
            extra = {key: original}
            with self.assertRaisesRegex(SystemExit, "tdd"):
                install.pocock_providers(extra, root, self.home, codex, strict=True)
            install.pocock_providers(extra, root, self.home, codex)
            self.assertEqual(extra, {})
            (root / ".cloud-setup-manifest.json").write_text(json.dumps({key: install.digest(original)}))
            extra = {key: original}
            install.pocock_providers(extra, root, self.home, codex)
            if codex:
                self.assertIn(b"allow_implicit_invocation: false",
                              extra[".agents/skills/diagnosing-bugs/agents/openai.yaml"])
            else:
                self.assertIn(b"disable-model-invocation: true", extra[key])
