# 进化玩法验收（art/VIS9-BRIEF-LEAD.md）
# 用法：先 python -m http.server 8099 --bind 127.0.0.1，然后 python art/_ref/verify_vis9_evolve.py
# 输出：逐项 PASS/FAIL + 摘要；报告写 art/_ref/vis9-evolve-report.json；截图 art/vis9-evolve-*.png
import json
import sys
from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8099/index.html'
GEO = {'latitude': 39.9042, 'longitude': 116.4074}
STORE = 'pixel_pet_state_v3'

report = {'url': URL, 'checks': {}, 'console': [], 'pageErrors': []}
failures = []


def check(name, ok, detail=None):
    report['checks'][name] = {'ok': bool(ok), 'detail': detail}
    if not ok:
        failures.append(name)
    line = ('[PASS] ' if ok else '[FAIL] ') + name + ('  -> ' + str(detail) if detail is not None else '')
    try:
        print(line)
    except UnicodeEncodeError:
        print(line.encode('gbk', 'replace').decode('gbk'))


def new_page(pw):
    browser = pw.chromium.launch(channel='chrome', headless=True,
                                 args=['--no-proxy-server', '--force-device-scale-factor=1'])
    ctx = browser.new_context(viewport={'width': 390, 'height': 844},
                              geolocation=GEO, permissions=['geolocation'], locale='zh-CN')
    page = ctx.new_page()
    page.on('console', lambda m: report['console'].append('[%s] %s' % (m.type, m.text)))
    page.on('pageerror', lambda e: report['pageErrors'].append(str(e)))
    return browser, ctx, page


def boot(page, clear=False):
    if clear:
        page.goto(URL, wait_until='domcontentloaded')
        page.evaluate('(k) => localStorage.removeItem(k)', STORE)
    page.goto(URL, wait_until='load')
    page.wait_for_function('() => !!window.__mapPoc', timeout=20000)
    page.wait_for_timeout(2500)


def open_pets(page):
    page.evaluate("""() => {
      const P = window.__mapPoc;
      P.renderPets();
      const m = document.getElementById('petsModal');
      if (m) m.classList.add('open');
    }""")
    page.wait_for_timeout(200)


def pet_row(page, uid):
    return page.evaluate("""(uid) => {
      const r = document.querySelector('#petsList .pet-row[data-uid="' + uid + '"]');
      if (!r) return null;
      const b = r.querySelector('button[data-evolve]');
      const img = r.querySelector('img');
      return { sid: img ? img.dataset.sid : null, src: img ? img.src.slice(0, 64) : null,
               srcLen: img ? img.src.length : 0, srcTail: img ? img.src.slice(-64) : null,
               hasEvolve: !!b, evolveText: b ? b.textContent.trim() : '',
               evolveDisabled: b ? b.disabled : null, evolveTitle: b ? (b.title || '') : '',
               name: r.querySelector('.pname') ? r.querySelector('.pname').textContent.trim() : '' };
    }""", uid)


def pet_state(page, uid):
    return page.evaluate("""(uid) => {
      const P = window.__mapPoc;
      const p = P.state.pets.find(x => x.uid === uid);
      if (!p) return null;
      return { uid: p.uid, sid: p.sid, level: p.level, exp: p.exp, hp: p.hp,
               iv: p.iv, nature: p.nature, rarity: p.rarity, shiny: p.shiny,
               stats: P.statsFor(p), dex: P.state.dex.fire || 0 };
    }""", uid)


