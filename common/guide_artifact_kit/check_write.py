"""안내서 문구 점검기: write.md 가운데 글자 꼴로 가릴 수 있는 규칙만 본다.

쓰는 법: python -I check_write.py <문서.html|문서.md> [--words <금지어.tsv>] [--max <한 줄 글자 수>]
- 금지어.tsv: "낱말<TAB>대신 쓸 말" 한 줄에 하나. 프로젝트마다 더할 말을 둔다(기본 목록에 덧붙음).
  --words를 주지 않으면 문서 옆의 words.tsv가 있을 때 그것을 읽는다.
- 출력: 줄번호  규칙  내용. 걸린 것이 있으면 종료 코드 1.
- 알림이지 강제가 아니다. 뜻을 읽어야 하는 규칙(합침, 그림과 겹침)은 write.md를 보고 사람이 고친다.
- 휴리스틱(거짓 경보 있음): line.conn, paren.inline, line.chain, line.dup, arrow.cond, box.meta, word.banned 일부.
"""
import html
import re
import sys
from pathlib import Path

BANNED = {
    "기계": "에이전트", "작성자 주도": "수동", "도우미 주도": "자동", "막연": "(대상을 구체적으로)",
    "수령": "받음", "무조건": "(빼거나 '반드시 하지 않음'을 풀어 씀)", "분홍": "(단계 번호로)",
    "적합:": "(빼기)", "가상임": "(빼기)", "짧은 꼴": "브리프", "분석 꼴": "이슈 분석",
    "좋음": "(대상을 씀)", "담는 것": "(내용을 씀)", "받기": "수정", "뼈대": "구조",
    "불필요": "(빼기)", "문체는": "(빼기)",
    "조율 네 층": "실행 구조",
    "속 구조": "내부 구조",
    "에이전트 일 맞춤표": "에이전트별 설정",
    "일 한 칸의 열쇠": "일 정의 항목",
    "이 안내서에서 확인한 정도": "검증 범위",
    "에이전트 한 명": "에이전트 하나씩",
    "다시 돌림": "다시 실행함",
    "다시 돎": "다시 실행됨",
    "병렬로 돌": "병렬로 실행",
    "계속 돌": "계속 실행",
    "이어 돌기": "이어 실행",
    "이미 돈": "이미 실행한",
    "돌려 보": "실행해 보",
    "돌릴": "실행할",
    "끝 코드": "종료 코드",
    "걸린 줄": "지적된 줄",
    "걸린 항목": "지적 항목",
    "걸리는 줄": "지적되는 줄",
    "짜임": "구성",
    "지시문 짓": "지시문 작성",
    "다시 지음": "다시 생성",
    "사슬": "연결·절차",
    "하려는 일": "목적",
    "넣는 것": "입력",
    "나오는 것": "출력",
    "글자 꼴": "글자 형식",
    "글 꼴": "글 형식",
    "카드 칸": "카드 항목",
    "선택 칸": "선택 항목",
    "찍고": "출력하고",
    "근거 행을 뽑": "근거 행을 추출",
    "렌즈": "관점",
    "견주": "비교",
    "맞대어": "비교해",
    "추림": "선별",
    "값 골격": "값 구조",
    "사람 일": "사용자 일",
    "까닭": "사유",
    "폭을 잼": "변동 폭을 측정",
    "같은 부품": "같은 도구",
    "더미를": "임시 파일을",
    "맨 위 한계": "전체 상한",
    "글자본": "텍스트 변환본",
    "고친 본": "고친 판",
    "고치기 전 본": "고치기 전 판",
    "줄 세움": "순서를 정함",
    "에이전트가 받을 묶음": "에이전트에 전달할 묶음",
    "문턱": "기준",
    "손으로 돌릴": "직접 실행할",
    "손으로 관리": "수작업으로 관리",
}
COLLOQUIAL = re.compile(r"(니다|해요|에요|예요|어요|아요|세요|돼요|되죠|죠|네요|까요|해줘|해 줘|거든|잖아)(?=[.!?)\s]|$)")
FIG_NUM = re.compile(r"(<|&lt;)(그림|표) ?\d+(>|&gt;)")
BARE_NUM = re.compile(r"^(그림|표)\s*\d+")
COMMA_AND = re.compile(r",\s*및\s")
DASH_RANGE = re.compile(r"\d\s*[–—]\s*\d")
SEC_REF = re.compile(r"\d+\s*절(?!\s*\d)")
VERBAL_HEAD = re.compile(r"(하지 않는|않는|하는|되는)\s*(일|것|부분)")
CONN = re.compile(r"하면|하며|하여|하고|이며|으며|지만|는데")
INNER_PAREN = re.compile(r"\([^)]{2,}\)")
TAG = re.compile(r"⟦[A-Z]\d+⟧")
ARROW_COND = re.compile(r"→[^→]{0,20}(으면|이면|없으면|있으면)")
CHAIN_FRAG = re.compile(r"「([^」]*)」")
VERB_END = re.compile(r"(다|해|하여|되어|며)$")
BOX_BAD = re.compile(r"^□(?!\s*\[)|^□\s*\[\s*\d|\bW\d{2}\b")
BOX_META = re.compile(r"^□.*(?:안내|설명|소개)함?\.?$")
MARKS = "□◇○–•※"
GUIDE_LINE = re.compile(r"""<p\b[^>]*\sclass=["'](round|dash|dot|term|limit)["'][^>]*>""")


