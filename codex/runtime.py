"""Standalone payload installer. Run via the generated setup script."""
import os
from pathlib import Path
import tempfile


def install(files):
    home = Path(os.environ["HOME"])
    root = Path(os.getenv("CODEX_HOME") or home / ".codex")
    if not home.is_absolute() or not root.is_absolute():
        raise SystemExit("HOME과 CODEX_HOME에는 절대 경로가 필요합니다.")
    override = root / "AGENTS.override.md"
    if os.path.lexists(override):
        raise SystemExit(f"우선 적용되는 지침이 있습니다. 설치 중단 {override}")
    pending = {}
    for name, data in files.items():
        path = (home if name.startswith(".agents/") else root) / name
        if any(p.is_symlink() for p in (path, *path.parents)):
            raise SystemExit(f"심볼릭 링크가 있습니다. 설치 중단 {path}")
        if os.path.lexists(path):
            if not path.is_file() or path.read_bytes() != data.encode():
                raise SystemExit(f"기존 파일을 보존합니다. 설치 중단 {path}")
        else:
            pending[path] = data.encode()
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
