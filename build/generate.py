"""Render four self-contained installers from explicit source modules."""
import base64
import json
from pathlib import Path
import re
import sys
import bz2

ROOT = Path(__file__).resolve().parents[1]
TARGETS = {
    ("claude", "cloud"): "setup.sh",
    ("codex", "cloud"): "codex/setup.sh",
    ("claude", "windows"): "installers/windows/claude.py",
    ("codex", "windows"): "installers/windows/codex.py",
}
LIMIT = 64 * 1024
SECRET = re.compile(r"sk-[\w-]{20}|AKIA[0-9A-Z]{16}|gh[pousr]_\w{30}|github_pat_\w{30}|PRIVATE KEY|[\w.+-]+@[\w-]+\.[a-z]{2}")
PLACEHOLDER = re.compile(r"{{([a-z_]+)}}")
CATALOG = json.loads((ROOT / "plugins/catalog.json").read_text(encoding="utf-8"))


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def settings(values, cloud):
    hooks = [{"matcher": "startup|clear|compact", "hooks": [
        dict(type="command", command="bash ~/.claude/bin/session_start.sh", timeout=15)]}]
    result = dict(model=values["opus"], effortLevel=values["opus_effort"],
                  modelSettings={values["opus"]: {"effortLevel": values["opus_effort"]}},
                  autoCompactWindow=400000, hooks={"SessionStart": hooks})
    if cloud:
        command = 'K="$CLAUDE_PROJECT_DIR/kairos/cloud/start.sh"; [ ! -f "$K" ] || bash "$K"'
        hooks.append({"matcher": "startup|resume|clear|compact", "hooks": [
            dict(type="command", command=command, timeout=120)]})
    else:
        preset = json.loads(read("platforms/windows/claude-settings.json"))
        result["env"] = {"CLAUDE_CODE_MAX_CONTEXT_TOKENS": preset["env"]["CLAUDE_CODE_MAX_CONTEXT_TOKENS"]}
        result["statusLine"] = dict(type="command", command='powershell -NoProfile -File "$HOME/.claude/ponytail-statusline.ps1"')
    python = "python3 -I" if cloud else "py -3 -X utf8 -I"
    mode = [dict(type="command", command=python + " ~/.claude/bin/mode.py", timeout=10)]
    hooks.append({"matcher": "resume|compact", "hooks": mode})
    result["hooks"]["UserPromptSubmit"] = [{"hooks": mode}]
    return json.dumps(result, indent=2) + "\n"