def lines_of(path):
    """(줄번호, 종류, 글) — 종류: cell(표 칸·카드), line(개조식 줄), head(절 제목), title(그림·표 제목),
    example(pre·예시 칸), text."""
    raw = open(path, encoding="utf-8").read().splitlines()
    is_html = path.lower().endswith((".html", ".htm"))
    in_style = in_pre = in_fence = False
    for n, l in enumerate(raw, 1):
        if is_html:
            if "<style" in l:
                in_style = True
            if in_style:
                if "</style>" in l:
                    in_style = False
                continue
            if "<pre" in l:
                in_pre = True
            for cell in re.findall(r"<(?:td|th)[^>]*>(.*?)</(?:td|th)>", l):
                yield n, "cell", html.unescape(re.sub(r"<[^>]+>", "", cell)).strip()
            for cell in re.findall(r'<div class="oc[^"]*">.*?<span>(.*?)</span>', l):
                yield n, "cell", html.unescape(re.sub(r"<[^>]+>", "", cell)).strip()
            text = html.unescape(re.sub(r"<[^>]+>", "", l)).strip()
            if (re.search(r'class="r l[0-3]', l) or GUIDE_LINE.search(l)
                    or (text.startswith("□") and re.search(r"<h3\b", l))):
                kind = "line"
            elif re.search(r"<h[23][ >]", l):
                kind = "head"
            elif 'class="tt"' in l:
                kind = "title"
            elif in_pre or re.search(r'class="(sample|say|do)"', l):
                kind = "example"
            else:
                kind = "text"
            if "</pre>" in l:
                in_pre = False
            if text:
                yield n, kind, text
        else:
            t = l.strip()
            if t.startswith("```"):
                in_fence = not in_fence
                continue
            if t:
                if in_fence:
                    yield n, "example", t
                elif t.startswith("#"):
                    yield n, "head", t.lstrip("# ").strip()
                else:
                    bare = re.sub(r"^(\*\*|__)(□.*)\1$", r"\2", t)  # 네모 줄은 전체를 굵게 씀
                    yield n, "line" if bare[:1] in MARKS else "text", bare


def criteria_checks(text):
    """data-criteria로 연결한 표만 앞선 span의 이름 목록과 대조한다."""
    if "data-criteria" not in text:
        return []

    def label(fragment):
        return " ".join(html.unescape(re.sub(r"<[^>]+>", "", fragment)).split())

    text = re.sub(r"<!--.*?-->|<(script|style)\b[^>]*>.*?</\1>", lambda m: "\n" * m[0].count("\n"), text, flags=re.S)
    spans = list(re.finditer(r"""<span\b[^>]*\sid\s*=\s*(["'])(.*?)\1[^>]*>(.*?)</span>""", text, re.S))
    hits = []
    for table in re.finditer(r"""<table\b[^>]*\sdata-criteria\s*=\s*(["'])(.*?)\1[^>]*>(.*?)</table>""", text, re.S):
        line, key = text.count("\n", 0, table.start()) + 1, table[2]
        refs = [s for s in spans if s[2] == key]
        if not key or len(refs) != 1 or refs[0].end() > table.start():
            hits.append((line, "table.criteria", f"표 앞에 기준 목록 span id={key!r} 하나 필요"))
            continue
        names = [name.strip() for name in label(refs[0][3]).split("·")]
        body = re.sub(r"<(thead|tfoot)\b[^>]*>.*?</\1>", "", table[3], flags=re.S)
        rows = re.findall(r"<tr\b[^>]*>(.*?)</tr>", body, re.S)
        first = [label(cell[1]) for row in rows if re.search(r"<td\b", row)
                 if (cell := re.match(r"\s*<t[hd]\b[^>]*>(.*?)</t[hd]>", row, re.S))]
        if "" in names or len(set(names)) != len(names) or names != first:
            hits.append((line, "table.criteria", f"{key} 기준 이름·순서 확인. 본문 {names}, 표 첫 열 {first}"))
    return hits


