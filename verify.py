#!/usr/bin/env python3
"""AI 성장권 판정기(AI GROWTH PASS) 자체 검수 — 정적 문구·고지·엔진 전수 대조·화면 조작·폭·다크모드·인쇄·라이브 자산.

사용:
  python3 work/venture/seoul_ai_pass/verify.py                 # 로컬 (index.html + 로컬 서버)
  python3 work/venture/seoul_ai_pass/verify.py --live          # https://aipass.pickteller.com/
  python3 work/venture/seoul_ai_pass/verify.py --live <URL>
"""
from __future__ import annotations

import datetime as dt
import functools
import http.server
import json
import os
import pathlib
import re
import socketserver
import sys
import threading
import urllib.request

os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.pw-browsers")
os.environ.setdefault("LD_LIBRARY_PATH", "/workspace/.libs/root/usr/lib/x86_64-linux-gnu")
os.environ.setdefault("TMPDIR", "/workspace/tmp/pw")
os.environ["FONTCONFIG_FILE"] = "/workspace/work/venture/fonts.conf"
from playwright.sync_api import sync_playwright  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent
PORT = 8987
LIVE = "https://aipass.pickteller.com/"
SITE_URL = LIVE
SHOTS = ROOT / "screenshots"

KST = dt.timezone(dt.timedelta(hours=9))


class Report:
    def __init__(self):
        self.passed = 0
        self.failed = []

    def check(self, cond: bool, name: str, detail: str = ""):
        if cond:
            self.passed += 1
        else:
            self.failed.append(f"{name}" + (f" — {detail}" if detail else ""))


# ── 독립 참조 모델 ───────────────────────────────────────────────────────
AS_OF = "2026-12-29"
PRIORITY_START = "2026-12-21T10:00:00+09:00"
MAIN_START = "2027-01-04T10:00:00+09:00"
CLOSE_AT = "2027-01-29T17:00:00+09:00"
BLOCKS = [
    ("2026-12-31T23:00:00+09:00", "2027-01-01T00:00:00+09:00", "2026-12-31 23:00~23:59"),
    ("2027-01-04T09:00:00+09:00", "2027-01-04T10:00:00+09:00", "2027-01-04 09:00~09:59"),
]
TYPES = {
    "none": "none",
    "basic": "auto", "near": "auto", "single": "auto", "disabled": "auto", "veteran": "auto",
    "care_leaver": "agency", "family_care": "agency", "isolated": "agency",
    "out_of_home": "agency", "injured_vet": "agency",
}
TYPE_ORDER = ["none", "basic", "near", "single", "disabled", "veteran",
              "care_leaver", "family_care", "isolated", "out_of_home", "injured_vet"]


def ts(s: str) -> int:
    return int(dt.datetime.fromisoformat(s).timestamp() * 1000)


def kst_day(ms: int) -> int:
    return (ms + 9 * 3600000) // 86400000


def ref_calc(st: dict, now_ms: int) -> dict:
    raw = st.get("birthOther") if st.get("birth") == "other" else st.get("birth")
    try:
        birth_year = int(str(raw).strip())
    except (TypeError, ValueError):
        birth_year = None
    if birth_year is not None and not (1900 <= birth_year <= 2100):
        birth_year = None
    in_range = birth_year is not None and 1998 <= birth_year <= 2008
    age2027 = 2027 - birth_year if birth_year is not None else None
    seoul = "no" if st.get("seoul") == "no" else "yes"
    type_key = st.get("btype") if st.get("btype") in TYPES else "none"
    group = TYPES[type_key]
    eligible = in_range and seoul == "yes"
    reason = ""
    if not eligible:
        reason = "both" if (not in_range and seoul != "yes") else ("year" if not in_range else "seoul")
    track = "priority" if group == "auto" else "main"
    start_iso = PRIORITY_START if track == "priority" else MAIN_START
    blocked = None
    if not eligible:
        phase = "ineligible"
    elif now_ms >= ts(CLOSE_AT):
        phase = "closed"
    elif now_ms < ts(start_iso):
        phase = "before"
    else:
        for bf, bt, bl in BLOCKS:
            if ts(bf) <= now_ms < ts(bt):
                blocked = bl
                break
        phase = "blocked" if blocked else "open"
    return {
        "birthYear": birth_year, "age2027": age2027, "inRange": in_range, "seoul": seoul,
        "typeKey": type_key, "group": group, "eligible": eligible, "reason": reason,
        "track": track, "startIso": start_iso, "closeIso": CLOSE_AT, "phase": phase,
        "blockedLabel": blocked,
        "ddayStart": kst_day(ts(start_iso)) - kst_day(now_ms),
        "ddayClose": kst_day(ts(CLOSE_AT)) - kst_day(now_ms),
    }


