# -*- coding: utf-8 -*-
"""手机真机试玩反馈修复（5 项）打补丁脚本。锚点命中数≠1 直接报错，不静默跳过。
用法：python art/_ref/apply_mobile_fix.py
"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HTML = os.path.join(ROOT, 'index.html')
src = io.open(HTML, encoding='utf-8').read()
orig = len(src)


def sub(old, new, note):
    global src
    n = src.count(old)
    if n != 1:
        raise SystemExit('锚点命中 %d 次（应为 1）: %s' % (n, note))
    src = src.replace(old, new, 1)


# ---------- 1. 顶满屏幕（dvh + 固定容器） ----------
sub('  html, body { height:100%; overflow:hidden; background:#05070f; }',
    '  /* 真机竖屏顶满：100dvh 跟随地址栏/工具栏收起展开（不支持时回退 100vh → 100%），\n'
    '     应用容器用 fixed 铺满视口，避免被 body 滚动/安全区挤出黑边 */\n'
    '  html, body { height:100%; height:100vh; height:100dvh; overflow:hidden;\n'
    '               background:#05070f; overscroll-behavior:none; }',
    'html/body 高度')
sub('  #map { position:absolute; inset:0; background:#05070f; }',
    '  #map { position:fixed; inset:0; background:#05070f; }',
    '#map 铺满视口')

# ---------- 4. 玩家定位点 48px ----------
sub('  .marker-me { width:32px; height:32px; background:none; border:none; image-rendering:pixelated; }',
    '  .marker-me { width:48px; height:48px; background:none; border:none; image-rendering:pixelated; }',
    'marker-me 32->48')
sub('    const N = 8, SCALE = 4;\n    const cv = document.createElement(\'canvas\');',
    '    const N = 8, SCALE = 6;        // 8 格 × 6px = 48px 画布（1× 显示 48px，像素块整齐）\n'
    '    const cv = document.createElement(\'canvas\');',
    'ME_SPRITE 4->6')
sub("      const meIcon = L.icon({ iconUrl: ME_SPRITE, iconSize: [32, 32], iconAnchor: [16, 16], className: 'marker-me' });",
    "      const meIcon = L.icon({ iconUrl: ME_SPRITE, iconSize: [48, 48], iconAnchor: [24, 24], className: 'marker-me' });",
    '玩家 marker iconSize 48')

# ---------- 3/5. 缩放与刷宠参数 ----------
sub('    ZOOM_MIN: 15, ZOOM_MAX: 18,',
    '    ZOOM_MIN: 12, ZOOM_MAX: 18,     // z12 可缩看范围（高德 z12 有瓦片），z18 极限放大',
    'ZOOM_MIN 15->12')
sub('    GRID_DEG: 0.002,          // 刷宠网格 ≈ 220m',
    '    GRID_DEG: 0.0011,         // 刷宠网格 ≈ 122m（200m 半径内约 8 格，够铺 5~10 只）',
    'GRID_DEG 0.002->0.0011')
sub('    SPAWN_CHANCE: 0.5,',
    '    SPAWN_CHANCE: 0.85,       // 每格刷出概率\n'
    '    MIN_SPAWN_COUNT: 5,       // 200m 内保底只数（不足按哈希序补足，位置仍落在 200m 内）',
    'SPAWN_CHANCE + MIN_SPAWN_COUNT')

# ---------- 5. 刷宠保底 ----------
sub('''    /* 该区域哈希碰巧一只都没刷出时，保底按哈希序取最近一格 —— 避免"走半天空场" */
    if (!petMarkers.size && cands.length) {
      cands.sort((a, b) => rand01(a.gx, a.gy, 5) - rand01(b.gx, b.gy, 5));
      for (const c of cands) {
        if (cellCooldown.get(c.key) > now) continue;
        addPetMarker(c.key, c.gx, c.gy, c.ll, c.d);
        wanted.add(c.key);
        break;
      }
    }''',
    '''    /* 保底：200m 内不足 MIN_SPAWN_COUNT 只时按哈希序补足 —— 避免"走半天空场"。
       只补位置仍在 200m 内（cands 已过滤）、不在冷却中的格子；已刷出的格不重复加。 */
    if (petMarkers.size < CONFIG.MIN_SPAWN_COUNT && cands.length) {
      const pool = cands
        .filter(c => !petMarkers.has(c.key) && !(cellCooldown.get(c.key) > now))
        .sort((a, b) => (rand01(a.gx, a.gy, 5) - rand01(b.gx, b.gy, 5)) || (a.d - b.d));
      for (const c of pool) {
        if (petMarkers.size >= CONFIG.MIN_SPAWN_COUNT) break;
        addPetMarker(c.key, c.gx, c.gy, c.ll, c.d);
        wanted.add(c.key);
      }
    }''',
    'refreshPets 保底 5 只')

# ---------- 4. 精度圈 ×1.5 ----------
sub('  function applyPosition(lat, lng, accuracy, isDemo) {',
    '''  /* 定位精度圈的视觉半径：真实精度 ×1.5（与 48px 玩家点配套更醒目），最小 15m */
  const ACC_CIRCLE_MULT = 1.5;
  function accCircleRadius(accuracy) {
    return Math.max(accuracy || 20, 10) * ACC_CIRCLE_MULT;
  }

  function applyPosition(lat, lng, accuracy, isDemo) {''',
    'accCircleRadius 助手')
sub('''        radius: Math.max(accuracy || 20, 10), color: '#3b82f6', weight: 1, opacity: 0.55,''',
    '''        radius: accCircleRadius(accuracy), color: '#3b82f6', weight: 2, opacity: 0.7,''',
    '精度圈创建半径')
sub('      meAccCircle.setRadius(Math.max(accuracy || 20, 10));',
    '      meAccCircle.setRadius(accCircleRadius(accuracy));',
    '精度圈更新半径')

# ---------- 1. 视口变化 → invalidateSize + 重铺 overlay ----------
sub("    map.on('resize', () => { scheduleDraw(); });",
    '''    map.on('resize', () => { scheduleDraw(); });

    /* 真机竖屏：地址栏收起/展开、旋屏、软键盘 → 重新量容器并重铺地图与 overlay */
    function syncViewport() {
      if (!map) return;
      map.invalidateSize(false);
      scheduleDraw();
    }
    window.addEventListener('resize', syncViewport);
    window.addEventListener('orientationchange', () => setTimeout(syncViewport, 120));
    if (window.visualViewport) {
      window.visualViewport.addEventListener('resize', syncViewport);
      window.visualViewport.addEventListener('scroll', syncViewport);
    }''',
    '视口变化重铺')

# ---------- 调试出口 ----------
sub('      applyPosition: applyPosition, throttleStats: () => throttleStats,',
    '      applyPosition: applyPosition, throttleStats: () => throttleStats,\n'
    '      meMarker: () => meMarker, meAccCircle: () => meAccCircle,\n'
    '      accCircleRadius: accCircleRadius, ACC_CIRCLE_MULT: ACC_CIRCLE_MULT,',
    '调试出口')

io.open(HTML, 'w', encoding='utf-8', newline='\n').write(src)
print('OK  %d -> %d chars (+%d)' % (orig, len(src), len(src) - orig))