def html_raw_checks(path):
    """HTML 글자 그대로 보는 규칙: bold.name, sym.card, table.criteria 등."""
    hits, in_style = [], False
    text = Path(path).read_text(encoding="utf-8")
    for n, l in enumerate(text.splitlines(), 1):
        if "<style" in l:
            in_style = True
        if in_style:
            in_style = "</style>" not in l
            continue
        if 'class="r l1"' in l and not re.search(r"</b>\s*<strong>\(", l):
            hits.append((n, "bold.name", "동그라미 앞 (이름)은 굵게(<strong>)"))
        if 'class="r l2"' in l and re.search(r"</b>[^:]*:", l) and "<strong><u>" not in l:
            hits.append((n, "bold.name", "찍 앞 이름:은 굵게 + 밑줄(<strong><u>)"))
        guide = GUIDE_LINE.search(l)
        if guide and guide[1] == "round" and not re.match(r"\s*○\s*<b>\(", l[guide.end():]):
            hits.append((n, "bold.name", "동그라미 앞 (이름)은 굵게(<b>)"))
        if guide and guide[1] == "dash":
            body = l[guide.end():]
            if ":" in re.sub(r"<[^>]+>", "", body) and not re.match(r'\s*–\s*<b class="n">[^<]+</b>\s*:', body):
                hits.append((n, "bold.name", '찍 앞 이름:은 굵게 + 밑줄(<b class="n">)'))
        if ('class="r l1"' in l or (guide and guide[1] == "round")) and 'class="n"' in l:
            hits.append((n, "circle.jobs", "동그라미에 일 이름 칩: 아래 '– 일:' 줄로 내림(write.md 동그라미 몫)"))
        if re.search(r'<(?!p\b)\w+[^>]*class="[^"]*\br\b', l) and 'p.r{' not in text:
            hits.append((n, "css.rscope", "p 밖에 r 꾸밈: 줄 규칙을 p.r로만 걺(figure.md 줄 꾸밈 이름)"))
        if re.search(r'class="oc sym"[^>]*>\s*<b>[▲`]</b>', l):
            hits.append((n, "sym.card", "기호 카드에 ▲·` 같은 부호를 넣지 않음(구조 기호만, figure.md 2)"))
    return hits + criteria_checks(text)


