#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""VIS2 火样例体检：对 vis2_fire_sample.py 产出的 NEW 网格做硬指标 + 风格分析。"""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vis2_fire_sample as V  # noqa: E402

g = V.build_fill()
g = V.auto_outline(g)
rows = V.to_rows(g)

MAP = {'.': ' ', '1': '#', '2': 'o', '3': '+', '4': 'W', '5': '*'}
print('=== NEW fire 32x32 (最近邻 ASCII) ===')
print('    ' + ''.join(str(i % 10) for i in range(32)))
for y, r in enumerate(rows):
    print('%2d  %s' % (y, ''.join(MAP[c] for c in r)))

# --- 指标 ---
errs, cnt, bbox = V.validate(rows)
print('\ncolors:', cnt, 'bbox:', bbox)

# 锚点
xs = [x for r in rows for x, c in enumerate(r) if c != '.']
ys = [y for y, r in enumerate(rows) if any(c != '.' for c in r)]
cx = (min(xs) + max(xs)) / 2.0
print('bbox cx=%.1f (锚点要求 16, 偏差 %.1f)' % (cx, cx - 16))
# 脚底行 30 的中心（真实锚点，不受尾巴影响）
foot = [x for x, c in enumerate(rows[30]) if c != '.']
print('脚底行 y=30: cols %d..%d, center=%.1f' % (min(foot), max(foot), (min(foot) + max(foot)) / 2.0))

# --- 描边厚度（4 邻域）---
thick = []
for y in range(32):
    for x in range(32):
        if rows[y][x] != '1':
            continue
        nb = [rows[y + dy][x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
              if 0 <= x + dx < 32 and 0 <= y + dy < 32]
        if '.' in nb and not any(c in '2345' for c in nb):
            thick.append((x, y))
print('描边厚度 >1px 的点:', thick[:8], '共 %d' % len(thick))

# --- 连通性（4 邻域 flood fill，看主体/尾巴是否连通）---
seen = set()
def flood(sx, sy):
    stack = [(sx, sy)]
    n = 0
    while stack:
        x, y = stack.pop()
        if (x, y) in seen:
            continue
        if not (0 <= x < 32 and 0 <= y < 32):
            continue
        if rows[y][x] == '.':
            continue
        seen.add((x, y))
        n += 1
        stack += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return n

# 从身体中心 (15,22) 起 flood
n_body = flood(15, 22)
total = sum(1 for r in rows for c in r if c != '.')
print('从身体 (15,22) flood 覆盖 %d / %d 非空像素' % (n_body, total))
if n_body != total:
    # 找剩余连通块
    remaining = [(x, y) for y in range(32) for x in range(32)
                 if rows[y][x] != '.' and (x, y) not in seen]
    # 对每个剩余块取代表点
    reps = []
    rs = set(remaining)
    while rs:
        p = next(iter(rs))
        flood(*p)
        reps.append(p)
        rs = set(remaining) - seen
        remaining = list(rs)
    print('  未连通的块代表点:', reps[:6])

# --- 左右镜像对称性（身体部分，忽略右侧尾巴 cols>=23）---
asym = []
for y in range(32):
    for x in range(16):
        a = rows[y][x]
        b = rows[y][31 - x]
        if a != b:
            asym.append((x, y, a, b))
# 只统计身体区 (y<=29, x<=22) 的不对称
body_asym = [(x, y, a, b) for (x, y, a, b) in asym if y <= 29 and x <= 22]
print('身体区(x<=22,y<=29)镜像不对称点: %d 处' % len(body_asym))
for t in body_asym[:12]:
    print('   ', t)

# --- 眼睛视平线 ---
ey = [y for y, r in enumerate(rows) for c in r if c == '4']
print('眼白(4) 所在行: min=%d max=%d' % (min(ey), max(ey)))

# --- 3 米外可读性：把网格降到 ~8px 看剪影 ---
print('\n=== 降采样剪影（每 4px 取 1，看 3 米外轮廓）===')
for y in range(0, 32, 4):
    line = ''
    for x in range(0, 32, 4):
        block = [rows[yy][xx] for yy in (y, y + 1, y + 2, y + 3) for xx in (x, x + 1, x + 2, x + 3)
                 if 0 <= xx < 32 and 0 <= yy < 32]
        line += '#' if any(c != '.' for c in block) else ' '
    print('   ' + line)