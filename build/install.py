"""Standalone payload installer. Run via the generated setup script."""
import io
import hashlib
import json
import re
import stat
import os
import subprocess
import sys
import tarfile
import time
from pathlib import Path
import tempfile


POCOCK = "mattpocock/skills"
SCIENTIFIC = "K-Dense-AI/scientific-agent-skills"
# Wording changes to pinned pstack skills. codex/test_setup.py checks that they still apply.
EDITS = {
    "how": [("Spawn one read-only", "When a few files answer the question, explore and explain it yourself, using the brief below as the "
             "standard. When it takes reading across many files, spawn one read-only"),
            ("Give it the user's question", "Give the subagent the user's question")],
    "ketchup": [("Keep what happened under 100 words, not counting pictures, and shorter", "Keep what happened to a quick read, and shorter"),
                ("Give each item about 30 words.", "Give each item only what the user needs to decide it."),
                ("number of items: two items need well under 150 words in all, not counting pictures, and thirty need far more. "
                 "Never cut items or shrink them to stay under a word count: no count", "number of items. List every item: no count")],
}


def pocock_files(git, pin, policy):
    # Only these documents, no upstream scripts, hooks or other plugin skills.
    out = {"rules/licenses/mattpocock-skills": git("show", pin + ":LICENSE")}
    for name, scope in (("diagnosing-bugs", "Isolate unclear bugs and performance regressions. Stop before writing tests or fixing."),
                        ("codebase-design", "Clarify a module interface or test seam. Use architect for system design.")):
        if policy.get(("mattpocock-skills", name)) != "invocable":
            continue
        src = pin + ":skills/engineering/" + name + "/"
        dst = ".agents/skills/" + name + "/"
        body = git("show", src + "SKILL.md").decode().split("---\n", 2)[2]
        if name == "diagnosing-bugs":
            body = body[:body.index("## Phase 5:")]
            body = "\n".join(s for s in body.splitlines() if "hitl-loop" not in s and
                             "Phase 5" not in s and "Refuse to give up" not in s and not s.startswith("**Show the ranked list"))
            body += "\nRemove temporary debug logs. Pass the repro to pstack tdd once.\n"
        else:
            body = body[:body.index("- **Exploring alternative interfaces**")]
            out[dst + "DEEPENING.md"] = git("show", src + "DEEPENING.md")
        header = f"---\nname: {name}\ndescription: {scope}\n---\n"
        out[dst + "SKILL.md"] = (header + body).encode()
    return out


def pocock_providers(extra, root, home, codex, strict=False):
    # Respect existing user and native plugin installs. Only manage our own copies.
    manifest = json.loads(current(root / ".cloud-setup-manifest.json") or b"{}")
    if codex:
        cfg = {}
        raw = current(root / "config.toml")
        if raw and b"mattpocock-skills@" in raw:
            import tomllib
            cfg = tomllib.loads(raw.decode("utf-8-sig"))
        plugin = any(k.startswith("mattpocock-skills@") and v.get("enabled") is True
                     for k, v in cfg.get("plugins", {}).items())
    else:
        cfg = json.loads(current(root / "settings.json") or b"{}")
        plugin = any(k.startswith("mattpocock-skills@") and v is True
                     for k, v in cfg.get("enabledPlugins", {}).items())
    if plugin:
        warning = "Pocock 전체 플러그인 설정 감지. tdd 중복 가능. pstack tdd만 사용하세요."
        if strict:
            raise SystemExit(warning + " 설치 중단")
        print("경고", warning)
    for key in list(extra):
        if not key.endswith("/SKILL.md"):
            continue
        folder = key.removesuffix("SKILL.md")
        name = Path(folder).name
        path = (home if codex else root) / key
        other = plugin or (codex and (root / "skills" / name / "SKILL.md").is_file())
        if key not in manifest and (other or os.path.lexists(path.parent)):
            print(name, "existing provider preserved")
            for file in list(extra):
                if file.startswith(folder):
                    del extra[file]
        elif other:
            print(name, "local auto-invocation disabled")
            if codex:
                extra[folder + "agents/openai.yaml"] = b"policy:\n  allow_implicit_invocation: false\n"
            else:
                extra[key] = extra[key].replace(b"---\n", b"---\ndisable-model-invocation: true\n", 1)
        elif codex:
            extra[folder + "agents/openai.yaml"] = b"policy:\n  allow_implicit_invocation: true\n"


