"""Standalone payload installer. Run via the generated setup script."""
import io
import os
import subprocess
import tarfile
from pathlib import Path
import tempfile


def skill_files(repo, pin, policy):
    # Read the pinned tree without checking out or running any upstream scripts.
    with tempfile.TemporaryDirectory() as tmp:
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}

        def git(*args):
            return subprocess.run(
                ["git", *args], cwd=tmp, check=True, capture_output=True, timeout=60,
                env=dict(env, GIT_TERMINAL_PROMPT="0")).stdout

        git("init", "-q")
        git("fetch", "-q", "--depth=1", f"https://github.com/{repo}.git", pin)
        archive = git("archive", "--format=tar", pin, "skills", "LICENSE")
    result = {}
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:") as tree:
        for item in tree:
            if item.isdir():
                continue
            path = Path(item.name)
            if not item.isfile() or path.is_absolute() or ".." in path.parts:
                raise ValueError("잘못된 스킬 경로")
            if item.name == "LICENSE":
                name = "rules/licenses/" + repo.split("/")[1]
            elif len(path.parts) >= 3 and path.parts[0] == "skills":
                skill = path.parts[1]
                if skill == "setup-pstack" or policy.get(skill) == "off":
                    continue
                name = ".agents/" + item.name
            else:
                continue
            result[name] = tree.extractfile(item).read()
    for name in list(result):
        if not name.endswith("/SKILL.md"):
            continue
        folder = name.removesuffix("SKILL.md")
        skill = Path(folder).name
        if repo == "backnotprop/pstack":
            allowed = policy.get(skill, "invocable") == "invocable"
            if allowed:
                result[name] = result[name].replace(b"disable-model-invocation: true\n", b"", 1)
        elif skill == "ponytail-task-to-pr":
            allowed = False
        else:
            continue
        result[folder + "agents/openai.yaml"] = (
            b"policy:\n  allow_implicit_invocation: " + (b"true" if allowed else b"false") + b"\n")
    return result


def install(files, pins):
    home = Path(os.environ["HOME"])
    root = Path(os.getenv("CODEX_HOME") or home / ".codex")
    if not home.is_absolute() or not root.is_absolute():
        raise SystemExit("HOME과 CODEX_HOME에는 절대 경로가 필요합니다.")
    override = root / "AGENTS.override.md"
    if os.path.lexists(override):
        raise SystemExit(f"우선 적용되는 지침이 있습니다. 설치 중단 {override}")
    policy = {}
    for line in files["rules/skills-policy.tsv"].splitlines():
        fields = line.split("\t")
        if len(fields) >= 3 and fields[1] == "pstack":
            policy[fields[0]] = fields[2]
    files = {name: data.encode() for name, data in files.items()}
    mode = os.getenv("CODEX_SETUP_SKILLS", "auto")
    if mode not in ("auto", "off", "required"):
        raise SystemExit("CODEX_SETUP_SKILLS 값은 auto, off, required 중 하나입니다.")
    for repo, pin in pins.items():
        if mode == "off":
            print(f"{repo} 외부 설치 생략")
            continue
        try:
            extra = skill_files(repo, pin, policy)
        except (FileNotFoundError, subprocess.SubprocessError):
            if mode == "required":
                raise SystemExit(f"{repo} 다운로드 실패")
            print(f"경고: {repo} 다운로드 실패. 해당 스킬 설치 생략")
            continue
        if files.keys() & extra.keys():
            raise SystemExit(f"{repo} 스킬 경로 중복")
        files.update(extra)
        print(f"{repo} {pin[:10]} 스킬 {sum(k.endswith('/SKILL.md') for k in extra)}개 확인")
    pending = {}
    for name, data in files.items():
        path = (home if name.startswith(".agents/") else root) / name
        if any(p.is_symlink() for p in (path, *path.parents)):
            raise SystemExit(f"심볼릭 링크가 있습니다. 설치 중단 {path}")
        if os.path.lexists(path):
            if not path.is_file() or path.read_bytes() != data:
                raise SystemExit(f"기존 파일을 보존합니다. 설치 중단 {path}")
        else:
            pending[path] = data
    created = []
    try:
        for path, data in pending.items():
            path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=path.parent) as tmp:
                tmp.write(data)
                tmp.flush()
                os.link(tmp.name, path)
                created.append(path)
    except Exception:
        for path in reversed(created):
            path.unlink()
        raise
    print(f"Codex 설정 파일 확인 완료. 신규 {len(created)}개. 모델 접근 권한은 별도 확인하세요.")
