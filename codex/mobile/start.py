"""Short-lived, single-purpose Claude setup terminal for Linux x86-64."""
import argparse
import hashlib
import os
from pathlib import Path
import platform
import runpy
import shlex
import subprocess
import tempfile
from urllib.parse import urlsplit
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
PACKAGE = "https://deb.debian.org/debian/pool/main/s/shellinabox/shellinabox_2.21+b3_amd64.deb"
SHA256 = "7007c29eaf0cc0faaaeae52b634f7dfe45e5e3d8be86261bf37767b91c1cf184"


def terminal(directory, env):
    with urlopen(PACKAGE, timeout=30) as response:
        data = response.read(1024 * 1024)
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise SystemExit("Debian 패키지 체크섬이 다릅니다.")
    deb = directory / "terminal.deb"
    deb.write_bytes(data)
    subprocess.run(["dpkg-deb", "-x", deb, directory], env=env, check=True)
    return directory / "usr/bin/shellinaboxd"


def session(directory, demo):
    # Shell In A Box resets the environment. Forward only non-secret proxy settings.
    if demo:
        return """printf 'Demo: type demo and press Enter\\n'
read -r answer
[ "$answer" = demo ] || exit 1
printf 'Demo only\\n  sk-ant-oat01-%090d\\n  %011d_-ZZ\\n\\n' 0 1
sleep 30
"""
    helper = runpy.run_path(str(HERE.parent / "opus_review.py"))
    cli = helper["install_cli"]()
    if not cli:
        raise SystemExit("지정된 버전의 Claude Code를 설치하거나 확인할 수 없습니다.")
    exports = []
    for key in ("HTTPS_PROXY", "HTTP_PROXY", "SSL_CERT_FILE", "NODE_EXTRA_CA_CERTS"):
        value = os.getenv(key)
        if not value:
            continue
        if key.endswith("_PROXY"):
            url = urlsplit(value)
            if url.username or url.password or url.query or url.fragment or url.path not in ("", "/"):
                raise SystemExit("인증 정보가 들어간 프록시 주소는 전달할 수 없습니다.")
        elif not Path(value).is_file():
            continue
        exports.append(f"export {key}={shlex.quote(value)}")
    return "\n".join(exports) + f"""
export HOME="$(mktemp -d {directory}/home.XXXXXXXX)"
export TMPDIR="$HOME" LANG=C.UTF-8 BROWSER=/bin/false
export CLAUDE_CODE_SKIP_PROMPT_HISTORY=1 CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1
cd "$HOME"
if timeout --foreground -k 3 600 {shlex.quote(str(cli))} setup-token; then
  printf '\\n토큰을 복사한 뒤 탭을 닫으세요. 3분 뒤 화면을 지웁니다.\\n'
  sleep 180
else
  printf '\\n인증을 완료하지 못했습니다. 새로고침하면 다시 시작합니다.\\n'
  sleep 10
fi
printf '\\033[2J\\033[3J\\033[H'
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=3000)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--cloud-preview", action="store_true", help="본인 전용 Codex HTTP 미리보기")
    mode.add_argument("--demo", action="store_true", help="로컬 예시로만 시험")
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535 or os.getuid() == 0:
        parser.error("일반 사용자와 1024~65535 포트가 필요합니다.")
    if platform.system() != "Linux" or platform.machine() != "x86_64":
        parser.error("Linux x86-64가 필요합니다.")
    if args.cloud_preview and not os.getenv("CODEX_ENVIRONMENT_ID"):
        parser.error("Codex 클라우드의 본인 전용 HTTP 미리보기에서만 사용하세요.")
    os.umask(0o077)
    with tempfile.TemporaryDirectory(prefix="codex-mobile-", dir="/tmp") as tmp:
        directory = Path(tmp)
        env = dict(HOME=tmp, LANG="C.UTF-8", PATH="/usr/bin:/bin")
        script = directory / "session.sh"
        script.write_text("set -eu\numask 077\nulimit -c 0\n" + session(directory, args.demo))
        binary = terminal(directory, env)
        # Never expose a general shell, a directory listing or an automatic login.
        cmd = [binary, "-n", "-t", "--disable-ssl-menu", "--disable-utmp-logging",
               "--no-beep", "--linkify=normal", "-p", str(args.port), "-q",
               "-s", f"/terminal:{os.getuid()}:{os.getgid()}:{tmp}:/bin/sh {script}",
               "-f", f"/renew/:{HERE}/index.html", "-f", f"/controls.js:{HERE}/controls.js"]
        if args.cloud_preview:
            # The authenticated preview can route successive requests through
            # different proxies. Retain Shell In A Box's per-session token.
            cmd.append("--disable-peer-check")
        else:
            cmd.append("--localhost-only")
        print(f"포트 {args.port} 경로 /renew/ · 최대 20분", flush=True)
        try:
            status = subprocess.run(["timeout", "-k", "4", "1200", *cmd], cwd=tmp, env=env,
                                    stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                    stderr=subprocess.DEVNULL).returncode
            if status not in (0, 124):
                raise SystemExit("터미널 실행 실패. 포트와 실행 환경을 확인하세요.")
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
