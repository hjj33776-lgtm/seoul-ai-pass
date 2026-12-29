# AI 성장권 판정기 (AI GROWTH PASS)

서울 청년 AI 성장권 — 대상 여부와 내 접수 시작일 판정기.
**확인일 2026-12-29 · 청년몽땅정보통 사업 안내·서울시 발표 기준** — 참고용 정보 도구입니다.

- 배포 주소: https://aipass.pickteller.com/ (CNAME `aipass.pickteller.com` → 카페24 별칭 CNAME → GitHub Pages, Enforce HTTPS)
- 구 주소 https://hjj33776-lgtm.github.io/seoul-ai-pass/ → 301 → https://aipass.pickteller.com/
- 저장소: `hjj33776-lgtm/seoul-ai-pass`
- 패밀리 바 24칩(23개 도구 + 허브) — 모든 딸깍공방 도구 저장소와 같은 순서, 이 사이트 칩(23번째)이 `is-here`.
- 허브 `pickteller.com` 23번째 카드(`AI성장권판정기`, 주거·생활, NEW)로 편입.
- Google Search Console 속성 `https://aipass.pickteller.com/` · HTML 파일 소유권 확인 · `sitemap.xml` 제출 성공(발견 1) · 색인 생성 요청 접수.

## 핵심 기준 (확인일 2026-12-29 11:00 KST)

| 항목 | 내용 |
|---|---|
| 사업 | 서울 청년 AI 성장권 지원사업 — 2027년 예산 266억 원, 모집 50만 명 |
| 대상 | 주민등록상 서울시 거주 19~29세 (2027년 기준, 1998~2008년생) — 소득·재산 기준 없음 |
| 우선접수(사회배려 비대면 5종) | 2026-12-21 10:00 ~ 2027-01-29 17:00 · 기초생활수급자·차상위계층·한부모가족·장애청년·국가보훈대상자 · 비대면 자격검증(별도 서류 없음) |
| 본접수 | 2027-01-04 10:00 ~ 2027-01-29 17:00 · 모든 청년(사회배려 포함) — 당초 1-18에서 12-24 **2주 앞당김** |
| 전담기관 5종 | 자립준비청년·가족돌봄청년·고립·은둔청년·가정밖청소년·청년부상제대군인 — 본접수 후 해당 전담기관에 이름·생년월일·통합회원 아이디 전달 → 자격확인 → 우선 배정 |
| 접수 불가 시간 | 2026-12-31 23:00~23:59 · 2027-01-04 09:00~09:59 |
| 선발 | 50만 명 초과 시 사회배려청년 우선 선정, 나머지 선착순 |
| 결과·이용 | 2027년 2월 청년몽땅정보통 마이페이지 · 이용 2027-02~2028-01 (12개월) |
| 회수 | 배정 후 15일간 미활성화 · 15일 연속 미접속 · 이용률 현저히 저조 → 사전 안내 후 회수·재배정 |
| 혜택 | 고성능 AI 이용권(상용 AI 유료 버전 전용 계정 12개월) · 수준별 교육 · 수료 인증·디지털 배지·포트폴리오 · 창업(부트캠프·시제품) · 기업 연계 프로젝트 · 분기별 의무 윤리교육 · 개인정보 모델 학습 차단 |
| 전담기관 5곳 | 서울자립지원전담기관 02-2226-1524 · 서울시 청년미래센터 02-497-5110 · 서울청년기지개센터 02-6953-2520 · 서울시립청소년자립지원관 02-6959-5012 · 청년부상제대군인 상담센터 02-6354-2030~1 |

## 구성

