import sys
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
url='http://127.0.0.1:8099/index.html'
with sync_playwright() as pw:
    b = pw.chromium.launch(
        executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',
        args=['--no-proxy-server'])
    pg=b.new_page()
    errs=[]
    pg.on('pageerror', lambda e: errs.append(str(e)+' || STACK: '+(e.stack or '').split('\n')[1:8]))
    pg.goto(url)
    pg.wait_for_timeout(2500)
    pg.evaluate('''() => {
      const P = window.__mapPoc;
      P.state.balls = { normal: 8, great: 2 };
      P.state.dex = {}; P.state.pets = [{ uid: 'ptestp1', sid: 'fire', level: 3, exp: 0 }];
      P.state.active = 'ptestp1';
      P.cellCooldown.clear();
      P.map().setView(P.me(), 17, {animate:false});
      P.refreshPets();
    }''')
    pg.wait_for_timeout(1200)

    pg.evaluate('''() => {}''')
    pg.evaluate('''async () => {
      const P = window.__mapPoc;
      P.state.pets = [{ uid: 'ptestp1', sid: 'fire', level: 3 }];   // 故意缺 exp（模拟旧存档）
      P.state.active = 'ptestp1';
      localStorage.removeItem(P.CONFIG.STORAGE_KEY);
      P.cellCooldown.clear();
      P.map().setView(P.me(), 17, {animate:false});
      P.refreshPets();
    }''')
    pg.wait_for_timeout(1200)
    pg.evaluate('''async () => {
      const P = window.__mapPoc;
      if (!P.encounter()) return;
      const e = P.encounter();
      e.wild.hp = 1;
      P.attackWild();
      await new Promise(r => setTimeout(r, 3500));
    }''')
    pg.wait_for_timeout(3000)
    print('pageerrors:', errs)
    b.close()