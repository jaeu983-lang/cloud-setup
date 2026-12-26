import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import build_setup as source


def read(name):
    return (HERE / name).read_text(encoding="utf-8")


def build():
    originals = source.files()
    model, = [line.split()[1] for line in originals["MODELS.md"].splitlines()
              if line.startswith("astra_model:")]
    if model != "gpt-6.3-astra":
        raise SystemExit("원본의 모델 지정이 바뀌었습니다.")
    entry = read("entry.md")
    if model not in entry:
        raise SystemExit("모델 지침이 다릅니다.")
    rules = originals["CLAUDE.md"]
    intake = rules[rules.index("## Intake"):rules.index("- pstack's arena")]      # Intake, then Ideas and forks
    report = originals["REPORTING.md"].split("Worker → main")[0]
    policy = (source.PC / "skills-policy.tsv").read_text(encoding="utf-8")
    files = {
        "config.toml": f'model = "{model}"\nmodel_reasoning_effort = "low"\n',
        ".agents/skills/astra/SKILL.md": read("astra.md"),
        "rules/skills-policy.tsv": policy[policy.index("skill\tsource"):],
        "AGENTS.md": entry + "\n" + read("workflow.md") + "\n" + intake + report,
    }
    for name, parent in (("md-structure-principles.md", "md-structure-principles"), ("user-guide-writing.md", "user-guides")):
        files["rules/" + name] = source.swap(originals[name], [("CLAUDE.md#documents", "CLAUDE.md#" + parent)])      # workflow.md has them as two sections
    for name, data in files.items():
        files[name] = (data.replace("CLAUDE.md", "AGENTS.md")
                       .replace("Don't block on the user", "Entry")
                       .replace(" (model names: MODELS.md)", "")
                       .replace(" (yours or a worker's)", "")
                       .replace("Long searches go to the `investigation` role.",
                                "Run long investigations directly."))
    skills = json.loads((source.PC / "skill-lock.json").read_text(encoding="utf-8"))["skills"]
    pin, = {s["commit"] for s in skills.values() if s["source"] == "backnotprop/pstack"}
    pins = {"DietrichGebert/ponytail": source.PONYTAIL, "backnotprop/pstack": pin}
    marker = "CODEX_INSTALL_END"
    script = ("#!/usr/bin/env bash\n(\nset -eu\npython3 -I - <<'" + marker + "'\n"
              + read("runtime.py") + "\ninstall(" + json.dumps(files, ensure_ascii=False, indent=2)
              + ", " + json.dumps(pins) + ")\n" + marker + "\n) || exit 1\n")
    if len(script.encode()) > source.LIMIT or source.SECRET.search(script):
        raise SystemExit("크기 또는 비밀값 검사 실패")
    return script


if __name__ == "__main__":
    out = HERE / "setup.sh"
    script = build().encode()
    if sys.argv[1:] == ["--check"]:
        sys.exit(0 if out.read_bytes() == script else "다시 빌드하세요.")
    out.write_bytes(script)
