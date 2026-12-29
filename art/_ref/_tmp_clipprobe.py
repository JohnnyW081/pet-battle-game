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
      d.id = '_clipprobe';
      d.style.cssText = 'position:absolute;left:0;top:0;width:200px;height:40px;clip-path:inset(100%);z-index:5000;';
      d.innerHTML = '<button id="_clipbtn" onclick="window._clicked=true">x</button>';
      document.body.appendChild(d);
      return { sw: document.documentElement.scrollWidth };
    }''')
    print('before:', r)
    try:
        page.click('#_clipbtn', timeout=5000)
        print('clicked OK')
    except Exception as e:
        print('click failed:', str(e)[:100])
    after = page.evaluate('''() => ({ sw: document.documentElement.scrollWidth, clicked: window._clicked || false })''')
    print('after:', after)
    b.close()