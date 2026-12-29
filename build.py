#!/usr/bin/env python3
"""AI 성장권 판정기(AI GROWTH PASS) 빌드 — index.src.html + assets + 공방 공통 레이어 → index.html.

커스텀 도메인(aipass.pickteller.com) — 카페24 CNAME + GitHub Pages custom domain + Enforce HTTPS.

사용: python3 work/venture/seoul_ai_pass/build.py
"""
from __future__ import annotations

import datetime
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
import pf_mate as M  # noqa: E402
from brand_marks import mark  # noqa: E402

SITE_URL = "https://aipass.pickteller.com/"
HERE = "aipass"

# 딸깍공방 패밀리 바 24칩(23개 도구 + 허브).
TOOLS = [
    ("tax", "환급시계", "tax", "TAXCLOCK"),
    ("forms", "서식자판기", "forms", "FORMS"),
    ("quote", "견적방패", "quote", "QUOTE SHIELD"),
    ("payout", "정산저울", "payout", "PAYOUT SCALE"),
    ("seller", "팔면얼마", "seller", "SELLER FEE"),
    ("homeshop", "진짜총액", "homeshop", "REAL PRICE"),
    ("care", "효도영수증", "care", "CARE BENEFIT"),
    ("stay", "요양갈림길", "stay", "CARE FORK"),
    ("pension", "연금 출발선", "pension", "PENSION START"),
    ("chairstack", "ChairStack", "chairstack", "DENTAL STACK"),
    ("lens", "혜택돋보기", "benefit", "BENEFIT LENS"),
    ("saju", "팔자나침반", "saju", "PALJA COMPASS"),
    ("vitals", "건강계기판", "vitals", "VITALS GAUGE"),
    ("imo", "이모딱지", "imo", "IMO DDAKJI"),
    ("exit", "퇴사나침반", "exit", "EXIT COMPASS"),
    ("lighthouse", "간병등대", "lighthouse", "CARE LIGHTHOUSE"),
    ("jeonse", "전세문턱", "jeonse", "JEONSE THRESHOLD"),
    ("customs", "직구통관체크", "customs", "CUSTOMS PASS"),
    ("rental", "보편문턱", "rental", "RENTAL THRESHOLD"),
    ("alba", "알바보험돋보기", "alba", "ALBA INSURANCE"),
    ("relocate", "이전수당", "move", "RELOCATE BENEFIT"),
    ("implant", "임플란트 문턱", "implant", "IMPLANT GATE"),
    ("aipass", "AI 성장권 판정기", "aipass", "AI GROWTH PASS"),
    ("hub", "딸깍공방", "pickteller.com", "PICKTELLER LAB"),
]


def family_bar(indent: str = "    ") -> str:
    rows = [f'{indent}<nav class="pf-family" aria-label="딸깍공방 무료 도구">']
    for key, name, sub, en in TOOLS:
        if key == HERE:
            rows.append(f'{indent}  <a class="pf-tool is-here" aria-current="page" href="./" title="{name} — AI 성장권 판정기">')
        elif key == "hub":
            rows.append(f'{indent}  <a class="pf-tool is-hub" target="_blank" rel="noopener" href="https://pickteller.com/" title="딸깍공방 — pickteller.com">')
        else:
            rows.append(f'{indent}  <a class="pf-tool" target="_blank" rel="noopener" href="https://{sub}.pickteller.com/" title="{name} — {sub}.pickteller.com">')
        rows.append(f'{indent}    <span class="pf-mark" aria-hidden="true">{mark(key, 30, suffix="nav")}</span>')
        rows.append(f'{indent}    <span class="pf-txt"><b>{name}</b><i>{en}</i></span>')
        rows.append(f"{indent}  </a>")
    rows.append(f"{indent}</nav>")
    return "\n".join(rows)

