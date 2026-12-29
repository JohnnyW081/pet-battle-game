#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""VIS4 候选样图：给火系出 3 个不同方向的候选（不改 sprites.json/frames.json）。

A = 宝可梦式夸张萌系（大头/小身/大眼/圆润 + 三瓣焰冠）
B = Tuxemon 式有角有尾的小怪兽（棱角/长身/角/焰尾，更「怪物」）
C = 现有 v3 轮廓 + 双档明暗 + 更干净的轮廓线

硬指标：32x32、透明底、四邻域 1px 深色有色描边、5 色契约
（1 描边 / 2 主色 / 3 亮部 / 4 眼白 / 5 点缀）、脚底 y=30、锚点 (16,30)。
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PAL = {'1': '#7c2d12', '2': '#f97316', '3': '#fdba74', '4': '#ffffff', '5': '#fde047'}
BG = '#0B1020'
W = H = 32


def blank():
    return [['.' for _ in range(W)] for _ in range(H)]


def put(g, x, y, c):
    if 0 <= x < W and 0 <= y < H:
        g[y][x] = c


def span(g, y, x0, x1, c='2'):
    for x in range(x0, x1 + 1):
        put(g, x, y, c)


def sym(g, y, x0, x1, c='2'):
    """左半 (x0..x1) 及其镜像（轴 col 15|16 之间）。"""
    span(g, y, x0, x1, c)
    span(g, y, 31 - x1, 31 - x0, c)


def auto_outline(g):
    """填充外 4 邻域补 1 描边（只填 '.' 位置）。"""
    add = []
    for y in range(H):
        for x in range(W):
            if g[y][x] != '.':
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < W and 0 <= ny < H and g[ny][nx] != '.':
                    add.append((x, y))
                    break
    for x, y in add:
        g[y][x] = '1'
    return g


def to_rows(g):
    return [''.join(r) for r in g]