def check(path, extra=None, max_len=70):
    if extra is None and (Path(path).parent / "words.tsv").exists():
        extra = load_words(str(Path(path).parent / "words.tsv"))
    banned = dict(BANNED, **(extra or {}))
    hits, items, seen = [], list(lines_of(path)), {}
    for n, kind, t in items:
        if kind == "cell":
            if t.endswith(".") and not t.endswith("..."):
                hits.append((n, "punct.cell", f"칸 끝 온점: {t[-20:]}"))
            if TAG.search(t):
                hits.append((n, "tag.inline", "내부 꼬리표를 칸·카드에 쓰지 않음(write.md 4)"))
            continue
        for w, alt in banned.items():
            if w in t:
                hits.append((n, "word.banned", f"'{w}' → {alt}"))
        if COLLOQUIAL.search(t):
            hits.append((n, "tone.colloquial", f"구어체 끝맺음: …{t[-15:]}"))
        if FIG_NUM.search(t) or (kind == "title" and BARE_NUM.search(t)):
            hits.append((n, "fig.number", "그림·표 번호는 빼고 제목만"))
        if COMMA_AND.search(t):
            hits.append((n, "punct.comma_and", "및 앞에 쉼표를 두지 않음(A, B 및 C)"))
        if DASH_RANGE.search(t):
            hits.append((n, "punct.range", "범위는 ~로 씀(1~3월)"))
        if SEC_REF.search(t):
            hits.append((n, "ref.section", "절 번호 언급"))
        if kind == "example" and TAG.search(t):
            hits.append((n, "tag.inline", "내부 꼬리표를 예시 문장에 섞지 않음(write.md 4)"))
        if kind == "head":
            if VERBAL_HEAD.search(t):
                hits.append((n, "head.verbal", "제목은 명사구로(예: 제외 범위와 한계)"))
            continue
        if kind == "title":
            continue
        if kind == "line" and BOX_META.match(t):
            hits.append((n, "box.meta", "네모에는 누가 무엇을 하는지 또는 절의 결론을 씀(사람이나 도구가 주어면 넘김)"))
        if kind != "line":
            continue
        if len(t) > max_len:
            hits.append((n, "line.long", f"{len(t)}자(> {max_len}): 나누거나 줄임"))
        if t.startswith("□"):
            if VERBAL_HEAD.search(t.split("]")[0]):
                hits.append((n, "head.verbal", "네모 표제어는 명사구로"))
            if BOX_BAD.search(t):
                hits.append((n, "box.num", "네모는 □ [표제어] 꼴이며 숫자·W번호를 붙이지 않음"))
        if len(TAG.findall(t)) > 1:
            hits.append((n, "tag.inline", "내부 꼬리표는 설명 줄에서 한 번만"))
        if len(CONN.findall(t)) >= 2:
            hits.append((n, "line.conn", "연결어미가 둘 이상: 나누기(휴리스틱)"))
        body = re.sub(r"^[□◇○–•※]\s*(\([^)]*\)|\[[^\]]*\])?", "", t)
        if INNER_PAREN.search(body):
            hits.append((n, "paren.inline", "줄 안의 괄호 풀이: 아래 줄로 내리거나 낱말을 바꿈(휴리스틱)"))
        if ARROW_COND.search(t):
            hits.append((n, "arrow.cond", "화살표로 조건을 이음: 온점으로 나눔(휴리스틱)"))
        for frag in CHAIN_FRAG.findall(t):
            if any(VERB_END.search(p.strip()) for p in frag.split("→")):
                hits.append((n, "line.chain", f"「…」 경로는 명사형 조각만: 「{frag[:15]}」(휴리스틱)"))
        if t.count("으로") >= 3:
            hits.append((n, "line.chain", "같은 조사(으로) 셋 이상: 끊어 씀(휴리스틱)"))
        key = re.sub(r"\W+", "", t)
        if len(key) > 12:
            if key in seen:
                hits.append((n, "line.dup", f"{seen[key]}줄과 같은 줄: 합침(완전 일치만)"))
            seen.setdefault(key, n)
    for i, (n, kind, t) in enumerate(items):
        if kind == "title" and i and items[i - 1][1] == "line":
            # 같은 말의 반복만 알린다. 제목과 공통 낱말이 있어도 판단 기준까지 담은 줄은 유지한다.
            prev, _, lead = items[i - 1]
            circle = re.fullmatch(r"○\s*\(([^)]+)\)\s*(.*)", lead)
            if circle and (circle[2] or circle[1]).split() == t.split():
                hits.append((prev, "fig.repeat", "바로 뒤 그림·표 제목과 같은 문구. 제목만 남길지 확인"))
        if kind == "line" and t.startswith("◇"):
            k = 0
            for _, k2, t2 in items[i + 1:]:
                if k2 != "line" or t2[:1] in "□◇":
                    break
                k += t2.startswith("○")
            if k < 2:
                hits.append((n, "diamond.min", f"◇ 아래 ○가 {k}개: 마름모는 동그라미 둘 이상일 때만"))
    if path.lower().endswith((".html", ".htm")):
        hits += html_raw_checks(path)
    return sorted(hits, key=lambda h: h[0])


def load_words(path):
    out = {}
    for l in open(path, encoding="utf-8-sig"):
        if l.strip() and not l.startswith("#"):
            k, _, v = l.rstrip("\n").partition("\t")
            out[k.strip()] = v.strip() or "(빼기)"
    return out


