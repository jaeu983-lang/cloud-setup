"""안내서 한 건을 한 번에 점검: 글쓰기(write.md) + 그림·표(figure.md) + 인쇄(print_rules.md).

쓰는 법: python -I check.py <문서.html> [--words <금지어.tsv>] [--pdf] [--head "<정규식>"]
- 글쓰기: check_write.py 규칙(구어체, 쓰지 않는 말, 그림 번호, 칸 끝 온점, 긴 줄, 및 앞 쉼표, 범위 줄표, 제목 꼴, 굵게, 연결어미, 괄호 풀이, 꼬리표, 기호 카드 등).
- 그림·표: 아래 F 규칙(제목 없는 그림·표, 긴 표, 열 설명표, 범례 없는 단계 점, 지시 행 표시 섞임, 제목 크기).
- 인쇄: --pdf를 주면 make_pdf.py로 PDF를 만들고 CSS·쪽 경계를 본다(P 규칙).
- 걸린 것이 있으면 종료 코드 1. 알림이지 강제가 아니다.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import check_write  # noqa: E402
import make_pdf  # noqa: E402

FIG_START = re.compile(r'<(div class="ovg|table|ol class="(?:ex|line)|div class="(?:ex|sample)")')


def px(css, selector):
    """CSS에서 selector{…font…NNpx…}의 첫 글자 크기(px)."""
    m = re.search(re.escape(selector) + r"\{[^}]*?(?:font-size:|font:\s*\d+\s+)(\d+(?:\.\d+)?)px", css)
    return float(m.group(1)) if m else None


def figure_lint(path):
    s = open(path, encoding="utf-8").read()
    style = "".join(re.findall(r"<style>(.*?)</style>", s, re.S))
    screen = re.sub(r"@media[^{]*\{(?:[^{}]*\{[^}]*\})*[^{}]*\}", "", style)  # @media 밖 규칙만
    body = s[s.find("<body"):]
    lines = body.splitlines()
    off = s[:s.find("<body")].count("\n")
    out = []
    for i, l in enumerate(lines):
        if not FIG_START.search(l) or 'class="line"' in l and i < 40:  # 머리의 흐름 그림은 제목이 앞에 따로 있음
            continue
        prev = "\n".join(lines[max(0, i - 2):i])
        if 'class="tt"' not in prev and "<h" not in prev:
            out.append((off + i + 1, "fig.title", "그림·표 앞에 제목(.tt)이 없음 (figure.md 1)"))
    for m in re.finditer(r"<table[^>]*>(.*?)</table>", body, re.S):
        n = body.count("\n", 0, m.start()) + off + 1
        rows = len(re.findall(r"<tr", m.group(1))) - (1 if "<thead" in m.group(1) else 0)
        if rows > 8:
            out.append((n, "table.long", f"표 {rows}행: 갈래별로 접기 (figure.md 3)"))
        head = re.findall(r"<th>(.*?)</th>", m.group(1))
        if head[:2] in (["열", "내용"], ["열", "설명"], ["칸", "내용"]):
            out.append((n, "table.colspec", "열 설명표 대신 실제 모양 예 두 줄 (figure.md 3)"))
    for m in re.finditer(r'class="steps"|class="sts"', body):
        tail = body[m.end():m.end() + 1500]
        if 'class="lg' not in tail:
            out.append((body.count("\n", 0, m.start()) + off + 1, "fig.legend", "단계 점에 범례 줄이 없음 (figure.md 2)"))
            break
    marks = set(re.findall(r'<span class="ic">([^<]*)</span>', body))
    if len(marks) > 1:
        out.append((0, "fig.marks", f"지시 행 표시가 섞임 {sorted(marks)}: ✓ 하나로 (figure.md 2)"))
    tt, card = px(screen, ".tt"), px(screen, ".oc span")
    if tt and card and tt < card:
        out.append((0, "fig.titlesize", f"그림 제목 {tt}px < 카드 글자 {card}px (figure.md 1)"))
    return out


def selftest():
    import tempfile
    rows = "".join(f"<tr><td>{i}</td><td>x</td></tr>" for i in range(10))
    bad = ("<html><head><style>.tt{font:700 12px/1 a}.oc span{display:block;font-size:16px}</style></head><body>\n"
           "<p>앞</p>\n<p>앞</p>\n<div class=\"ovg two\"><div class=\"oc\"><span>a</span></div></div>\n"
           f"<p class=\"tt\">t</p>\n<table><thead><tr><th>열</th><th>내용</th></tr></thead><tbody>{rows}</tbody></table>\n"
           "<p class=\"tt\">s</p>\n<div class=\"ovg\"><div class=\"steps\"></div></div>\n"
           "<p class=\"tt\">e</p>\n<ol class=\"ex\"><li><span class=\"ic\">#</span></li><li><span class=\"ic\">✓</span></li></ol>\n</body></html>")
    p = Path(tempfile.mkdtemp()) / "t.html"
    p.write_text(bad, encoding="utf-8")
    codes = {c for _, c, _ in figure_lint(str(p))}
    want = {"fig.title", "table.long", "table.colspec", "fig.legend", "fig.marks", "fig.titlesize"}
    assert want <= codes, want - codes
    check_write.selftest()
    make_pdf.selftest()
    print("selftest ok")


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "--selftest":
        selftest()
        return 0
    path = argv[0]
    extra = check_write.load_words(argv[argv.index("--words") + 1]) if "--words" in argv else None
    head = argv[argv.index("--head") + 1] if "--head" in argv else "^§"
    rows = [f"{n:>5}  {c:<16} {m}" for n, c, m in check_write.check(path, extra)]
    rows += [f"{n:>5}  {c:<16} {m}" for n, c, m in figure_lint(path)]
    out = ["[글쓰기·그림]"] + (rows or ["걸린 것 없음"])
    bad = bool(rows)
    lint = make_pdf.css_lint(path)
    out += ["", "[CSS]"] + (lint or ["걸린 것 없음"])
    bad |= bool(lint)
    if "--pdf" in argv:
        pdf = str(Path(path).with_suffix(".pdf"))
        make_pdf.print_pdf(path, pdf)
        rep = make_pdf.report(pdf, head)
        out += ["", f"[인쇄] {pdf}"] + rep
        bad |= "걸린 것 없음" not in rep
    sys.stdout.buffer.write(("\n".join(out) + "\n").encode("utf-8"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