def validate(rows):
    errs = []
    if len(rows) != 32:
        errs.append('行数 != 32')
    for i, r in enumerate(rows):
        if len(r) != 32:
            errs.append('行宽 != 32')
        if set(r) - set('.12345'):
            errs.append('非法字符')
    cnt = {c: sum(r.count(c) for r in rows) for c in '12345'}
    for c in '12345':
        if cnt[c] == 0:
            errs.append('色 %s 未用' % c)
    xs = [x for r in rows for x, ch in enumerate(r) if ch != '.']
    ys = [y for y, r in enumerate(rows) if any(ch != '.' for ch in r)]
    bb = (min(xs), min(ys), max(xs), max(ys))
    if bb[0] < 1 or bb[1] < 1 or bb[2] > 30 or bb[3] > 30:
        errs.append('留边/越界 %s' % (bb,))
    if bb[3] != 30:
        errs.append('脚底 y=%d != 30' % bb[3])
    foot = [x for x, c in enumerate(rows[30]) if c != '.']
    if abs((min(foot) + max(foot)) / 2.0 - 16) > 1:
        errs.append('脚底未居中')
    # 描边厚度
    for y in range(32):
        for x in range(32):
            if rows[y][x] != '1':
                continue
            nb = [rows[y + dy][x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                  if 0 <= x + dx < 32 and 0 <= y + dy < 32]
            if '.' in nb and not any(c in '2345' for c in nb):
                errs.append('粗描边 (%d,%d)' % (x, y))
    return errs, cnt, bb


def eyes(g, x0, x1, y0=14, y1=17, pupil_col=10):
    """4x4 眼：眼白 + 内视瞳孔。"""
    for y in range(y0, y1 + 1):
        span(g, y, x0, x1, '4')
        span(g, y, 31 - x1, 31 - x0, '4')
    for y in (y0 + 1, y0 + 2):
        put(g, pupil_col, y, '1')
        put(g, 31 - pupil_col, y, '1')


# ============================================================ 候选 A：宝可梦式夸张萌系
def cand_a():
    g = blank()
    # 三瓣焰冠（比 v3 更饱满、焰芯更大）
    for y, (a, b) in [(2, (14, 17)), (3, (13, 18)), (4, (12, 19)), (5, (12, 19)),
                      (6, (12, 19)), (7, (11, 20)), (8, (11, 20)), (9, (11, 20))]:
        sym(g, y, a, b)
    for y, (a, b) in [(3, (9, 11)), (4, (8, 12)), (5, (8, 12)), (6, (8, 12)),
                      (7, (8, 12)), (8, (8, 12)), (9, (8, 12))]:
        sym(g, y, a, b)
    # 大焰芯（黄）
    for y, (a, b) in [(3, (14, 17)), (4, (13, 18)), (5, (13, 18)), (6, (13, 18)),
                      (7, (13, 18)), (8, (13, 18))]:
        sym(g, y, a, b, '5')
    for y, (a, b) in [(4, (9, 11)), (5, (9, 11)), (6, (9, 11))]:
        sym(g, y, a, b, '5')
    # 大圆头（更圆、更大）
    head = {9: (11, 20), 10: (9, 22), 11: (7, 24), 12: (6, 25), 13: (6, 25),
            14: (6, 25), 15: (6, 25), 16: (6, 25), 17: (6, 25), 18: (7, 24),
            19: (9, 22), 20: (10, 21), 21: (12, 19)}
    for y, (a, b) in head.items():
        sym(g, y, a, b)
    # 矮胖身
    body = {21: (12, 19), 22: (12, 19), 23: (12, 19), 24: (12, 19), 25: (12, 19),
            26: (12, 19), 27: (13, 18), 28: (13, 18), 29: (13, 18)}
    for y, (a, b) in body.items():
        sym(g, y, a, b)
    # 小脚
    for y in (28, 29):
        span(g, y, 12, 15)
        span(g, y, 16, 19)
    # 大眼 4x4
    eyes(g, 9, 12)
    # 弯嘴（3px 弧）
    put(g, 14, 20, '1'); put(g, 15, 21, '1'); put(g, 16, 20, '1')
    # 亮部（左上大块受光面）
    for y, (a, b) in [(11, (8, 10)), (12, (7, 9)), (13, (7, 9)), (14, (7, 8)),
                      (15, (7, 8)), (22, (13, 14)), (23, (13, 14)), (24, (13, 14))]:
        for x in range(a, b + 1):
            if g[y][x] == '2':
                put(g, x, y, '3')
    # 焰尾
    tail = {19: (24, 26), 20: (23, 27), 21: (22, 28), 22: (22, 28), 23: (22, 27),
            24: (22, 26), 25: (23, 25), 26: (24, 24)}
    for y, (a, b) in tail.items():
        span(g, y, a, b)
    for x, y in [(25, 20), (25, 21), (24, 22), (26, 22), (24, 23), (25, 23), (24, 24)]:
        if g[y][x] == '2':
            put(g, x, y, '5')
    return g


# ============================================================ 候选 B：Tuxemon 式有角小怪兽
def cand_b():
    g = blank()
    # 角：头顶两根尖角（棱角分明）
    for y, (a, b) in [(2, (14, 15)), (3, (13, 16)), (4, (12, 17)), (5, (11, 18)),
                      (6, (11, 18)), (7, (10, 19)), (8, (10, 19))]:
        sym(g, y, a, b)
    # 角金边
    for y, (a, b) in [(2, (14, 15)), (3, (14, 15)), (4, (13, 16)), (5, (13, 16))]:
        sym(g, y, a, b, '5')
    # 方头（棱角，下颌方）
    head = {8: (11, 20), 9: (9, 22), 10: (8, 23), 11: (7, 24), 12: (6, 25),
            13: (6, 25), 14: (6, 25), 15: (6, 25), 16: (7, 24), 17: (8, 23),
            18: (10, 21), 19: (11, 20), 20: (12, 19)}
    for y, (a, b) in head.items():
        sym(g, y, a, b)
    # 颊甲（硬边高光，强调棱角）
    for y, (a, b) in [(12, (6, 7)), (13, (6, 7)), (14, (6, 7)), (15, (6, 7))]:
        for x in range(a, b + 1):
            if g[y][x] == '2':
                put(g, x, y, '3')
    for y, (a, b) in [(12, (24, 25)), (13, (24, 25)), (14, (24, 25)), (15, (24, 25))]:
        for x in range(a, b + 1):
            if g[y][x] == '2':
                put(g, x, y, '3')
    # 长身（更瘦长，有怪物感）
    body = {20: (12, 19), 21: (11, 20), 22: (11, 20), 23: (11, 20), 24: (11, 20),
            25: (11, 20), 26: (12, 19), 27: (12, 19), 28: (13, 18), 29: (13, 18)}
    for y, (a, b) in body.items():
        sym(g, y, a, b)
    # 手臂（短粗，从身体伸出）
    for y in (22, 23, 24):
        span(g, y, 9, 11)
        span(g, y, 20, 22)
    for y in (25, 26):
        span(g, y, 10, 12)
        span(g, y, 19, 21)
    # 脚
    for y in (28, 29):
        span(g, y, 12, 15)
        span(g, y, 16, 19)
    # 眼 4x4（更窄长，显凶）
    eyes(g, 9, 12, y0=14, y1=17, pupil_col=10)
    # 凶嘴（下撇）
    put(g, 13, 19, '1'); put(g, 14, 20, '1'); put(g, 15, 20, '1'); put(g, 16, 19, '1')
    # 焰尾（更长更翘）
    tail = {18: (24, 27), 19: (23, 28), 20: (22, 29), 21: (22, 29), 22: (21, 28),
            23: (21, 27), 24: (21, 26), 25: (22, 25), 26: (23, 24)}
    for y, (a, b) in tail.items():
        span(g, y, a, b)
    for x, y in [(26, 19), (26, 20), (25, 21), (27, 21), (25, 22), (26, 22),
                 (25, 23), (26, 23), (25, 24)]:
        if g[y][x] == '2':
            put(g, x, y, '5')
    return g


# ============================================================ 候选 C：v3 轮廓 + 双档明暗
def cand_c():
    g = blank()
    # 三瓣焰冠（v3 原样）
    for y, (a, b) in [(3, (15, 16)), (4, (14, 17)), (5, (13, 18)), (6, (13, 18)),
                      (7, (12, 19)), (8, (12, 19)), (9, (12, 19))]:
        sym(g, y, a, b)
    for y, (a, b) in [(4, (9, 10)), (5, (8, 11)), (6, (8, 11)), (7, (8, 11)),
                      (8, (8, 11)), (9, (8, 11))]:
        sym(g, y, a, b)
    for y, (a, b) in [(4, (15, 16)), (5, (14, 17)), (6, (14, 17)), (7, (14, 17)),
                      (7, (15, 16)), (8, (14, 17))]:
        sym(g, y, a, b, '5')
    for y, (a, b) in [(4, (9, 10)), (5, (9, 10)), (6, (9, 10))]:
        sym(g, y, a, b, '5')
    # v3 头
    head = {10: (11, 20), 11: (9, 22), 12: (8, 23), 13: (8, 23), 14: (7, 24),
            15: (7, 24), 16: (7, 24), 17: (7, 24), 18: (8, 23), 19: (8, 23),
            20: (10, 21)}
    for y, (a, b) in head.items():
        sym(g, y, a, b)
    body = {20: (10, 21), 21: (10, 21), 22: (10, 21), 23: (10, 21), 24: (10, 21),
            25: (10, 21), 26: (10, 21), 27: (11, 20), 28: (11, 20)}
    for y, (a, b) in body.items():
        sym(g, y, a, b)
    for y in (28, 29):
        span(g, y, 12, 15)
        span(g, y, 16, 19)
    eyes(g, 9, 12)
    put(g, 15, 21, '1')
    # 双档明暗：亮部(3) 左上 + 暗部(1) 右下（暗部只放在**身体内部**，
    # 贴着右侧轮廓内缩 1px，避免与外描边挤成 2px 粗）
    for y, (a, b) in [(10, (11, 12)), (11, (10, 11)), (12, (9, 10)), (13, (8, 9)),
                      (14, (8, 9)), (15, (8, 9))]:
        for x in range(a, b + 1):
            if g[y][x] == '2':
                put(g, x, y, '3')
    # 暗档：沿头/身右侧轮廓内缩 1px（right_edge-1）
    shadow = {10: 19, 11: 21, 12: 22, 13: 22, 14: 23, 15: 23, 16: 23, 17: 23,
              18: 22, 19: 22, 20: 20, 21: 20, 22: 20, 23: 20, 24: 20, 25: 20,
              26: 20, 27: 19, 28: 19}
    for y, x in shadow.items():
        if g[y][x] == '2':
            put(g, x, y, '1')
    # 焰尾
    tail = {18: (24, 26), 19: (23, 27), 20: (22, 28), 21: (22, 28), 22: (22, 27),
            23: (22, 26), 24: (23, 25), 25: (24, 24)}
    for y, (a, b) in tail.items():
        span(g, y, a, b)
    for x, y in [(25, 19), (25, 20), (24, 21), (26, 21), (24, 22), (25, 22),
                 (24, 23), (25, 23), (24, 24)]:
        if g[y][x] == '2':
            put(g, x, y, '5')
    return g


CANDS = [('A', '宝可梦式夸张萌系', cand_a),
         ('B', 'Tuxemon 式有角小怪兽', cand_b),
         ('C', 'v3 轮廓 + 双档明暗', cand_c)]


def render(rows, size):
    from PIL import Image
    img = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
    px = img.load()
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != '.':
                c = PAL[ch]
                px[x, y] = (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16), 255)
    return img.resize((size, size), Image.NEAREST)


