"""Expose the global Codex instructions to sessions starting at the cloud root."""
from pathlib import Path


def link_workspace_rules(workspace):
    if not workspace.is_dir():
        return
    path = workspace / "AGENTS.md"
    try:
        with path.open("x", encoding="utf-8") as output:
            output.write("새 요청마다 먼저 작업을 분류한다. 전역 지침이 주입되지 않았다면 "
                         "$CODEX_HOME/AGENTS.md (기본 ~/.codex/AGENTS.md)를 읽고 "
                         "클라우드 작업 분류와 스킬 자동 선택 절차를 적용한다.\n")
    except FileExistsError:
        print(f"{path} 기존 지침 보존")
    except OSError as error:
        print(f"{path} 전역 지침 연결 실패: {error}")


if __name__ == "__main__":
    import pwd
    # Temporary HOME installs must not write to the real cloud workspace.
    if Path.home() == Path(pwd.getpwuid(os.getuid()).pw_dir):
        link_workspace_rules(Path("/workspace"))