def without_allowed_tools(data):
    parts = re.split(rb"(?m)^((?:\xef\xbb\xbf)?---[ \t]*\r?)$", data, maxsplit=2)
    if len(parts) == 5 and not parts[0]:
        parts[2] = re.sub(rb"(?m)^[\"']?allowed-tools[\"']?[ \t]*:.*\n(?:(?:[ \t]*(?:#.*)?\r?\n)*(?:[ \t]+[^\s#].*\n|-[ \t].*\n))*", b"", parts[2])
    return b"".join(parts)


def skill_files(repo, pin, policy, legacy):
    # Read the pinned tree without checking out or running any upstream scripts.
    with tempfile.TemporaryDirectory() as tmp:
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}

        def git(*args):
            return subprocess.run(
                # Git for Windows defaults to autocrlf=true, which rewrites archived skills to CRLF.
                ["git", "-c", "core.autocrlf=false", *args], cwd=tmp, check=True, capture_output=True, timeout=60,
                env=dict(env, GIT_TERMINAL_PROMPT="0")).stdout

        git("init", "-q")
        url = f"https://github.com/{repo}.git"
        source = repo.split("/")[1]
        license_name = "LICENSE.md" if repo == SCIENTIFIC else "LICENSE"
        paths = [license_name, "skills"]
        # cloud only
        guide = repo == "jaeu983-lang/cloud-setup"
        if guide:
            paths = ["common/guide_artifact_kit/"]
        # end cloud only
        if repo == SCIENTIFIC:
            git("remote", "add", "origin", url)
            paths = [license_name] + ["skills/" + name for (src, name), state in policy.items()
                                      if src == source and state == "invocable"]
        for wait in (2, 5, None):  # A skipped download would stay in the cached environment for days.
            try:
                if repo == SCIENTIFIC:
                    git("fetch", "-q", "--depth=1", "--filter=blob:none", "origin", pin)
                    tree = git("ls-tree", "-r", pin, "--", *paths)
                    oids = [line.split()[2].decode() for line in tree.splitlines()]
                    git("-c", "fetch.negotiationAlgorithm=noop", "fetch", "-q", "--no-tags",
                        "--no-write-fetch-head", "--filter=blob:none", "origin", *oids)
                else:
                    git("fetch", "-q", "--depth=1", url, pin)
                break
            except subprocess.CalledProcessError:
                if wait is None:
                    raise
                time.sleep(wait)
        if repo == POCOCK:
            return pocock_files(git, pin, policy)
        archive = git("archive", "--format=tar", pin, *paths)
    result = {}
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:") as tree:
        for item in tree:
            if item.isdir():
                continue
            path = Path(item.name)
            if not item.isfile() or path.is_absolute() or ".." in path.parts:
                raise ValueError("잘못된 스킬 경로")
            if item.name == license_name:
                name = "rules/licenses/" + source
            # cloud only
            elif guide:
                if not item.name.startswith(paths[0]):
                    continue
                name = item.name.removeprefix("common/")
            # end cloud only
            elif len(path.parts) >= 3 and path.parts[0] == "skills":
                skill = path.parts[1]
                if repo == SCIENTIFIC and "skills/" + skill not in paths:
                    continue
                if skill == "setup-pstack" or policy.get((source, skill)) == "off":
                    continue
                name = ".agents/" + item.name
            else:
                continue
            result[name] = tree.extractfile(item).read()
    for name in list(result):
        if not name.endswith("/SKILL.md"):
            continue
        if repo == SCIENTIFIC:
            if name.count("/") == 3:
                result[name] = without_allowed_tools(result[name])
            continue
        folder = name.removesuffix("SKILL.md")
        skill = Path(folder).name
        # A newly added upstream skill stays manual until explicitly approved.
        allowed = policy.get((source, skill)) == "invocable"
        if repo == "backnotprop/pstack":
            for old, new in EDITS.get(skill, ()):
                result[name] = result[name].replace(old.encode(), new.encode())
            flag = b"disable-model-invocation: true\n"
            unlocked = result[name].replace(flag, b"", 1)
            if allowed:
                result[name] = unlocked
            else:
                # Legacy Claude put this key first, ahead of the name.
                legacy[name] = [digest(unlocked.replace(b"---\n", b"---\n" + flag, 1))]
                if flag not in result[name]:
                    result[name] = unlocked.replace(b"---\n", b"---\n" + flag, 1)
        elif allowed:
            continue
        yaml = folder + "agents/openai.yaml"
        if yaml in result:
            legacy[yaml] = [digest(result[yaml])]
        result[yaml] = (
            b"policy:\n  allow_implicit_invocation: " + (b"true" if allowed else b"false") + b"\n")
    return result