MATE_LINE = (
    "출생연도와 서울 거주 <b>두 개</b>만 고르면 서울 청년 AI 성장권 대상 여부와 "
    "내 접수 시작일(우선 12-21 10:00 · 본접수 1-4 10:00), 마감 D-day까지 바로 알려드려요!"
)
MATE_NOTE = (
    "2026-12-29 확인 — 서울 거주 19~29세(1998~2008년생) 청년 50만 명, "
    "고성능 AI 이용권 12개월 무료(2027-02~2028-01). 본접수는 2027-01-04 10:00에 열려요. "
    "청년몽땅정보통 공고가 최종 기준이에요."
)
MATE_WORDS = [
    ("청년 AI 성장권", "서울시가 서울 거주 <b>19~29세(1998~2008년생) 청년 50만 명</b>에게 <b>고성능 AI 이용권</b>과 수준별 교육·성과 인증·기업 연계 프로젝트를 지원하는 사업이에요. 2027년도 예산 266억 원이 확정됐어요."),
    ("청년몽땅정보통", "서울시 청년정책 포털(<b>youth.seoul.go.kr</b>). 청년 AI 성장권 신청과 자격 확인, 2월 결과 확인(마이페이지)이 모두 여기서 이뤄져요."),
    ("주민등록상 거주", "실제로 사는 곳이 아니라 <b>주민등록에 적힌 주소지</b> 기준이에요. 주민등록상 서울시에 주소가 있어야 신청할 수 있어요."),
    ("사회배려청년", "<b>10종</b> — 기초생활수급자, 차상위계층, 한부모가족, 장애청년, 국가보훈대상자, 자립준비청년, 가족돌봄청년, 고립·은둔청년, 가정밖청소년, 청년부상제대군인. 50만 명을 넘으면 <b>우선선발</b>돼요."),
    ("비대면 자격검증", "신청페이지에서 <b>공공 데이터로 자격을 자동 조회</b>하는 방식. 별도 서류를 내지 않아요. 기초생활수급자·차상위계층·한부모가족·장애청년·국가보훈대상자 5종이 해당해요."),
    ("전담기관", "자립준비청년·가족돌봄청년·고립·은둔청년·가정밖청소년·청년부상제대군인 5종의 자격을 확인해 주는 기관이에요. 청년몽땅정보통에서 신청한 뒤 <b>이름·생년월일·통합회원 아이디를 전달</b>해야 해요."),
    ("우선접수", "사회배려청년 중 비대면 5종이 <b>2026-12-21 10:00부터</b> 먼저 신청하는 구간이에요. 2027-01-29 17:00에 본접수와 함께 마감해요."),
    ("본접수", "모든 청년(사회배려 포함)이 신청하는 구간. <b>2027-01-04 10:00 ~ 01-29 17:00</b>이에요. 당초 1월 18일 시작 예정이던 것을 12-24에 <b>2주 앞당겼어요</b>."),
    ("선착순", "신청 순서대로 마감까지 채워서 뽑는 방식이에요. 50만 명을 넘으면 <b>사회배려청년을 먼저 선정</b>하고, 남은 자리를 일반 청년이 신청 순서대로 받아요."),
    ("통합회원", "서울시 청년몽땅정보통에 가입한 본인 계정이에요. 신청·자격 확인·결과 확인에 쓰이고, 전담기관 5종은 신청 후 기관에 <b>통합회원 아이디</b>를 알려 줘야 해요."),
    ("고성능 AI 이용권", "상용 AI의 <b>유료 버전 기능</b>을 쓸 수 있는 전용 계정이에요. 선정되면 2027년 2월부터 2028년 1월까지 <b>12개월 무료</b>로 이용해요."),
    ("디지털 배지", "교육과 과제를 마치면 받는 <b>온라인 인증 뱃지</b>예요. 수료 인증·포트폴리오와 함께 취업·창업에 활용할 수 있어요."),
    ("부트캠프", "짧은 기간에 집중해서 배우는 <b>실무 중심 집중교육</b>이에요. 창업을 준비하는 청년은 앱·웹 시제품 구현까지 경험할 수 있어요."),
    ("회수", "이용권을 받고도 <b>15일간 계정을 활성화하지 않거나 15일 연속 접속하지 않으면</b>, 이용률이 현저히 저조하면 사전 안내 후 이용권을 거둬 가는 것이에요. 거둔 이용권은 추가 모집으로 다시 나눠 줘요."),
]


