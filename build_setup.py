"""Builds setup.sh, the text for the setup script of a Claude Code cloud environment: python -X utf8 build_setup.py
In: pc/ (files copied from ~/.claude on the PC, unchanged) and only/ (what exists only in the cloud). Change a rule there, build, paste again.
--check: says whether setup.sh is what these files give. Every replacement below must hit, so a changed source stops the build instead of slipping through."""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PC, ONLY, OUT = HERE / "pc", HERE / "only", HERE / "setup.sh"
CODEX, OPENCODE = "0.180.0", "2.6.7"
PONYTAIL = "4b36f09c2754e7663f93afe1ee8b79b684e59356"      # v5.4.0, its hooks read before it was taken: read them again before a newer one
LIMIT = 64 * 1024                                       # the environment form takes a file up to 64 KB
SECRET = re.compile(r"sk-[\w-]{20}|AKIA[0-9A-Z]{16}|gh[pousr]_\w{30}|github_pat_\w{30}|PRIVATE KEY|[\w.+-]+@[\w-]+\.[a-z]{2}")
MARK = "EOF_7f3a"


def swap(text, pairs):
    for old, new in pairs:
        if old not in text:
            raise SystemExit(f"바꿀 글이 없음(원본이 바뀜): {old[:80]}")
        text = text.replace(old, new)
    return text


def linux(text):
    """C:\\Users\\user\\x\\y -> ~/x/y, C:\\Projects\\atlas\\x -> x: beside this repository the clones have no common folder above them."""
    text = re.sub(r"C:\\Users\\user\\([\w.\\-]+)", lambda m: "~/" + m[1].replace("\\", "/"), text)
    text = re.sub(r"C:\\Projects\\atlas\\([\w.\\-]+)", lambda m: "../" + m[1].replace("\\", "/"), text)
    if left := re.search(r"[A-Z]:[\\/]\w+", text):
        raise SystemExit(f"윈도 경로가 남음: {left[0]}")
    return text