# ── 정적 검사 ────────────────────────────────────────────────────────────
def static_checks(html: str, rep: Report):
    rep.check("__SITE_URL__" not in html and "<!--PF_" not in html and "__APP_" not in html and "__PF_" not in html,
              "정적: 자리표시자 전부 치환")
    rep.check(f'<link rel="canonical" href="{SITE_URL}">' in html, "정적: canonical = SITE_URL")
    rep.check('property="og:title"' in html and 'property="og:image"' in html and 'name="twitter:card"' in html,
              "정적: OG·트위터 카드")
    rep.check('"@type":"WebApplication"' in html and '"@type":"FAQPage"' in html and '"@type":"BreadcrumbList"' in html,
              "정적: JSON-LD WebApplication·FAQPage·Breadcrumb")
    rep.check('rel="manifest" href="manifest.webmanifest"' in html, "정적: manifest 링크")
    rep.check('assets/favicon.svg' in html and 'apple-touch-icon' in html, "정적: 파비콘·애플 아이콘")
    rep.check('id="pf-motion"' in html and 'id="pf-mate"' in html, "정적: 공방 모션·안내 레이어")
    rep.check('name="color-scheme" content="light"' in html, "정적: color-scheme light 메타")
    rep.check("html{color-scheme:light" in html, "정적: CSS color-scheme light 강제")
    rep.check("prefers-color-scheme: dark" in html, "정적: 다크모드 방어 미디어쿼리")
    # 패밀리 바 24칩(23개 도구 + 허브) + 커스텀 도메인
    nav = html[html.find('<nav class="pf-family"'):]
    nav = nav[:nav.find("</nav>")]
    chips = re.findall(r'<a class="pf-tool[^"]*"', nav)
    rep.check(len(chips) == 24, "정적: 패밀리 바 24칩", str(len(chips)))
    rep.check(nav.count('class="pf-tool is-here" aria-current="page" href="./"') == 1, "정적: 현재 도구 is-here 1개")
    rep.check('class="pf-tool is-hub"' in nav and "https://pickteller.com/" in nav, "정적: 허브 칩 is-hub")
    for sub in ("tax", "forms", "quote", "payout", "seller", "homeshop", "care", "stay", "pension", "chairstack",
                "benefit", "saju", "vitals", "imo", "exit", "lighthouse", "jeonse", "customs", "rental", "alba",
                "move", "implant"):
        rep.check(f"https://{sub}.pickteller.com/" in nav, f"정적: 패밀리 링크 {sub}")
    rep.check('aipass.pickteller.com' in html, "정적: 도메인 반영")
    rep.check((ROOT / "CNAME").exists() and (ROOT / "CNAME").read_text(encoding="utf-8").strip() == "aipass.pickteller.com",
              "정적: CNAME aipass.pickteller.com")
    rep.check('https://pickteller.com/' in html, "정적: 허브 링크")

    # 필수 문구·고지
    must = [
        "확인일 2026-12-29", "1998~2008년생", "2027년 기준 19~29세", "주민등록상 서울", "서울시에 거주",
        "50만 명", "266억 원", "청년몽땅정보통", "youth.seoul.go.kr",
        "우선접수", "본접수", "2026-12-21 10:00", "2027-01-04 10:00", "2027-01-29 17:00",
        "2026-12-31 23:00~23:59", "2027-01-04 09:00~09:59",
        "사회배려청년", "비대면 자격검증", "전담기관",
        "기초생활수급자", "차상위계층", "한부모가족", "장애청년", "국가보훈대상자",
        "자립준비청년", "가족돌봄청년", "고립·은둔청년", "가정밖청소년", "청년부상제대군인",
        "서울자립지원전담기관", "02-2226-1524", "서울시 청년미래센터", "02-497-5110",
        "서울청년기지개센터", "02-6953-2520", "서울시립청소년자립지원관", "02-6959-5012",
        "청년부상제대군인 상담센터", "02-6354-2030",
        "12개월", "2027-02", "2028-01", "15일", "회수", "재배정", "선착순",
        "마이페이지", "2월", "1월 18일", "1월 4일", "2주", "12-24",
        "고성능 AI", "이용권", "윤리교육", "포트폴리오", "디지털 배지", "부트캠프",
        "유료 버전", "통합회원 아이디", "이름·생년월일",
        "공식 서비스가 아닌", "참고용", "서버로 전송되지 않아요",
        "세 가지 조건", "사회배려청년 10종", "접수 불가 시간", "접수 4단계", "세 갈래 접수",
        "소득·재산 기준", "고성능 AI 이용권"
    ]
    for m in must:
        rep.check(m in html, f"정적: 문구 '{m}'")

    # 공식 출처 링크
    for u in (
        "https://youth.seoul.go.kr/youthConts.do?key=2608240001&amp;sc_pbancSeCd=033",
        "https://mediahub.seoul.go.kr/archives/2020396",
        "https://scpm.seoul.go.kr/seoul-policy/evt0336",
        "https://www.seoul.go.kr/news/news_report.do?nttNo=472380",
        "https://www.etnews.com/20261224000185",
        "https://www.yna.co.kr/view/AKR20261224083100004",
        "https://youth.seoul.go.kr/bbs/view.do?key=2303300002&amp;pstSn=2612220003",
        "https://youth.seoul.go.kr/network/bbs/view.do?key=2310100091&amp;pstSn=2612170004",
    ):
        rep.check(u in html, f"정적: 공식 출처 링크 {u[:66]}")
    for u in ("https://benefit.pickteller.com/", "https://alba.pickteller.com/",
              "https://exit.pickteller.com/", "https://pickteller.com/"):
        rep.check(f'href="{u}"' in html, f"정적: 연계 링크 {u}")

    # 구조
    rep.check(html.count("<details") >= 14, "정적: details 접기(FAQ 12 + 세부 2)", str(html.count("<details")))
    rep.check('id="more-box"' in html and 'id="block-box"' in html, "정적: 세부 조정 접기 2개")
    rep.check(html.count('type="radio" name="birth"') == 12, "정적: 출생연도 라디오 12개", str(html.count('type="radio" name="birth"')))
    rep.check(html.count('type="radio" name="seoul"') == 2, "정적: 서울 거주 라디오 2개")
    rep.check(html.count('type="radio" name="btype"') == 11, "정적: 사회배려 유형 라디오 11개", str(html.count('type="radio" name="btype"')))
    rep.check('id="year-other"' in html and 'id="birth-other"' in html, "정적: 출생연도 직접 입력")
    rep.check('id="copy-check-btn"' in html and 'id="copy-check-btn2"' in html and 'id="share-btn"' in html
              and 'id="print-btn"' in html, "정적: 체크리스트·요약 복사·인쇄 버튼")
    rep.check(html.count('id="cl') >= 8, "정적: 체크리스트 8", str(html.count('id="cl')))
    rep.check("TODO" not in html and "undefined" not in html, "정적: 미완성 표시 없음")
    rep.check(html.count("<h1") == 1, "정적: h1 1개")

    # 토큰 대비(정적 WCAG)
    def lum(hexs):
        h = hexs.lstrip("#")
        r, g, b = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
        return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)

    def cr(a, b):
        la, lb = lum(a), lum(b)
        hi, lo = max(la, lb), min(la, lb)
        return (hi + 0.05) / (lo + 0.05)

    pairs = [("본문/canvas", "#3B3B5E", "#F4F4FA", 4.5), ("본문/카드", "#3B3B5E", "#FFFFFF", 4.5),
             ("muted/카드", "#666685", "#FFFFFF", 4.5), ("ink/카드", "#17153F", "#FFFFFF", 7),
             ("violet-deep/바이올렛팔레", "#3227A8", "#EEEBFB", 4.5),
             ("amber-deep/앰버팔레", "#6D4506", "#FFF2D8", 4.5),
             ("coral-deep/코랄팔레", "#873221", "#FBEBE7", 4.5),
             ("hero 본문/딥인디고", "#C9C6EC", "#1A1552", 4.5),
             ("hero 노트/딥인디고", "#A7A4CF", "#1A1552", 4.5),
             ("hero 라임/딥인디고", "#D9FF9C", "#1A1552", 4.5),
             ("pre-main/앰버", "#553402", "#FFE7B4", 4.5)]
    for name, fg, bg, need in pairs:
        rep.check(cr(fg, bg) >= need, f"정적: 대비 {name} ≥ {need}", f"{cr(fg, bg):.2f}")

    # 동기화 자산·설정
    rep.check((ROOT / ".nojekyll").exists(), "정적: .nojekyll")
    rob = (ROOT / "robots.txt").read_text(encoding="utf-8")
    rep.check("Sitemap: " + SITE_URL + "sitemap.xml" in rob, "정적: robots sitemap")
    sm = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    rep.check(f"<loc>{SITE_URL}</loc>" in sm, "정적: sitemap loc")
    man = json.loads((ROOT / "manifest.webmanifest").read_text(encoding="utf-8"))
    rep.check(man.get("name", "").startswith("AI 성장권 판정기") and man.get("theme_color") == "#1A1552"
              and any(i.get("purpose") == "maskable" for i in man.get("icons", []))
              and any(i.get("src") == "assets/favicon.svg" for i in man.get("icons", [])),
              "정적: manifest 이름·테마·아이콘")
    for f in ("assets/icon-192.png", "assets/icon-512.png", "assets/icon-maskable-512.png",
              "assets/apple-touch-icon.png", "assets/og.png", "assets/favicon.svg"):
        rep.check((ROOT / f).exists() and (ROOT / f).stat().st_size > 500, f"정적: 자산 {f}")
    rep.check('"aipass"' in (ROOT.parent / "brand_marks.py").read_text(encoding="utf-8"), "정적: brand_marks 고유 마크 등록")


