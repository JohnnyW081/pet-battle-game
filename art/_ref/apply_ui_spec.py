# -*- coding: utf-8 -*-
"""把 pixel-pet-art 规范接进 index.html：SPRITE_DATA 重同步 + FRAMES_DATA 内嵌 +
整数倍显示/锚点 + 多帧动画（idle/attack/hit）。幂等失败即报错，不静默跳过。
用法：python art/_ref/apply_ui_spec.py
"""
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HTML = os.path.join(ROOT, 'index.html')

src = io.open(HTML, encoding='utf-8').read()
orig_len = len(src)


def sub(old, new, note):
    global src
    n = src.count(old)
    if n != 1:
        raise SystemExit('替换锚点命中 %d 次（应为 1）: %s' % (n, note))
    src = src.replace(old, new, 1)


# ---------- 1. SPRITE_DATA 重同步 + FRAMES_DATA 内嵌 ----------
sprites = json.load(io.open(os.path.join(ROOT, 'art', 'sprites.json'), encoding='utf-8'))
frames = json.load(io.open(os.path.join(ROOT, 'art', 'frames.json'), encoding='utf-8'))
sp_json = json.dumps(sprites, ensure_ascii=False, separators=(',', ':'))
fr_json = json.dumps(frames, ensure_ascii=False, separators=(',', ':'))

start = src.index('  const SPRITE_DATA = ')
end = src.index('\n', start)
src = (src[:start] +
       '  const SPRITE_DATA = ' + sp_json + ';\n'
       '\n'
       '  /* 多帧动画数据（来自 art/frames.json，构建时内嵌，运行时不 fetch）\n'
       '     idle 4 帧 / attack 4 帧 / hit 1 帧，每帧 32×32 字符网格 + 同调色盘 */\n'
       '  const FRAMES_DATA = ' + fr_json + ';' +
       src[end:])

# ---------- 2. 整数倍显示 + 去 CSS 派生动画 ----------
sub('  .pet-card img { width:32px; height:32px; image-rendering:pixelated; animation:idleBob 2.4s steps(1) infinite; }',
    '  .pet-card img { width:32px; height:32px; image-rendering:pixelated; }',
    'pet-card img 32px')
sub('  .dex-item img { width:48px; height:48px; image-rendering:pixelated; animation:idleBob 2.8s steps(1) infinite; }',
    '  .dex-item img { width:64px; height:64px; image-rendering:pixelated; }',
    'dex-item img 48->64')
sub('  .pet-row img { width:44px; height:44px; image-rendering:pixelated; animation:idleBob 2.6s steps(1) infinite; }',
    '  .pet-row img { width:64px; height:64px; image-rendering:pixelated; }',
    'pet-row img 44->64')
sub('  .fighter img { width:64px; height:64px; image-rendering:pixelated; animation:idleBob 2.2s steps(1) infinite; }',
    '  .fighter img { width:64px; height:64px; image-rendering:pixelated; }',
    'fighter img 去 idleBob')
sub('  /* 精灵待机：1px 上下呼吸（像素跳帧，不用平滑过渡） */\n'
    '  @keyframes idleBob { 0%, 49% { transform:translateY(0); } 50%, 100% { transform:translateY(-1px); } }',
    '  /* 精灵待机呼吸改由 art/frames.json 的 idle 帧驱动（见 startIdleLoop），\n'
    '     不再用 CSS transform 位移，避免脚底基线被平移出锚点 y=30 */',
    'idleBob keyframes')
sub('  .marker-pet { width:44px; height:44px; background:none; border:none;\n'
    '                image-rendering:pixelated; filter:drop-shadow(0 3px 3px rgba(0,0,0,.7));\n'
    '                animation:idleBobMarker 2.4s steps(1) infinite; }\n'
    '  .marker-pet.hl { animation:idleBobMarker 2.4s steps(1) infinite, hlRing 1.2s steps(1) 1; }',
    '  .marker-pet { width:64px; height:64px; background:none; border:none;\n'
    '                image-rendering:pixelated; filter:drop-shadow(0 3px 3px rgba(0,0,0,.7)); }\n'
    '  .marker-pet.hl { animation:hlRing 1.2s steps(1) 1; }',
    'marker-pet 44->64 + 去 idleBobMarker')
sub('  @keyframes idleBobMarker { 0%, 49% { translate:0 0; } 50%, 100% { translate:0 -1px; } }\n', '', 'idleBobMarker keyframes')
sub('  .marker-me { width:26px; height:26px; background:none; border:none; image-rendering:pixelated; }',
    '  .marker-me { width:32px; height:32px; background:none; border:none; image-rendering:pixelated; }',
    'marker-me 26->32')