def files():
    read = lambda p: p.read_text(encoding="utf-8").replace("\r\n", "\n")
    out = {n: linux(read(PC / n)) for n in ("MODELS.md", "REPORTING.md", "briefs.md", "md-structure-principles.md", "agents/worker.md", "skills/astra/SKILL.md")}
    out["user-guide-writing.md"] = swap(read(PC / "user-guide-writing.md"), [
        ("저장소 자리는 PC에서 `D:\\Projects\\guide_artifact_kit`이다. 없는 곳에서는 프로젝트 옆에", "저장소 자리는 프로젝트 옆이다. 비공개라 이 세션에 붙어 있어야 받아진다. 없으면"),
        ("```powershell", "```bash"), ("C:/Users/user/anaconda3/python.exe", "python3"), (" --pdf\n", "\n"),
        ("PDF도 내는 문서면 쪽마다 본다.", "PDF도 내는 문서면 PC에서 만들어 쪽마다 보도록 남긴다(만드는 명령이 Windows의 Edge나 Chrome만 찾는다)."),
        ("PDF가 있으면 다시 만든다.", "PDF가 있으면 다시 만들 일도 PC에 남긴다."),
        ("\\", "/")])
    main, imports = linux(read(PC / "CLAUDE.md")).split("\n@~/.claude/MODELS.md", 1)
    out["CLAUDE.md"] = main.rstrip() + "\n" + read(ONLY / "CLOUD.md") + "\n@~/.claude/MODELS.md" + imports
    out["bin/astra.sh"] = swap(read(PC / "bin/astra.sh"), [
        ('tmp=$(mktemp -d);', 'bash "$CL/bin/codex_check.sh" || { echo "SKIPPED: the Astra step did not run. Go on without it and say so in the report."; exit 6; }\n\ntmp=$(mktemp -d);'),
        ("7 timeout (", "6 Codex not ready here, 7 timeout ("),
        (" -c windows.sandbox=elevated", ""),
        ('"$(cygpath -w "$(cd "$dir" && pwd)")"', '"$(cd "$dir" && pwd)"'),
        ('"$(cygpath -w "$tmp/reply")"', '"$tmp/reply"')])
    out["deepseek.md"] = linux(swap(read(PC / "deepseek.md"), [
        ("`%TEMP%/tmp.*/err`", "`/tmp/tmp.*/err`"),
        ("(`taskkill /T /F` on the opencode PID)", "(`pkill -TERM -P <opencode PID>`, then the PID itself)"),
        # history and measurements stay in pc/: the text to paste is near its limit
        (" Cause found 2026-11-30: `opencode run` waits forever on an open stdin, which a background shell can hand it; three runs sat 6 hours with no output.", ""),
        (" (2026-12-07, measured: a lane makes about 120-170 tool calls per hour; 50 web-read items with tool checks ran past 3600 s)", ""),
        (" (13 at once hit 22-45 rate-limit retries each)", ""),
        (" The read guard now hashes HEAD, the branch tip, staged changes and stash only, so another worktree's commit or a `git status` index refresh no longer trips it, and `__pycache__` is ignored.", ""),
        ("Git state (HEAD, index, refs) is guarded too;", "Git state (HEAD, branch tip, staged changes, stash) is guarded too;")]))
    out["bin/codex_login.sh"] = read(ONLY / "bin/codex_login.sh")
    ds = read(PC / "bin/ds.sh")
    registry = ds[ds.index("  # a user env var set after"):ds.index('  if [ -n "${OPENCODE_API_KEY:-}" ]; then echo')]
    out["bin/ds.sh"] = swap(ds, [
        (registry, ""),
        ("  logged_in >/dev/null && return 0\n", """  if logged_in >/dev/null; then
    # an unreachable host makes opencode retry until DS_TIMEOUT, so look first
    curl -s -m 20 -o /dev/null https://opencode.ai/ && return 0
    echo "UNREACHABLE: this environment cannot reach opencode.ai. The user adds it to the allowed domains or as the network secret's host. Next: use the fallback in MODELS.md."; exit 5
  fi
"""),
        ("if [ $rc -ne 0 ] || [ ! -s", """if [ $rc -ne 0 ] && grep -qiE 'invalid api key|unauthorized|forbidden|missing api key' "$tmp/err"; then
  echo "REFUSED: OpenCode did not accept the key. OPENCODE_API_KEY holds only a placeholder here; the real key is a network secret of the environment, which the user sets: host opencode.ai, header Authorization, prefix Bearer. Next: do not retry; use the fallback in MODELS.md."
  keep; exit 3
fi
if [ $rc -ne 0 ] || [ ! -s""")])
    for name in ("bin/ds.sh", "bin/astra.sh", "bin/codex_login.sh"):              # the text to paste is near its limit: the code comments stay in pc/
        text = re.sub(r"(?m)^ *# (?!Rules$|Brief$).*\n", "", out[name])
        out[name] = "#!/usr/bin/env bash\n" + "".join(l + "\n" for l in out[name].split("\n")[1:3]) + text.split("\n", 1)[1]
    out["bin/codex_check.sh"] = swap(read(ONLY / "bin/codex_check.sh"), [("CODEX_VERSION", CODEX)])
    out["bin/session_start.sh"] = read(ONLY / "bin/session_start.sh")
    kept = {k: v for k, v in json.loads(read(PC / "settings.json")).items() if k in ("effortLevel", "modelSettings", "autoCompactWindow")}
    hook = {"type": "command", "command": "bash ~/.claude/bin/session_start.sh", "timeout": 15}
    # A session with several repositories starts above them and loads none of their hooks, so Kairos is started from here. With Kairos alone its own hook does it.
    kairos = {"type": "command", "command": 'K="$CLAUDE_PROJECT_DIR/kairos/cloud/start.sh"; [ ! -f "$K" ] || bash "$K"', "timeout": 120}
    out["setup-settings.json"] = json.dumps({**kept, "hooks": {"SessionStart": [
        {"matcher": "startup|clear|compact", "hooks": [hook]}, {"matcher": "startup|resume|clear|compact", "hooks": [kairos]}]}}, separators=(",", ":")) + "\n"
    return out


