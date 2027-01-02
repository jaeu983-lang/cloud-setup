"""Hook: repeat the session's lead mode, read from Claude's own last "모드: ... 주도" line in the transcript."""
import json
import re
import sys

LINE = re.compile(r"^(?:\*\*)?모드: (코덱스|클로드) 주도(?:\*\*)?[ \t]*$", re.M)
LEAD = "주도".encode()


def reverse_lines(stream):
    pos = stream.seek(0, 2)
    parts = []
    while pos:
        size = min(pos, 65536)
        pos -= size
        stream.seek(pos)
        block = stream.read(size)
        end = len(block)
        while (start := block.rfind(b"\n", 0, end)) >= 0:
            parts.append(block[start + 1:end])
            yield b"".join(reversed(parts))
            parts.clear()
            end = start
        parts.append(block[:end])
    if parts:
        yield b"".join(reversed(parts))


def last_mode(path):
    with open(path, "rb") as stream:
        for line in reverse_lines(stream):
            if LEAD[:1] not in line and b"\\" not in line:
                continue
            if LEAD not in line and (b"\\u" not in line or b"\\uc8fc\\ub3c4" not in line.lower()):
                continue
            mode = None
            try:
                entry = json.loads(line.decode("utf-8", "replace"))
                if entry["type"] != "assistant" or entry.get("isSidechain"):
                    continue
                for part in entry["message"]["content"]:
                    if part["type"] == "text":
                        mode = (LINE.findall(part["text"]) or [mode])[-1]
            except (ValueError, KeyError, TypeError, RecursionError):
                pass
            if mode:
                return mode
    return None


if __name__ == "__main__":
    try:
        mode = last_mode(json.loads(sys.stdin.buffer.read().decode("utf-8"))["transcript_path"])
        if mode:
            sys.stdout.buffer.write((f"이 세션의 현재 모드는 {mode} 주도다. CLAUDE.md의 주도 모드를 따른다. "
                                     "사용자가 이 메시지에서 모드를 바꾸면 그 지시가 우선한다.\n").encode())
    except Exception:
        pass    # a reminder must never block a prompt