# ── 엔진 전수 대조 ───────────────────────────────────────────────────────
def engine_checks(pg, rep: Report):
    nows = [
        "2026-12-20T09:00:00+09:00", "2026-12-21T09:59:59+09:00", "2026-12-21T10:00:00+09:00",
        "2026-12-29T11:00:00+09:00", "2026-12-31T22:59:59+09:00", "2026-12-31T23:00:00+09:00",
        "2026-12-31T23:59:59+09:00", "2027-01-01T00:00:00+09:00", "2027-01-04T08:59:59+09:00",
        "2027-01-04T09:00:00+09:00", "2027-01-04T09:59:59+09:00", "2027-01-04T10:00:00+09:00",
        "2027-01-15T12:00:00+09:00", "2027-01-29T16:59:59+09:00", "2027-01-29T17:00:00+09:00",
        "2027-02-10T10:00:00+09:00",
    ]
    births = [("1997", ""), ("1998", ""), ("2002", ""), ("2008", ""), ("2009", ""),
              ("other", "1990"), ("other", "2010"), ("other", "")]
    keys = ("birthYear", "age2027", "inRange", "seoul", "typeKey", "group", "eligible", "reason",
            "track", "startIso", "closeIso", "phase", "ddayStart", "ddayClose")
    n = 0
    bad = []
    for (birth, other) in births:
        for seoul in ("yes", "no"):
            for tkey in TYPE_ORDER:
                for now_iso in nows:
                    st = {"birth": birth, "birthOther": other, "seoul": seoul, "btype": tkey}
                    now_ms = ts(now_iso)
                    got = pg.evaluate("([s, n]) => window.AiPass.calc(s, n)", [st, now_ms])
                    exp = ref_calc(st, now_ms)
                    n += 1
                    for k in keys:
                        if got.get(k) != exp[k]:
                            bad.append((st, now_iso, k, got.get(k), exp[k]))
                    gb = (got.get("blocked") or {}).get("label")
                    if gb != exp["blockedLabel"]:
                        bad.append((st, now_iso, "blocked", gb, exp["blockedLabel"]))
    rep.check(not bad, f"엔진: calc {n}건 전수 일치", str(bad[:3]))

    # 대표값 단언 (오늘 2026-12-29 11:00 KST)
    today = ts("2026-12-29T11:00:00+09:00")
    r = pg.evaluate("n => window.AiPass.calc({birth:'2002',seoul:'yes',btype:'none'}, n)", today)
    rep.check(r["eligible"] and r["track"] == "main" and r["phase"] == "before"
              and r["startIso"] == MAIN_START and r["ddayStart"] == 6 and r["ddayClose"] == 31,
              "엔진: 2002·서울·일반 → 본접수 개시 전 D-6 · 마감 D-31", str(r))
    r = pg.evaluate("n => window.AiPass.calc({birth:'2002',seoul:'yes',btype:'basic'}, n)", today)
    rep.check(r["eligible"] and r["track"] == "priority" and r["phase"] == "open"
              and r["startIso"] == PRIORITY_START and r["ddayClose"] == 31,
              "엔진: 2002·서울·기초생활수급자 → 우선접수 진행 중", str(r))
    r = pg.evaluate("n => window.AiPass.calc({birth:'2002',seoul:'yes',btype:'care_leaver'}, n)", today)
    rep.check(r["eligible"] and r["group"] == "agency" and r["track"] == "main" and r["phase"] == "before",
              "엔진: 전담기관 5종 → 본접수 + 전담기관", str(r))
    for y, exp_age, exp_ok in (("1997", 30, False), ("1998", 29, True), ("2008", 19, True), ("2009", 18, False)):
        r = pg.evaluate("([y,n]) => window.AiPass.calc({birth:y,seoul:'yes',btype:'none'}, n)", [y, today])
        rep.check(r["age2027"] == exp_age and r["inRange"] == exp_ok,
                  f"엔진: {y}년생 → 2027년 만 {exp_age}세 · {'대상' if exp_ok else '대상 아님'}", str(r))
    r = pg.evaluate("n => window.AiPass.calc({birth:'2002',seoul:'no',btype:'none'}, n)", today)
    rep.check(not r["eligible"] and r["reason"] == "seoul" and r["phase"] == "ineligible", "엔진: 서울 거주 아님 → 대상 아님", str(r))
    r = pg.evaluate("n => window.AiPass.calc({birth:'1997',seoul:'no',btype:'none'}, n)", today)
    rep.check(not r["eligible"] and r["reason"] == "both", "엔진: 나이+거주 모두 밖 → reason both", str(r))
    r = pg.evaluate("n => window.AiPass.calc({birth:'other',birthOther:'',seoul:'yes',btype:'none'}, n)", today)
    rep.check(not r["eligible"] and r["birthYear"] is None and r["reason"] == "year", "엔진: 출생연도 빈값 → 대상 아님", str(r))

    # 차단 시간 경계
    r = pg.evaluate("n => window.AiPass.calc({birth:'2002',seoul:'yes',btype:'basic'}, n)", ts("2026-12-31T23:30:00+09:00"))
    rep.check(r["phase"] == "blocked" and r["blocked"]["label"] == "2026-12-31 23:00~23:59", "엔진: 12-31 23:30 → 접수 불가", str(r.get("blocked")))
    r = pg.evaluate("n => window.AiPass.calc({birth:'2002',seoul:'yes',btype:'basic'}, n)", ts("2027-01-04T09:30:00+09:00"))
    rep.check(r["phase"] == "blocked" and r["blocked"]["label"] == "2027-01-04 09:00~09:59", "엔진: 1-4 09:30 우선접수 → 접수 불가", str(r.get("blocked")))
    r = pg.evaluate("n => window.AiPass.calc({birth:'2002',seoul:'yes',btype:'none'}, n)", ts("2027-01-04T09:30:00+09:00"))
    rep.check(r["phase"] == "before", "엔진: 1-4 09:30 일반 → 아직 개시 전", r["phase"])
    r = pg.evaluate("n => window.AiPass.calc({birth:'2002',seoul:'yes',btype:'none'}, n)", ts("2027-01-04T10:00:00+09:00"))
    rep.check(r["phase"] == "open", "엔진: 1-4 10:00 정각 일반 → 접수 가능", r["phase"])
    r = pg.evaluate("n => window.AiPass.calc({birth:'2002',seoul:'yes',btype:'none'}, n)", ts("2027-01-29T17:00:00+09:00"))
    rep.check(r["phase"] == "closed", "엔진: 1-29 17:00 정각 → 마감", r["phase"])
    r = pg.evaluate("n => window.AiPass.calc({birth:'2002',seoul:'yes',btype:'basic'}, n)", ts("2027-01-01T00:00:00+09:00"))
    rep.check(r["phase"] == "open", "엔진: 1-1 00:00 우선접수 → 차단 해제", r["phase"])

    # 상수 노출
    d = pg.evaluate("window.AiPass.D")
    rep.check(d["AS_OF"] == "2026-12-29" and d["YEAR_MIN"] == 1998 and d["YEAR_MAX"] == 2008
              and d["COUNT"] == 500000 and d["PRIORITY_START"] == PRIORITY_START
              and d["MAIN_START"] == MAIN_START and d["CLOSE_AT"] == CLOSE_AT
              and len(d["BLOCKS"]) == 2 and len(d["TYPES"]) == 11, "엔진: 규정 상수·블록 2·유형 11")


