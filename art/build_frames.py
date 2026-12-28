#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 art/frames.json + art/preview-frames.html —— 五行精灵多帧动画素材。

基于 art/sprites.json 的基础形态（已对齐锚点 (16,30)）做**确定性程序变换**派生，
不改造型、不新增调色盘颜色（字符仍只用 . 1 2 3 4 5）。

帧设计（全部保持脚底基线 y≈30，容差 ±1px）：
  idle   4 帧：基础 / 呼吸上浮 1px / 眨眼(4 眼白→1 描边) / 点缀 5 上移 1px
  attack 4 帧：蓄力后缩 1px+压暗(3→2) / 蓄力顶点+点缀发光(5→3)
               前冲 1px+亮部闪白(3→4) / 前冲峰值(上移1px)+点缀全亮(5→4)
  hit    1 帧：纯白剪影（所有非透明像素 → 4，含 1 描边；闪烁期间不保留内部明暗）

用法:
    python build_frames.py            # 写 art/frames.json + art/preview-frames.html
    python build_frames.py --json     # 只写 art/frames.json
"""
import json
import os
import sys

N = 32
ANCHOR = (16, 30)
BASE = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------- 变换原语

def shift(grid, dx, dy):
    """整帧整数平移，越界像素丢弃（调用方保证不越界，由 frames-verify 复核）。"""
    out = [['.'] * N for _ in range(N)]
    for y in range(N):
        for x in range(N):
            ch = grid[y][x]
            if ch == '.':
                continue
            nx, ny = x + dx, y + dy
            if 0 <= nx < N and 0 <= ny < N:
                out[ny][nx] = ch
    return [''.join(r) for r in out]


def remap(grid, table):
    """按 {旧字符: 新字符} 重新映射像素（例如 3→2 压暗、4→1 眨眼）。"""
    return [''.join(table.get(ch, ch) for ch in row) for row in grid]


def accent_shift(grid, dy):
    """点缀色 5 整体上移 dy 像素（只允许落到主体色上，不能压到描边行/空位，
    否则会出现「没描边的金色尖」这种脏边），用于点缀微动。"""
    src = [list(r) for r in grid]
    out = [list(r) for r in grid]
    pos = [(x, y) for y in range(N) for x in range(N) if src[y][x] == '5']
    for x, y in pos:
        out[y][x] = '2'  # 原位回填主体色，避免留空洞
    for x, y in pos:
        ny = y + dy
        if 0 <= ny < N and src[ny][x] in '2345':
            out[ny][x] = '5'
        else:
            out[y][x] = '5'
    return [''.join(r) for r in out]


def silhouette(grid):
    """受击剪影：所有非透明像素统一为 4（纯白，含 1 描边）。"""
    return [''.join('.' if ch == '.' else '4' for ch in row) for row in grid]


# ---------------------------------------------------------------- 帧表

def build_frames(sprites):
    frames = {}
    for sp in sprites:
        base = sp['grid']
        sid = sp['id']
        frames[sid] = {
            'anchor': list(ANCHOR),
            'idle': [
                base,                                   # idle_0 基础
                shift(base, 0, -1),                     # idle_1 呼吸上浮 1px
                remap(base, {'4': '1'}),                # idle_2 眨眼（眼白→描边）
                accent_shift(base, -1),                 # idle_3 点缀上移 1px
            ],
            'attack': [
                remap(shift(base, -1, 0), {'3': '2'}),  # attack_0 蓄力后缩+压暗
                remap(shift(base, -1, 0), {'3': '2', '5': '3'}),  # attack_1 蓄力顶点+点缀发光
                remap(shift(base, 1, 0), {'3': '4'}),   # attack_2 前冲+亮部闪白
                remap(shift(base, 1, -1), {'3': '4', '5': '4'}),  # attack_3 前冲峰值
            ],
            'hit': [silhouette(base)],
        }
    return frames


# ---------------------------------------------------------------- 预览页

HTML_TEMPLATE = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>多帧动画预览 · frames.json</title>
<style>
  :root { --bg:#0b1020; --panel:#131b2f; --line:#6b7fa8; --txt:#dbe7ff; }
  * { box-sizing: border-box; }
  body { margin:0; padding:24px; background:var(--bg); color:var(--txt);
         font:14px/1.6 "Segoe UI", "Microsoft YaHei", sans-serif; }
  h1 { font-size:18px; margin:0 0 4px; }
  p.sub { margin:0 0 20px; color:#8fa9d6; font-size:12px; }
  section { background:var(--panel); border:1px solid #24304d; border-radius:10px;
            padding:14px 16px; margin-bottom:14px; }
  h2 { font-size:14px; margin:0 0 10px; display:flex; gap:8px; align-items:center; }
  .sw { width:10px; height:10px; border-radius:2px; }
  .states { display:flex; gap:22px; flex-wrap:wrap; }
  .state { display:flex; flex-direction:column; gap:6px; }
  .state .lab { font-size:11px; color:#8fa9d6; letter-spacing:.5px; }
  .pair { display:flex; gap:10px; align-items:flex-end; }
  canvas { image-rendering: pixelated; image-rendering: crisp-edges;
           background:#05070f; border:1px solid #24304d; border-radius:6px; }
  .cap { font-size:10px; color:#6b7fa8; text-align:center; }
</style>
</head>
<body>
<h1>多帧动画预览 · idle / attack / hit</h1>
<p class="sub">64px(2×) + 96px(3×)，image-rendering: pixelated，深色底 ｜ 数据来自 art/frames.json（离线单文件）</p>
<div id="grid"></div>
<script>
const FRAMES = /*__FRAMES_DATA__*/null;
const PALETTES = /*__PALETTES_DATA__*/null;
const STATE_FPS = { idle: 4, attack: 7, hit: 12 };
const ORDER = ['metal', 'wood', 'water', 'fire', 'earth'];
const NAME = /*__NAMES_DATA__*/null;

function draw(cv, grid, pal) {
  const n = grid.length, px = cv.width / n;
  const g = cv.getContext('2d');
  g.clearRect(0, 0, cv.width, cv.height);
  for (let y = 0; y < n; y++) {
    for (let x = 0; x < n; x++) {
      const ch = grid[y][x];
      if (ch === '.') continue;
      g.fillStyle = pal[ch];
      g.fillRect(x * px, y * px, px, px);
    }
  }
}

function mk(px, frames, pal, fps) {
  const wrap = document.createElement('div');
  const cv = document.createElement('canvas');
  cv.width = cv.height = px;
  const cap = document.createElement('div');
  cap.className = 'cap';
  cap.textContent = px + 'px';
  wrap.appendChild(cv);
  wrap.appendChild(cap);
  let i = 0;
  draw(cv, frames[0], pal);
  setInterval(function () {
    i = (i + 1) % frames.length;
    draw(cv, frames[i], pal);
    cap.textContent = px + 'px · ' + i + '/' + frames.length;
  }, Math.round(1000 / fps));
  return wrap;
}

const root = document.getElementById('grid');
ORDER.forEach(function (id) {
  const fr = FRAMES[id], pal = PALETTES[id];
  const sec = document.createElement('section');
  const h2 = document.createElement('h2');
  const sw = document.createElement('span');
  sw.className = 'sw';
  sw.style.background = pal['2'];
  h2.appendChild(sw);
  h2.appendChild(document.createTextNode(NAME[id] + ' · ' + id + ' · anchor ' + fr.anchor.join(',')));
  sec.appendChild(h2);
  const row = document.createElement('div');
  row.className = 'states';
  ['idle', 'attack', 'hit'].forEach(function (st) {
    const box = document.createElement('div');
    box.className = 'state';
    const lab = document.createElement('div');
    lab.className = 'lab';
    lab.textContent = st.toUpperCase() + ' · ' + fr[st].length + ' 帧';
    const pair = document.createElement('div');
    pair.className = 'pair';
    pair.appendChild(mk(64, fr[st], pal, STATE_FPS[st]));
    pair.appendChild(mk(96, fr[st], pal, STATE_FPS[st]));
    box.appendChild(lab);
    box.appendChild(pair);
    row.appendChild(box);
  });
  sec.appendChild(row);
  root.appendChild(sec);
});
</script>
</body>
</html>
'''


def write_html(frames, sprites, path):
    palettes = {sp['id']: sp['palette'] for sp in sprites}
    names = {sp['id']: sp['name'] for sp in sprites}
    html = (HTML_TEMPLATE
            .replace('/*__FRAMES_DATA__*/null', json.dumps(frames, ensure_ascii=False))
            .replace('/*__PALETTES_DATA__*/null', json.dumps(palettes, ensure_ascii=False))
            .replace('/*__NAMES_DATA__*/null', json.dumps(names, ensure_ascii=False)))
    with open(path, 'w', encoding='utf-8') as f:
        f.write(html)
    print('[html] ->', path)


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    with open(os.path.join(BASE, 'sprites.json'), encoding='utf-8') as f:
        sprites = json.load(f)
    frames = build_frames(sprites)
    out = os.path.join(BASE, 'frames.json')
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(frames, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print('->', out)
    total = 0
    for sid, d in frames.items():
        n = sum(len(d[s]) for s in ('idle', 'attack', 'hit'))
        total += n
        print('%-6s idle=%d attack=%d hit=%d 合计=%d' %
              (sid, len(d['idle']), len(d['attack']), len(d['hit']), n))
    print('总帧数: %d' % total)
    if '--json' not in sys.argv:
        write_html(frames, sprites, os.path.join(BASE, 'preview-frames.html'))


if __name__ == '__main__':
    main()