def main() -> int:
    src = (ROOT / "index.src.html").read_text(encoding="utf-8")
    css = (ROOT / "assets" / "app.css").read_text(encoding="utf-8")
    js = (ROOT / "assets" / "app.js").read_text(encoding="utf-8")
    mate = M.guide(MATE_LINE, note=MATE_NOTE, c1="#3A2FB0", c2="#C9F26B", sfx="ap") + "\n" + \
        M.words(MATE_WORDS, sfx="ap", c1="#3A2FB0", lead="어려운 용어 14개를 한 줄로 풀었습니다.")

    out = src
    out = out.replace("__SITE_URL__", SITE_URL)
    out = out.replace("__APP_CSS__", css)
    out = out.replace("__PF_MATE_CSS__", M.CSS)
    out = out.replace("__PF_MOTION__", M.MOTION_JS)
    out = out.replace("__APP_JS__", js)
    out = out.replace("<!--PF_MATE-->", '<div class="pf-mate-wrap no-print">\n' + mate + "\n</div>")
    out = out.replace("<!--PF_BRAND_MARK-->", mark(HERE, 34, suffix="hd"))
    out = out.replace("<!--PF_BRAND_MARK_FOOT-->", mark(HERE, 34, suffix="ft"))
    out = out.replace("<!--PF_FAMILY-->", family_bar())
    for ph in ("__APP_CSS__", "__APP_JS__", "<!--PF_MATE-->", "<!--PF_FAMILY-->", "<!--PF_BRAND_MARK-->",
               "<!--PF_BRAND_MARK_FOOT-->", "__PF_MATE_CSS__", "__SITE_URL__", "__PF_MOTION__"):
        if ph in out:
            raise SystemExit(f"자리표시자 남음: {ph}")
    (ROOT / "index.html").write_text(out, encoding="utf-8")

    # 파비콘은 고유 마크에서 생성(40x40).
    fav = mark(HERE, 40, suffix="fv")
    (ROOT / "assets" / "favicon.svg").write_text(fav, encoding="utf-8")

    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}sitemap.xml\n", encoding="utf-8")
    today = datetime.date.today().isoformat()
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f'  <url>\n    <loc>{SITE_URL}</loc>\n    <lastmod>{today}</lastmod>\n'
        '    <changefreq>weekly</changefreq>\n    <priority>1.0</priority>\n  </url>\n</urlset>\n',
        encoding="utf-8")
    (ROOT / ".nojekyll").write_text("", encoding="utf-8")
    (ROOT / "CNAME").write_text("aipass.pickteller.com\n", encoding="utf-8")

    manifest = (
        '{\n'
        '  "name": "AI 성장권 판정기 — 서울 청년 AI 성장권 대상·접수 시작일",\n'
        '  "short_name": "AI 성장권 판정기",\n'
        '  "description": "서울 거주 1998~2008년생(2027년 기준 19~29세) 청년이면 서울 청년 AI 성장권 대상. 우선접수 2026-12-21 10:00·본접수 2027-01-04 10:00·마감 2027-01-29 17:00을 확인합니다. 입력값은 서버로 전송되지 않습니다.",\n'
        '  "lang": "ko",\n'
        '  "dir": "ltr",\n'
        '  "start_url": "./",\n'
        '  "scope": "./",\n'
        '  "display": "standalone",\n'
        '  "display_override": ["standalone", "minimal-ui"],\n'
        '  "orientation": "portrait-primary",\n'
        '  "background_color": "#F4F4FA",\n'
        '  "theme_color": "#1A1552",\n'
        '  "categories": ["education", "utilities", "lifestyle"],\n'
        '  "icons": [\n'
        '    { "src": "assets/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any" },\n'
        '    { "src": "assets/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any" },\n'
        '    { "src": "assets/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable" },\n'
        '    { "src": "assets/favicon.svg", "sizes": "any", "type": "image/svg+xml", "purpose": "any" }\n'
        '  ]\n'
        '}\n'
    )
    (ROOT / "manifest.webmanifest").write_text(manifest, encoding="utf-8")
    print(f"index.html {len(out)/1024:.1f}KB · 패밀리 칩 {len(TOOLS)}개 · 용어 {len(MATE_WORDS)}개 · SITE_URL {SITE_URL}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