# ── 브라우저 검사 ────────────────────────────────────────────────────────
def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    handler = functools.partial(Q, directory=str(ROOT))
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def goto_retry(pg, url, **kw):
    last = None
    for _ in range(4):
        try:
            return pg.goto(url, **kw)
        except Exception as e:  # noqa: BLE001
            last = e
            pg.wait_for_timeout(1500)
    raise last


def txt(pg, sel):
    return pg.locator(sel).inner_text()


def browser_checks(base: str, rep: Report, live: bool):
    SHOTS.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--force-color-profile=srgb"])
        ctx = b.new_context(viewport={"width": 1280, "height": 900}, device_scale_factor=1, locale="ko-KR")
        pg = ctx.new_page()
        errs, hosts = [], set()

        def on_req(r):
            m = re.match(r"https?://([^/]+)", r.url)
            if m:
                hosts.add(m.group(1).split(":")[0])
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("request", on_req)
        goto_retry(pg, base, wait_until="load")
        pg.wait_for_timeout(1000)

        rep.check(not errs, "브라우저: 콘솔·페이지 오류 0", str(errs[:3]))
        allowed = {"127.0.0.1", "cdn.jsdelivr.net"}
        if live:
            allowed.add(re.match(r"https?://([^/]+)/", base).group(1))
        ext = hosts - allowed
        rep.check(not ext, "브라우저: 외부 요청은 웹폰트뿐", str(sorted(ext)))

        engine_checks(pg, rep)

        # 기본 상태·결과 (오늘 2026-12-29 기준)
        rep.check("확인일 2026-12-29" in txt(pg, ".pre-main"), "기본: 상단 확인일 라벨")
        st0 = pg.evaluate("window.AiPass.state()")
        rep.check(st0 == {"birth": "2002", "birthOther": "1997", "seoul": "yes", "btype": "none"},
                  "기본 상태: 2002·서울·일반", str(st0))
        rep.check(pg.is_checked("#birth-2002") and pg.is_checked("#seoul-yes")
                  and pg.is_checked('input[name="btype"][value="none"]'), "기본: 라디오 선택")
        rep.check(pg.locator("#year-other").get_attribute("hidden") is not None, "기본: 직접 입력 숨김")
        vm = txt(pg, "#v-main").replace("\n", " ")
        rep.check("D-6" in vm and "열려요" in vm, "기본: 판정 'D-6 · 1월 4일 10시에 열려요'", vm)
        rep.check("본접수 개시 전" in txt(pg, "#v-tag"), "기본: 태그 본접수 개시 전", txt(pg, "#v-tag"))
        sub = txt(pg, "#v-sub")
        rep.check("2027-01-04 10:00" in sub and "2주 앞당김" in sub and "09:00~09:59" in sub, "기본: 결과 설명", sub[:140])
        rep.check(txt(pg, "#k-start").strip() == "2027-01-04 10:00" and "본접수 시작" in txt(pg, "#k-start-s"),
                  "기본: 내 접수 시작일 2027-01-04 10:00", txt(pg, "#k-start"))
        rep.check(txt(pg, "#k-close").strip() == "D-31" and "2027-01-29 17:00" in txt(pg, "#k-close-s"),
                  "기본: 마감 D-31", txt(pg, "#k-close"))
        rep.check(txt(pg, "#k-verify").strip() == "거주지·연령 자동 확인" and "청년몽땅정보통" in txt(pg, "#k-verify-s"),
                  "기본: 자격 확인 방법", txt(pg, "#k-verify"))
        rep.check(txt(pg, "#k-period").strip() == "12개월" and "2027-02" in txt(pg, "#k-period-s"), "기본: 지원 기간 12개월")
        rep.check(txt(pg, "#k-count").strip() == "50만 명" and "선착순" in txt(pg, "#k-count-s"), "기본: 모집 50만 명")
        rep.check(pg.locator("#k-agency-box").get_attribute("hidden") is not None, "기본: 전담기관 KPI 숨김")
        rep.check(pg.locator("#cmp-cards .cmp-card").count() == 3, "기본: 세 갈래 접수 카드 3개")
        rep.check(pg.locator("#cmp-cards .cmp-card.is-on").count() == 1
                  and pg.locator('#cmp-cards .cmp-card.is-on').get_attribute("data-track") == "main-none",
                  "기본: 본접수(일반) 카드 강조")
        rep.check(pg.locator("#type-body tr").count() == 11, "기본: 사회배려 표 11행")
        rep.check(pg.locator('#type-body tr.is-on').count() == 1
                  and pg.locator('#type-body tr[data-type="none"]').get_attribute("class") == "is-on",
                  "기본: 해당 없음 행 강조")
        fn = txt(pg, "#notes")
        for phrase in ("일정이 한 번 바뀌었어요", "접수 불가 시간", "선착순", "2027년 2월", "회수",
                       "소득·재산 기준은 없어요", "참고용"):
            rep.check(phrase in fn, f"기본: 결과 고지 — {phrase}")

        # 출생연도 변경: 그 밖 → 직접 입력
        pg.click('label.opt:has(#birth-out)'); pg.wait_for_timeout(160)
        rep.check(pg.locator("#year-other").get_attribute("hidden") is None, "조작: 그 밖 → 직접 입력 열림")
        pg.fill("#birth-other", "1997"); pg.wait_for_timeout(200)
        rep.check("출생연도가" in txt(pg, "#v-main") and "만 30세" in txt(pg, "#v-sub")
                  and "대상 아님" in txt(pg, "#v-tag"), "조작: 1997년생 → 대상 아님 · 만 30세",
                  txt(pg, "#v-main") + " / " + txt(pg, "#v-sub")[:80])
        rep.check(txt(pg, "#k-start").strip() == "—" and "대상이 아니면" in txt(pg, "#k-start-s"),
                  "조작: 대상 아님 → 시작일 —")
        rep.check(pg.locator("#cmp-cards .cmp-card.is-on").count() == 0, "조작: 대상 아님 → 강조 카드 0")
        pg.fill("#birth-other", "2009"); pg.wait_for_timeout(200)
        rep.check("만 18세" in txt(pg, "#v-sub"), "조작: 2009년생 → 만 18세", txt(pg, "#v-sub")[:80])
        pg.fill("#birth-other", ""); pg.wait_for_timeout(200)
        rep.check("출생연도를" in txt(pg, "#v-main") and "4자리" in txt(pg, "#v-sub"),
                  "조작: 빈 출생연도 → 확인 안내", txt(pg, "#v-main"))

        # 서울 거주 아니요
        pg.click('label.opt:has(#seoul-no)'); pg.wait_for_timeout(160)
        rep.check("두 요건" in txt(pg, "#v-main") and "주민등록상 서울시 거주" in txt(pg, "#v-sub"),
                  "조작: 서울 아님 + 빈 연도 → 두 요건 모두 밖", txt(pg, "#v-main"))
        pg.click('label.opt:has(#birth-1998)'); pg.wait_for_timeout(160)
        rep.check("서울 거주 요건" in txt(pg, "#v-main") and "다른 시·도" in txt(pg, "#v-sub"),
                  "조작: 1998년생·서울 아님 → 서울 거주 요건 해당 안 됨", txt(pg, "#v-main"))
        pg.click('label.opt:has(#birth-2008)'); pg.click('label.opt:has(#seoul-yes)'); pg.wait_for_timeout(160)
        rep.check("D-6" in txt(pg, "#v-main") and "2008년생 · 만 19세" in txt(pg, "#v-chips"),
                  "조작: 2008년생·서울 → 대상 · 만 19세", txt(pg, "#v-chips"))

        # 접기: 세부 조정 — 사회배려
        rep.check(pg.locator("#more-box").get_attribute("open") is None, "접기: 세부 조정 기본 닫힘")
        pg.click("#more-box > summary"); pg.wait_for_timeout(120)
        rep.check(pg.locator("#more-box").get_attribute("open") is not None, "접기: 세부 조정 펼침")
        pg.click('label.pill:has(input[name="btype"][value="basic"])'); pg.wait_for_timeout(180)
        rep.check("지금 접수 중 · 우선접수" in txt(pg, "#v-tag") and "지금" in txt(pg, "#v-main")
                  and "우선접수" in txt(pg, "#v-main"), "조작: 기초생활수급자 → 우선접수 진행 중", txt(pg, "#v-main"))
        rep.check(txt(pg, "#k-start").strip() == "2026-12-21 10:00" and "우선접수" in txt(pg, "#k-start-s"),
                  "조작: 우선접수 시작일 2026-12-21 10:00", txt(pg, "#k-start"))
        rep.check(txt(pg, "#k-verify").strip() == "비대면 자격검증" and "별도 서류 없음" in txt(pg, "#k-verify-s"),
                  "조작: 비대면 자격검증", txt(pg, "#k-verify"))
        rep.check(pg.locator('#cmp-cards .cmp-card.is-on').get_attribute("data-track") == "priority",
                  "조작: 우선접수 카드 강조")
        rep.check(pg.locator('#type-body tr[data-type="basic"]').get_attribute("class") == "is-on",
                  "조작: 기초생활수급자 행 강조")

        pg.click('label.pill:has(input[name="btype"][value="care_leaver"])'); pg.wait_for_timeout(180)
        rep.check("본접수 개시 전" in txt(pg, "#v-tag") and "우선 배정" in txt(pg, "#v-sub")
                  and "서울자립지원전담기관" in txt(pg, "#v-sub"), "조작: 자립준비청년 → 본접수 개시 전·전담기관·우선 배정",
                  txt(pg, "#v-tag") + " / " + txt(pg, "#v-sub")[-90:])
        rep.check(pg.locator("#k-agency-box").get_attribute("hidden") is None
                  and txt(pg, "#k-agency").strip() == "서울자립지원전담기관"
                  and "02-2226-1524" in txt(pg, "#k-agency-s"), "조작: 전담기관 KPI 노출", txt(pg, "#k-agency"))
        rep.check(txt(pg, "#k-verify").strip() == "전담기관 자격 확인" and "서울자립지원전담기관" in txt(pg, "#k-verify-s"),
                  "조작: 자격 확인 전담기관")
        rep.check(pg.locator('#cmp-cards .cmp-card.is-on').get_attribute("data-track") == "main-agency",
                  "조작: 본접수+전담기관 카드 강조")
        rep.check("전담기관 5종" in txt(pg, "#notes"), "조작: 전담기관 고지")

        pg.click('label.pill:has(input[name="btype"][value="injured_vet"])'); pg.wait_for_timeout(160)
        rep.check(txt(pg, "#k-agency").strip() == "청년부상제대군인 상담센터"
                  and "02-6354-2030~1" in txt(pg, "#k-agency-s"),
                  "조작: 청년부상제대군인 전담기관", txt(pg, "#k-agency-s"))

        # 시간 의존 상태 UI (Date.now 스텁)
        pg.click('label.pill:has(input[name="btype"][value="basic"])'); pg.wait_for_timeout(120)
        pg.evaluate("() => { window.__realNow = Date.now; Date.now = () => Date.parse('2026-12-31T23:30:00+09:00'); window.AiPass.render(); }")
        pg.wait_for_timeout(120)
        rep.check("접수 불가 시간" in txt(pg, "#v-tag") and "2026-12-31 23:00~23:59" in txt(pg, "#v-sub"),
                  "조작: 12-31 23:30 → 접수 불가 시간", txt(pg, "#v-tag") + " / " + txt(pg, "#v-sub")[:90])
        pg.evaluate("() => { Date.now = () => Date.parse('2027-01-04T10:30:00+09:00'); window.AiPass.render(); }")
        pg.wait_for_timeout(120)
        rep.check("우선접수" in txt(pg, "#v-tag"), "조작: 1-4 10:30 우선접수 유지", txt(pg, "#v-tag"))
        pg.click('label.pill:has(input[name="btype"][value="none"])'); pg.wait_for_timeout(120)
        rep.check("지금" in txt(pg, "#v-main") and "본접수" in txt(pg, "#v-main")
                  and "본접수" in txt(pg, "#v-tag"), "조작: 1-4 10:30 일반 → 지금 본접수 가능", txt(pg, "#v-main"))
        pg.evaluate("() => { Date.now = () => Date.parse('2027-02-05T10:00:00+09:00'); window.AiPass.render(); }")
        pg.wait_for_timeout(120)
        rep.check("접수 마감" in txt(pg, "#v-tag") and "접수 마감" in txt(pg, "#v-main")
                  and "마이페이지" in txt(pg, "#v-sub"), "조작: 2월 → 접수 마감·마이페이지 안내", txt(pg, "#v-main"))
        pg.evaluate("() => { Date.now = window.__realNow; window.AiPass.render(); }")
        pg.wait_for_timeout(120)

        # 접기: 접수 불가 시간
        rep.check(pg.locator("#block-box").get_attribute("open") is None, "접기: 접수 불가 시간 기본 닫힘")
        pg.click("#block-box > summary"); pg.wait_for_timeout(120)
        rep.check("2026-12-31 23:00~23:59" in txt(pg, "#block-box") and "2027-01-04 09:00~09:59" in txt(pg, "#block-box")
                  and "15일" in txt(pg, "#block-box"), "조작: 접수 불가 시간 접기 내용")
        pg.click("#block-box > summary")

        # 초기화
        pg.click("#reset"); pg.wait_for_timeout(200)
        rep.check(pg.is_checked("#birth-2002") and pg.is_checked("#seoul-yes")
                  and pg.is_checked('input[name="btype"][value="none"]')
                  and pg.locator("#year-other").get_attribute("hidden") is not None
                  and "D-6" in txt(pg, "#v-main"), "조작: 초기화 → 기본값 복원")

        # 공유 텍스트
        share = pg.evaluate("window.AiPass.shareText(false)")
        for needle in ("AI 성장권 판정기", "확인일 2026-12-29", "본접수 개시 전",
                       "• 내 접수 구간: 본접수(2027-01-04 10:00~)",
                       "• 마감: 2027-01-29 17:00 · 결과: 2027년 2월 청년몽땅정보통 마이페이지",
                       "※ 접수 불가: 2026-12-31 23:00~23:59, 2027-01-04 09:00~09:59",
                       "50만 명 초과 시 사회배려 우선·나머지 선착순"):
            rep.check(needle in share, f"공유: 요약 '{needle[:40]}'")

        # 체크리스트
        rep.check(txt(pg, "#cl-count").strip() == "0 / 8 완료", "체크리스트: 초기 0/8")
        pg.click('label.cl-item:has(#cl1)'); pg.click('label.cl-item:has(#cl3)'); pg.wait_for_timeout(160)
        rep.check(txt(pg, "#cl-count").strip() == "2 / 8 완료", "체크리스트: 2/8", txt(pg, "#cl-count"))
        saved = pg.evaluate("localStorage.getItem('seoul_ai_pass_check_v1')")
        rep.check(saved is not None and '"1":true' in saved and '"3":true' in saved, "체크리스트: localStorage 저장", str(saved))
        cltxt = pg.evaluate("window.AiPass.checklistText()")
        rep.check("[x] 청년몽땅정보통 로그인" in cltxt and "[x] 출생연도 1998~2008년생 확인" in cltxt
                  and "[ ] 주민등록상 서울 거주 확인" in cltxt, "체크리스트: 복사 텍스트 체크 반영", cltxt[:120])
        pg.reload(wait_until="load"); pg.wait_for_timeout(700)
        rep.check(txt(pg, "#cl-count").strip() == "2 / 8 완료" and pg.is_checked("#cl1") and pg.is_checked("#cl3"),
                  "체크리스트: 새로고침 후 유지")
        cc = pg.evaluate("window.AiPass.shareText(true)")
        rep.check("[신청 전 체크리스트]" in cc and "[x] 청년몽땅정보통 로그인" in cc and "[접수 4단계]" in cc,
                  "체크리스트: 결과+체크리스트 복사 텍스트")
        pg.click("#cl-reset"); pg.wait_for_timeout(150)
        rep.check(txt(pg, "#cl-count").strip() == "0 / 8 완료" and not pg.is_checked("#cl1"), "체크리스트: 비우기")

        # 접근성·링크·이미지
        hrefs = pg.evaluate("[...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href'))")
        bad_links = [h for h in hrefs if not (h.startswith("http") or h.startswith("#") or h == "./")]
        rep.check(not bad_links, "링크: 상대·빈 링크 없음", str(bad_links[:3]))
        imgs = pg.evaluate("[...document.images].map(i=>i.complete && i.naturalWidth>0)")
        rep.check(all(imgs), "이미지: 전부 로드")
        rep.check(pg.locator('svg[role="presentation"]').count() >= 1 and pg.locator('.brand svg').count() >= 1,
                  "접근성: 장식 SVG aria-hidden·역할 확인")
        rep.check(pg.evaluate("document.documentElement.lang") == "ko" and
                  pg.evaluate("document.querySelector('h1') !== null"), "접근성: lang=ko·h1")

        # 인쇄 PDF
        pg.evaluate("document.getElementById('more-box').open = true; document.getElementById('block-box').open = true")
        pdf = pg.pdf(format="A4", print_background=True, prefer_css_page_size=True)
        rep.check(pdf[:5] == b"%PDF-" and len(pdf) > 30000, "인쇄: A4 PDF 생성", str(len(pdf)))
        (SHOTS / "print_local.pdf").write_bytes(pdf)
        ctx.close()

        # ── 폭 검사 ──
        widths = [320, 360, 390, 412, 768, 1280, 1440]
        for w in widths:
            c = b.new_context(viewport={"width": w, "height": 844 if w < 700 else 900}, device_scale_factor=1,
                              locale="ko-KR", is_mobile=w < 700, has_touch=w < 700)
            q = c.new_page()
            e2 = []
            q.on("console", lambda m: e2.append(m.text) if m.type == "error" else None)
            q.on("pageerror", lambda e: e2.append(str(e)))
            goto_retry(q, base, wait_until="load")
            q.wait_for_timeout(700)
            sw = q.evaluate("document.documentElement.scrollWidth")
            rep.check(sw <= w, f"폭 {w}: 가로 스크롤 0 (scrollWidth {sw})")
            rep.check(not e2, f"폭 {w}: 콘솔 오류 0", str(e2[:2]))
            if w <= 412:
                over = q.evaluate("""(w) => {
                  const allow = el => el.closest('.tbl-wrap,.sources-wrap,.cmp-wrap,.toast');
                  const out = [];
                  for (const el of document.querySelectorAll('main *, footer *, header *')) {
                    const r = el.getBoundingClientRect();
                    if (r.width === 0 || r.height === 0) continue;
                    if (allow(el)) continue;
                    if (el.closest('.hero-art') || el.closest('.pf-mate') || el.closest('svg')) continue;
                    if (r.right > w + 1.5 || r.left < -1.5) out.push((el.className || el.tagName) + ':' + Math.round(r.left) + '..' + Math.round(r.right));
                  }
                  return out.slice(0, 6);
                }""", w)
                rep.check(not over, f"폭 {w}: 넘침 요소 0", str(over))
            ell = q.evaluate("""() => [...document.querySelectorAll('.vchips span,.opt .ol,.opt .os,.pill,.btn,.hero h1 em')]
              .filter(e => e.scrollWidth > e.clientWidth + 2 || e.scrollHeight > e.clientHeight + 4)
              .map(e => (e.className || e.tagName) + ':' + e.textContent.trim().slice(0,18))""")
            rep.check(not ell, f"폭 {w}: 칩·버튼·선택지 말줄임 0", str(ell[:5]))
            rep.check(q.locator(".pf-family .pf-tool").count() == 24, f"폭 {w}: 패밀리 바 24칩 렌더",
                      str(q.locator(".pf-family .pf-tool").count()))
            rep.check(q.locator(".pf-family .pf-tool.is-here").count() == 1, f"폭 {w}: 패밀리 is-here 1개")
            fell = q.evaluate("""() => [...document.querySelectorAll('.pf-family .pf-txt b, .pf-family .pf-txt i')]
              .filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.textContent)""")
            rep.check(not fell, f"폭 {w}: 패밀리 칩 말줄임 0", str(fell[:4]))
            if w in (320, 390, 1280, 1440):
                q.screenshot(path=str(SHOTS / f"verify_{w}_top.png"))
            c.close()

        # ── 다크모드(안드로이드 강제 다크) ──
        c = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=1, locale="ko-KR",
                          color_scheme="dark", is_mobile=True, has_touch=True)
        q = c.new_page()
        e3 = []
        q.on("console", lambda m: e3.append(m.text) if m.type == "error" else None)
        q.on("pageerror", lambda e: e3.append(str(e)))
        goto_retry(q, base, wait_until="load")
        q.wait_for_timeout(700)
        bg = q.evaluate("getComputedStyle(document.body).backgroundColor")
        rep.check(bg == "rgb(244, 244, 250)", "다크모드: 강제 다크 방어 — 캔버스 유지", bg)
        panel_bg = q.evaluate("getComputedStyle(document.querySelector('.panel')).backgroundColor")
        rep.check(panel_bg == "rgb(255, 255, 255)", "다크모드: 카드 흰 배경 유지", panel_bg)
        col = q.evaluate("getComputedStyle(document.querySelector('.opt .os')).color")
        rep.check(col == "rgb(59, 59, 94)", "다크모드: 본문 글자색 유지", col)
        sw = q.evaluate("document.documentElement.scrollWidth")
        rep.check(sw <= 390, "다크모드: 가로 스크롤 0", str(sw))
        rep.check(not e3, "다크모드: 콘솔 오류 0", str(e3[:2]))
        q.evaluate("document.getElementById('result').scrollIntoView({block:'start'})")
        q.wait_for_timeout(350)
        q.screenshot(path=str(SHOTS / "verify_390_dark.png"))
        c.close()
        b.close()


