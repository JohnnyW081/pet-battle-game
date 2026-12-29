# -*- coding: utf-8 -*-
"""VIS11 视觉检查：顶栏 3x 放大截图 + 右边距标注"""
from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8099/index.html'
GEO = {'latitude': 39.9042, 'longitude': 116.4074}
OUT = 'D:/Agent/pet-battle-game/art/'

with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--no-proxy-server'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, geolocation=GEO,
                        permissions=['geolocation'], locale='zh-CN', device_scale_factor=3)
    page = ctx.new_page()
    page.goto(URL, wait_until='load')
    page.wait_for_function('() => window.__mapPoc && window.__mapPoc.map()')
    page.wait_for_timeout(1200)
    page.screenshot(path=OUT + 'vis11-ui-top-3x.png', clip={'x': 0, 'y': 0, 'width': 390, 'height': 60})
    print('-> art/vis11-ui-top-3x.png')
    b.close()