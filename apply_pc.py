"""Puts the committed rule files of pc/ into ~/.claude on the PC: python -X utf8 apply_pc.py [--check]
A file there is replaced only when it equals some committed version of itself, so an edit made on the PC is reported and kept. --check changes nothing."""
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKIP = {"pc/settings.json", "pc/skill-lock.json"}      # Claude Code and the skill installer write these themselves


def git(*args):
    return subprocess.run(["git", *args], cwd=HERE, capture_output=True, check=True).stdout


def lf(data):
    return data.replace(b"\r\n", b"\n")


def apply(home, check=False):
    """Returns {file: state}. A replaced file is first copied to home/backups/rules-<time>/."""
    states, backup = {}, home / "backups" / time.strftime("rules-%Y%m%d-%H%M%S")
    for path in git("ls-tree", "-r", "--name-only", "HEAD", "pc").decode().split():
        if path in SKIP:
            continue
        name = path[3:]
        target, new = home / name, git("show", f"HEAD:{path}")
        old = target.read_bytes() if target.exists() else None
        if old is not None and (old == new if name.endswith(".sh") else lf(old) == lf(new)):      # bash cannot run a CRLF script
            states[name] = "같음"
            continue
        commits = git("log", "--format=%H", "--diff-filter=AM", "HEAD", "--", path).decode().split()
        if old is not None and all(lf(old) != lf(git("show", f"{c}:{path}")) for c in commits):
            states[name] = "남겨 둠(PC에서 고친 내용이 있음)"
            continue
        states[name] = "새로 넣음" if old is None else "바꿈"
        if check:
            continue
        if old is not None:
            (backup / name).parent.mkdir(parents=True, exist_ok=True)
            (backup / name).write_bytes(old)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(new)
    return states


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--check"]):
        sys.exit("쓰는 법: python -X utf8 apply_pc.py [--check]")
    states = apply(Path.home() / ".claude", bool(sys.argv[1:]))
    for name, state in states.items():
        print(f"{state}\t{name}")
    if any(s.startswith("남겨") for s in states.values()):
        sys.exit("남겨 둔 파일은 pc/의 같은 파일과 비교해 직접 합쳐야 한다. 다른 파일과 규칙이 어긋날 수 있다.")
