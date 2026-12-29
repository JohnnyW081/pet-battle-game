# -*- coding: utf-8 -*-
"""VIS11 探针：多宽度量顶栏右对齐情况"""
import json
from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8099/index.html'
GEO = {'latitude': 39.9042, 'longitude': 116.4074}
JS = r'''() => {
  const R = e => { const q = e.getBoundingClientRect(); return [Math.round(q.left), Math.round(q.right), Math.round(q.top)]; };
  const top = document.querySelector('.hud-top');
  const actions = document.querySelector('.hud-actions');
  const btns = [...document.querySelectorAll('.hud-actions .btn')];
  return {
    vw: window.innerWidth, topH: Math.round(top.getBoundingClientRect().height),
    actions: R(actions),
    scrollW: actions.scrollWidth, clientW: actions.clientWidth,
    btnsRight: btns.map(b => Math.round(b.getBoundingClientRect().right)),
    rows: [...new Set([...document.querySelectorAll('.hud-top .hud-pill'), ...btns]
        .map(e => Math.round(e.getBoundingClientRect().top)))].sort((a,b)=>a-b)
  };
}'''

with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--no-proxy-server'])
    for w in (320, 360, 375, 390, 414, 430, 480, 768):
        ctx = b.new_context(viewport={'width': w, 'height': 844}, geolocation=GEO,
                            permissions=['geolocation'], locale='zh-CN')
        page = ctx.new_page()
        page.goto(URL, wait_until='load')
        page.wait_for_function('() => window.__mapPoc && window.__mapPoc.map()')
        page.wait_for_timeout(900)
        r = page.evaluate(JS)
        print(w, json.dumps(r, ensure_ascii=False))
        ctx.close()
    b.close()