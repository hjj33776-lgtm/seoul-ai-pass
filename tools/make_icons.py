#!/usr/bin/env python3
"""AI 성장권 판정기 아이콘(PNG)·OG 이미지 생성 — favicon.svg를 브라우저로 렌더해 PNG로 저장.

사용: python3 work/venture/seoul_ai_pass/build.py && python3 work/venture/seoul_ai_pass/tools/make_icons.py
"""
from __future__ import annotations

import os
import pathlib

os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.pw-browsers")
os.environ.setdefault("LD_LIBRARY_PATH", "/workspace/.libs/root/usr/lib/x86_64-linux-gnu")
os.environ.setdefault("TMPDIR", "/workspace/tmp/pw")
os.environ.setdefault("FONTCONFIG_FILE", "/workspace/work/venture/fonts.conf")
from playwright.sync_api import sync_playwright  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
SVG = (ASSETS / "favicon.svg").read_text(encoding="utf-8")


def page_html(body: str, w: int, h: int, bg: str = "transparent") -> str:
    return f"""<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<style>
  html,body{{margin:0;padding:0;background:{bg};}}
  .box{{width:{w}px;height:{h}px;display:grid;place-items:center;overflow:hidden}}
  .box svg{{width:100%;height:100%;display:block}}
  body{{font-family:"Pretendard Variable",Pretendard,sans-serif;-webkit-font-smoothing:antialiased}}
</style></head><body>{body}</body></html>"""


