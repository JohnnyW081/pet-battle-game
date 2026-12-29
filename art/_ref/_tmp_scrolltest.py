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
    # inject an off-screen button + a probe
    r = page.evaluate('''() => {
      const d = document.createElement('div');
      d.id = '_offprobe'; d.style.cssText = 'position:absolute;left:-99999px;top:0;width:200px;height:40px;';
      d.innerHTML = '<button id="_offbtn" onclick="window._clicked=true">x</button>';
      document.body.appendChild(d);
      const before = document.documentElement.scrollWidth;
      return { before: before };
    }''')
    print('before click scrollWidth:', r['before'])
    try:
        page.click('#_offbtn', timeout=5000)
        print('clicked OK')
    except Exception as e:
        print('click failed:', str(e)[:120])
    after = page.evaluate('''() => ({ sw: document.documentElement.scrollWidth,
      bodyW: document.body.getBoundingClientRect().width,
      clicked: window._clicked || false })''')
    print('after click:', after)
    b.close()