# ---------- 3. CONFIG：帧动画参数 ----------
sub('    /* 待机眨眼：每 3.6s 眨 130ms（帧由 32×32 网格的白色眼睛像素改描边色派生） */\n'
    '    IDLE_BLINK_MS: 3600,\n'
    '    IDLE_BLINK_HOLD_MS: 130,',
    '    /* 多帧动画（art/frames.json）：idle 4 帧循环 / attack 4 帧出手 / hit 1 帧白闪 */\n'
    '    IDLE_FPS: 4,\n'
    '    ATTACK_FPS: 8,\n'
    '    HIT_HOLD_MS: 120,\n'
    '    ACTION_STEP_MS: 660,      // 一次行动（attack→hit）播完再进下一步，避免动画被下一步覆盖\n'
    '    SPRITE_DISPLAY: 64,       // 宠物显示尺寸：只允许整数倍 32 / 64 / 96',
    'CONFIG 帧动画参数')

# ---------- 4. 渲染核心：帧缓存 + idle/attack/hit ----------
OLD_ANIM = '''  function spriteDataURL(sp, blink, shiny) {
    const ck = sp.id + (blink ? '#blink' : '') + (shiny ? '#shiny' : '');
    if (spriteCache[ck]) return spriteCache[ck];
    const g = sp.grid, N = g.length, SCALE = 2;
    const pal = shiny ? shinyPalette(sp) : sp.palette;
    const cv = document.createElement('canvas');
    cv.width = N * SCALE; cv.height = N * SCALE;
    const ctx = cv.getContext('2d');
    for (let y = 0; y < N; y++) {
      const row = g[y] || '';
      for (let x = 0; x < row.length; x++) {
        let ch = row[x];
        if (!ch || ch === '.' || ch === ' ') continue;
        if (blink && ch === '4') ch = '1';
        const col = pal[ch];
        if (!col) continue;
        ctx.fillStyle = col;
        ctx.fillRect(x * SCALE, y * SCALE, SCALE, SCALE);
      }
    }
    spriteCache[ck] = cv.toDataURL();
    return spriteCache[ck];
  }

  /* 待机眨眼：全局定时器只改 img.src（dataURL 已缓存），不重建 DOM、不碰 overlay */
  let blinkOn = false;
  function setBlink(on) {
    blinkOn = on;
    const nodes = document.querySelectorAll('img[data-sid]');
    for (let i = 0; i < nodes.length; i++) {
      const sp = SPECIES_BY_ID[nodes[i].dataset.sid];
      if (!sp) continue;
      nodes[i].src = spriteDataURL(sp, on);
    }
  }
  function startBlinkLoop() {
    if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    setInterval(function () {
      if (document.visibilityState !== 'visible' || !document.querySelector('img[data-sid]')) return;
      setBlink(true);
      setTimeout(function () { setBlink(false); }, CONFIG.IDLE_BLINK_HOLD_MS);
    }, CONFIG.IDLE_BLINK_MS);
  }'''

