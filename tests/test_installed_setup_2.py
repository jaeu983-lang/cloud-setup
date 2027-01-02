import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from build.install import merge_config

ROOT = Path(__file__).resolve().parents[1]


def group(*commands, matcher=None):
    result = {"hooks": [{"type": "command", "command": c} for c in commands]}
    if matcher is not None:
        result["matcher"] = matcher
    return result


class InstalledSetup(unittest.TestCase):
    def test_hook_matchers(self):
        base = dict(model="example", effortLevel="high", modelSettings={})
        for existing, desired, expected in [
            ([], "new", [group("managed", matcher="new")]),
            ([group("managed")], "new", [group("managed", matcher="new")]),
            ([group("managed", matcher="old")], "new", [group("managed", matcher="new")]),
            ([group("managed", matcher="old")], None, [group("managed")]),
            ([group("managed", "other", matcher="old")], "new",
             [group("managed", "other", matcher="old")]),
        ]:
            with self.subTest(existing=existing, desired=desired):
                def settings(groups):
                    return dict(base, custom=True, hooks={
                        "PreToolUse": [group("user"), *groups],
                        "PostToolUse": [group("managed", matcher="keep")]})

                wanted = json.dumps(dict(base, hooks={
                    "PreToolUse": [group("managed", matcher=desired)]})).encode()
                result = merge_config("settings.json", json.dumps(settings(existing)).encode(), wanted, {})
                self.assertEqual(json.loads(result), settings(expected))
                self.assertEqual(merge_config("settings.json", result, wanted, {}), result)

    def test_astra_brief_and_git_snapshot(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as folder:
            home = Path(folder)
            work = home / "work"
            work.mkdir()
            config = home / ".claude"
            config.mkdir()
            for name in ("MODELS.md", "briefs.md"):
                shutil.copy(ROOT / "claude" / name, config)
            (home / "brief").write_text("Review")
            (home / "empty").touch()
            # Simulate Git refusing untrusted repositories. Only Git metadata
            # changes during exec, so the file listing cannot detect the edit.
            for name, script in {
                "git": r"""
case " $* " in *" safe.directory="*) ;; *) exit 128 ;; esac
case " $* " in
  *" rev-parse "*) echo initial; field=head ;;
  *" diff "*) field=index ;;
  *) exit 1 ;;
esac
if [ "$CHANGE" = "$field" ] && [ -f "$HOME/ran" ]; then echo changed; fi
""",
                "codex": r"""
touch "$HOME/called"
case "$1 $2" in "login status"|"exec --help") exit 0 ;; esac
while [ "$#" -gt 0 ]; do
    if [ "$1" = -o ]; then
        touch "$HOME/ran"
        echo OK > "$2"
        exit 0
    fi
    shift
done
exit 1
""",
            }.items():
                path = home / name
                path.write_text("#!/bin/sh\n" + script)
                path.chmod(0o755)
            for brief, change, code in [
                ("empty", "", 2), ("work", "", 2), ("brief", "", 0),
                ("brief", "head", 4), ("brief", "index", 4),
            ]:
                with self.subTest(brief=brief, change=change):
                    for marker in ("called", "ran"):
                        (home / marker).unlink(missing_ok=True)
                    env = dict(os.environ, HOME=folder, TMPDIR=folder, CHANGE=change,
                               CLOUD_SETUP_REVIEWER="", PATH=folder + os.pathsep + os.environ["PATH"])
                    result = subprocess.run(
                        ["bash", ROOT / "claude/bin/astra.sh", "review", "--brief", home / brief,
                         "--out", home / "reply", "--dir", work],
                        cwd=home, env=env, capture_output=True)
                    self.assertEqual((result.returncode, (home / "called").exists()), (code, code != 2))

    def test_build_arguments(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as folder:
            root = Path(folder)
            for name in ("build", "common", "claude", "codex", "platforms", "plugins", "diagnostics"):
                shutil.copytree(ROOT / name, root / name)

            def run(*args):
                return subprocess.run([sys.executable, "-B", "-m", "build", *args],
                                      cwd=root, capture_output=True).returncode

            def files():
                return {p.relative_to(root): p.stat().st_mtime_ns
                        for p in root.rglob("*") if p.is_file()}

            for args in [("--unknown",), ("--check", "extra"), ("--check", "--check")]:
                with self.subTest(args=args):
                    before = files()
                    code = run(*args)
                    after = files()
                    changed = sorted(str(p) for p in before.keys() | after.keys()
                                     if before.get(p) != after.get(p))
                    self.assertEqual((code != 0, changed), (True, []))
            self.assertEqual(run(), 0)
            self.assertTrue((root / "setup.sh").is_file())
            self.assertEqual(run("--check"), 0)

    def test_tracked_text_has_no_conflict_markers(self):
        result = subprocess.run(
            ["git", "-c", "safe.directory=*", "grep", "-IlE",
             "^(<<<<<<< |>>>>>>> |=======\r?$)", "--", "."],
            cwd=ROOT, capture_output=True, text=True)
        self.assertIn(result.returncode, (0, 1))
        self.assertEqual(result.stdout.splitlines(), [])