def files(agent, platform):
    cloud = platform == "cloud"
    claude = agent == "claude"
    folder = "platforms/" + platform
    values = {**json.loads(read("common/models.json")), **json.loads(read(folder + "/paths.json")),
              "entry": "CLAUDE.md" if claude else "AGENTS.md",
              "rules": "~/.claude" if claude else "$CODEX_HOME/rules",
              "skills": "~/.claude/skills" if claude else "~/.agents/skills",
              "agent": agent, "target": platform,
              "report": "REPORTING.md",
              "research": "Long searches go to the investigation role." if claude else "Run long investigations directly or in a separate low-effort agent.",
              **CATALOG}
    root = values["guide_root"][agent]
    kit = root + "/guide_artifact_kit"
    values["guide_path"] = f"`{kit}/`"
    if not cloud and not claude:
        values["guide_path"] = f"`$env:CODEX_HOME/guide_artifact_kit/`(기본 `{kit}/`)"
        values["python"] = (f'$cx = if ($env:CODEX_HOME) {{ $env:CODEX_HOME }} else {{ "{root}" }}\n   '
                            + values["python"])
        kit = "$cx/guide_artifact_kit"
    values["guide_check"] = kit + "/check.py" if cloud and claude else f'"{kit}/check.py"'

    def render(path):
        return PLACEHOLDER.sub(lambda m: values[m[1]], read(path)).rstrip() + "\n"

    for part in ("core", "decisions", "workflow", "review", "code", "documents"):
        values[part] = render(f"common/{part}.md").rstrip()
    values["reporting"] = render("common/REPORTING.md").rstrip()
    values["models"] = render(f"{agent}/MODELS.md").rstrip()
    data = {("" if claude else "rules/") + name: render("common/" + name) for name in
            ("md-structure-principles.md", "guide-writing.md", "skills-policy.tsv")}
    prefix = "" if claude else "rules/"
    data[prefix + "WORKFLOW.md"] = values["workflow"] + "\n\n" + values["code"] + "\n"
    data[prefix + "REPORTING.md"] = values["reporting"] + "\n"
    rows = [r.split("\t") for r in data[prefix + "skills-policy.tsv"].splitlines()[1:]]
    selected = {r[0] for r in rows if r[1:3] == ["mattpocock-skills", "invocable"]}
    if selected != set(CATALOG["pocock_skills"]) or "tdd" in selected:
        raise ValueError("Pocock 스킬 목록과 정책이 다릅니다.")
    data["bin/doctor.py"] = render("diagnostics/doctor.py")
    if claude:
        values["platform"] = render(folder + ("/CLOUD.md" if cloud else "/WINDOWS.md")).rstrip()
        data["settings.json"] = settings(values, cloud)
        for name in ("CLAUDE.md", "MODELS.md", "briefs.md", "agents/worker.md", "agents/opus-reviewer.md",
                     "bin/astra.sh", "bin/mode.py", "skills/astra/SKILL.md"):
            data[name] = render("claude/" + name)
        data["bin/session_start.sh"] = render(folder + "/bin/session_start.sh")
        if cloud:
            data["bin/tools.sh"] = render(folder + "/tools.sh")
            data["bin/tools.py"] = render(folder + "/tools.py")
            data["bin/codex_login.sh"] = render(folder + "/bin/codex_login.sh")
            data["bin/codex_check.sh"] = render(folder + "/bin/codex_check.sh")
        else:
            data["ponytail-statusline.ps1"] = render(folder + "/ponytail-statusline.ps1")
    else:
        values["dispatch"] = render("codex/workflow.md").rstrip()
        data["config.toml"] = 'model = "{astra}"\nmodel_reasoning_effort = "{astra_effort}"\n'.format(**values)
        data["AGENTS.md"] = render("codex/AGENTS.md") + "\n경로 표기에서 CODEX_HOME의 기본값은 ~/.codex다.\n"
        if cloud:
            data["AGENTS.md"] += "\n" + read("codex/cloud-intake.md")
        data[".agents/skills/astra/agents/openai.yaml"] = "policy:\n  allow_implicit_invocation: false\n"
        data[".agents/skills/astra/SKILL.md"] = render("codex/astra.md")
        data["bin/opus_review.py"] = read("codex/opus_review.py")
        if ('MODEL = "{opus}"'.format(**values) not in data["bin/opus_review.py"]
                or '"--effort", "{opus_effort}"'.format(**values) not in data["bin/opus_review.py"]):
            raise ValueError("Opus 모델 설정 불일치")
    for name, body in data.items():
        if PLACEHOLDER.search(body) or SECRET.search(body):
            raise ValueError(f"변환 누락 또는 비밀값 의심 {name}")
    return data


def build(agent, platform):
    skills = json.loads(read("common/skill-lock.json"))["skills"]
    pin, = {s["commit"] for s in skills.values() if s["source"] == "backnotprop/pstack"}
    pins = {"backnotprop/pstack": pin}
    if agent == "codex":
        pins["DietrichGebert/ponytail"] = CATALOG["ponytail"]
    pins["mattpocock/skills"] = CATALOG["pocock"]
    installer = read("build/install.py")
    if platform == "cloud":
        pins["K-Dense-AI/scientific-agent-skills"] = CATALOG["scientific_agent_skills"]
    pins["jaeu983-lang/cloud-setup"] = CATALOG["guide_kit"]
    legacy = json.loads(read(f"build/legacy-{agent}.json"))
    data = json.dumps([files(agent, platform), pins, legacy, agent, platform], ensure_ascii=False)
    payload = base64.b85encode(bz2.compress(data.encode())).decode()
    body = ("# Generated by python -m build. Edit sources in cloud-setup.\n" +
            installer + "\nimport base64, bz2\nPAYLOAD = '''\n" +
            "\n".join(payload[i:i + 1000] for i in range(0, len(payload), 1000)) + "\n'''\ninstall(*json.loads(bz2.decompress(base64.b85decode(PAYLOAD.replace('\\n', '')))))\n")
    if agent == "codex" and platform == "cloud":
        body += "\n" + read("codex/workspace.py")
    if platform == "cloud":
        body = "#!/usr/bin/env bash\n(\nset -eu\npython3 -I - <<'SETUP_END'\n" + body + "SETUP_END\n) || exit 1\n"
    if len(body.encode()) > LIMIT or SECRET.search(body):
        raise ValueError(f"{agent} {platform} 크기 또는 비밀값 검사 실패 {len(body.encode())}")
    return body


def main(only=None):
    if sys.argv[1:] not in ([], ["--check"]):
        sys.exit("사용법: python3 -m build [--check]")
    for (agent, platform), relative in TARGETS.items():
        if only and agent != only:
            continue
        path = ROOT / relative
        data = build(agent, platform).encode()
        if sys.argv[1:] == ["--check"]:
            if not path.exists() or path.read_bytes() != data:
                sys.exit(f"다시 빌드하세요. {relative}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        print(relative, len(data))