NEW_ANIM = '''  /* 帧缓存：key = sid|state|idx[#shiny]，同一帧只画一次 canvas */
  const frameCache = {};
  const FRAME_SCALE = 2;                    // 32×32 网格 → 64×64 canvas（2× 整数倍）
  function spriteFrameURL(sid, state, idx, shiny) {
    const ck = sid + '|' + state + '|' + idx + (shiny ? '#shiny' : '');
    if (frameCache[ck]) return frameCache[ck];
    const sp = SPECIES_BY_ID[sid];
    const fd = FRAMES_DATA[sid];
    let g = fd && fd[state] && fd[state][idx];
    if (!g) g = (sp && sp.grid) || (fd && fd.idle && fd.idle[0]);
    if (!g) return '';
    const N = g.length, SCALE = FRAME_SCALE;
    const pal = shiny ? shinyPalette(sp) : (sp ? sp.palette : {});
    const cv = document.createElement('canvas');
    cv.width = N * SCALE; cv.height = N * SCALE;
    const ctx = cv.getContext('2d');
    for (let y = 0; y < N; y++) {
      const row = g[y] || '';
      for (let x = 0; x < row.length; x++) {
        const ch = row[x];
        if (!ch || ch === '.' || ch === ' ') continue;
        const col = pal[ch];
        if (!col) continue;
        ctx.fillStyle = col;
        ctx.fillRect(x * SCALE, y * SCALE, SCALE, SCALE);
      }
    }
    frameCache[ck] = cv.toDataURL();
    return frameCache[ck];
  }

  /* 兼容旧接口（verify/旧调用方）：blink=true 映射到 idle_2（眨眼帧），shiny 走异色调色盘 */
  function spriteDataURL(sp, blink, shiny) {
    if (!sp) return '';
    return spriteFrameURL(sp.id, 'idle', blink ? 2 : 0, !!shiny);
  }

  /* 显示尺寸/锚点：宠物只允许整数倍（32 / 64 / 96），脚底 y=30/32 落底边 → 底边居中锚点 */
  const PET_DISPLAY = CONFIG.SPRITE_DISPLAY;
  const PET_ANCHOR = [PET_DISPLAY / 2, PET_DISPLAY * 30 / 32];   // [32, 60]
  const REDUCED_MOTION = !!(window.matchMedia &&
    window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  const animLog = [];                       // 验证钩子：记录播放过的 attack/hit
  let idleFrame = 0;

  /* idle 帧数：取所有物种 idle 帧数的最大值（当前 4） */
  const IDLE_FRAMES = (function () {
    let n = 0;
    Object.keys(FRAMES_DATA).forEach(function (k) {
      const arr = FRAMES_DATA[k] && FRAMES_DATA[k].idle;
      if (arr) n = Math.max(n, arr.length);
    });
    return n || 1;
  })();

  /* 给 img 设置某物种的 idle 帧（不动 animLock 中的元素：攻击/受击演出优先） */
  function setIdleFrame(el) {
    if (!el || !el.dataset.sid || el.dataset.animLock === '1') return;
    el.src = spriteFrameURL(el.dataset.sid, 'idle', idleFrame, el.dataset.shiny === '1');
    el.dataset.frame = 'idle';
  }
  /* 面板/列表里的精灵图统一入口：写 data-sid/data-shiny，非动画锁定态直接落到 idle 帧 */
  function setSpriteImg(el, sid, shiny) {
    if (!el) return;
    el.dataset.sid = sid;
    el.dataset.shiny = shiny ? '1' : '0';
    setIdleFrame(el);
  }

  /* idle 轮播：只改已缓存 dataURL 的 img.src（不重建 DOM、不碰 Leaflet overlay） */
  function startIdleLoop() {
    if (REDUCED_MOTION) return;             // 系统要求减弱动效 → 固定 idle_0
    setInterval(function () {
      if (document.visibilityState !== 'visible') return;
      if (!document.querySelector('img[data-sid]')) return;
      idleFrame = (idleFrame + 1) % IDLE_FRAMES;
      const nodes = document.querySelectorAll('img[data-sid]');
      for (let i = 0; i < nodes.length; i++) setIdleFrame(nodes[i]);
      /* marker 的 <img> 由 Leaflet 持有：同步 iconUrl，marker 被重建时仍是当前帧 */
      petMarkers.forEach(function (info) {
        const el = info.marker.getElement && info.marker.getElement();
        const im = el && (el.tagName === 'IMG' ? el : el.querySelector('img'));
        if (im) setIdleFrame(im);
        const opt = info.marker.options && info.marker.options.icon && info.marker.options.icon.options;
        if (opt) opt.iconUrl = spriteFrameURL(info.species.id, 'idle', idleFrame, !!info.shiny);
      });
    }, Math.round(1000 / CONFIG.IDLE_FPS));
  }

  /* 对战/遭遇面板的当前精灵 img（_fxHosts: my/enemy → 容器 id） */
  function hostImg(side) {
    const id = _fxHosts[side];
    const host = id && document.getElementById(id);
    return host && host.querySelector('img');
  }

  /* attack：4 帧播一遍（约 500ms），结束后回到 idle 并解锁；不改任何结算数据 */
  function playAttackFrames(img, sid, shiny, done) {
    const fd = FRAMES_DATA[sid];
    const n = (fd && fd.attack && fd.attack.length) || 0;
    if (!img || !n || REDUCED_MOTION) { if (done) setTimeout(done, 0); return; }
    const per = Math.round(1000 / CONFIG.ATTACK_FPS);
    img.dataset.animLock = '1';
    img.dataset.frame = 'attack';
    animLog.push({ kind: 'attack', sid: sid, shiny: !!shiny, frames: n, t: Date.now() });
    for (let i = 0; i < n; i++) {
      setTimeout(function () {
        if (img.dataset.animLock !== '1') return;
        img.src = spriteFrameURL(sid, 'attack', i, !!shiny);
      }, i * per);
    }
    setTimeout(function () {
      img.dataset.animLock = '0';
      setIdleFrame(img);
      if (done) done();
    }, n * per);
  }

  /* hit：白色剪影 1 帧保持 HIT_HOLD_MS（容器震动/闪白仍走 CSS hitShake/hitFlash） */
  function playHitFrame(img, sid, shiny) {
    const fd = FRAMES_DATA[sid];
    if (!img || !fd || !fd.hit || !fd.hit.length || REDUCED_MOTION) return;
    img.dataset.animLock = '1';
    img.dataset.frame = 'hit';
    animLog.push({ kind: 'hit', sid: sid, shiny: !!shiny, t: Date.now() });
    img.src = spriteFrameURL(sid, 'hit', 0, !!shiny);
    setTimeout(function () {
      img.dataset.animLock = '0';
      setIdleFrame(img);
    }, CONFIG.HIT_HOLD_MS);
  }

  /* 一次行动的多帧演出：攻击方 attack → 命中则受击方 hit（与 phase 状态机解耦） */
  function playMoveFrames(attacker, defender, hit) {
    if (!attacker || REDUCED_MOTION) return;
    const aImg = hostImg(attacker.isMine ? 'my' : 'enemy');
    if (!aImg) return;
    const dImg = defender ? hostImg(defender.isMine ? 'my' : 'enemy') : null;
    const aSid = aImg.dataset.sid || (attacker.sp && attacker.sp.id);
    const dSid = dImg && (dImg.dataset.sid || (defender.sp && defender.sp.id));
    playAttackFrames(aImg, aSid, aImg.dataset.shiny === '1', function () {
      if (hit && dImg) playHitFrame(dImg, dSid, dImg.dataset.shiny === '1');
    });
  }'''