def make_sample(new_rows, out_png, tag):
    from PIL import Image, ImageDraw
    old = json.load(open(os.path.join(HERE, 'sprites.json'), encoding='utf-8'))
    old_fire = [s for s in old if s['id'] == 'fire'][0]
    old_rows = old_fire['grid']
    sizes = [32, 64, 128]
    pad, gap = 16, 24
    row_h = max(sizes) + pad * 2
    Wt = 120 + sum(pad + s + pad for s in sizes)
    Ht = row_h * 2 + 40
    img = Image.new('RGBA', (Wt, Ht), BG)
    d = ImageDraw.Draw(img)
    for i, (label, rows) in enumerate((('OLD', old_rows), ('NEW ' + tag, new_rows))):
        y0 = i * row_h
        d.text((14, y0 + 20), label, fill='#8FA9D6')
        x = 120
        for s in sizes:
            img.paste(render(rows, s), (x + pad, y0 + pad + (128 - s) // 2))
            d.text((x + pad, y0 + pad - 12), '%dpx' % s, fill='#6B7FA8')
            x += pad + s + pad
    img.save(out_png)
    return Wt, Ht


def ascii_grid(rows):
    MAP = {'.': ' ', '1': '#', '2': 'o', '3': '+', '4': 'W', '5': '*'}
    out = ['    ' + ''.join(str(i % 10) for i in range(32))]
    for y, r in enumerate(rows):
        out.append('%2d  %s' % (y, ''.join(MAP[c] for c in r)))
    return '\n'.join(out)


def main():
    report = []
    for tag, desc, fn in CANDS:
        g = fn()
        g = auto_outline(g)
        rows = to_rows(g)
        errs, cnt, bb = validate(rows)
        out = os.path.join(HERE, 'vis4-fire-cand-%s.png' % tag)
        make_sample(rows, out, tag)
        report.append('=' * 60)
        report.append('候选 %s：%s' % (tag, desc))
        report.append('palette: %s' % PAL)
        report.append('colors 1:%d 2:%d 3:%d 4:%d 5:%d  bbox=%s' %
                      (cnt['1'], cnt['2'], cnt['3'], cnt['4'], cnt['5'], bb))
        report.append('校验: %s' % ('通过' if not errs else '失败 %d: %s' % (len(errs), errs[:4])))
        report.append(ascii_grid(rows))
        report.append('sample: %s' % out)
        print('cand', tag, 'errs=', len(errs), 'bbox=', bb)
    with io.open(os.path.join(HERE, '_vis4_candidates.txt'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(report))
    print('report -> art/_vis4_candidates.txt')


if __name__ == '__main__':
    main()