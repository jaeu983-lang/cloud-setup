"""Compatibility entry point for both Claude Code targets."""
from build import generate

OUT = generate.ROOT / "setup.sh"


def files():
    return generate.files("claude", "cloud")


def build():
    return generate.build("claude", "cloud")


if __name__ == "__main__":
    generate.main("claude")