sub(OLD_ANIM, NEW_ANIM, 'spriteDataURL + blink → 帧动画核心')

# ---------- 5. performAction 挂多帧演出（结算逻辑不变） ----------
sub('''    move.curPp = Math.max(0, move.curPp - 1);
    if (move.category === 'status') {
      logAction(attacker.name + ' 使用了 ' + move.name + '！');
      applyStatusMove(attacker, move, logAction);
      return false;
    }''',
    '''    move.curPp = Math.max(0, move.curPp - 1);
    if (move.category === 'status') {
      logAction(attacker.name + ' 使用了 ' + move.name + '！');
      playMoveFrames(attacker, defender, false);      // 变化招也播 attack 帧
      applyStatusMove(attacker, move, logAction);
      return false;
    }''',
    'performAction 变化招动画')
sub('''      logAction(attacker.name + ' 的 ' + move.name + ' 未命中！');
      battleFx(_fxHosts[defender.isMine ? 'my' : 'enemy'], 0, 1, { miss: true });
      return false;''',
    '''      logAction(attacker.name + ' 的 ' + move.name + ' 未命中！');
      battleFx(_fxHosts[defender.isMine ? 'my' : 'enemy'], 0, 1, { miss: true });
      playMoveFrames(attacker, defender, false);      // 未命中：只播攻击方 attack
      return false;''',
    'performAction 未命中动画')
sub('''    battleFx(_fxHosts[defender.isMine ? 'my' : 'enemy'], res.dmg, res.mult, { crit: res.crit });
    sfx('hit');''',
    '''    battleFx(_fxHosts[defender.isMine ? 'my' : 'enemy'], res.dmg, res.mult, { crit: res.crit });
    playMoveFrames(attacker, defender, true);         // 命中：attack → 受击方 hit 剪影
    sfx('hit');''',
    'performAction 命中动画')

# ---------- 6. 行动间隔 480 → ACTION_STEP_MS（动画播完再走下一步） ----------
assert src.count('setTimeout(nextStep, 480);') == 2
src = src.replace('setTimeout(nextStep, 480);', 'setTimeout(nextStep, CONFIG.ACTION_STEP_MS);')

# ---------- 7. 各处显示尺寸 / 帧入口 ----------
sub('''    const icon = L.icon({
      iconUrl: spriteDataURL(sp, false, build.shiny), iconSize: [44, 44], iconAnchor: [22, 22],''',
    '''    const icon = L.icon({
      iconUrl: spriteFrameURL(sp.id, 'idle', 0, build.shiny),
      iconSize: [PET_DISPLAY, PET_DISPLAY], iconAnchor: PET_ANCHOR,''',
    '地图宠物 marker 64 + 底边居中锚点')