def digest(data):
    try:
        data = data.decode("utf-8-sig").replace("\r\n", "\n").encode()
    except UnicodeDecodeError:
        pass
    return hashlib.sha256(data).hexdigest()


def current(path):
    for part in (path, *path.parents):
        if part.is_symlink() or (os.name == "nt" and os.path.lexists(part)
                                 and part.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT):
            raise SystemExit(f"링크가 있습니다. 설치 중단 {part}")
    if not os.path.lexists(path):
        return None
    if not path.is_file():
        raise SystemExit(f"일반 파일이 아닙니다. 설치 중단 {path}")
    return path.read_bytes()


def merge_config(name, old, wanted, previous):
    if name == "config.toml":
        if not old or old == wanted:
            return wanted
        import tomllib
        text = old.decode("utf-8-sig")
        existing = tomllib.loads(text)
        desired = tomllib.loads(wanted.decode())
        # Only replace a verbatim, previously installed header. Preserve user tables and comments.
        header = "".join(text.splitlines(keepends=True)[:len(desired)])
        if digest(header.encode()) in previous:
            result = wanted + text[len(header):].encode()
        else:
            additions = []
            for key, value in desired.items():
                if key in existing and existing[key] != value:
                    raise SystemExit(f"config.toml의 {key} 값이 다릅니다. 기존 설정 보존")
                if key not in existing:
                    additions.append(f'{key} = "{value}"\n')
            result = ("".join(additions) + text).encode() if additions else old
        if tomllib.loads(result.decode("utf-8-sig")) != {**existing, **desired}:
            raise SystemExit("config.toml 병합 실패")
        return result
    data = json.loads(old.decode("utf-8-sig")) if old else {}
    settings = json.loads(wanted)
    for k in ("model", "effortLevel"):
        data[k] = settings[k]
    for model, values in settings["modelSettings"].items():
        data.setdefault("modelSettings", {}).setdefault(model, {}).update(values)
    for event, wanted_groups in settings["hooks"].items():
        groups = data.setdefault("hooks", {}).setdefault(event, [])
        for hook in wanted_groups:
            cmd = hook["hooks"][0]["command"]
            found = False
            for group in groups:
                commands = {h.get("command") for h in group.get("hooks", [])}
                if cmd not in commands:
                    continue
                found = True
                if commands == {cmd}:
                    if group.get("matcher") != hook.get("matcher"):
                        print(f"설치기 훅의 실행 조건을 설치본 값으로 바꿉니다. {event}: {group.get('matcher')} -> {hook.get('matcher')}")
                    if "matcher" in hook:
                        group["matcher"] = hook["matcher"]
                    else:
                        group.pop("matcher", None)
            if not found:
                groups.append(hook)
    for k in ("autoCompactWindow", "statusLine"):
        if k in settings:
            data.setdefault(k, settings[k])
    for k, v in settings.get("env", {}).items():
        data.setdefault("env", {}).setdefault(k, v)
    if old and data == json.loads(old.decode("utf-8-sig")):
        return old
    return (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode()


def replace(path, old, new):
    if new is None:
        if current(path) != old:
            raise RuntimeError(f"설치 중 파일이 변경되었습니다. {path}")
        path.unlink()
        return
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as stage:
        target = Path(stage) / "next"
        target.write_bytes(new)
        target.chmod(0o700 if path.suffix == ".sh" else 0o600)
        if current(path) != old:
            raise RuntimeError(f"설치 중 파일이 변경되었습니다. {path}")
        if old is None:
            os.link(target, path)
        else:
            os.replace(target, path)


def preserve_legacy_links(extra, root, home):
    # The previous shell installer linked each pstack folder by absolute path.
    # Leave those folders unmanaged, never write through a link.
    keep = set()
    for name in extra:
        if not name.startswith("skills/") or not name.endswith("/SKILL.md"):
            continue
        folder = Path(name).parent
        link = root / folder
        target = home / ".agents" / folder
        if link.is_symlink() and link.readlink() == target and current(target / "SKILL.md") is not None:
            keep.add(folder)
    if keep:
        print(f"이전 pstack 링크 {len(keep)}개 보존. 연결된 폴더의 자동 갱신 생략")
    return {k: v for k, v in extra.items() if not keep.intersection(Path(k).parents)}


def apply(files, root, home, legacy, platform):
    manifest = root / ".cloud-setup-manifest.json"
    saved = current(manifest)
    known = json.loads(saved) if saved else {}
    changes = []
    for name, data in files.items():
        if Path(name).anchor or ".." in Path(name).parts or "\\" in name or ":" in name:
            raise SystemExit("잘못된 경로")
        path = (home if name.startswith(".agents/") else root) / name
        old = current(path)
        if name in ("config.toml", "settings.json"):
            desired = data
            data = merge_config(name, old, data, (known.get(name), *legacy.get(name, [])))
            if name == "config.toml":
                known[name] = digest(desired)
        else:
            match = digest(old) if old is not None else None
            if old is not None and match not in (digest(data), known.get(name), *legacy.get(name, [])):
                if platform == "windows" and name in ("bin/session_start.sh", "ponytail-statusline.ps1"):
                    known.pop(name, None)
                    print(f"사용자 스크립트 보존 {path}")
                    continue
                raise SystemExit(f"기존 파일을 보존합니다. 설치 중단 {path}")
            known[name] = digest(data)
            if match == known[name] and path.suffix != ".sh":
                continue
        if old != data:
            changes.append((path, old, data))
    created = sum(not old for _, old, _ in changes)
    updated = len(changes) - created
    for name in ("user-guide-writing.md", "rules/user-guide-writing.md"):
        if name not in legacy:
            continue
        installed = known.pop(name, None)
        path = root / name
        old = current(path)
        if old is None:
            continue
        if digest(old) not in (installed, *legacy[name]):
            print(f"사용자 수정본 보존 {path} (이제 규칙은 guide-writing.md를 읽습니다)")
            continue
        backup = path.with_suffix(".md.bak")
        number = 1
        while os.path.lexists(backup):
            backup = path.with_suffix(f".md.bak.{number}")
            number += 1
        changes.append((backup, None, old))
        changes.append((path, old, None))
    state = (json.dumps(known, sort_keys=True, indent=2) + "\n").encode()
    if saved != state:
        changes.append((manifest, saved, state))
    done = []
    try:
        for change in changes:
            replace(*change)
            done.append(change)
    except BaseException:
        for path, old, data in reversed(done):
            if current(path) == data:
                replace(path, data, old)
        raise
    print(f"설정 파일 확인 완료. 신규 {created}개, 갱신 {updated}개.")


def install(files, pins, legacy, agent, platform):
    for name in ("CLAUDE_CODE_OAUTH_TOKEN", "OPENCODE_API_KEY", "ANTHROPIC_API_KEY",
                 "OPENAI_API_KEY", "CODEX_AUTH_1", "CODEX_AUTH_2", "CODEX_AUTH_3"):
        os.environ.pop(name, None)
    home = Path.home()
    codex = agent == "codex"
    root = Path(os.getenv("CODEX_HOME") or home / ".codex") if codex else home / ".claude"
    if not home.is_absolute() or not root.is_absolute() or ".." in root.parts:
        raise SystemExit("설치 위치에는 절대 경로가 필요합니다.")
    if codex and os.path.lexists(root / "AGENTS.override.md"):
        raise SystemExit("AGENTS.override.md가 우선 적용됩니다. 설치 중단")
    policy = {}
    for line in files["rules/skills-policy.tsv" if codex else "skills-policy.tsv"].splitlines():
        fields = line.split("\t")
        if len(fields) >= 3:
            policy[fields[1], fields[0]] = fields[2]
    files = {name: data.encode() for name, data in files.items()}
    mode = os.getenv(agent.upper() + "_SETUP_SKILLS", "auto")
    if mode not in ("auto", "off", "required"):
        raise SystemExit("스킬 설치 모드는 auto, off, required 중 하나입니다.")
    option = "CODEX_SETUP_CLAUDE" if codex else "CLAUDE_SETUP_TOOLS"
    tools = os.getenv(option, "auto")
    if tools not in ("auto", "off", "required"):
        raise SystemExit(f"{option} 값은 auto, off, required 중 하나입니다.")
    if not codex and platform == "windows":
        if tools == "required":
            raise SystemExit("CLAUDE_SETUP_TOOLS=required는 클라우드 전용입니다. PC의 기존 프로그램은 보존합니다.")
        tools = "off"
    for repo, pin in pins.items():
        if mode == "off":
            print(f"{repo} 외부 설치 생략")
            continue
        try:
            extra = skill_files(repo, pin, policy, legacy)
        except (OSError, subprocess.SubprocessError):
            if mode == "required":
                raise SystemExit(f"{repo} 다운로드 실패")
            print(f"경고: {repo} 다운로드 실패. 해당 스킬 설치 생략")
            continue
        if not codex:
            extra = {k.removeprefix(".agents/"): v for k, v in extra.items()
                     if not k.endswith("/agents/openai.yaml")}
            extra = preserve_legacy_links(extra, root, home)
        if repo == POCOCK:
            pocock_providers(extra, root, home, codex, mode == "required")
        if files.keys() & extra.keys():
            raise SystemExit(f"{repo} 스킬 경로 중복")
        files.update(extra)
        # cloud only
        if repo == "jaeu983-lang/cloud-setup":
            print(f"{repo} {pin[:10]} guide_artifact_kit 파일 {len(extra)}개 확인")
            continue
        # end cloud only
        print(f"{repo} {pin[:10]} 스킬 {sum(k.endswith('/SKILL.md') for k in extra)}개 확인")
    apply(files, root, home, legacy, platform)
    print("모델 실호출 미확인. 최초 위임에서 확인합니다.", flush=True)
    if tools == "off":
        return
    command = ([sys.executable, "-I", root / "bin/opus_review.py", "--install"] if codex
               else ["bash", root / "bin/tools.sh"])
    try:
        subprocess.run(command, check=True, timeout=180 if codex else 660,
                       capture_output=codex, stdin=subprocess.DEVNULL)
        if codex:
            print("Opus 검토용 CLI 체크섬 확인 완료")
    except (OSError, subprocess.SubprocessError) as exc:
        message = ("Claude Code 설치 또는 버전 확인 실패. 독립 검토는 별도 Astra로 진행하세요."
                   if codex else "Claude 외부 도구 일부를 사용할 수 없습니다. 위의 상태를 확인하세요.")
        if isinstance(exc, subprocess.TimeoutExpired):
            message += " 제한 시간 초과."
        elif codex and isinstance(exc, subprocess.CalledProcessError):
            message += {1: " 파일 경로·버전·체크섬을 확인하세요.", 2: " 다운로드 실패.",
                        3: " 로컬 파일 설치 실패."}.get(exc.returncode, " 설치 실행 실패.")
        if tools == "required":
            raise SystemExit(message)
        print("경고", message)