def live_checks(url: str, rep: Report):
    """라이브 자산·헤더·SEO 점검 (HTTP)."""
    for path in ("", "index.html", "manifest.webmanifest", "robots.txt", "sitemap.xml", "assets/favicon.svg",
                 "assets/og.png", "assets/icon-192.png", "assets/icon-512.png", "assets/apple-touch-icon.png"):
        u = url + path
        try:
            req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 verify"})
            with urllib.request.urlopen(req, timeout=30) as r:
                code = r.status
                body = r.read()
            rep.check(code == 200 and len(body) > 20, f"라이브: {path or '/'} 200", str(code))
            if path == "robots.txt":
                rep.check(SITE_URL.encode() in body, "라이브: robots SITE_URL")
            if path == "sitemap.xml":
                rep.check(SITE_URL.encode() in body, "라이브: sitemap SITE_URL")
            if path == "":
                rep.check(f'<link rel="canonical" href="{url}">'.encode() in body, "라이브: canonical = URL")
        except Exception as e:  # noqa: BLE001
            rep.check(False, f"라이브: {path or '/'} 200", str(e))


def main() -> int:
    live = "--live" in sys.argv
    base = LIVE
    if live:
        idx = sys.argv.index("--live")
        if len(sys.argv) > idx + 1 and sys.argv[idx + 1].startswith("http"):
            base = sys.argv[idx + 1]
    rep = Report()
    if live:
        rep.check(re.search(r"^https://", base) is not None, "라이브: HTTPS")
        if not base.endswith("/"):
            base += "/"
        html = urllib.request.urlopen(urllib.request.Request(base, headers={"User-Agent": "Mozilla/5.0 verify"}), timeout=30).read().decode("utf-8")
        rep.check(len(html) > 100000, "라이브: HTML 수신", str(len(html)))
        rep.check(base in html, "라이브: HTML에 자기 URL 포함")
    else:
        srv = serve()
        base = f"http://127.0.0.1:{PORT}/index.html"
        html = (ROOT / "index.html").read_text(encoding="utf-8")

    static_checks(html, rep)
    if live:
        live_checks(base, rep)
    browser_checks(base, rep, live)
    if not live and "srv" in locals():
        srv.shutdown()

    print(f"[{'LIVE' if live else 'LOCAL'}] PASS {rep.passed} / FAIL {len(rep.failed)} — {base}")
    for f in rep.failed:
        print("  FAIL:", f)
    return 0 if not rep.failed else 1


if __name__ == "__main__":
    sys.exit(main())