- `index.src.html` — 원본 HTML(본문·FAQ 12·출처 7행·인라인 히어로 SVG)
- `assets/app.css` — 딥 인디고·라임·스카이 디자인, 반응형(320~1440), 강제 다크 방어(`color-scheme: light`), 인쇄
- `assets/app.js` — 판정 엔진(`AiPass.calc(state, now)`), 결과 렌더, 접수 구간 비교, 사회배려 10종 표, 체크리스트(localStorage), 공유 텍스트
- `build.py` — 공방 공통 안내 레이어(`pf_mate`)·브랜드 마크(`brand_marks` aipass)·robots·sitemap·manifest 생성
- `tools/make_icons.py` — 파비콘 SVG에서 PNG 아이콘·OG 이미지 생성
- `verify.py` — 자체 검수(로컬/`--live`)
- `shots.py` — 눈 검수용 화면 캡처

## 빌드·검수

```bash
python3 work/venture/seoul_ai_pass/build.py
python3 work/venture/seoul_ai_pass/tools/make_icons.py
python3 work/venture/seoul_ai_pass/verify.py            # LOCAL — PASS 296 / FAIL 0
python3 work/venture/seoul_ai_pass/verify.py --live     # LIVE — PASS 312 / FAIL 0
python3 work/venture/seoul_ai_pass/shots.py             # 눈 검수 캡처
```

`verify.py` 검사 범위:
- 정적: 자리표시자, SEO/JSON-LD(WebApplication·FAQPage·Breadcrumb), 필수 문구·고지 80+, 공식 출처 링크 7, 구조(라디오 12·2·11, details 14+), 색 대비 11쌍, manifest·robots·sitemap·아이콘, CNAME aipass.pickteller.com, 패밀리 바 24칩·is-here 1·허브 칩
- 엔진: `calc` 8(출생연도) × 2(서울) × 11(유형) × 16(시각) = **2,816건** 전수 대조(독립 파이썬 참조 모델), 대표값 8건, 경계(1997·1998·2008·2009, 12-31 23:00/23:59, 1-1 00:00, 1-4 09:00/09:59/10:00, 1-29 16:59/17:00, 2월)
- 화면: 기본(2002·서울·일반 → D-6·본접수 개시 전·D-31), 직접 입력 1997/2009/빈값, 서울 아님, 사회배려 비대면(우선접수)·전담기관(본접수+우선 배정), 시간 스텁(접수 불가·본접수 중·마감), 초기화, 공유 텍스트, 체크리스트 저장·복원, A4 PDF
- 폭: 320/360/390/412/768/1280/1440 — 가로 스크롤 0, 넘침 0, 칩·버튼·선택지·패밀리 칩 말줄임 0, 콘솔 오류 0
- 다크모드 390: `prefers-color-scheme: dark`에서도 라이트 테마 유지
- 라이브: HTTPS 200, canonical·robots·sitemap·manifest·아이콘/OG

## 갱신 트리거

서울시가 일정·대상을 다시 바꾸면(12-24처럼) `assets/app.js`의 `D.PRIORITY_START`·`D.MAIN_START`·`D.CLOSE_AT`·`D.BLOCKS`·`D.TYPES`, `index.src.html`의 문구·타임라인·출처를 고치고 `build.py → verify.py → --live`.

## 공식 출처 (확인일 2026-12-29)

- 청년몽땅정보통 「청년 AI 성장권 지원」: https://youth.seoul.go.kr/youthConts.do?key=2608240001&sc_pbancSeCd=033
- 서울시 「내 손안에 서울」(2026-12-18 발행·12-24 수정): https://mediahub.seoul.go.kr/archives/2020396
- 스마트서울뷰(2026-12-23): https://scpm.seoul.go.kr/seoul-policy/evt0336
- 서울특별시 뉴스(2026-12-17): https://www.seoul.go.kr/news/news_report.do?nttNo=472380
- 전자신문(2026-12-24): https://www.etnews.com/20261224000185 · 연합뉴스: https://www.yna.co.kr/view/AKR20261224083100004
- 청년몽땅정보통 공지(2026-12-22): https://youth.seoul.go.kr/bbs/view.do?key=2303300002&pstSn=2612220003
- 서울청년정책네트워크 공지(2026-12-17): https://youth.seoul.go.kr/network/bbs/view.do?key=2310100091&pstSn=2612170004