sub("      const meIcon = L.icon({ iconUrl: ME_SPRITE, iconSize: [26, 26], iconAnchor: [13, 13], className: 'marker-me' });",
    "      const meIcon = L.icon({ iconUrl: ME_SPRITE, iconSize: [32, 32], iconAnchor: [16, 16], className: 'marker-me' });",
    '玩家 marker 26->32')
sub('''    document.getElementById('encWildImg').src = spriteDataURL(info.species, false, info.shiny);''',
    '''    setSpriteImg(document.getElementById('encWildImg'), info.species.id, info.shiny);''',
    '遭遇面板野生精灵帧入口')
sub('''      document.getElementById('encMyImg').src = spriteDataURL(e.mySp, false, e.my.shiny);''',
    '''      setSpriteImg(document.getElementById('encMyImg'), e.mySp.id, e.my.shiny);''',
    '遭遇面板出战精灵帧入口')
sub('''    const myImg = document.getElementById('myImg');
    myImg.dataset.sid = mySp.id;
    myImg.src = spriteDataURL(mySp);''',
    '''    const myImg = document.getElementById('myImg');
    setSpriteImg(myImg, mySp.id, !!(battle.my && battle.my.shiny));''',
    '对战我方精灵帧入口')
sub('''    const enImg = document.getElementById('enemyImg');
    enImg.dataset.sid = enSp.id;
    enImg.src = spriteDataURL(enSp);''',
    '''    const enImg = document.getElementById('enemyImg');
    setSpriteImg(enImg, enSp.id, !!battle.enemy.shiny);''',
    '对战敌方精灵帧入口')
sub('''          <img src="${spriteDataURL(it.species, false, it.shiny)}" data-sid="${it.species.id}" alt="">''',
    '''          <img src="${spriteFrameURL(it.species.id, 'idle', idleFrame, it.shiny)}" data-sid="${it.species.id}" data-shiny="${it.shiny ? '1' : '0'}" alt="">''',
    '附近卡片帧入口')
sub('''        <img src="${spriteDataURL(sp)}"${owned ? ` data-sid="${sp.id}"` : ''} alt="">''',
    '''        <img src="${spriteFrameURL(sp.id, 'idle', idleFrame, false)}"${owned ? ` data-sid="${sp.id}"` : ''} alt="">''',
    '图鉴帧入口')
sub('''        <img src="${spriteDataURL(sp, false, p.shiny)}" data-sid="${sp.id}" alt="">''',
    '''        <img src="${spriteFrameURL(sp.id, 'idle', idleFrame, p.shiny)}" data-sid="${sp.id}" data-shiny="${p.shiny ? '1' : '0'}" alt="">''',
    '我的宠物帧入口')

# ---------- 8. 启动 + 调试出口 ----------
sub('    startBlinkLoop();', '    startIdleLoop();', '启动 idle 轮播')
sub('''      spriteDataURL: spriteDataURL, spriteCache: spriteCache,''',
    '''      spriteDataURL: spriteDataURL, spriteCache: spriteCache,
      SPRITE_DATA: SPRITE_DATA, FRAMES_DATA: FRAMES_DATA,
      spriteFrameURL: spriteFrameURL, frameCache: frameCache, animLog: animLog,
      idleFrame: () => idleFrame, IDLE_FRAMES: IDLE_FRAMES,
      PET_DISPLAY: PET_DISPLAY, PET_ANCHOR: PET_ANCHOR,
      ANIM: { IDLE_FPS: CONFIG.IDLE_FPS, ATTACK_FPS: CONFIG.ATTACK_FPS,
              HIT_HOLD_MS: CONFIG.HIT_HOLD_MS, ACTION_STEP_MS: CONFIG.ACTION_STEP_MS },''',
    '调试出口')

# ---------- 9. 残留检查 ----------
for bad in ('startBlinkLoop', 'IDLE_BLINK_MS', 'idleBob', 'iconSize: [44, 44]', 'iconSize: [26, 26]'):
    if bad in src:
        raise SystemExit('残留旧实现: %s' % bad)

io.open(HTML, 'w', encoding='utf-8', newline='\n').write(src)
print('OK  %d -> %d bytes  (+%d)' % (orig_len, len(src), len(src) - orig_len))
print('SPRITE_DATA=%d chars  FRAMES_DATA=%d chars' % (len(sp_json), len(fr_json)))
