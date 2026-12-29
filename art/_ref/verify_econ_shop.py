# 经济闭环验收（art/ECON-SHOP-BRIEF.md）：移除补给站 / 击败掉金币+药水 / 补给商店 / 自然回血
# 用法：先 python -m http.server 8099 --bind 127.0.0.1，然后 python art/_ref/verify_econ_shop.py
# 输出：逐项 PASS/FAIL + 摘要；报告写 art/_ref/econ-shop-report.json；截图 art/econ-*.png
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


def give_pet(page, level=10, hp=None):
    """注入一只出战宠（经济测试需要 active pet），返回 uid。"""
    return page.evaluate("""([level, hp]) => {
      const P = window.__mapPoc;
      const sp = P.SPECIES_DB.species[0];
      const pet = P.newPet(sp.speciesId, level, {});
      if (hp !== null && hp !== undefined) pet.hp = hp;
      P.state.pets.push(pet);
      P.state.active = pet.uid;
      P.saveState();
      return pet.uid;
    }""", [level, hp])


def settle(page, mode='wild', rarity='common', enemy_level=None, rand=None, gym=None):
    """开一场战斗并直接结算胜利（结算逻辑 = finishBattle，横幅/toast 与真实胜利一致）。"""
    return page.evaluate("""([mode, rarity, enemyLevel, rand, gym]) => {
      const P = window.__mapPoc;
      const before = { coins: P.state.coins || 0, potions: P.state.potions || 0,
                       pity: P.state.potionPity || 0 };
      if (mode === 'gym') P.startBattle({ mode: 'gym', type: gym.type, gymKey: gym.key, gymName: gym.name });
      else P.startBattle({ mode: 'wild', rarity: rarity });
      const b = P.battle();
      const levelBefore = b.my.level;
      if (enemyLevel !== null && enemyLevel !== undefined) b.enemy.level = enemyLevel;
      b.enemy.rarity = mode === 'gym' ? 'common' : rarity;
      if (rand !== null && rand !== undefined) { window.__rndBackup = Math.random; Math.random = () => rand; }
      P.finishBattle(true);
      const after = { coins: P.state.coins || 0, potions: P.state.potions || 0,
                      pity: P.state.potionPity || 0,
                      saved: JSON.parse(localStorage.getItem('pixel_pet_state_v3') || '{}'),
                      banner: (document.getElementById('battleBanner') || {}).textContent || '',
                      toast: (document.getElementById('toast') || {}).textContent || '' };
      return { before: before, after: { coins: after.coins, potions: after.potions, pity: after.pity,
               savedCoins: after.saved.coins, savedPotions: after.saved.potions,
               savedPity: after.saved.potionPity },
               banner: after.banner, toast: after.toast, myLevel: b.my.level,
               levelBefore: levelBefore };
      Math.random = window.__rndBackup || Math.random;
    }""", [mode, rarity, enemy_level, rand, gym])


