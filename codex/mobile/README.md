# 휴대폰에서 Claude Code 토큰 발급하기

Claude 구독을 처음 연결하거나 만료된 토큰을 갱신할 때 쓴다. Codex 설치본은 이 화면을 자동 실행하지 않는다. 터미널은 Claude Code의 `setup-token` 명령만 실행한다.

## 열기

**공개 서버나 공동 작업용 미리보기에서는 실행하지 않는다.** `--cloud-preview`는 모든 인터페이스에서 요청을 받는다. HTTPS와 소유자 인증은 클라우드가 맡는다. 본인만 접근할 수 있는지 먼저 확인한다. 실행기는 `CODEX_ENVIRONMENT_ID`의 존재만 확인하며 미리보기의 공개 범위를 검사하지 않는다.

아래 예는 3000번 포트를 쓴다. 사용 중이면 1024~65535 중 비어 있는 미리보기 포트를 고른다. 예시에서 `--cloud-preview`를 빼면 같은 컴퓨터의 `http://127.0.0.1:3000/renew/`에서만 열린다.

저장소 루트에서 다음 명령을 실행한다.

```bash
python3 -I codex/mobile/start.py --cloud-preview --port 3000
```

휴대폰에서 같은 계정으로 해당 포트의 HTTPS 미리보기 주소 끝에 `/renew/`를 붙여 연다. 실행 중인 환경마다 주소가 다르다. 미리보기와 서버는 따로 동작한다. 서버는 최대 20분간 실행되며 중간에 종료하려면 실행한 터미널에서 Ctrl+C를 누른다.

## 승인하고 저장하기

1. 화면에서 `claude.ai` 링크를 눌러 승인한다. 원래 탭은 새로고침하지 않는다.
2. 승인 코드가 표시되면 복사하고 원래 탭으로 돌아와 **붙여넣기**와 **엔터 ↵**를 차례로 누른다. 인증 명령의 제한 시간은 10분이다. 실패 안내가 나오면 새로고침해 다시 시작한다.
3. 발급 결과가 표시되면 3분 안에 **토큰 복사**를 누른다. 이 버튼은 브라우저에서 화면에 표시된 토큰의 줄바꿈과 공백을 제거해 클립보드에 복사한다.
4. [Codex의 HTTP 시크릿 설정](../README.md#독립-검토)에 저장하고 탭을 닫는다. 실행한 터미널에서 Ctrl+C로 서버도 종료한다. 클립보드 기록에서도 지운다. 코드와 토큰, 발급 화면 캡처를 채팅에 보내지 않는다.

## 실행 조건과 시험

Linux x86-64 일반 사용자, Python 3.9 이상, dpkg-deb, GNU timeout이 필요하다. 실행 시 [Debian의 Shell In A Box](https://deb.debian.org/debian/pool/main/s/shellinabox/) 패키지를 임시 폴더에 풀며 SHA-256을 확인한다. Claude Code는 [검토 도구](../opus_review.py)와 같은 버전을 사용한다. 터미널 패키지와 인증용 임시 홈은 종료 시 정리한다. 검토용 Claude CLI는 [설치 경로](../README.md#독립-검토)에 남는다.

시험은 별도 터미널 두 개에서 순서대로 실행한다. 예시 서버는 로컬에서만 열리고 Claude 계정이나 실제 클립보드를 사용하지 않는다. 자동 시험에는 Python Playwright와 Chromium이 필요하다.

```bash
python3 -I codex/mobile/start.py --demo --port 3174
python3 codex/mobile/test_demo.py --port 3174
```
