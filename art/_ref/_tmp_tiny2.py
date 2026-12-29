import json
from playwright.sync_api import sync_playwright
URL = 'http://127.0.0.1:8099/index.html'
GEO = {'latitude': 39.9042, 'longitude': 116.4074}
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--no-proxy-server'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, geolocation=GEO,
                        permissions=['geolocation'], locale='zh-CN')
    page = ctx.new_page()
    page.goto(URL, wait_until='load')
    page.wait_for_function('() => window.__mapPoc && window.__mapPoc.map()')
    page.wait_for_timeout(1200)
    r = page.evaluate('''() => {
      const d = document.createElement('div');
      d.style.cssText = 'position:absolute;right:10px;top:2px;width:1px;height:1px;overflow:hidden;z-index:1001;';
      d.innerHTML = '<button id="_b1" style="width:1px;height:1px;padding:0;margin:0;border:0;background:transparent;font-size:0;line-height:0;">x</button>';
      document.querySelector('.hud-top').appendChild(d);
      const b = document.getElementById('_b1');
      const rr = b.getBoundingClientRect();
      return { w: rr.width, h: rr.height, left: Math.round(rr.left), top: Math.round(rr.top) };
    }''')
    print('box:', r)
    try:
        page.click('#_b1', timeout=5000)
        print('clicked OK')
    except Exception as e:
        print('click failed:', str(e)[:90])
    after = page.evaluate('''() => ({ sw: document.documentElement.scrollWidth,
      btns: [...document.querySelectorAll('.hud-top .btn')].map(b=>b.getBoundingClientRect().width) })''')
    print('after:', after)
    b.close()