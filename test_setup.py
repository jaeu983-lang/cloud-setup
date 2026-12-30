"""python -X utf8 test_setup.py"""
import base64, gzip, os, shutil, subprocess, tempfile, unittest
from pathlib import Path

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

    @unittest.skipUnless(os.name == "posix", "the built scripts are for Linux")
    def test_session_start_corrects_the_platform_hook_skill(self):
        example = """```bash\necho '{"async": true, "asyncTimeout": 300000}'\n```\n"""
        head = "cat > .claude/hooks/session-start.sh << 'EOF'\nset -e\n"
        tail = 'cd "$X"\nEOF\n'
        with tempfile.TemporaryDirectory() as home:
            script = Path(home) / "start.sh"
            script.write_text(build_setup.files()["bin/session_start.sh"], encoding="utf-8")
            def run():
                r = subprocess.run(["bash", script], env={**os.environ, "HOME": home}, capture_output=True, text=True)
                self.assertEqual((r.returncode, r.stderr), (0, ""))
            run()                                            # no such skill: nothing to do
            skill = Path(home) / ".claude/skills/session-start-hook/SKILL.md"
            self.assertFalse(skill.exists())
            skill.parent.mkdir(parents=True)
            skill.write_text(example + head + """echo '{"async": true, "asyncTimeout": 300000}'\n""" + tail + "IMPORTANT: Verify it.\n")
            for _ in range(2):                               # a second start changes nothing more
                run()
                self.assertEqual(skill.read_text(), example + head + tail + "Verify it.\n")

    @unittest.skipUnless(os.name == "posix", "the built scripts are for Linux")
    def test_astra_and_sign_in_with_a_stand_in_codex(self):
        with tempfile.TemporaryDirectory() as home:
            home = Path(home)
            for name, text in build_setup.files().items():
                (home / ".claude" / name).parent.mkdir(parents=True, exist_ok=True)
                (home / ".claude" / name).write_text(text, encoding="utf-8")
            (home / "bin").mkdir()
            (home / "work").mkdir()
            (home / "brief").write_text("task")
            fake = home / "bin/codex"
            fake.write_text("""#!/bin/bash
case "$1 $2" in
  "exec --help") echo --no-subagents; exit ;;
  "login status") [ -e "$HOME/signed_in" ] || [ -e "$HOME/.codex/auth.json" ]; exit ;;
  "login --device-auth") printf 'open \\033[94mhttps://auth.example/device\\033[0m\\ncode \\033[94mAB12-CD345\\033[0m\\n'; exit ;;
esac
echo "$*" > "$HOME/args"; cat > "$HOME/prompt"; echo x >> "$HOME/work/f"
while [ $# -gt 0 ]; do [ "$1" = -o ] && echo reply > "$2"; shift; done
""")
            fake.chmod(0o755)
            (home / "bin/pgrep").write_text("#!/bin/sh\nexit 1\n")      # a real sign-in on this machine must not be seen
            (home / "bin/pgrep").chmod(0o755)
            env = {**{k: v for k, v in os.environ.items() if not k.startswith("CODEX_AUTH_") and k != "CODEX_HOME"}, "HOME": str(home), "PATH": f"{home}/bin:{os.environ['PATH']}"}
            run = lambda script, *a: subprocess.run(["bash", home / ".claude/bin" / script, *a], env=env, capture_output=True, text=True, timeout=30)
            astra = lambda mode, *a: run("astra.sh", mode, "--brief", home / "brief", "--out", home / "out", "--dir", home / "work", *a).returncode

            start = run("session_start.sh").stdout
            self.assertEqual(start, "")
            self.assertFalse((home / ".claude/codex_login.log").exists())
            self.assertIn("https://auth.example/device  code AB12-CD345", run("codex_login.sh").stdout)
            self.assertEqual(astra("read"), 6)
            auth = home / ".codex/auth.json"
            pack = lambda text: base64.b64encode(gzip.compress(text)).decode()
            saved = pack(b"saved sign-in")
            env["CODEX_AUTH_1"] = saved[:-12]                # cut short: no half file, no automatic device code
            self.assertEqual(run("codex_check.sh").returncode, 1)
            self.assertEqual(list(auth.parent.iterdir()), [])
            env["CODEX_AUTH_2"] = saved[-12:]
            start = subprocess.run(["bash", "-x", home / ".claude/bin/codex_check.sh"], env=env, capture_output=True, text=True, timeout=30)
            self.assertNotIn(saved[:20], start.stdout + start.stderr)
            self.assertNotIn("SIGN-IN", run("session_start.sh").stdout)
            self.assertEqual((auth.read_text(), auth.stat().st_mode & 0o777), ("saved sign-in", 0o600))
            env["CODEX_AUTH_1"], env["CODEX_AUTH_2"] = pack(b"other"), ""
            run("codex_check.sh")
            self.assertEqual(auth.read_text(), "saved sign-in")      # a sign-in that is already here stays
            self.assertEqual(list(auth.parent.iterdir()), [auth])
            auth.unlink()
            del env["CODEX_AUTH_1"], env["CODEX_AUTH_2"]
            (home / "signed_in").touch()
            self.assertNotIn("SIGN-IN", run("session_start.sh").stdout)

            for mode, effort, sandbox, code in (("design", "high", "read-only", 4), ("review", "high", "read-only", 4), ("diagnose", "high", "read-only", 4),
                                                ("test", "low", "workspace-write", 0), ("read", "low", "read-only", 4), ("verify", "low", "workspace-write", 4), ("build", "high", "workspace-write", 0)):
                with self.subTest(mode):
                    self.assertEqual(astra(mode), code)      # the stand-in always writes a file: only build and test may
                    args = (home / "args").read_text()
                    self.assertIn(f"model_reasoning_effort={effort} ", args)
                    self.assertIn(f"-s {sandbox} ", args)
            self.assertEqual(astra("review", "--effort", "medium"), 2)
            self.assertIn("--no-subagents", (home / "args").read_text())
            self.assertIn("-m gpt-6.3-astra ", (home / "args").read_text())
            self.assertEqual(astra("read", "--model", "luna"), 4)
            self.assertIn("-m gpt-6-luna -c model_reasoning_effort=low ", (home / "args").read_text())
            (home / "args").unlink()
            for extra in (("review", "--model", "luna"), ("read", "--model", "luna", "--effort", "high"), ("read", "--model", "opus")):
                self.assertEqual(astra(*extra), 2)
            self.assertFalse((home / "args").exists())       # refused before any call
            for mode, effort in (("read", "high"), ("verify", "high"), ("test", "high"), ("build", "low")):
                astra(mode, "--effort", effort)              # a stand-in for a short Claude model sets its own effort
                self.assertIn(f"model_reasoning_effort={effort} ", (home / "args").read_text())
            script = fake.read_text()
            fake.write_text(script.replace('>> "$HOME/work/f"', '> "$HOME/work/.pytest_cache/f"'))
            (home / "work/.pytest_cache").mkdir()
            self.assertEqual(astra("verify"), 0)             # a test cache is not a changed file
            fake.write_text(script)
            fake.write_text(fake.read_text().replace("echo --no-subagents", "echo legacy"))
            self.assertEqual(astra("review"), 4)
            self.assertIn("--disable multi_agent --disable multi_agent_v2", (home / "args").read_text())
            custom = home / "custom codex home"
            env.update(CODEX_HOME=str(custom), CODEX_AUTH_1=saved)
            self.assertEqual(run("codex_check.sh").returncode, 0)
            self.assertEqual((custom / "auth.json").read_text(), "saved sign-in")
            self.assertFalse(auth.exists())
            models = home / ".claude/MODELS.md"
            models.write_text(models.read_text().replace("astra_high: design ", "astra_high: ").replace("astra_low: test ", "astra_low: design "))
            astra("design")                                  # MODELS.md, not the script, sets the effort
            self.assertIn("model_reasoning_effort=low ", (home / "args").read_text())
            self.assertEqual(astra("test"), 2)               # and a mode it does not name does not run


if __name__ == "__main__":
    unittest.main()