def main():
    with sync_playwright() as pw:
        browser, ctx, page = new_page(pw)
        boot(page, clear=True)

        # ---------- 1. 数据层就绪 ----------
        meta = page.evaluate("""() => {
          const P = window.__mapPoc;
          return { lv2: P.CONFIG.EVOLVE_LV2, lv3: P.CONFIG.EVOLVE_LV3,
                   n: P.EVOLVE_SPECIES.length,
                   ids: P.EVOLVE_SPECIES.map(s => s.id),
                   inSpeciesById: P.EVOLVE_SPECIES.every(s => !!P.SPECIES_BY_ID[s.id]),
                   baseCount: P.CONFIG.SPECIES.length };
        }""")
        check('E1 CONFIG.EVOLVE_LV2=16 / EVOLVE_LV3=32；10 只进化形态已挂进 SPECIES_BY_ID（CONFIG.SPECIES 仍 5 只基础）',
              meta['lv2'] == 16 and meta['lv3'] == 32 and meta['n'] == 10 and meta['inSpeciesById'] and meta['baseCount'] == 5,
              meta)

        # ---------- 2. 进化前的形态 / 门槛 ----------
        uid = page.evaluate("""() => {
          const P = window.__mapPoc;
          const pet = P.newPet('fire', 1, { rarity: 'common' });
          pet.iv = { hp: 15, atk: 15, def: 15, spd: 15 };
          P.state.pets.push(pet);
          P.state.active = pet.uid;
          P.state.dex.fire = 1;
          P.saveState();
          return pet.uid;
        }""")
        st0 = pet_state(page, uid)
        tgt = page.evaluate("""(uid) => {
          const P = window.__mapPoc;
          const p = P.state.pets.find(x => x.uid === uid);
          return { target: P.evolveTarget(p), blocked: P.evolveBlocked(p) };
        }""", uid)
        check('E2 进化前是基础形态 fire（Lv.1），下一形态 = fire_lv2，门槛 Lv.16（未达标被拦）',
              st0['sid'] == 'fire' and tgt['target'] and tgt['target']['speciesId'] == 'fire_lv2'
              and tgt['target']['level'] == 16 and tgt['blocked'] and '16' in tgt['blocked'], {'st0': st0, 'tgt': tgt})

        open_pets(page)
        row0 = pet_row(page, uid)
        check('E3 我的宠物里该行有「进化」按钮，Lv.1 时禁用且 title 写明需要 Lv.16',
              row0['hasEvolve'] and row0['evolveDisabled'] is True and '16' in row0['evolveTitle'], row0)

        # ---------- 3. 升到 Lv.16 → 按钮可点 ----------
        page.evaluate("""(uid) => {
          const P = window.__mapPoc;
          const p = P.state.pets.find(x => x.uid === uid);
          p.level = 16; P.saveState(); P.renderPets();
        }""", uid)
        open_pets(page)
        row16 = pet_row(page, uid)
        check('E4 升到 Lv.16 后「进化」按钮可点',
              row16['hasEvolve'] and row16['evolveDisabled'] is False, row16)

        # ---------- 4. 二次确认 + 进化到 lv2 ----------
        before = pet_state(page, uid)
        page.evaluate("""(uid) => { document.querySelector('#petsList .pet-row[data-uid="' + uid + '"] button[data-evolve]').click(); }""", uid)
        page.wait_for_timeout(150)
        mid = pet_row(page, uid)
        st_mid = pet_state(page, uid)
        check('E5 第一次点击只进入二次确认（sid 未变，按钮文案变「确认进化成…」）',
              st_mid['sid'] == 'fire' and '确认进化' in mid['evolveText'], {'mid': mid, 'sid': st_mid['sid']})

        page.screenshot(path='art/vis9-evolve-confirm.png')

        page.evaluate("""(uid) => { document.querySelector('#petsList .pet-row[data-uid="' + uid + '"] button[data-evolve]').click(); }""", uid)
        page.wait_for_timeout(300)
        after = pet_state(page, uid)
        row_after = pet_row(page, uid)
        check('E6 进化成功：sid = fire_lv2、uid 不变、等级/经验/IV/性格保留',
              after['sid'] == 'fire_lv2' and after['uid'] == uid and after['level'] == before['level']
              and after['exp'] == before['exp'] and after['iv'] == before['iv'] and after['nature'] == before['nature'],
              {'before': {'sid': before['sid'], 'level': before['level'], 'iv': before['iv'], 'nature': before['nature']},
               'after': {'sid': after['sid'], 'level': after['level'], 'iv': after['iv'], 'nature': after['nature']}})
        check('E7 进化后属性提升（种族值 ×1.25）：hp/atk/def/spd 均 >= 进化前',
              all(after['stats'][k] >= before['stats'][k] for k in ('hp', 'atk', 'def', 'spd'))
              and after['stats']['hp'] > before['stats']['hp'],
              {'before': before['stats'], 'after': after['stats']})
        check('E8 进化后外观切到进化帧（img data-sid = fire_lv2，src 与进化前不同）',
              row_after['sid'] == 'fire_lv2'
              and (row_after['srcLen'] != row0['srcLen'] or row_after['srcTail'] != row0['srcTail']), row_after)
        check('E9 进化不减图鉴 owned（同一只宠物）', after['dex'] == before['dex'], {'before': before['dex'], 'after': after['dex']})

        page.screenshot(path='art/vis9-evolve-lv2.png')

        # ---------- 5. Lv.32 → lv3 ----------
        tgt2 = page.evaluate("""(uid) => {
          const P = window.__mapPoc;
          const p = P.state.pets.find(x => x.uid === uid);
          return { target: P.evolveTarget(p), blocked: P.evolveBlocked(p) };
        }""", uid)
        check('E10 lv2 形态的下一形态 = fire_lv3，门槛 Lv.32',
              tgt2['target'] and tgt2['target']['speciesId'] == 'fire_lv3' and tgt2['target']['level'] == 32
              and tgt2['blocked'] and '32' in tgt2['blocked'], tgt2)
        page.evaluate("""(uid) => {
          const P = window.__mapPoc;
          const p = P.state.pets.find(x => x.uid === uid);
          p.level = 32; P.saveState(); P.renderPets();
        }""", uid)
        open_pets(page)
        before2 = pet_state(page, uid)
        page.evaluate("""(uid) => { document.querySelector('#petsList .pet-row[data-uid="' + uid + '"] button[data-evolve]').click(); }""", uid)
        page.wait_for_timeout(120)
        page.evaluate("""(uid) => { document.querySelector('#petsList .pet-row[data-uid="' + uid + '"] button[data-evolve]').click(); }""", uid)
        page.wait_for_timeout(300)
        after2 = pet_state(page, uid)
        row2 = pet_row(page, uid)
        check('E11 Lv.32 再进化：sid = fire_lv3、uid 不变、属性再提升',
              after2['sid'] == 'fire_lv3' and after2['uid'] == uid
              and after2['stats']['hp'] > before2['stats']['hp'],
              {'sid': after2['sid'], 'stats_before': before2['stats'], 'stats_after': after2['stats']})
        check('E12 lv3 是链尾：不再显示「进化」按钮，evolveTarget 返回 null',
              row2['hasEvolve'] is False and
              page.evaluate("""(uid) => { const P = window.__mapPoc;
                const p = P.state.pets.find(x => x.uid === uid); return P.evolveTarget(p); }""", uid) is None,
              row2)

        page.screenshot(path='art/vis9-evolve-lv3.png')

        # ---------- 6. 刷新后仍生效（localStorage） ----------
        page.reload(wait_until='load')
        page.wait_for_function('() => !!window.__mapPoc', timeout=20000)
        page.wait_for_timeout(1500)
        reloaded = pet_state(page, uid)
        check('E13 刷新后仍生效（localStorage 持久化）：sid=fire_lv3、uid/等级不变',
              reloaded and reloaded['sid'] == 'fire_lv3' and reloaded['uid'] == uid and reloaded['level'] == 32,
              reloaded)

        # ---------- 7. 进化后的宠物能战斗（属性/克制/开战不崩） ----------
        battle = page.evaluate("""(uid) => {
          const P = window.__mapPoc;
          const p = P.state.pets.find(x => x.uid === uid);
          const sp = P.SPECIES_BY_ID[p.sid];
          const tm = P.typeMult ? P.typeMult(sp.type, 'water') : null;
          P.startBattle({ mode: 'wild', rarity: 'common' });
          const b = P.battle();
          const mySid = b && b.my ? b.my.sid : null;
          const myStats = b && b.my ? P.statsFor(b.my) : null;
          const phase = b ? b.phase : null;
          P.quitBattle();
          return { type: sp.type, tm: tm, mySid: mySid, myStats: myStats, phase: phase, name: sp.name };
        }""", uid)
        check('E14 进化形态能正常开战：battle.my.sid=fire_lv3、属性可算、克制关系可用、无异常',
              battle['mySid'] == 'fire_lv3' and battle['myStats'] and battle['myStats']['hp'] > 0
              and battle['type'] == 'fire' and battle['tm'] is not None, battle)

        # ---------- 8. 图鉴：已进化标记 ----------
        dex = page.evaluate("""() => {
          const P = window.__mapPoc;
          P.renderDex();
          const items = [...document.querySelectorAll('#dexGrid .dex-item')];
          const fire = items[P.CONFIG.SPECIES.findIndex(s => s.id === 'fire')];
          return { items: items.length, mark: fire ? fire.querySelector('.evo-mark') ? fire.querySelector('.evo-mark').textContent : null : null,
                   dn: fire ? fire.querySelector('.dn').textContent.trim() : null };
        }""")
        check('E15 图鉴仍 5 格（基础物种），fire 那格带「已进化」标记',
              dex['items'] == 5 and dex['mark'] and '进化' in dex['mark'], dex)

        # ---------- 9. 进化帧可渲染（spriteFrameURL 走两张表） ----------
        frames = page.evaluate("""() => {
          const P = window.__mapPoc;
          const out = {};
          for (const sid of ['fire_lv2', 'fire_lv3', 'metal_lv2']) {
            const idle = P.spriteFrameURL(sid, 'idle', 0, false);
            const atk = P.spriteFrameURL(sid, 'attack', 1, false);
            const hit = P.spriteFrameURL(sid, 'hit', 0, false);
            out[sid] = { idle: idle.slice(0, 22), atk: atk.slice(0, 22), hit: hit.slice(0, 22),
                         ok: idle.startsWith('data:image') && atk.startsWith('data:image') && hit.startsWith('data:image') };
          }
          return out;
        }""")
        check('E16 进化形态 idle/attack/hit 帧都能取到 dataURL（spriteFrameURL 查两张表）',
              all(v['ok'] for v in frames.values()), frames)

        # ---------- 10. 存档加载不丢进化宠 ----------
        keep = page.evaluate("""(uid) => {
          const P = window.__mapPoc;
          P.saveState();
          P.loadState();
          return P.state.pets.some(p => p.uid === uid && p.sid === 'fire_lv3');
        }""", uid)
        check('E17 loadState() 后进化宠仍在（SPECIES_BY_ID 含进化 id，不会被过滤掉）', keep is True, keep)

        # ---------- 11. console / pageError ----------
        errs = [c for c in report['console'] if c.startswith('[error]')]
        check('E18 全程 console error = 0', len(errs) == 0, errs[:5])
        check('E19 全程 pageError = 0', len(report['pageErrors']) == 0, report['pageErrors'][:5])

        browser.close()

    total = len(report['checks'])
    passed = total - len(failures)
    print('')
    print('RESULT %d/%d PASS' % (passed, total))
    if failures:
        print('失败项：' + ' | '.join(failures))
    with open('art/_ref/vis9-evolve-report.json', 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    return 0 if not failures else 1


if __name__ == '__main__':
    sys.exit(main())
