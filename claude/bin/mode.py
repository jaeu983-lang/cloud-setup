"""Hook: repeat the session's lead mode, read from Claude's own last "모드: ... 주도" line in the transcript."""
import json
import re
import sys

LINE = re.compile(r"^(?:\*\*)?모드: (코덱스|클로드) 주도(?:\*\*)?[ \t]*$", re.M)


def last_mode(path):
    mode = None
    # shortcut: rereads the whole transcript on each prompt; read from the end if that ever gets slow.
    with open(path, encoding="utf-8", errors="replace") as lines:
        for line in lines:
            if "주도" not in line and "\\uc8fc\\ub3c4" not in line.lower():
                continue
            try:
                entry = json.loads(line)
                if entry["type"] != "assistant" or entry.get("isSidechain"):
                    continue
                for part in entry["message"]["content"]:
                    if part["type"] == "text":
                        mode = (LINE.findall(part["text"]) or [mode])[-1]
            except (ValueError, KeyError, TypeError):
                continue
    return mode


if __name__ == "__main__":
    try:
        mode = last_mode(json.loads(sys.stdin.buffer.read().decode("utf-8"))["transcript_path"])
        if mode:
            sys.stdout.buffer.write((f"이 세션의 현재 모드는 {mode} 주도다. CLAUDE.md의 주도 모드를 따른다. "
                                     "사용자가 이 메시지에서 모드를 바꾸면 그 지시가 우선한다.\n").encode())
    except Exception:
        pass    # a reminder must never block a prompt