def main() -> int:
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--force-color-profile=srgb"])
        pg = b.new_page(viewport={"width": 1200, "height": 900}, device_scale_factor=1)

        for size in (192, 512):
            pg.set_viewport_size({"width": size, "height": size})
            pg.set_content(page_html(f'<div class="box" style="width:{size}px;height:{size}px">{SVG}</div>', size, size))
            pg.wait_for_timeout(120)
            pg.screenshot(path=str(ASSETS / f"icon-{size}.png"), omit_background=True,
                          clip={"x": 0, "y": 0, "width": size, "height": size})
            print(f"icon-{size}.png")

        size = 512
        pg.set_viewport_size({"width": size, "height": size})
        inner = int(size * 0.78)
        pg.set_content(page_html(
            f'<div class="box" style="width:{size}px;height:{size}px;background:linear-gradient(150deg,#2B2490,#0A0824)">'
            f'<div style="width:{inner}px;height:{inner}px">{SVG}</div></div>', size, size, "#1A1552"))
        pg.wait_for_timeout(120)
        pg.screenshot(path=str(ASSETS / "icon-maskable-512.png"), clip={"x": 0, "y": 0, "width": size, "height": size})
        print("icon-maskable-512.png")

        size = 180
        pg.set_viewport_size({"width": size, "height": size})
        inner = int(size * 0.92)
        pg.set_content(page_html(
            f'<div class="box" style="width:{size}px;height:{size}px;background:#1A1552">'
            f'<div style="width:{inner}px;height:{inner}px">{SVG}</div></div>', size, size, "#1A1552"))
        pg.wait_for_timeout(120)
        pg.screenshot(path=str(ASSETS / "apple-touch-icon.png"), clip={"x": 0, "y": 0, "width": size, "height": size})
        print("apple-touch-icon.png")

        og = f"""<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<style>
html,body{{margin:0;width:1200px;height:630px;overflow:hidden;background:#0A0824;
  font-family:"Pretendard Variable",Pretendard,sans-serif;-webkit-font-smoothing:antialiased}}
.wrap{{position:relative;width:1200px;height:630px;padding:56px 66px;box-sizing:border-box;color:#E2E0F5;
  background:
    radial-gradient(85% 120% at 100% 0%,rgba(201,242,107,.26),transparent 55%),
    radial-gradient(70% 100% at 0% 100%,rgba(159,216,255,.12),transparent 60%),
    linear-gradient(151deg,#2B2490,#1A1552 56%,#0A0824);overflow:hidden}}
.line{{position:absolute;left:0;right:0;top:0;height:2px;background:linear-gradient(90deg,transparent,#C9F26B,#FFFFFF,transparent)}}
.brand{{display:flex;align-items:center;gap:15px;position:relative}}
.brand svg{{width:68px;height:68px}}
.brand b{{display:block;font-size:30px;font-weight:820;letter-spacing:-.03em;line-height:1.1;color:#fff}}
.brand i{{display:block;font-style:normal;font-size:12px;letter-spacing:.2em;color:#D9FF9C;font-weight:720;margin-top:5px}}
.pre{{position:absolute;right:66px;top:66px;display:inline-flex;align-items:center;gap:8px;padding:10px 18px;border-radius:999px;background:#C9F26B;color:#22310A;font-size:16px;font-weight:820}}
h1{{position:relative;margin:30px 0 0;font-size:58px;line-height:1.12;letter-spacing:-.05em;font-weight:840;color:#fff}}
h1 em{{font-style:normal;color:#D4FF8E;text-shadow:0 0 34px rgba(201,242,107,.28)}}
p{{position:relative;margin:16px 0 0;font-size:19px;color:#C3C0E4;letter-spacing:-.025em;line-height:1.52;max-width:560px}}
.chips{{position:absolute;left:66px;bottom:54px;display:flex;gap:10px}}
.chip{{font-size:15px;font-weight:700;color:#E2E0F5;background:rgba(255,255,255,.075);
  border:1px solid rgba(255,255,255,.16);border-radius:999px;padding:9px 16px;letter-spacing:-.01em}}
.panel{{position:absolute;right:64px;top:154px;width:374px;border-radius:25px;padding:24px 24px 22px;
  background:rgba(30,24,96,.82);border:1px solid rgba(201,242,107,.38);box-shadow:0 30px 60px -30px rgba(0,0,0,.7)}}
.panel .ph{{display:flex;justify-content:space-between;align-items:baseline;color:#C3C0E4;font-size:14px;font-weight:680}}
.panel .ph b{{font-size:22px;color:#C9F26B;font-weight:800;letter-spacing:-.03em}}
.row{{display:grid;grid-template-columns:92px 1fr 90px;gap:10px;align-items:center;margin-top:17px}}
.row span{{font-size:13.5px;color:#E2E0F5;font-weight:660}}
.row i{{height:14px;border-radius:99px;background:rgba(255,255,255,.09);display:block;position:relative;overflow:hidden}}
.row i:after{{content:"";position:absolute;left:0;top:0;bottom:0;border-radius:99px;width:var(--w)}}
.row.r1 i:after{{background:linear-gradient(90deg,#D9FF9C,#C9F26B)}}
.row.r2 i:after{{background:linear-gradient(90deg,#9FD8FF,#4CA8E8)}}
.row.r3 i:after{{background:linear-gradient(90deg,#C9F26B,#8FBF2A)}}
.row em{{font-style:normal;text-align:right;font-size:12.6px;font-weight:760;color:#fff;white-space:nowrap}}
.total{{margin-top:20px;padding-top:15px;border-top:1px solid rgba(255,255,255,.12);display:flex;justify-content:space-between;align-items:baseline}}
.total span{{font-size:13.5px;color:#C3C0E4;font-weight:660}}
.total b{{font-size:28px;color:#C9F26B;font-weight:830;letter-spacing:-.03em}}
.foot{{position:absolute;right:64px;bottom:36px;font-size:12.5px;color:#8E8AC2;font-weight:600}}
</style></head><body><div class="wrap">
<div class="line"></div>
<div class="brand">{SVG}<span><b>AI 성장권 판정기</b><i>AI GROWTH PASS</i></span></div>
<div class="pre">확인일 2026-12-29 · 서울시 공고 기준</div>
<h1>서울 1998~2008년생,<br><em>1월 4일 10시에<br>문이 열립니다</em></h1>
<p>서울 거주 19~29세 50만 명 · 고성능 AI 12개월 무료<br>2클릭이면 대상 여부와 내 접수 시작일까지</p>
<div class="chips"><span class="chip">우선접수 12.21~</span><span class="chip">본접수 1.4 10:00</span><span class="chip">마감 1.29 17:00</span></div>
<div class="panel">
  <div class="ph"><span>내 접수 구간</span><b>본접수</b></div>
  <div class="row r1"><span>출생연도</span><i style="--w:100%"></i><em>1998–2008</em></div>
  <div class="row r2"><span>서울 거주</span><i style="--w:100%"></i><em>예</em></div>
  <div class="row r3"><span>접수 시작</span><i style="--w:74%"></i><em>1.4 10:00</em></div>
  <div class="total"><span>50만 명 · 선착순</span><b>2027-01-29 마감</b></div>
</div>
<div class="foot">청년몽땅정보통 사업 안내 기준 · 2026-12-29 확인 · 참고용</div>
</div></body></html>"""
        pg.set_viewport_size({"width": 1200, "height": 630})
        pg.set_content(og)
        pg.wait_for_timeout(900)
        pg.screenshot(path=str(ASSETS / "og.png"), clip={"x": 0, "y": 0, "width": 1200, "height": 630})
        print("og.png")
        b.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