def selftest():
    import os
    import tempfile
    d = tempfile.mkdtemp()

    def codes(body, name="t.html"):
        p = os.path.join(d, name)
        with open(p, "w", encoding="utf-8") as f:
            f.write(body)
        return {c for _, c, _ in check(p)}

    def r(cls, mark, inner):
        return f'<p class="r {cls}"><b>{mark}</b>{inner}</p>\n'

    ok1 = r("l1", "○", "<strong>(범위)</strong> 사용자는 1단계와 6단계만 참여")
    circle = '<p class="round">○ <b>(신청일)</b> 근무일에만 신청 가능</p>'
    dash = '<p class="dash">– <b class="n">반차</b>: 시간대 기재</p>'
    cases = [  # (code, 걸리는 조각, 안 걸리는 짝)
        ("word.banned", r("l1", "○", "<strong>(주체)</strong> 기계가 진행"), ok1),
        ("word.banned", r("l1", "○", "<strong>(구조)</strong> 뼈대를 먼저 잡음"), ok1),
        ("word.banned", r("l1", "○", "<strong>(실행)</strong> 일을 병렬로 돌림 · 조율 네 층"), ok1),
        ("tone.colloquial", r("l1", "○", "<strong>(말투)</strong> 알아서 해요"), ok1),
        ("tone.colloquial", r("l1", "○", "<strong>(말투)</strong> 이렇게 돼요"), ok1),
        ("tone.colloquial", r("l1", "○", "<strong>(말투)</strong> 그렇게 하죠"), ok1),
        ("tone.colloquial", r("l1", "○", "<strong>(말투)</strong> 좋네요"), ok1),
        ("fig.number", '<p class="tt">&lt;그림 3&gt; 흐름</p>\n', '<p class="tt">흐름</p>\n'),
        ("fig.number", '<p class="tt">표 1 단계별 담당</p>\n', '<p class="tt">단계별 담당</p>\n'),
        ("punct.cell", "<tr><td>방향성</td><td>주장이 드러남.</td></tr>\n", "<tr><td>방향성</td><td>주장이 드러남</td></tr>\n"),
        ("punct.comma_and", r("l1", "○", "<strong>(나열)</strong> A, 및 B"), ok1),
        ("punct.range", r("l1", "○", "<strong>(기간)</strong> 1–3월"), ok1),
        ("ref.section", r("l1", "○", "<strong>(참조)</strong> 5절이란 말을 쓰지 않음"), ok1),
        ("ref.section", r("l1", "○", "<strong>(참조)</strong> 5 절은 이미 있음"), ok1),
        ("line.long", r("l1", "○", "<strong>(길이)</strong> " + "가" * 80), ok1),
        ("head.verbal", "<h2>하지 않는 일과 한계</h2>\n", "<h2>제외 범위와 한계</h2>\n"),
        ("head.verbal", r("l0", "□", "[하는 것] 범위"), r("l0", "□", "[제외 범위] 범위")),
        ("box.num", r("l0", "□", "1. 개요"), r("l0", "□", "[개요] 범위")),
        ("box.num", r("l0", "□", "[W05] 개요"), r("l0", "□", "[개요] 범위")),
        ("box.meta", "<h3>□ <strong>[신청]</strong> 신청 방법을 안내함</h3>",
         "<h3>□ <strong>[신청]</strong> 신청자가 휴가 날짜와 종류를 적음</h3>"),
        ("box.meta", r("l0", "□", "[구분] 휴가 종류를 설명함"), r("l0", "□", "[구분] 하루 휴가는 연차임")),
        ("bold.name", r("l1", "○", "(범위) 굵지 않음"), ok1),
        ("bold.name", r("l2", "–", "이름: 밑줄 없음"), r("l2", "–", "<strong><u>이름</u></strong>: 밑줄 있음")),
        ("box.num", '<h3 id="신청">□ <strong>[1. 신청]</strong> 안내</h3>', '<h3>□ <strong>[신청]</strong> 절차</h3>'),
        ("line.long", circle.replace("근무일", "가" * 80), circle),
        ("line.conn", dash.replace("시간대 기재", "작성하고 확인하며 신청"), dash),
        ("paren.inline", '<p class="dot">• 반차(오후) 선택</p>', '<p class="dot">• 오후 반차 선택</p>'),
        ("line.long", '<p class="term">※ ' + "가" * 80 + '</p>', '<p class="term">※ 부재 인원의 뜻</p>'),
        ("line.long", '<p class="limit">* ' + "가" * 80 + '</p>', '<p class="limit">* 공휴일 제외</p>'),
        ("bold.name", '<p class="round">○ (신청일) 근무일에만 신청 가능</p>', circle),
        ("bold.name", '<p class="dash">– 반차: 시간대 기재</p>', dash),
        ("circle.jobs", circle.replace("근무일", '<b class="n">근무일</b>'), circle),
        ("line.conn", r("l1", "○", "<strong>(연결)</strong> 보내면 받아 하고 읽으며 씀"), ok1),
        ("paren.inline", r("l1", "○", "<strong>(범위)</strong> 1단계(주제 설정)만 참여"), ok1),
        ("tag.inline", "<pre>최근 평균은 ⟦E13⟧</pre>\n", r("l1", "○", "<strong>(값)</strong> 근거 번호(⟦E12⟧)를 붙임")),
        ("tag.inline", "<tr><td>⟦E1⟧</td></tr>\n", "<tr><td>번호</td></tr>\n"),
        ("sym.card", '<div class="oc sym"><b>▲</b><span>나열</span></div>\n', '<div class="oc sym"><b>◇</b><span>머리</span></div>\n'),
        ("arrow.cond", r("l1", "○", "<strong>(모드)</strong> 요청 → 없으면 자동"), ok1),
        ("line.chain", r("l1", "○", "<strong>(경로)</strong> 「금리 상승하여 → 환율 상승」"), ok1),
        ("line.dup", ok1 + ok1, ok1),
        ("fig.repeat", r("l1", "○", "<strong>(개요)</strong> 단계별 담당") + '<p class="tt">단계별 담당</p>',
         r("l1", "○", "<strong>(개요)</strong> 단계별 담당 범위를 독립적으로 구분") + '<p class="tt">단계별 담당</p>'),
        ("fig.repeat", r("l1", "○", "<strong>(비교 기준)</strong>") + '<p class="tt">비교 기준</p>',
         r("l1", "○", "<strong>(비교 기준)</strong> 집계 기간이 같은 자료만 선정") + '<p class="tt">비교 기준</p>'),
        ("circle.jobs", r("l1", "○", '<strong>(근거표)</strong> <b class="n">merge</b>가 병합'), ok1),
        ("css.rscope", '<style>.r{x}</style>\n' + r("l2", "–", '<strong><u>일</u></strong>: <code class="p r">a.md</code>'), '<style>p.r{x}</style>\n' + r("l2", "–", '<strong><u>일</u></strong>: <code class="p r">a.md</code>')),
    ]
    for code, bad, good in cases:
        assert code in codes(bad), (code, bad)
        assert code not in codes(good), (code, "거짓 경보", good)
    names = '<span id="items">기간 · 단위</span>\n'
    table = """<table data-criteria='items'><thead><tr><th>기준</th></tr></thead>
<tbody><tr><th scope="row">기간</th><td>한 달</td></tr>
<tr><td><b>단위</b></td><td>명</td></tr></tbody></table>"""
    assert "table.criteria" not in codes(names + table)
    assert "table.criteria" not in codes(table.replace(" data-criteria='items'", ""))
    for bad in (table, table + names, names * 2 + table, names.replace("기간 · 단위", "단위·기간") + table,
                names.replace("기간 · ", "") + table, names + table.replace("단위", "기간")):
        assert "table.criteria" in codes(bad), bad
    # 마름모: 동그라미 둘 미만이면 걸리고 둘이면 안 걸림(md)
    assert "box.num" not in codes("□ [꼴] 공문서 개조식\n", "t.md")  # 마크다운 □ 뒤 공백
    assert "box.num" in codes("□ 1. 개요\n", "t.md")
    assert "box.meta" in codes("□ [신청] 신청 방법을 소개함", "t.md")
    assert "box.meta" in codes("**□ [신청] 신청 방법을 안내함**", "t.md")
    assert "box.meta" not in codes("**□ [신청] 신청자가 휴가 날짜와 종류를 적음**\n○ (문의) 담당자가 안내함", "t.md")
    assert "box.num" in codes("**□ 1. 개요**\n", "t.md")  # 굵게 감싼 네모 줄도 다른 검사를 받음
    assert "box.meta" in codes("□ [신청] 신청 방법 안내", "t.md")
    assert "diamond.min" in codes("◇ 묶음\n○ (하나) 내용\n", "t.md")
    assert "diamond.min" not in codes("◇ 묶음\n○ (하나) 내용\n○ (둘) 내용\n", "t.md")
    # 예시 칸이 아닌 설명 ○ 줄의 꼬리표 한 번 언급은 걸리지 않음
    assert "tag.inline" not in codes(r("l1", "○", "<strong>(값)</strong> 근거 번호(⟦E12⟧)를 붙임"))
    print("selftest ok")


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "--selftest":
        selftest()
        return 0
    extra, max_len = None, 70
    if "--words" in argv:
        extra = load_words(argv[argv.index("--words") + 1])
    if "--max" in argv:
        max_len = int(argv[argv.index("--max") + 1])
    hits = check(argv[0], extra, max_len)
    out = [f"{n:>5}  {c:<16} {m}" for n, c, m in hits] or ["문구 점검: 걸린 것 없음"]
    sys.stdout.buffer.write(("\n".join(out) + "\n").encode("utf-8"))
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