def build():
    skills = json.loads((PC / "skill-lock.json").read_text(encoding="utf-8"))["skills"]
    pinned = {s["commit"] for s in skills.values() if s["source"] == "backnotprop/pstack"}
    if len(pinned) != 1:
        raise SystemExit("pstack의 판이 하나가 아님")
    rows = [r.split("\t") for r in (PC / "skills-policy.tsv").read_text(encoding="utf-8").splitlines() if r and not r.startswith("#")]
    locked = [r[0] for r in rows if r[1] == "pstack" and r[2] != "invocable"]
    put = "\n".join(f'put {name} <<\'{MARK}\'\n{text.rstrip()}\n{MARK}' for name, text in files().items())
    text = f'''#!/bin/bash
# Setup script of the cloud environment: the user's own Claude Code settings for every repository opened there, and the Codex and OpenCode CLIs.
# Built by build_setup.py in the cloud-setup repository; change the files there, not this text. It holds no key and no sign-in.
# Whatever fails here, the session still starts. Log: ~/.claude/setup.log
C="$HOME/.claude"; S="$HOME/.agents/skills"
mkdir -p "$C" "$S" "$C/skills"
put() {{ mkdir -p "$(dirname "$C/$1")"; cat > "$C/$1"; }}

codex_cli() {{ npm install -g --no-fund --no-audit @openai/codex@{CODEX} >/dev/null 2>&1 && echo "codex: ok" || echo "codex: FAILED"; }}
# npm fetches four builds of 270 MB for one machine; the one in use is copied to bin/, so the rest can go.
opencode_cli() {{
  npm install -g --no-fund --no-audit @opencode/cli@{OPENCODE} >/dev/null 2>&1; rm -rf "$(npm root -g)/@opencode/cli/node_modules"
  opencode --version >/dev/null 2>&1 && echo "opencode: ok" || echo "opencode: FAILED"
}}

# The pstack skills come from their public source, at the version the PC has. Which ones Claude may call by itself is the user's choice.
pstack() {{
  local t; t=$(mktemp -d)
  if git -C "$t" init -q && git -C "$t" fetch -q --depth 1 https://github.com/backnotprop/pstack.git {pinned.pop()} && git -C "$t" checkout -q FETCH_HEAD && cp -r "$t/skills/." "$S/"; then
    local n
    for d in "$S"/*/; do
      n=$(basename "$d"); sed -i '2,/^---\\r*$/{{/^disable-model-invocation:/d}}' "$d/SKILL.md"
      case " {' '.join(locked)} " in *" $n "*) sed -i '1a disable-model-invocation: true' "$d/SKILL.md" ;; esac
      [ "$n" = setup-pstack ] || [ -e "$C/skills/$n" ] || ln -s "$S/$n" "$C/skills/$n"
    done
    echo "pstack: ok, $(ls "$S" | wc -l) skills"
  else echo "pstack: FAILED"; fi
  rm -rf "$t"
}}

# Ponytail from its public source at one version, not the newest. Its task board, band and status line offer are off: the workspace is thrown away.
ponytail() {{
  local p="$HOME/.agents/ponytail"
  mkdir -p "$p" && git -C "$p" init -q && timeout 60 git -C "$p" fetch -q --depth 1 https://github.com/DietrichGebert/ponytail.git {PONYTAIL} && git -C "$p" checkout -qf FETCH_HEAD &&
    timeout 60 claude plugin marketplace add "$p" </dev/null >/dev/null 2>&1 && timeout 60 claude plugin install ponytail@ponytail --config ledger=false </dev/null >/dev/null 2>&1 &&
    echo off > "$C/.ponytail-band" && : > "$C/.ponytail-statusline-nudged" && echo "ponytail: ok" || echo "ponytail: FAILED"
}}

{put}

# Settings that are already there stay; ours are added.
settings() {{ python3 - "$C/settings.json" "$C/setup-settings.json" <<'{MARK}' && echo "settings: ok" || echo "settings: FAILED"
import json, os, sys
old = json.load(open(sys.argv[1])) if os.path.exists(sys.argv[1]) else {{}}
new = json.load(open(sys.argv[2]))
starts = old.setdefault("hooks", {{}}).setdefault("SessionStart", [])
starts += [h for h in new.pop("hooks")["SessionStart"] if h not in starts]
json.dump({{**new, **old}}, open(sys.argv[1], "w"), indent=2)
{MARK}
}}

{{ {{ codex_cli; opencode_cli; }} & pstack & {{ settings; ponytail; }} & wait; echo "done"; }} > "$C/setup.log" 2>&1
cat "$C/setup.log"
exit 0
'''
    if hit := SECRET.search(text):
        raise SystemExit(f"비밀 값이나 주소로 보이는 글: {hit[0][:12]}...")
    if len(text.encode()) > LIMIT:
        raise SystemExit(f"{len(text.encode())}바이트: 64KB를 넘음")
    return text


if __name__ == "__main__":
    text = build()
    if sys.argv[1:] == ["--check"]:
        sys.exit(0 if OUT.exists() and OUT.read_text(encoding="utf-8") == text else "setup.sh가 원본과 다름: 다시 만들 것")
    OUT.write_text(text, encoding="utf-8", newline="\n")
    print(f"{OUT}: {len(text.encode()):,}바이트, {text.count(chr(10)):,}줄")
