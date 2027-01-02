"""HTML 안내서를 A4 PDF로 인쇄하고 쪽마다 첫 줄·끝 줄과 글꼴을 보여 준다.

쓰는 법: python -I make_pdf.py <문서.html> [<나갈.pdf>]
- 나갈 파일을 주지 않으면 html 옆에 같은 이름의 .pdf를 만든다.
- Edge(또는 Chrome)를 headless로 돌려 인쇄하므로 화면용 CSS가 아니라 @media print 규칙이 적용된다.
- 출력: 쪽 수, 쪽마다 "첫 줄 ... 끝 줄", 들어간 글꼴, 그리고 print_rules.md의 규칙 점검(CSS 글자 점검 + 쪽 경계 점검).
- --head "<정규식>": 절 머리로 볼 첫 줄 꼴(기본 ^§).
- pdf.tail(마지막 쪽 6줄 이하)과 pdf.gap(쪽 아래 25% 넘게 빔)은 글줄 수·위치로 잰 휴리스틱이다.
"""
import os
import re
import subprocess
import sys
from pathlib import Path

BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]


def browser():
    for b in BROWSERS:
        if os.path.exists(b):
            return b
    sys.exit("Edge나 Chrome을 찾지 못함")


def print_pdf(html, pdf):
    url = Path(html).resolve().as_uri()
    subprocess.run([browser(), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={Path(pdf).resolve()}", url],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120, check=False)
    if not Path(pdf).exists() or Path(pdf).stat().st_size == 0:
        sys.exit("PDF가 만들어지지 않음")


def css_lint(html):
    """P01 P02 P13: HTML의 CSS를 글자로 본다."""
    s = open(html, encoding="utf-8").read()
    out = []
    if "@page" not in s:
        out.append("css.page     @page(A4·여백)가 없음 (P01)")
    for m in re.finditer(r"@media\s*\(max-width", s):
        out.append(f"css.screen   {s.count(chr(10), 0, m.start()) + 1}줄: max-width 규칙에 screen이 없음 (P02)")
    if re.search(r"text-indent:\s*-", s) and not re.search(r"\.r \*\{text-indent:0", s):
        out.append("css.indent   음수 들여쓰기 줄 안의 칩·코드가 겹침: .r *{text-indent:0} 필요 (figure.md 1)")
    for m in re.finditer(r'<ol class="line"([^>]*)>(.*?)</ol>', s, re.S):
        n = len(re.findall(r"<li\b", m.group(2)))
        v = re.search(r"--n:\s*(\d+)", m.group(1))
        cols = int(v.group(1)) if v else None
        if cols is None:
            g = re.search(r"\.line\{[^}]*grid-template-columns:repeat\((\d+)", s)
            cols = int(g.group(1)) if g else None
        if cols and cols != n:
            out.append(f"css.grid     흐름 줄 칸 {cols}개에 단계 {n}개: 남는 칸만큼 한쪽으로 치우침 (P19)")
    pr = s[s.find("@media print"):] if "@media print" in s else ""
    if re.search(r"(^|[,{\s])table\s*[,{][^}]*?break-inside:\s*avoid", pr) or re.search(r"(^|[\s,}])table,[^{]*\{[^}]*break-inside:\s*avoid", pr):
        out.append("css.table    인쇄에서 표 전체를 쪼개지 않게 함: 긴 표가 통째로 넘어가 쪽 아래가 빔. tr만 묶고 thead를 되풀이 (P18)")
    if re.search(r"<button", s) and not re.search(r"@media print[^@]*button[^{]*\{[^}]*display:\s*none", s, re.S):
        out.append("css.button   화면 전용 단추를 인쇄에서 숨기지 않음 (P13)")
    return out


HEADISH = re.compile(r"^(§|□|\d+(\.\d+)?\s|[①-⑳])")
ENDS = re.compile(r"(다|함|임|음|됨|요|[.)\]」>%0-9a-zA-Z])$")
BOTTOM_MARGIN = 39.7  # pt, 14mm: P01의 @page 여백
OK_FONTS = ("MalgunGothic", "MalgunGothicBold", "Consolas", "CambriaMath")


TAIL_MAX = 6      # P15: 마지막 쪽 글줄이 이 수 이하이면 경고
GAP_MAX = 0.25    # P16: 쪽 아래 빈 곳이 본문 높이의 이 비율을 넘으면 경고


def page_lint(pages, fonts, head, gaps=None):
    """P05~P08 P10 P03 P15 P16: 쪽 첫 줄·끝 줄과 쪽 아래 빈 곳으로 본다.

    gaps: 쪽마다 아래 빈 곳 비율(0~1). pdf.tail은 글줄 수, pdf.gap은 글줄 위치로 잰 휴리스틱이라
    글 없는 그림이 쪽 끝이면 빈 곳을 크게 잡을 수 있음.
    """
    out = []
    if len(pages) > 1 and 0 < len(pages[-1]) <= TAIL_MAX:
        out.append(f"pdf.tail    마지막 {len(pages)}쪽이 {len(pages[-1])}줄뿐(휴리스틱): 앞 절과 합침 (P15)")
    for i, g in enumerate(gaps or []):
        if i < len(pages) - 1 and g > GAP_MAX:
            out.append(f"pdf.gap     {i + 1}쪽 아래 {g:.0%}가 빔(휴리스틱): 앞뒤 블록을 합치거나 그림을 줄임 (P16)")
    for i in range(1, len(pages)):
        prev, cur = pages[i - 1], pages[i]
        if not cur:
            continue
        if not re.search(head, cur[0]):
            out.append(f"pdf.start    {i + 1}쪽이 절 머리가 아닌 '{cur[0][:20]}'로 시작 (P08, P10)")
        if cur[0].startswith("※"):
            out.append(f"pdf.note     {i + 1}쪽 첫 줄이 ※ 주석 (P07)")
        if prev and HEADISH.search(prev[-1]) and len(prev[-1]) < 25:
            out.append(f"pdf.orphan   {i}쪽 끝이 머리처럼 보임: '{prev[-1][:20]}' (P06)")
        if prev and not ENDS.search(prev[-1]) and not HEADISH.search(cur[0]):
            out.append(f"pdf.split    {i}~{i + 1}쪽에 걸친 줄일 수 있음: '…{prev[-1][-12:]}' (P05)")
    extra = sorted(f for f in fonts if f not in OK_FONTS)
    if extra:
        out.append("pdf.fonts    맑은 고딕·Consolas 밖 글꼴: " + ", ".join(extra) + " (P03)")
    return out


def report(pdf, head="^§"):
    try:
        import pypdf
    except ImportError:
        return [f"{pdf} 만듦(pypdf가 없어 쪽 점검은 건너뜀)"]
    r = pypdf.PdfReader(pdf)
    out = [f"{len(r.pages)}쪽"]
    fonts = set()
    pages, gaps = [], []
    for i, p in enumerate(r.pages, 1):
        ys = []

        def seen(text, cm, tm, fd, fs, ys=ys):
            if text.strip():
                ys.append(cm[5] + cm[3] * tm[5])
        lines = [l.strip() for l in p.extract_text(visitor_text=seen).splitlines() if l.strip()]
        h = float(p.mediabox.height)
        gaps.append(max(0.0, (min(ys) - BOTTOM_MARGIN) / (h - 2 * BOTTOM_MARGIN)) if ys else 1.0)
        pages.append(lines)
        first, last = (lines[0][:30], lines[-1][:30]) if lines else ("(빈 쪽)", "")
        out.append(f"{i:>2}  {first} ... {last}")
        for f in (p["/Resources"].get("/Font") or {}).values():
            name = f.get_object().get("/BaseFont")
            if name:
                fonts.add(str(name).split("+")[-1])
    out.append("글꼴: " + ", ".join(sorted(fonts)))
    hits = page_lint(pages, fonts, head, gaps)
    out += ["", "인쇄 규칙 점검(print_rules.md):"] + (hits or ["걸린 것 없음"])
    return out


def selftest():
    body = ["§ 1", "글줄"] * 20
    ok = page_lint([body, body, body], ("MalgunGothic",), "^§", [0.1, 0.1, 0.9])
    assert ok == [], ok
    tail = page_lint([body, body, ["§ 3", "끝 한 줄"]], ("MalgunGothic",), "^§", [0.1, 0.1, 0.9])
    assert any(h.startswith("pdf.tail") for h in tail), tail
    gap = page_lint([body, body, body], ("MalgunGothic",), "^§", [0.1, 0.4, 0.1])
    assert any(h.startswith("pdf.gap") and "2쪽" in h for h in gap), gap
    assert not any(h.startswith("pdf.gap") for h in page_lint([body, body], ("MalgunGothic",), "^§", [0.1, 0.9]))
    import tempfile, os
    def lint(txt):
        f = tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8"); f.write(txt); f.close()
        try: return css_lint(f.name)
        finally: os.unlink(f.name)
    base = "@page{} @media print{tr{break-inside:avoid}}"
    assert any(h.startswith("css.grid") for h in lint(base + '.line{grid-template-columns:repeat(9,1fr)}<ol class="line">' + "<li>a</li>" * 6 + "</ol>"))
    assert not any(h.startswith("css.grid") for h in lint(base + '<ol class="line" style="--n:6">' + "<li>a</li>" * 6 + "</ol>"))
    assert any(h.startswith("css.table") for h in lint("@page{} @media print{table,tr,pre{break-inside:avoid}}"))
    assert not any(h.startswith("css.table") for h in lint(base))
    print("selftest ok")


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "--selftest":
        selftest()
        return 0
    head = "^§"
    if "--head" in argv:
        i = argv.index("--head")
        head = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    html = argv[0]
    pdf = argv[1] if len(argv) > 1 else str(Path(html).with_suffix(".pdf"))
    lint = css_lint(html)
    print_pdf(html, pdf)
    out = report(pdf, head) + ["", "CSS 점검:"] + (lint or ["걸린 것 없음"])
    sys.stdout.buffer.write(("\n".join(out) + "\n").encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
