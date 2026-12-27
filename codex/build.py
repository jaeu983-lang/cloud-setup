"""Compatibility entry point for both Codex targets."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from build import generate


def build():
    return generate.build("codex", "cloud")


if __name__ == "__main__":
    generate.main("codex")
