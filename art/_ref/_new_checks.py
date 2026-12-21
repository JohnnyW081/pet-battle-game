
    # ======================================================================
    # UI 抛光（第 2 步）新增断言：像素 HUD / 克制小标 / 动效 / 玩法闭环 / 技术债
    # ======================================================================
    page.wait_for_function('() => document.fonts.check("12px FusionPixel")', timeout=15000)
    ui = page.evaluate('''() => {
      const cs = sel => getComputedStyle(document.querySelector(sel));
      const names = [];
      for (const sh of document.styleSheets) {
        let rules; try { rules = sh.cssRules; } catch (e) { continue; }
        for (const r of rules) if (r.type === 7) names.push(r.name);
      }
      const btn = cs('.btn');
      return {
        blur: [cs('.hud-top').backdropFilter, cs('.hud-bottom').backdropFilter, btn.backdropFilter,
               cs('#dexModal').backdropFilter, cs('.sheet').backdropFilter, cs('#toast').backdropFilter],
        radius: [btn.borderRadius, cs('.sheet').borderRadius, cs('.hud-bottom').borderRadius,
                 cs('.pet-card').borderRadius, cs('#toast').borderRadius, cs('#locateBtn').borderRadius],
        clip: btn.clipPath, shadow: btn.boxShadow, hudShadow: cs('.hud-bottom').boxShadow,
        fontFamily: cs('body').fontFamily, fontLoaded: document.fonts.check('12px FusionPixel'),
        keyframes: names
      };
    }''')
    check('像素 HUD：HUD/按钮/弹窗已无 backdrop-filter 毛玻璃',
          all(b in ('none', '') for b in ui['blur']), ui['blur'])
    check('像素 HUD：全部直角 + clip-path 切角 + 双层描边阴影',
          all(r == '0px' for r in ui['radius']) and ui['clip'].startswith('polygon')
          and 'inset' in ui['shadow'], {'radius': ui['radius'], 'clip': ui['clip'][:40]})
    check('像素字体内嵌并已加载（Fusion Pixel 12px Monospaced SC / OFL-1.1）',
          ui['fontLoaded'] and 'FusionPixel' in ui['fontFamily'], ui['fontFamily'])
    need_kf = ['idleBob', 'hitFlash', 'hitShake', 'dmgFloat', 'victoryJump', 'hlRing', 'ringPulse']
    check('动效关键帧齐备（待机/闪白/震动/飘字/胜利/高亮环/脉冲）',
          all(k in ui['keyframes'] for k in need_kf), [k for k in need_kf if k not in ui['keyframes']])

    # ---- 附近列表：克制小标 + 距离分层 ----
    page.evaluate('() => { const P = window.__mapPoc; P.map().setView(P.me(), 17, {animate:false}); }')
    page.wait_for_timeout(1500)
    cards = page.evaluate('''() => {
      const P = window.__mapPoc;
      const ap = P.state.pets.find(p => p.uid === P.state.active);
      const apType = ap ? P.CONFIG.SPECIES.find(s => s.id === ap.sid).type : null;
      const mult = (a, d) => {
        if (!a || !d) return 1;
        if ((P.CONFIG.STRONG[a] || []).indexOf(d) >= 0) return 1.5;
        if ((P.CONFIG.STRONG[d] || []).indexOf(a) >= 0) return 0.67;
        return 1;
      };
      return [...document.querySelectorAll('.pet-card')].map(c => {
        const dEl = c.querySelector('.dist');
        const sid = c.querySelector('img').dataset.sid;
        const t = P.CONFIG.SPECIES.find(s => s.id === sid).type;
        const m = mult(apType, t);
        return {
          ctr: (c.querySelector('.ctr') || {}).textContent,
          expected: m > 1.1 ? '克' : (m < 0.9 ? '被克' : '平'),
          tier: dEl.className, dist: +dEl.dataset.dist, text: dEl.textContent
        };
      });
    }''')
    check('附近卡片有克制小标且与五行相克表一致',
          len(cards) > 0 and all(c['ctr'] == c['expected'] for c in cards), cards[:4])
    tier_ok = all(
        (c['tier'].endswith('near') if c['dist'] < 50 else
         c['tier'].endswith('mid') if c['dist'] < 120 else c['tier'].endswith('far')) for c in cards)
    check('附近卡片距离分层（<50m 近 / 50–120m 中 / >120m 远）', tier_ok, cards[:4])

    # 点卡片 → 居中 + marker 高亮环
    hl = page.evaluate('''() => {
      const P = window.__mapPoc;
      const card = document.querySelector('.pet-card');
      if (!card) return null;
      card.click();
      const key = card.dataset.key;
      const el = P.petMarkers.get(key).marker.getElement();
      return { sel: card.classList.contains('sel'), hl: !!el && el.classList.contains('hl'),
               anim: el ? getComputedStyle(el, '::after').animationName : null };
    }''')
    check('点卡片居中该宠物并给 marker 短暂高亮环', bool(hl) and hl['sel'] and hl['hl'], hl)

    # ---- 待机：眨眼帧由网格派生 + idleBob 生效 ----
    blink = page.evaluate('''() => {
      const P = window.__mapPoc;
      const sp = P.CONFIG.SPECIES[0];
      const a = P.spriteDataURL(sp, false), b = P.spriteDataURL(sp, true);
      const mk = document.querySelector('.marker-pet img');
      return {
        sameUrl: a === b,
        anim: mk ? getComputedStyle(mk).animationName : null,
        blinkImgs: document.querySelectorAll('img[data-sid]').length,
        cacheKeys: Object.keys(P.spriteCache)
      };
    }''')
    check('待机眨眼帧由 32×32 网格派生（未改 sprites.json）',
          (not blink['sameUrl']) and blink['blinkImgs'] > 0 and any('#' in k for k in blink['cacheKeys']), blink)
    check('地图 marker 待机呼吸动画（idleBob）', blink['anim'] == 'idleBob', blink['anim'])

    # ---- 受击：飘字 + 震动 + 闪白 ----
    page.click('#btnBattle')
    page.wait_for_timeout(400)
    page.click('#btnAttack')
    page.wait_for_timeout(90)
    fx = page.evaluate('''() => {
      const ef = document.getElementById('enemyFighter');
      const fl = [...document.querySelectorAll('.dmg-float')];
      return { n: fl.length, hostAnim: getComputedStyle(ef).animationName,
               imgAnim: getComputedStyle(ef.querySelector('img')).animationName,
               cls: fl.map(e => e.className), text: fl.map(e => e.textContent) };
    }''')
    check('受击同时触发：伤害飘字 + 容器震动 + 精灵闪白',
          fx['n'] >= 1 and fx['hostAnim'] == 'hitShake' and fx['imgAnim'] == 'hitFlash'
          and fx['text'][0].startswith('-'), fx)
    check('飘字按克制着色（普通 / 克制 strong / 被抵抗 weak 三档类名）',
          all(c.replace('dmg-float', '').strip() in ('', 'strong', 'weak') for c in fx['cls']), fx['cls'])

    # ---- 胜利演出 ----
    page.evaluate('() => { const b = window.__mapPoc.battle(); if (b) b.enemyHp = 1; }')
    page.wait_for_timeout(700)
    page.click('#btnAttack')
    page.wait_for_timeout(700)
    vic = page.evaluate('''() => ({
      bannerCls: document.getElementById('battleBanner').className,
      banner: document.getElementById('battleBanner').textContent,
      winAnim: getComputedStyle(document.getElementById('myFighter').querySelector('img')).animationName,
      label: document.getElementById('btnAttack').textContent,
      disabled: document.getElementById('btnAttack').disabled,
      phase: (window.__mapPoc.battle() || {}).phase
    })''')
    check('胜利小演出：横幅 + 精灵跳一下（victoryJump）',
          'show' in vic['bannerCls'] and 'EXP' in vic['banner'] and vic['winAnim'] == 'victoryJump', vic)
    check('战斗按钮由状态机统一管理（ENDED 后才给重开文案）',
          vic['phase'] == 'ENDED' and vic['label'] in ('再战一场', '再来一次') and not vic['disabled'], vic)
    page.screenshot(path='art/ui-battle.png')
    print('screenshot -> art/ui-battle.png')
    page.click('#btnCloseBattle')
    page.wait_for_timeout(250)

    # ---- 道馆：挑战入口 + 徽章记录 ----
    gym = page.evaluate('''() => {
      const P = window.__mapPoc;
      const gg = P.CONFIG.GYM_GRID_DEG;
      const me = P.me();
      const gx0 = Math.floor(me.lng / gg), gy0 = Math.floor(me.lat / gg);
      /* 和 refreshPoi 完全同一套确定性哈希，先算出最近的馆主格 */
      for (let r = 0; r <= 3; r++) {
        for (let dx = -r; dx <= r; dx++) for (let dy = -r; dy <= r; dy++) {
          if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue;
          const gx = gx0 + dx, gy = gy0 + dy;
          if (P.rand01(gx, gy, 201) >= P.CONFIG.GYM_CHANCE) continue;
          return { key: 'g:' + gx + ',' + gy,
                   lat: (gy + 0.25 + P.rand01(gx, gy, 203) * 0.5) * gg,
                   lng: (gx + 0.25 + P.rand01(gx, gy, 207) * 0.5) * gg };
        }
      }
      return null;
    }''')
    page.evaluate('(g) => { if (g) window.__mapPoc.map().setView([g.lat, g.lng], 17, {animate:false}); }', gym)
    page.wait_for_timeout(1800)
    gym_key = gym['key'] if gym else None
    page.evaluate('(k) => { const d = window.__mapPoc.poiData.get(k); if (d) d.marker.openPopup(); }', gym_key)
    page.wait_for_timeout(400)
    gym_pop = page.evaluate('''() => {
      const el = document.querySelector('.leaflet-popup-content');
      return { text: el ? el.textContent.trim() : null,
               hasBtn: !!(el && el.querySelector('[data-act="gym"]')) };
    }''')
    check('道馆 popup 有「挑战馆主」入口', bool(gym_pop) and gym_pop['hasBtn'], gym_pop)
    page.click('.leaflet-popup-content [data-act="gym"]')
    page.wait_for_timeout(600)
    gym_b = page.evaluate('''() => {
      const b = window.__mapPoc.battle() || {};
      return { open: document.getElementById('battleModal').classList.contains('open'),
               title: document.getElementById('battleTitle').textContent,
               mode: b.mode, phase: b.phase,
               enemyLv: b.enemy ? b.enemy.level : null, myLv: b.my ? b.my.level : null };
    }''')
    check('点「挑战馆主」进入道馆战（馆主等级 = 出战宠 +1）',
          gym_b['open'] and gym_b['mode'] == 'gym' and gym_b['enemyLv'] == gym_b['myLv'] + 1, gym_b)
    page.evaluate('() => { const b = window.__mapPoc.battle(); if (b) b.enemyHp = 1; }')
    page.click('#btnAttack')
    page.wait_for_timeout(800)
    badge = page.evaluate('''(k) => {
      const P = window.__mapPoc;
      return { has: !!P.state.gyms[k], gyms: P.state.gyms,
               pill: document.getElementById('gymPill').textContent,
               banner: document.getElementById('battleBanner').textContent,
               log: [...document.querySelectorAll('#battleLog div')].map(e => e.textContent).slice(-2),
               saved: Object.keys((JSON.parse(localStorage.getItem(P.CONFIG.STORAGE_KEY) || '{}').gyms) || {}) };
    }''', gym_key)
    check('道馆胜利记入 state.gyms（持久化）并更新 HUD 徽章',
          badge['has'] and badge['pill'].strip().endswith('1') and badge['pill'].strip().endswith(str(len(badge['gyms'])))
          and gym_key in badge['saved'], badge)
    page.click('#btnCloseBattle')
    page.wait_for_timeout(250)

    # ---- 补给站：领取 → 捕捉 +15% → 冷却 ----
    stop = page.evaluate('''() => {
      const P = window.__mapPoc;
      const sg = P.CONFIG.STOP_GRID_DEG;
      const me = P.me();
      const gx0 = Math.floor(me.lng / sg), gy0 = Math.floor(me.lat / sg);
      for (let r = 0; r <= 4; r++) {
        for (let dx = -r; dx <= r; dx++) for (let dy = -r; dy <= r; dy++) {
          if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue;
          const gx = gx0 + dx, gy = gy0 + dy;
          if (P.rand01(gx, gy, 101) >= P.CONFIG.STOP_CHANCE) continue;
          return { key: 's:' + gx + ',' + gy,
                   lat: (gy + 0.2 + P.rand01(gx, gy, 103) * 0.6) * sg,
                   lng: (gx + 0.2 + P.rand01(gx, gy, 107) * 0.6) * sg };
        }
      }
      return null;
    }''')
    page.evaluate('(s) => { if (s) window.__mapPoc.map().setView([s.lat, s.lng], 17, {animate:false}); }', stop)
    page.wait_for_timeout(1800)
    stop_key = stop['key'] if stop else None
    page.evaluate('(k) => { const d = window.__mapPoc.poiData.get(k); if (d) d.marker.openPopup(); }', stop_key)
    page.wait_for_timeout(400)
    page.click('.leaflet-popup-content [data-act="stop"]')
    page.wait_for_timeout(400)
    claim = page.evaluate('''() => {
      const P = window.__mapPoc;
      const el = document.getElementById('bonusPill');
      const pop = document.querySelector('.leaflet-popup-content');
      const saved = JSON.parse(localStorage.getItem(P.CONFIG.STORAGE_KEY) || '{}');
      return { display: getComputedStyle(el).display, text: el.textContent,
               catchBonus: P.state.catchBonus, savedBonus: saved.catchBonus,
               savedStops: Object.keys(saved.stops || {}).length,
               pop: pop ? pop.textContent.trim() : null,
               hasBtn: !!(pop && pop.querySelector('[data-act="stop"]')) };
    }''')
    check('补给站「领取补给」→ 捕捉 +15% 小标 + 写入 localStorage',
          claim['catchBonus'] and claim['savedBonus'] and claim['display'] == 'inline-flex'
          and '15' in claim['text'] and claim['savedStops'] >= 1, claim)
    check('领取后 popup 变冷却剩余、按钮消失', (not claim['hasBtn']) and '冷却' in (claim['pop'] or ''), claim)
    again = page.evaluate('''() => {
      const P = window.__mapPoc;
      const k = Object.keys(P.state.stops)[0];
      const r = P.claimStop(k);
      return { r: r, toast: document.getElementById('toast').textContent,
               left: P.stopCooldownLeft(k), ms: P.CONFIG.STOP_COOLDOWN_MS };
    }''')
    check('冷却期内重复领取被拒并提示剩余时间',
          again['r'] is False and '冷却' in again['toast'] and 0 < again['left'] <= again['ms'], again)
    page.wait_for_timeout(300)
    page.screenshot(path='art/ui-poi.png')
    print('screenshot -> art/ui-poi.png')

    # 加成真的生效：Math.random 固定在 chance+0.10（无加成必失败，有加成必成功）
    page.evaluate('() => { const P = window.__mapPoc; P.map().setView(P.me(), 17, {animate:false}); P.refreshPets(); }')
    page.wait_for_timeout(1200)
    bonus = page.evaluate('''() => {
      const P = window.__mapPoc;
      const keys = [...P.petMarkers.keys()];
      if (!keys.length) return { skip: 'no pet' };
      const k = keys[0], sp = P.petMarkers.get(k).species;
      const before = P.state.pets.length;
      const rnd = Math.random;
      Math.random = () => sp.chance + 0.10;
      P.tryCatch(k);
      Math.random = rnd;
      return { before: before, after: P.state.pets.length, chance: sp.chance,
               bonusNow: P.state.catchBonus,
               pill: document.getElementById('bonusPill').textContent,
               display: getComputedStyle(document.getElementById('bonusPill')).display };
    }''')
    check('加成提升实际成功率：随机数落在 chance+0.10 仍捕捉成功，且用一次即清',
          (not bonus.get('skip')) and bonus['after'] == bonus['before'] + 1
          and bonus['bonusNow'] is False, bonus)
    check('加成用掉后 HUD 转冷却剩余（不再显示 +15%）',
          '冷却' in bonus['pill'] and bonus['display'] == 'inline-flex', bonus)
    page.evaluate('() => { window.__mapPoc.refreshPets(); }')
    page.wait_for_timeout(900)
    nob = page.evaluate('''() => {
      const P = window.__mapPoc;
      const keys = [...P.petMarkers.keys()];
      if (!keys.length) return { skip: 'no pet' };
      const k = keys[0], sp = P.petMarkers.get(k).species;
      const before = P.state.pets.length;
      const rnd = Math.random;
      Math.random = () => sp.chance + 0.10;
      P.tryCatch(k);
      Math.random = rnd;
      return { before: before, after: P.state.pets.length,
               toast: document.getElementById('toast').textContent };
    }''')
    check('无加成时同一随机数确实捕捉失败（A/B 反证 +15% 生效）',
          (not nob.get('skip')) and nob['after'] == nob['before'], nob)

    # ---- 技术债 ----
    cache = page.evaluate('''() => {
      const P = window.__mapPoc;
      const v = [...P.tileCache().values()];
      return { n: v.length, types: [...new Set(v.map(x => typeof x))],
               allCanvas: v.every(x => x && x.tagName === 'CANVAS'),
               hasString: v.some(x => typeof x === 'string'), max: P.TILE_CACHE_MAX };
    }''')
    check('瓦片缓存改存离屏 canvas 引用（不再存 base64 dataURL），LRU 上限 240',
          cache['n'] > 0 and cache['allCanvas'] and not cache['hasString'] and cache['max'] == 240, cache)
    thr = page.evaluate('''() => {
      const P = window.__mapPoc;
      const st = P.throttleStats();
      const d = P.CONFIG.DEMO_LATLNG;
      const s0 = { r: st.refreshed, s: st.skipped };
      P.applyPosition(d[0], d[1], 15, false);                 // 位移 0 → 跳过重活
      const s1 = { r: st.refreshed, s: st.skipped };
      P.applyPosition(d[0] + 0.00036, d[1], 15, false);       // 约 40m → 必须刷新
      const s2 = { r: st.refreshed, s: st.skipped };
      P.applyPosition(d[0], d[1], 15, false);                 // 复位（可能被时间兜底刷新）
      return { s0: s0, s1: s1, s2: s2 };
    }''')
    check('定位节流：位移 <15m 且距上次 <3s 时跳过刷宠/POI/重绘',
          thr['s1']['s'] == thr['s0']['s'] + 1 and thr['s1']['r'] == thr['s0']['r'], thr)
    check('定位节流：位移 >15m 时立即重算', thr['s2']['r'] == thr['s1']['r'] + 1, thr)

    src = io.open('index.html', encoding='utf-8').read()
    check('技术债：overlay 不再带 willReadFrequently（只画不读）',
          "overlay.ctx = cv.getContext('2d')" in src
          and "overlay.ctx = cv.getContext('2d', { willReadFrequently: true })" not in src, 'ok')
    check('技术债：瓦片缓存不再 toDataURL，死代码 EVOLVE_LEVEL/evolveTo 已删',
          'tileCache.set(key, processed.toDataURL())' not in src
          and 'EVOLVE_LEVEL' not in src and 'evolveTo' not in src, 'ok')
    check('技术债：战斗用 phase 状态机（IDLE/ACTING/ENDED）替代 setTimeout 链 + onclick 改写',
          "phase: 'IDLE'" in src and "'ACTING'" in src and "'ENDED'" in src
          and 'btnAttack\').onclick' not in src and 'defaultAttack' not in src, 'ok')
