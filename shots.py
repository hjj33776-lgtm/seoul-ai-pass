#!/usr/bin/env python3
"""AI 성장권 판정기 — 눈 검수용 화면 캡처(로컬). 사용: python3 work/venture/seoul_ai_pass/shots.py [--live URL]"""
from __future__ import annotations

import functools
import http.server
import os
import pathlib
import socketserver
import sys
import threading

os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.pw-browsers")
os.environ.setdefault("LD_LIBRARY_PATH", "/workspace/.libs/root/usr/lib/x86_64-linux-gnu")
os.environ.setdefault("TMPDIR", "/workspace/tmp/pw")
os.environ["FONTCONFIG_FILE"] = "/workspace/work/venture/fonts.conf"
from playwright.sync_api import sync_playwright  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent
SHOTS = ROOT / "screenshots"
PORT = 8988
LIVE = "https://hjj33776-lgtm.github.io/seoul-ai-pass/"


def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    handler = functools.partial(Q, directory=str(ROOT))
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def main() -> int:
    live = "--live" in sys.argv
    base = LIVE
    if live:
        idx = sys.argv.index("--live")
        if len(sys.argv) > idx + 1 and sys.argv[idx + 1].startswith("http"):
            base = sys.argv[idx + 1]
    else:
        serve()
        base = f"http://127.0.0.1:{PORT}/index.html"
    SHOTS.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--force-color-profile=srgb"])
        # PC 1440
        c = b.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1, locale="ko-KR")
        q = c.new_page()
        q.goto(base, wait_until="load"); q.wait_for_timeout(900)
        tag = "live" if live else "local"
        for sel, name in (("#scan", "scan"), ("#gate", "gate"), ("#benefit", "benefit"),
                          ("#priority", "priority"), ("#prepare", "prepare"), ("#faq", "faq"),
                          ("#sources", "sources")):
            q.evaluate("(s) => document.querySelector(s).scrollIntoView({block:'start',behavior:'instant'})", sel)
            q.wait_for_timeout(350)
            q.screenshot(path=str(SHOTS / f"shot_1440_{name}.png"))
        q.evaluate("document.querySelector('#result').scrollIntoView({block:'start',behavior:'instant'})")
        q.wait_for_timeout(300)
        q.screenshot(path=str(SHOTS / "shot_1440_result.png"))
        c.close()

        # 모바일 390
        c = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=1, locale="ko-KR",
                          is_mobile=True, has_touch=True)
        q = c.new_page()
        q.goto(base, wait_until="load"); q.wait_for_timeout(900)
        q.evaluate("document.querySelector('#scan').scrollIntoView({block:'start',behavior:'instant'})"); q.wait_for_timeout(300)
        q.screenshot(path=str(SHOTS / "shot_390_scan.png"))
        q.evaluate("document.querySelector('#form .step:nth-child(2)').scrollIntoView({block:'start',behavior:'instant'})"); q.wait_for_timeout(300)
        q.screenshot(path=str(SHOTS / "shot_390_form2.png"))
        q.evaluate("document.querySelector('#result').scrollIntoView({block:'start',behavior:'instant'})"); q.wait_for_timeout(300)
        q.screenshot(path=str(SHOTS / "shot_390_result.png"))
        q.evaluate("document.querySelector('#more-box').scrollIntoView({block:'start',behavior:'instant'})"); q.wait_for_timeout(300)
        q.screenshot(path=str(SHOTS / "shot_390_more_closed.png"))
        q.click("#more-box > summary"); q.wait_for_timeout(200)
        q.click('label.pill:has(input[name="btype"][value="basic"])'); q.wait_for_timeout(250)
        q.evaluate("document.querySelector('#more-box').scrollIntoView({block:'start',behavior:'instant'})"); q.wait_for_timeout(250)
        q.screenshot(path=str(SHOTS / "shot_390_more_open.png"))
        q.evaluate("document.querySelector('#result').scrollIntoView({block:'start',behavior:'instant'})"); q.wait_for_timeout(250)
        q.screenshot(path=str(SHOTS / "shot_390_result_priority.png"))
        q.evaluate("document.querySelector('#priority').scrollIntoView({block:'start',behavior:'instant'})"); q.wait_for_timeout(250)
        q.screenshot(path=str(SHOTS / "shot_390_priority.png"))
        q.evaluate("document.querySelector('#prepare').scrollIntoView({block:'start',behavior:'instant'})"); q.wait_for_timeout(250)
        q.screenshot(path=str(SHOTS / "shot_390_prepare.png"))
        c.close()
        b.close()
    print(f"shots {tag} done → {SHOTS}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
