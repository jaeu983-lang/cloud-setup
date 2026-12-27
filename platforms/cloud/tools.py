"""Install only missing cloud tools. Keep the marketplace checkout after registration failure."""
import json
import os
from pathlib import Path
import runpy
import sys
import tempfile

doctor = runpy.run_path(str(Path(__file__).with_name("doctor.py")))
run = doctor["run"]
pin = doctor["PONYTAIL"]
source = Path.home() / ".agents/ponytail"


def cli(name, package, version):
    actual = doctor["cli"](name)
    if actual == "missing":
        if run("npm", "install", "-g", "--no-fund", "--no-audit", package + "@" + version,
               timeout=180) is None:
            print(name, "install failed")
            return False
        actual = doctor["cli"](name)
    print(name, actual, "target", version)
    if actual in ("missing", "invalid", "incompatible"):
        return False
    if actual != version:
        print(name, "version differs, existing CLI preserved")
    return True


def checkout():
    if source.parent.is_symlink() or source.is_symlink():
        return False
    if not source.exists():
        source.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=source.parent) as tmp:
            stage = Path(tmp) / "pony"
            if (run("git", "init", "-q", stage) is None or
                    run("git", "-C", stage, "fetch", "-q", "--depth=1",
                        "https://github.com/DietrichGebert/ponytail.git", pin, timeout=60) is None or
                    run("git", "-C", stage, "checkout", "-q", pin) is None):
                return False
            if os.path.lexists(source):
                return False
            stage.rename(source)
    # Only retry a known, clean checkout. Don't register arbitrary local folders.
    git = ("git", "-C", source)
    return ((source / ".git").is_dir() and not (source / ".git").is_symlink()
            and (run(*git, "rev-parse", "HEAD") or "").strip() == pin
            and run(*git, "status", "--porcelain", "--ignored") == "")


def ponytail():
    state = doctor["plugin"]()
    print("ponytail", state)
    if state == "enabled":
        return defaults()
    if state not in ("missing", "incomplete"):
        return False
    markets = json.loads(run("claude", "plugin", "marketplace", "list", "--json") or "null")
    if not isinstance(markets, list):
        return False
    matches = [m for m in markets if m.get("name") == "ponytail"]
    if matches and (len(matches) != 1 or matches[0].get("source") != "directory"
                    or matches[0].get("installLocation") != str(source)):
        print("ponytail marketplace conflict, preserved")
        return False
    if state == "incomplete":
        # Only retry a managed registration. Do not remove any existing cache or user settings.
        records = doctor["get_json"](doctor["ROOT"] / "plugins/installed_plugins.json")
        entries = records.get("plugins", {}).get(doctor["PLUGIN"], [])
        if not matches or len(entries) != 1 or entries[0].get("gitCommitSha") != pin:
            return False
    if not checkout():
        print("ponytail checkout unavailable or changed")
        return False
    cmd = ("claude", "plugin")
    if not matches and run(*cmd, "marketplace", "add", source, timeout=60) is None:
        print("ponytail marketplace registration failed")
        return False
    if run(*cmd, "install", doctor["PLUGIN"], "--config", "ledger=false", timeout=60) is None:
        print("ponytail installation failed")
        return False
    state = doctor["plugin"]()
    print("ponytail after installation", state)
    if state != "enabled":
        return False
    return defaults()


def defaults():
    for name, text in ((".ponytail-band", "off\n"), (".ponytail-statusline-nudged", "")):
        try:
            with (doctor["ROOT"] / name).open("x") as stream:
                stream.write(text)
        except FileExistsError:
            pass
    return True


def main():
    errors = []
    checks = {"codex": lambda: cli("codex", "@openai/codex", doctor["CODEX"]),
              "opencode": lambda: cli("opencode", "@opencode/cli", doctor["OPENCODE"]),
              "ponytail": ponytail}
    for name, check in checks.items():
        try:
            if check():
                continue
        except (OSError, ValueError, KeyError, AttributeError, TypeError):
            pass
        errors.append(name)
    if errors:
        print("Unavailable:", ", ".join(errors))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
