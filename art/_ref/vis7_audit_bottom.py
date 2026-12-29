# -*- coding: utf-8 -*-
"""VIS7 底部抽屉 .hud-bottom 中文字号审计（只读，不改产品）
用法：python art/_ref/vis7_audit_bottom.py
"""
import re
from collections import Counter
from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8099/index.html'
GEO = {'latitude': 39.9042, 'longitude': 116.4074}
OUT = 'D:/Agent/pet-battle-game/art/vis7-ui-audit.txt'

JS = r'''() => {
  const root = document.querySelector('.hud-bottom');
  const rows = [];
  const walk = (node) => {
    node.querySelectorAll('*').forEach(e => {
      const cs = getComputedStyle(e);
      if (cs.display === 'none' || cs.visibility === 'hidden') return;
      const r = e.getBoundingClientRect();
      if (r.width === 0 || r.height === 0) return;
      let txt = '';
      e.childNodes.forEach(n => { if (n.nodeType === 3) txt += n.textContent; });
      txt = txt.trim();
      if (!txt) return;
      const id = e.id ? '#' + e.id : '';
      const cls = e.className && typeof e.className === 'string'
        ? '.' + e.className.trim().split(/\s+/).slice(0, 2).join('.') : '';
      rows.push({ sel: e.tagName.toLowerCase() + id + cls, fs: cs.fontSize, txt: txt.slice(0, 24),
                  cjk: /[\u4e00-\u9fff]/.test(txt), num: /[0-9A-Za-z]/.test(txt) });
    });
  };
  walk(root);
  return { rows: rows, h: Math.round(root.getBoundingClientRect().height) };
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

        data = page.evaluate(JS)
        rows = data['rows']
        lines = []
        lines.append('== .hud-bottom 内所有可见文本节点 ==')
        for r in rows:
            tag = []
            if r['cjk']:
                tag.append('CJK')
            if r['num']:
                tag.append('NUM')
            lines.append('  %-8s %-34s %-28s %s' % (r['fs'], r['sel'], '/'.join(tag), r['txt']))
        lines.append('')
        cjk = [r for r in rows if r['cjk']]
        lines.append('== 中文元素字号分布（.hud-bottom）==')
        for fs, n in Counter(r['fs'] for r in cjk).most_common():
            lines.append('  %-8s %d 处' % (fs, n))
        lines.append('')
        bad = [r for r in cjk if r['fs'] != '12px']
        lines.append('== 非 12px 的中文元素 ==')
        if bad:
            for r in bad:
                lines.append('  %-8s %-34s %s' % (r['fs'], r['sel'], r['txt']))
        else:
            lines.append('  （无）')
        numel = [r for r in rows if r['num'] and not r['cjk']]
        lines.append('')
        lines.append('== 纯数字/英文元素字号分布 ==')
        for fs, n in Counter(r['fs'] for r in numel).most_common():
            lines.append('  %-8s %d 处' % (fs, n))
        lines.append('')
        lines.append('.hud-bottom 高度: %spx' % data['h'])
        txt = '\n'.join(lines)
        open(OUT, 'w', encoding='utf-8').write(txt)
        print(txt)
        b.close()


if __name__ == '__main__':
    main()