"""Local setup checks only. Never open login files or send model requests."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

AGENT = "{{agent}}"
TARGET = "{{target}}"
CODEX = "{{codex_version}}"
PONYTAIL = "{{ponytail}}"
VERSION = "{{ponytail_version}}"
PLUGIN = "ponytail@ponytail"
ROOT = Path(__file__).resolve().parents[1]
HOME = Path.home()


def find_cli(name, home):
    path = shutil.which(name)
    if path or name != "claude":
        return path or name
    folder = home / ".claude/remote/ccd-cli"
    try:
        versions = (p for p in folder.iterdir() if not p.is_symlink() and p.is_file() and os.access(p, os.X_OK))
        return str(max(versions, key=lambda p: p.stat().st_mtime_ns, default=name))
    except OSError:
        return name


def run(*args, timeout=15, codex_home=None):
    # Avoid inheriting credentials, tracing and repository-specific Git settings.
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("CODEX_AUTH_", "GIT_", "ANTHROPIC_", "CLAUDE_CODE_OAUTH_"))
           and k not in ("OPENAI_API_KEY", "OPENCODE_API_KEY", "CLAUDE_CONFIG_DIR")}
    if codex_home:
        env["CODEX_HOME"] = codex_home
    # Windows only starts npm's .cmd shims by full path.
    args = (find_cli(args[0], HOME), *args[1:])
    try:
        result = subprocess.run(args, cwd=HOME, stdin=subprocess.DEVNULL, capture_output=True,
                                env=dict(env, GIT_TERMINAL_PROMPT="0"), timeout=timeout)
        if result.returncode == 0:
            return result.stdout.decode("utf-8", "replace")
    except (OSError, subprocess.SubprocessError):
        pass
    return None


def cli(name):
    path = find_cli(name, HOME)
    if path == name and not shutil.which(name):
        return "missing"
    version = run(path, "--version")
    match = re.search(r"\d+\.\d+\.\d+(?:-[\w.]+)?", version or "")
    if not match:
        return "invalid"
    if name == "codex":
        help_text = run("codex", "exec", "--help") or ""
        flags = ["--ignore-user-config", "--ignore-rules", "--disable", "--ephemeral",
                 "--skip-git-repo-check", "--output-last-message"]
        if "--no-subagents" not in help_text:
            # Check binary capabilities even before the user's CODEX_HOME exists.
            with tempfile.TemporaryDirectory() as tmp:
                output = run("codex", "features", "list", codex_home=tmp)
            features = set(re.findall(r"(?m)^([\w-]+)\s", output or ""))
            if not {"multi_agent", "multi_agent_v2"} <= features:
                return "incompatible"
        if any(flag not in help_text for flag in flags):
            return "incompatible"
    return match[0]


def get_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig")) if path.is_file() else {}


def plugin():
    try:
        if get_json(ROOT / "settings.json").get("enabledPlugins", {}).get(PLUGIN) is False:
            return "disabled"
        items = json.loads(run("claude", "plugin", "list", "--json") or "null")
        if not isinstance(items, list):
            return "unverified"
        found = [p for p in items if p.get("id") == PLUGIN]
        if not found:
            return "missing"
        if len(found) != 1 or found[0].get("scope") != "user":
            return "conflict"
        item = found[0]
        if not item.get("enabled"):
            return "disabled"
        if item.get("version") != VERSION:
            return "version-mismatch"
        folder = Path(item["installPath"])
        if item.get("errors") or not folder.is_absolute() or not all(
                (folder / name).is_file() for name in (".claude-plugin/plugin.json",
                "skills/ponytail/SKILL.md", "hooks/claude-codex-hooks.json", "hooks/ponytail-activate.js")):
            return "incomplete"
        records = get_json(ROOT / "plugins/installed_plugins.json").get("plugins", {}).get(PLUGIN, [])
        if not any(p.get("gitCommitSha") == PONYTAIL and p.get("installPath") == str(folder)
                   for p in records):
            return "pin-unverified"
        return "enabled"
    except (OSError, ValueError, KeyError, AttributeError, TypeError):
        return "unverified"


def matches(path, expected):
    try:
        raw = path.read_bytes()
        try:
            raw = raw.decode("utf-8-sig").replace("\r\n", "\n").encode()
        except UnicodeDecodeError:
            pass
        return hashlib.sha256(raw).hexdigest() == expected
    except OSError:
        return False


def report():
    codex = AGENT == "codex"
    manifest = get_json(ROOT / ".cloud-setup-manifest.json")
    prefix = ".agents/skills/" if codex else "skills/"
    policy = ROOT / ("rules/skills-policy.tsv" if codex else "skills-policy.tsv")
    rows = [s.split("\t") for s in policy.read_text(encoding="utf-8").splitlines()[1:]]
    expected = {r[0] for r in rows if r[1] == "pstack" and r[2] != "off" and r[0] != "setup-pstack"}
    if codex:
        expected.update(r[0] for r in rows if r[1] == "ponytail" and r[2] != "off")
    if TARGET == "cloud":
        expected.update(r[0] for r in rows if r[1:3] == ["scientific-agent-skills", "invocable"])
    expected.add("astra")
    pocock = {r[0] for r in rows if r[1:3] == ["mattpocock-skills", "invocable"]}
    expected.update(pocock)
    base = HOME if codex else ROOT
    verified = sum(matches(base / prefix / skill / "SKILL.md",
                           manifest.get(prefix + skill + "/SKILL.md")) for skill in expected)
    print("Pocock managed:", ", ".join(sorted(s for s in pocock if
          matches(base / prefix / s / "SKILL.md", manifest.get(prefix + s + "/SKILL.md")))) or "none")
    entry = "AGENTS.md" if codex else "CLAUDE.md"
    required = [entry, "bin/doctor.py", prefix + "astra/SKILL.md"]
    folder = "rules/" if codex else ""
    required += [folder + f for f in ("WORKFLOW.md", "REPORTING.md", "skills-policy.tsv",
                 "md-structure-principles.md", "user-guide-writing.md")]
    if codex:
        required += ["bin/opus_review.py", prefix + "astra/agents/openai.yaml"]
    else:
        required += ["agents/opus-reviewer.md", "bin/astra.sh", "bin/mode.py", "MODELS.md", "agents/worker.md",
                     "briefs.md"]
        if TARGET == "cloud":
            required += ["bin/session_start.sh", "bin/codex_check.sh", "bin/codex_login.sh",
                         "bin/tools.sh", "bin/tools.py"]
        else:
            for script in ("bin/session_start.sh", "ponytail-statusline.ps1"):
                if script not in manifest and (ROOT / script).is_file() and not (ROOT / script).is_symlink():
                    print(script, "user-managed")
                else:
                    required.append(script)
    ok = all(matches((HOME if f.startswith(".agents/") else ROOT) / f, manifest.get(f)) for f in required)
    if codex:
        import tomllib
        cfg = tomllib.loads((ROOT / "config.toml").read_text(encoding="utf-8-sig"))
        ok &= (cfg.get("model") == "{{astra}}" and cfg.get("model_reasoning_effort") == "{{astra_effort}}"
               and not os.path.lexists(ROOT / "AGENTS.override.md"))
    else:
        cfg = get_json(ROOT / "settings.json")
        starts = cfg.get("hooks", {}).get("SessionStart", [])
        hooks = [group for group in starts for hook in group.get("hooks", [])
                 if hook.get("command") == "bash ~/.claude/bin/session_start.sh" and hook.get("type") == "command"]
        ok &= len(hooks) == 1 and "startup" in (hooks[0].get("matcher") or "startup").split("|")
        command = ("python3 -I" if TARGET == "cloud" else "py -3 -X utf8 -I") + " ~/.claude/bin/mode.py"
        for event, needed in (("SessionStart", {"resume", "compact"}), ("UserPromptSubmit", set())):
            ok &= any(hook.get("command") == command and hook.get("type") == "command"
                      and (not group.get("matcher") or needed <= set(group["matcher"].split("|")))
                      for group in cfg.get("hooks", {}).get(event, []) for hook in group.get("hooks", []))
        ok &= (cfg.get("model") == "{{opus}}" and cfg.get("effortLevel") == "{{opus_effort}}"
               and cfg.get("modelSettings", {}).get("{{opus}}", {}).get("effortLevel") == "{{opus_effort}}")
    plugins = cfg.get("plugins" if codex else "enabledPlugins", {})
    if any(k.startswith("mattpocock-skills@") and (v.get("enabled") if codex else v)
           for k, v in plugins.items()):
        print("Warning: full Pocock plugin configured. Check duplicate tdd. Use pstack tdd only.")
    print(AGENT, "core=ok" if ok else "core=changed-or-missing", f"skills={verified}/{len(expected)}")
    if verified != len(expected):
        print("Optional skills missing, unmanaged or changed. Check setup output.")
    if codex:
        ready = ok and run(sys.executable, "-I", ROOT / "bin/opus_review.py", "--check", timeout=45) is not None
        print("Opus SHA-256:", "verified" if ready else "unverified", "fallback=Astra High")
    else:
        print("ponytail:", plugin(), "expected", VERSION)
        print("Codex CLI:", cli("codex"), "target", CODEX, "fallback=Opus Low")
    print("Model access: untested (local checks only)")
    return 0 if ok else 1


if __name__ == "__main__":
    try:
        sys.exit(report())
    except (ValueError, OSError, AttributeError, KeyError, TypeError, ImportError, IndexError):
        sys.exit("설정 진단 실패. 설치 파일과 Python 버전을 확인하세요.")