def main():
    with sync_playwright() as pw:
        browser, ctx, page = new_page(pw)
        boot(page, clear=True)

        # ---------- 1. 新档初始值 ----------
        init = page.evaluate("""() => {
          const P = window.__mapPoc, s = P.state;
          return { coins: s.coins, potions: s.potions, pity: s.potionPity,
                   balls: s.balls, cfgPotions: P.CONFIG.INITIAL_POTIONS, cfgBalls: P.CONFIG.INITIAL_BALLS,
                   saved: JSON.parse(localStorage.getItem('pixel_pet_state_v3') || 'null') };
        }""")
        check('E01 新档初始：金币 0 / 药水 2 / 普通球 5 / 高级球 1 / 保底 0',
              init['coins'] == 0 and init['potions'] == 2 and init['balls'] == {'normal': 5, 'great': 1}
              and init['pity'] == 0 and init['cfgPotions'] == 2, init)

        # ---------- 2. 补给站彻底移除 ----------
        page.evaluate("""() => {
          const P = window.__mapPoc, m = P.map();
          m.setView([39.9042, 116.4074], 13, { animate: false });
        }""")
        page.wait_for_timeout(1200)
        page.evaluate("() => window.__mapPoc.refreshPoi()")
        page.wait_for_timeout(600)
        poi = page.evaluate("""() => {
          const P = window.__mapPoc;
          const kinds = [...P.poiData.values()].map(d => d.kind);
          const popups = [...P.poiData.keys()].map(k => P.popupHtml(k));
          return { total: kinds.length, stop: kinds.filter(k => k === 'stop').length,
                   gym: kinds.filter(k => k === 'gym').length,
                   stopPopup: popups.filter(t => t.indexOf('补给站') >= 0).length,
                   stopConfig: Object.keys(P.CONFIG).filter(k => k.indexOf('STOP_') === 0),
                   stopPalette: Object.keys(P.CONFIG.POI_PALETTES),
                   api: [typeof P.claimStop, typeof P.stopCooldownLeft],
                   stateKeys: ['stops', 'catchBonus'].filter(k => k in P.state),
                   domStopBtn: document.querySelectorAll('[data-act="stop"]').length };
        }""")
        check('E02 地图 POI 只剩道馆（stop=0 / gym>0）', poi['stop'] == 0 and poi['gym'] > 0, poi)
        check('E03 无补给站 popup / 无领取按钮 / API 已删',
              poi['stopPopup'] == 0 and poi['domStopBtn'] == 0
              and poi['api'] == ['undefined', 'undefined'], poi['api'])
        check('E04 CONFIG 无 STOP_* 且 POI 调色板只剩 gym',
              poi['stopConfig'] == [] and poi['stopPalette'] == ['gym'],
              {'stopConfig': poi['stopConfig'], 'palette': poi['stopPalette']})
        check('E05 state 无 stops / catchBonus（旧字段被忽略）', poi['stateKeys'] == [], poi['stateKeys'])

        hud = page.evaluate("""() => {
          const el = document.getElementById('coinPill');
          return { bonus: !!document.getElementById('bonusPill'),
                   coin: !!el, text: document.getElementById('coinCount').textContent,
                   shopBtn: !!document.getElementById('btnShop') };
        }""")
        check('E06 HUD 无补给冷却 pill、有金币 pill + 商店按钮',
              (not hud['bonus']) and hud['coin'] and hud['text'] == '0' and hud['shopBtn'], hud)

        # 捕捉率不再有补给加成
        bonus = page.evaluate("""() => {
          const P = window.__mapPoc;
          const raw = P.SPECIES_DB.species[0];
          const sp = { chance: raw.catchRate, type: raw.element };
          const a = P.catchChanceFor(sp, 10, 20, 1, 'common');
          P.state.catchBonus = true;   // 即使有人硬写这个字段也不生效
          const b = P.catchChanceFor(sp, 10, 20, 1, 'common');
          delete P.state.catchBonus;
          return { a: a, b: b, hasCfg: 'STOP_CATCH_BONUS' in P.CONFIG };
        }""")
        check('E07 捕捉率无补给 +15% 加成（写 catchBonus 也无效）',
              bonus['a'] == bonus['b'] and bonus['hasCfg'] is False, bonus)

        # ---------- 3. 老存档迁移 ----------
        page.evaluate("""(k) => {
          localStorage.setItem(k, JSON.stringify({
            dex: { metal: 1 }, dexShiny: {}, pets: [], active: null, visited: [],
            stops: { 's:1,1': 123 }, catchBonus: true, gyms: {},
            balls: { normal: 7, great: 2 }, sound: true
          }));
        }""", STORE)
        page.reload(wait_until='load')
        page.wait_for_function('() => !!window.__mapPoc', timeout=20000)
        page.wait_for_timeout(1500)
        mig = page.evaluate("""() => {
          const s = window.__mapPoc.state;
          return { coins: s.coins, potions: s.potions, pity: s.potionPity, balls: s.balls,
                   keys: ['stops', 'catchBonus'].filter(k => k in s) };
        }""")
        check('E08 老存档迁移：缺 potions→1 / 缺 coins→0 / 球保留 / pity 0 / 旧字段忽略',
              mig['potions'] == 1 and mig['coins'] == 0 and mig['balls'] == {'normal': 7, 'great': 2}
              and mig['pity'] == 0 and mig['keys'] == [], mig)

        # 复位成干净新档，准备经济测试
        boot(page, clear=True)
        uid = give_pet(page, level=10)
        page.evaluate("() => { window.__mapPoc.state.coins = 0; window.__mapPoc.state.potions = 0; window.__mapPoc.saveState(); }")

        # ---------- 4. 野生战金币公式 + 稀有度倍率 ----------
        base = page.evaluate("""() => {
          const P = window.__mapPoc, C = P.CONFIG;
          return { base: C.COIN_BASE, per: C.COIN_PER_LEVEL, mult: C.COIN_RARITY_MULT,
                   gymBase: C.GYM_COIN_BASE, gymPer: C.GYM_COIN_PER_LEVEL,
                   drop: C.POTION_DROP_CHANCE, pity: C.POTION_PITY,
                   heal: C.POTION_HEAL_PCT, shop: C.SHOP,
                   regen: [C.REGEN_DISTANCE_M, C.REGEN_INTERVAL_MS, C.REGEN_HP_PER_TICK] };
        }""")
        check('E09 CONFIG 数值单点（8/2/倍率 1·1.5·2·3/道馆 30+2/掉率 .35/保底 3/回血 .5/商店 20·15·45）',
              base['base'] == 8 and base['per'] == 2
              and base['mult'] == {'common': 1, 'rare': 1.5, 'epic': 2, 'legend': 3}
              and base['gymBase'] == 30 and base['gymPer'] == 2 and base['drop'] == 0.35
              and base['pity'] == 3 and base['heal'] == 0.5
              and base['shop'] == {'potion': {'name': '体力药水', 'price': 20, 'kind': 'potion'},
                                   'normal': {'name': '精灵球', 'price': 15, 'kind': 'normal'},
                                   'great': {'name': '高级球', 'price': 45, 'kind': 'great'}}
              and base['regen'] == [100, 90000, 1], base)

        r1 = settle(page, 'wild', 'common', enemy_level=5, rand=0.9)   # 不掉药水
        check('E10 野生胜利(普通/Lv5)：金币 round((8+5*2)*1)=18 + 横幅/toast 文案',
              (r1['after']['coins'] - r1['before']['coins']) == 18
              and '+18 金币' in r1['banner'] and '18 金币' in r1['toast'], r1['banner'])

        r2 = settle(page, 'wild', 'legend', enemy_level=3, rand=0.9)
        check('E11 传说倍率×3：Lv3 → round((8+6)*3)=42',
              (r2['after']['coins'] - r2['before']['coins']) == 42, r2['after'])
        r3 = settle(page, 'wild', 'epic', enemy_level=3, rand=0.9)
        check('E12 史诗倍率×2：Lv3 → round((8+6)*2)=28',
              (r3['after']['coins'] - r3['before']['coins']) == 28, r3['after'])
        r4 = settle(page, 'wild', 'rare', enemy_level=4, rand=0.9)
        check('E13 稀有倍率×1.5：Lv4 → round((8+8)*1.5)=24',
              (r4['after']['coins'] - r4['before']['coins']) == 24, r4['after'])

        pers = page.evaluate("""() => {
          const P = window.__mapPoc, s = JSON.parse(localStorage.getItem('pixel_pet_state_v3'));
          return { state: P.state.coins, saved: s.coins,
                   hud: document.getElementById('coinCount').textContent };
        }""")
        check('E14 金币持久化 + HUD 同步（state / localStorage / #coinCount 一致）',
              pers['state'] == pers['saved'] and str(pers['state']) == pers['hud'], pers)

        # ---------- 5. 药水掉落 + 保底 ----------
        page.evaluate("() => { const P = window.__mapPoc; P.state.potions = 0; P.state.potionPity = 0; P.saveState(); }")
        d1 = settle(page, 'wild', 'common', enemy_level=5, rand=0.01)
        check('E15 掉药水分支（rand=0.01 < 0.35）：+1 瓶 + 文案「药水」',
              (d1['after']['potions'] - d1['before']['potions']) == 1
              and '药水' in d1['banner'] and d1['after']['pity'] == 0, d1['banner'])
        d2 = settle(page, 'wild', 'common', enemy_level=5, rand=0.9)
        d3 = settle(page, 'wild', 'common', enemy_level=5, rand=0.9)
        d4 = settle(page, 'wild', 'common', enemy_level=5, rand=0.9)
        check('E16 未掉药水：potionPity 逐场递增 1→2→3 且不掉',
              d2['after']['pity'] == 1 and d3['after']['pity'] == 2 and d4['after']['pity'] == 3
              and d2['after']['potions'] == d3['after']['potions'] == d4['after']['potions'],
              [d2['after'], d3['after'], d4['after']])
        d5 = settle(page, 'wild', 'common', enemy_level=5, rand=0.9)   # 第 4 场：保底必掉
        check('E17 保底：连续 3 场未掉后第 4 场 rand=0.9 也必掉，且 pity 归 0',
              (d5['after']['potions'] - d5['before']['potions']) == 1 and d5['after']['pity'] == 0,
              d5['after'])
        pity_saved = page.evaluate("""() => {
          const s = JSON.parse(localStorage.getItem('pixel_pet_state_v3'));
          return { savedPity: s.potionPity, statePity: window.__mapPoc.state.potionPity };
        }""")
        check('E18 potionPity 持久化（掉后清零写入存档）',
              pity_saved['savedPity'] == 0 and pity_saved['statePity'] == 0, pity_saved)

        # ---------- 6. 道馆胜利：给金币、不掉药水、不动保底 ----------
        page.evaluate("() => { const P = window.__mapPoc; P.state.potionPity = 2; P.state.potions = 0; P.saveState(); }")
        g = settle(page, 'gym', gym={'type': 'fire', 'key': 'g:test', 'name': '测试道场'}, rand=0.01)
        check('E19 道馆胜利：金币 30+等级*2、不掉药水、不改 potionPity',
              (g['after']['coins'] - g['before']['coins']) == 30 + g['levelBefore'] * 2
              and g['after']['potions'] == g['before']['potions']
              and g['after']['pity'] == g['before']['pity'], {'before': g['before'], 'after': g['after'],
                                                              'levelBefore': g['levelBefore']})

        # ---------- 7. 捕捉成功不掉金币/药水 ----------
        page.wait_for_timeout(1600)
        catch_res = page.evaluate("""() => {
          const P = window.__mapPoc;
          const before = { coins: P.state.coins, potions: P.state.potions };
          const key = P.spawnWildPet({ latlng: P.me(), rarity: 'common', shiny: false,
                                       build: { rarity: 'common', shiny: false, iv: { hp: 5, atk: 5, def: 5, spd: 5 }, nature: 'balanced' } });
          P.openEncounter(key);
          const e = P.encounter();
          e.wild.hp = 1; e.wild.maxHp = 99;
          P.state.balls.normal = (P.state.balls.normal || 0) + 3;
          window.__rndBackup = Math.random; Math.random = () => 0.01;
          return { before: before, hasEnc: !!e };
        }""")
        page.wait_for_timeout(150)
        page.evaluate("() => { window.__mapPoc.throwBall('normal'); }")
        page.wait_for_timeout(3500)
        catch_after = page.evaluate("""() => {
          const P = window.__mapPoc;
          const out = { coins: P.state.coins, potions: P.state.potions,
                        pets: P.state.pets.length, enc: P.encounter() };
          Math.random = window.__rndBackup || Math.random;
          return out;
        }""")
        check('E20 捕捉成功不掉金币/药水（只有战斗胜利才掉）',
              catch_after['coins'] == catch_res['before']['coins']
              and catch_after['potions'] == catch_res['before']['potions']
              and catch_after['pets'] == 2 and catch_after['enc'] is None,
              {'before': catch_res['before'], 'after': catch_after})

        # ---------- 8. 药水使用 ----------
        page.evaluate("""() => {
          const P = window.__mapPoc;
          P.state.potions = 2;
          const p = P.state.pets.find(x => x.uid === P.state.active);
          p.hp = 1;
          P.saveState();
          P.renderPets();
        }""")
        pot = page.evaluate("""() => {
          const P = window.__mapPoc, uid = P.state.active;
          const p = P.state.pets.find(x => x.uid === uid);
          const r = P.usePotion(uid);
          const st = JSON.parse(localStorage.getItem('pixel_pet_state_v3'));
          return { r: r, hp: p.hp, maxHp: P.statsFor(p).hp, potions: P.state.potions,
                   savedPotions: st.potions, savedHp: st.pets.find(x => x.uid === uid).hp };
        }""")
        maxhp = pot['maxHp']
        expect_heal = min(maxhp - 1, -(-maxhp // 2))
        check('E21 药水回复 ceil(maxHp*0.5) 且封顶、扣 1 瓶并持久化',
              pot['hp'] == 1 + expect_heal and pot['potions'] == 1 and pot['savedPotions'] == 1
              and pot['savedHp'] == pot['hp'], {'maxHp': maxhp, 'got': pot})

        zero = page.evaluate("""() => {
          const P = window.__mapPoc, uid = P.state.active;
          const p = P.state.pets.find(x => x.uid === uid);
          p.hp = 0; P.state.potions = 1; P.saveState();
          const r = P.usePotion(uid);
          return { r: r, hp: p.hp, potions: P.state.potions };
        }""")
        check('E22 HP=0 可用药水救回（≥1 HP）', zero['r']['ok'] and zero['hp'] > 0 and zero['potions'] == 0, zero)

        full = page.evaluate("""() => {
          const P = window.__mapPoc, uid = P.state.active;
          const p = P.state.pets.find(x => x.uid === uid);
          const mx = P.statsFor(p).hp;
          p.hp = mx; P.state.potions = 1; P.saveState();
          const r = P.usePotion(uid);
          return { r: r, potions: P.state.potions, hp: p.hp, maxHp: mx };
        }""")
        check('E23 满血拒绝用药（why=full，不扣库存）',
              full['r']['ok'] is False and full['r']['why'] == 'full' and full['potions'] == 1, full)

        none = page.evaluate("""() => {
          const P = window.__mapPoc, uid = P.state.active;
          const p = P.state.pets.find(x => x.uid === uid);
          p.hp = 1; P.state.potions = 0; P.saveState();
          const r = P.usePotion(uid);
          return { r: r, potions: P.state.potions, hp: p.hp };
        }""")
        check('E24 0 瓶拒绝用药（why=no-potion）',
              none['r']['ok'] is False and none['r']['why'] == 'no-potion' and none['hp'] == 1, none)

        busy = page.evaluate("""() => {
          const P = window.__mapPoc, uid = P.state.active;
          const p = P.state.pets.find(x => x.uid === uid);
          p.hp = 1; P.state.potions = 3; P.saveState();
          P.openBattle();
          const r = P.usePotion(uid);
          const out = { r: r, potions: P.state.potions, hp: p.hp };
          P.quitBattle();
          return out;
        }""")
        check('E25 战斗中拒绝用药（why=busy，不扣瓶不回血）',
              busy['r']['ok'] is False and busy['r']['why'] == 'busy'
              and busy['potions'] == 3 and busy['hp'] == 1, busy)

        # ---------- 9. 补给商店 ----------
        page.evaluate("() => { const P = window.__mapPoc; P.state.coins = 100; P.state.potions = 0; P.state.balls = { normal: 0, great: 0 }; P.saveState(); P.hudTick(); }")
        page.click('#btnShop')
        page.wait_for_timeout(400)
        shop_ui = page.evaluate("""() => {
          const m = document.getElementById('shopModal');
          const sheet = m.querySelector('.sheet');
          const r = sheet.getBoundingClientRect();
          const btns = [...m.querySelectorAll('button[data-buy]')];
          return { open: m.classList.contains('open'),
                   sheetW: Math.round(r.width), sheetH: Math.round(r.height),
                   scrollW: sheet.scrollWidth, clientW: sheet.clientWidth,
                   docScrollW: document.documentElement.scrollWidth,
                   items: m.querySelectorAll('.shop-item').length,
                   disabled: btns.map(b => b.disabled),
                   coins: document.getElementById('shopCoins').textContent,
                   inView: btns.every(b => { const q = b.getBoundingClientRect(); return q.left >= 0 && q.right <= 390; }) };
        }""")
        check('E26 商店弹窗 390×844 不溢出、3 件商品按钮可点',
              shop_ui['open'] and shop_ui['items'] == 3 and shop_ui['docScrollW'] <= 390
              and shop_ui['scrollW'] <= shop_ui['clientW'] + 1 and shop_ui['inView']
              and shop_ui['disabled'] == [False, False, False], shop_ui)
        page.screenshot(path='art/econ-shop.png')
        print('screenshot -> art/econ-shop.png')

        buys = page.evaluate("""() => {
          const P = window.__mapPoc;
          const out = { start: P.state.coins, steps: [] };
          out.steps.push(P.buyItem('potion'));
          out.steps.push(P.buyItem('normal'));
          out.steps.push(P.buyItem('great'));
          out.after = { coins: P.state.coins, potions: P.state.potions, balls: P.state.balls,
                        saved: JSON.parse(localStorage.getItem('pixel_pet_state_v3')) };
          return out;
        }""")
        ok_buy = (buys['start'] == 100 and buys['after']['coins'] == 100 - 20 - 15 - 45
                  and buys['after']['potions'] == 1 and buys['after']['balls'] == {'normal': 1, 'great': 1}
                  and buys['after']['saved']['coins'] == 20
                  and buys['after']['saved']['potions'] == 1)
        check('E27 买药水 20 / 普通球 15 / 高级球 45：扣币加库存并持久化', ok_buy, buys)

        poor = page.evaluate("""() => {
          const P = window.__mapPoc;
          P.state.coins = 5; P.saveState(); P.renderShop();
          const before = { coins: P.state.coins, potions: P.state.potions, balls: JSON.stringify(P.state.balls) };
          const r = P.buyItem('great');
          const btns = [...document.querySelectorAll('#shopList button[data-buy]')].map(b => b.disabled);
          return { r: r, before: before, coins: P.state.coins, potions: P.state.potions,
                   balls: JSON.stringify(P.state.balls), disabled: btns };
        }""")
        check('E28 金币不足：按钮禁用 + 点击被拒（不扣币不加库存）',
              poor['r']['ok'] is False and poor['r']['why'] == 'no-coins'
              and poor['coins'] == 5 and poor['disabled'] == [True, True, True]
              and poor['balls'] == poor['before']['balls'], poor)

        page.evaluate("() => document.getElementById('btnCloseShop').click()")
        page.wait_for_timeout(200)
        page.evaluate("() => { const P = window.__mapPoc; P.state.coins = 123; P.saveState(); P.hudTick(); }")
        page.screenshot(path='art/econ-hud-coins.png', clip={'x': 0, 'y': 0, 'width': 390, 'height': 74})
        print('screenshot -> art/econ-hud-coins.png')
        topbar = page.evaluate("""() => {
          const btns = [...document.querySelectorAll('.hud-actions .btn')];
          const rects = btns.map(b => b.getBoundingClientRect());
          let overlap = false;
          for (let i = 0; i < rects.length; i++) for (let j = i + 1; j < rects.length; j++) {
            const a = rects[i], b = rects[j];
            if (a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1) overlap = true;
          }
          return { count: btns.length, ids: btns.map(b => b.id), overlap: overlap,
                   docScrollW: document.documentElement.scrollWidth,
                   inView: rects.every(r => r.right <= 390 && r.width > 0),
                   menuItems: [...document.querySelectorAll('#menuModal .menu-items .btn')].map(b => b.id),
                   hudH: Math.round(document.querySelector('.hud-top').getBoundingClientRect().height) };
        }""")
        # VIS7：宠物/图鉴/角色 已并入「菜单」弹层；旧 #btnPets/#btnDex 隐藏锚点已删除
        check('E29 顶栏 5 个可见按钮（全国/音效/菜单/商店/对战）+ 菜单弹层 3 项，390px 不溢出/不重叠',
              topbar['count'] == 5
              and set(topbar['ids']) == {'btnNation', 'btnSound', 'btnMenu', 'btnShop', 'btnBattle'}
              and set(topbar['menuItems']) == {'menuPets', 'menuDex', 'menuRole'}
              and not topbar['overlap'] and topbar['docScrollW'] <= 390
              and topbar['inView'], topbar)

        page.click('#btnShop')
        page.wait_for_timeout(300)
        page.click('#btnCloseShop')
        page.wait_for_timeout(200)
        page.click('#btnMenu')
        page.wait_for_timeout(200)
        page.click('#menuPets')
        page.wait_for_timeout(500)
        pets_ui = page.evaluate("""() => {
          const rows = [...document.querySelectorAll('#petsList .pet-row')];
          const pots = [...document.querySelectorAll('#petsList button[data-pot]')];
          return { rows: rows.length, potBtns: pots.length,
                   label: pots.length ? pots[0].textContent.trim() : '',
                   docScrollW: document.documentElement.scrollWidth,
                   shopClosed: !document.getElementById('shopModal').classList.contains('open') };
        }""")
        check('E30 我的宠物面板每行有「药水」按钮且不溢出',
              pets_ui['rows'] > 0 and pets_ui['potBtns'] == pets_ui['rows']
              and '药水' in pets_ui['label'] and pets_ui['docScrollW'] <= 390
              and pets_ui['shopClosed'], pets_ui)
        page.screenshot(path='art/econ-pets-potion.png')
        print('screenshot -> art/econ-pets-potion.png')
        page.evaluate("() => document.getElementById('btnClosePets').click()")

        # ---------- 10. 自然回血 ----------
        regen_setup = page.evaluate("""() => {
          const P = window.__mapPoc;
          P.state.pets.forEach(p => { p.hp = 1; });
          P.state.pets[0].hp = 0;
          P.saveState();
          P.regen.walkM = 0; P.regen.lastAt = Date.now();
          return { healed0: P.regenTick(), pets: P.state.pets.map(p => p.hp) };
        }""")
        check('E31 无触发条件（0m / 0s）不回血', regen_setup['healed0'] == 0, regen_setup)

        dist = page.evaluate("""() => {
          const P = window.__mapPoc;
          P.regen.walkM = P.CONFIG.REGEN_DISTANCE_M;
          P.regen.lastAt = Date.now();
          const healed = P.regenTick();
          const out = { healed: healed, hp: P.state.pets.map(p => p.hp), walkM: P.regen.walkM,
                        savedHp: JSON.parse(localStorage.getItem('pixel_pet_state_v3')).pets.map(p => p.hp) };
          return out;
        }""")
        check('E32 行走 100m 触发：全队 +1 HP（HP=0 也回到 1）并落盘',
              dist['healed'] == len(dist['hp']) and 0 not in dist['hp']
              and dist['walkM'] == 0 and dist['savedHp'] == dist['hp'], dist)

        time_trig = page.evaluate("""() => {
          const P = window.__mapPoc;
          P.regen.walkM = 0;
          P.regen.lastAt = Date.now() - (P.CONFIG.REGEN_INTERVAL_MS + 1000);
          const healed = P.regenTick();
          return { healed: healed, hp: P.state.pets.map(p => p.hp), lastAt: P.regen.lastAt };
        }""")
        check('E33 时间触发：距上次 ≥90s 全队 +1 HP',
              time_trig['healed'] == len(time_trig['hp']), time_trig)

        cap = page.evaluate("""() => {
          const P = window.__mapPoc;
          P.state.pets.forEach(p => { p.hp = P.statsFor(p).hp; });
          P.saveState();
          P.regen.walkM = P.CONFIG.REGEN_DISTANCE_M;
          const healedFull = P.regenTick();
          const p0 = P.state.pets[0];
          const mx = P.statsFor(p0).hp;
          p0.hp = mx - 1; P.saveState();
          P.regen.walkM = P.CONFIG.REGEN_DISTANCE_M;
          const h2 = P.regenTick();
          return { healedFull: healedFull, h2: h2, hp: p0.hp, maxHp: mx };
        }""")
        check('E34 自然回血封顶 maxHp、满血时不动',
              cap['healedFull'] == 0 and cap['h2'] == 1 and cap['hp'] == cap['maxHp'], cap)

        # ---------- 11. console / pageError ----------
        errs = [c for c in report['console'] if c.startswith('[error]')]
        check('E35 全程 console error = 0', len(errs) == 0, errs[:3])
        check('E36 全程 pageError = 0', len(report['pageErrors']) == 0, report['pageErrors'][:3])

        ctx.close()
        browser.close()

    report['failures'] = failures
    with open('art/_ref/econ-shop-report.json', 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print('\nRESULT %d/%d PASS' % (len(report['checks']) - len(failures), len(report['checks'])))
    if failures:
        print('FAILED: ' + ' | '.join(failures))
        sys.exit(1)


if __name__ == '__main__':
    main()
