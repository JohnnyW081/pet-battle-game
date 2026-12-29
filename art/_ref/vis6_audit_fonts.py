# -*- coding: utf-8 -*-
"""VIS6 中文字号审计：遍历页面上含中文的可见元素，统计 computed font-size 分布
用法：python art/_ref/vis6_audit_fonts.py
"""
import json
import re
from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8099/index.html'
GEO = {'latitude': 39.9042, 'longitude': 116.4074}
OUT = 'D:/Agent/pet-battle-game/art/vis6-ui-fonts.txt'
CJK = re.compile(r'[\u4e00-\u9fff]')

JS = r'''() => {
  const out = [];
  const walk = (root, path) => {
    const els = root.querySelectorAll('*');
    els.forEach(e => {
      const cs = getComputedStyle(e);
      if (cs.display === 'none' || cs.visibility === 'hidden') return;
      const r = e.getBoundingClientRect();
      if (r.width === 0 || r.height === 0) return;
      // 直接文本节点
      let txt = '';
      e.childNodes.forEach(n => { if (n.nodeType === 3) txt += n.textContent; });
      txt = txt.trim();
      if (!txt || !/[\u4e00-\u9fff]/.test(txt)) return;
      const id = e.id ? '#' + e.id : '';
      const cls = e.className && typeof e.className === 'string'
        ? '.' + e.className.trim().split(/\s+/).slice(0, 2).join('.') : '';
      out.push({ sel: e.tagName.toLowerCase() + id + cls, fs: cs.fontSize, txt: txt.slice(0, 18) });
    });
  };
  walk(document, '');
  return out;
}'''


def main():
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='chrome', headless=True, args=['--no-proxy-server'])
        ctx = b.new_context(viewport={'width': 390, 'height': 844}, geolocation=GEO,
                            permissions=['geolocation'], locale='zh-CN')
        page = ctx.new_page()
        page.goto(URL, wait_until='load')
        page.wait_for_function('() => window.__mapPoc && window.__mapPoc.map()')
        page.wait_for_timeout(1200)
        page.evaluate('''() => {
          const P = window.__mapPoc;
          if (!P.state.pets.length) { const p = P.newPet('fire', 5); P.state.pets.push(p); P.state.active = p.uid; }
          P.state.pets.forEach(p => { p.hp = P.statsFor(p).hp; });
          P.cellCooldown.clear(); P.map().setView(P.me(), 17, {animate:false}); P.refreshPets();
        }''')
        page.wait_for_timeout(1000)

        rows = page.evaluate(JS)

        # 打开几个面板再采一遍（宠物/图鉴/菜单/商店/遭遇/对战）
        for opener in ["document.getElementById('btnMenu').click()",
                       "document.getElementById('menuPets').click()",
                       "document.getElementById('menuDex').click()",
                       "document.getElementById('menuRole').click()",
                       "document.getElementById('btnShop').click()"]:
            try:
                page.evaluate('() => { ' + opener + ' }')
                page.wait_for_timeout(250)
                rows += page.evaluate(JS)
            except Exception:
                pass
            page.evaluate('''() => { document.querySelectorAll('.modal.open').forEach(m => m.classList.remove('open')); }''')

        from collections import Counter
        dist = Counter(r['fs'] for r in rows)
        lines = []
        lines.append('== 中文字号分布（computed font-size）==')
        for fs, n in sorted(dist.items(), key=lambda x: -x[1]):
            lines.append('  %-6s %4d 处' % (fs, n))
        lines.append('')
        lines.append('== 非 12px 的中文元素 ==')
        for r in rows:
            if r['fs'] != '12px':
                lines.append('  %-8s %-28s %s' % (r['fs'], r['sel'], r['txt']))
        lines.append('')
        lines.append('== 12px 中文元素（去重前 40 条）==')
        seen = set()
        for r in rows:
            if r['fs'] == '12px' and r['sel'] not in seen:
                seen.add(r['sel'])
                lines.append('  %-28s %s' % (r['sel'], r['txt']))
                if len(seen) >= 40:
                    break
        txt = '\n'.join(lines)
        open(OUT, 'w', encoding='utf-8').write(txt)
        print(txt)
        b.close()


if __name__ == '__main__':
    main()