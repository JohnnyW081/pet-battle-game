# -*- coding: utf-8 -*-
"""VIS11 探针：量顶栏布局（右对齐？换行？）+ 按钮/方框粗细
用法：python art/_ref/vis11_probe.py [url]
"""
import json
import sys
from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8099/index.html'
GEO = {'latitude': 39.9042, 'longitude': 116.4074}

JS = r'''() => {
  const R = e => { const q = e.getBoundingClientRect(); return { l: Math.round(q.left), r: Math.round(q.right), t: Math.round(q.top), b: Math.round(q.bottom), w: Math.round(q.width), h: Math.round(q.height) }; };
  const top = document.querySelector('.hud-top');
  const actions = document.querySelector('.hud-actions');
  const pills = [...document.querySelectorAll('.hud-top .hud-pill')];
  const btns = [...document.querySelectorAll('.hud-actions .btn')];
  const cs = e => { const c = getComputedStyle(e); return { bw: c.borderTopWidth, bc: c.borderTopColor, bs: c.boxShadow, pad: c.padding }; };
  return {
    innerW: window.innerWidth,
    top: R(top), topH: Math.round(top.getBoundingClientRect().height),
    actions: R(actions),
    actionsCS: { ml: getComputedStyle(actions).marginLeft, jc: getComputedStyle(actions).justifyContent,
                 ovx: getComputedStyle(actions).overflowX, wrap: getComputedStyle(actions).flexWrap },
    pills: pills.map(p => ({ id: p.id, ...R(p), cs: cs(p) })),
    btns: btns.map(b => ({ id: b.id, ...R(b), cs: cs(b) })),
    rows: [...new Set([...pills, ...btns].map(e => Math.round(e.getBoundingClientRect().top)))].sort((a,b)=>a-b)
  };
}'''


def main():
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='chrome', headless=True, args=['--no-proxy-server'])
        ctx = b.new_context(viewport={'width': 390, 'height': 844}, geolocation=GEO,
                            permissions=['geolocation'], locale='zh-CN')
        page = ctx.new_page()
        page.goto(URL, wait_until='load')
        page.wait_for_function('() => window.__mapPoc && window.__mapPoc.map()')
        page.wait_for_timeout(1500)
        r = page.evaluate(JS)
        print(json.dumps(r, ensure_ascii=False, indent=1))
        b.close()


if __name__ == '__main__':
    main()