#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""火系样例 v2（我手动调版）：在 ARTworker 的 build_fill 基础上改 3 处
   1) 眼睛缩成 2 格宽、视平线下移到 y=14..16（与五行统一视平线 y=15 对齐）
   2) 脸去掉「鼻子/嘴」的深色点（原来像鼻子/皱眉），只留干净小脸
   3) body 去掉大片亮色「肚皮」，亮部收到左上受光面
用法: python art/vis2_fire_v2.py   → 重新生成 art/vis2-fire-sample.png（OLD vs NEW v2）
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vis2_fire_sample as base

W = base.W


def build_fill_v2():
    g = base.blank()
    # ---- 火焰冠（中央主尖 + 左右两瓣，尖顶、瓣间 3px 凹口）----
    central = [(3, (13, 15)), (4, (12, 15)), (5, (11, 15)), (6, (11, 15)),
               (7, (11, 15)), (8, (11, 15)), (9, (11, 15))]
    for y, (a, b) in central:
        base.sym_span(g, y, a, b)
    side = [(4, (6, 7)), (5, (5, 7)), (6, (5, 7)), (7, (5, 7)), (8, (5, 9))]
    for y, (a, b) in side:
        base.sym_span(g, y, a, b)
    # 焰芯（黄）
    for y, (a, b) in [(4, (14, 15)), (5, (13, 15)), (6, (12, 15)),
                      (7, (12, 15)), (8, (12, 15))]:
        base.sym_span(g, y, a, b, '5')
    for y, (a, b) in [(6, (6, 7)), (7, (6, 7)), (8, (7, 8))]:
        base.sym_span(g, y, a, b, '5')
    # ---- 头部 rows 9..20 ----
    head = {9: (9, 15), 10: (10, 15), 11: (9, 15), 12: (9, 15), 13: (9, 15),
            14: (9, 15), 15: (9, 15), 16: (9, 15), 17: (9, 15), 18: (10, 15),
            19: (11, 15), 20: (12, 15)}
    for y, (a, b) in head.items():
        base.sym_span(g, y, a, b)
    # ---- 身体 rows 19..29 ----
    body = {19: (12, 15), 20: (11, 15), 21: (11, 15), 22: (11, 15), 23: (11, 15),
            24: (11, 15), 25: (11, 15), 26: (11, 15), 27: (11, 15), 28: (9, 15),
            29: (9, 15)}
    for y, (a, b) in body.items():
        base.sym_span(g, y, a, b)
    # ---- 尾焰（右侧，镜像左半边）----
    flame = {
        15: (25, 26), 16: (24, 27), 17: (23, 27), 18: (22, 28), 19: (22, 28),
        20: (21, 27), 21: (21, 27), 22: (21, 26), 23: (21, 25), 24: (21, 24),
        25: (22, 23),
    }
    for y, (a, b) in flame.items():
        base.fill_span(g, y, a, b)
    # ---- 眼睛：缩成 2 格宽（x 10..11 / 20..21），视平线 y=14..16 ----
    for y in (14, 16):
        for x in (10, 11, 20, 21):
            base.put(g, x, y, '4')
    for y in (15,):
        for x in (10, 11, 20, 21):
            base.put(g, x, y, '4')
    base.put(g, 11, 15, '1'); base.put(g, 20, 15, '1')
    # 不再画鼻子/嘴（原来 2px 深色点在大脸中央像鼻子）
    # ---- 亮部（左上受光）----
    for (x, y) in [(10, 9), (11, 9), (12, 9), (9, 10), (10, 10), (11, 10),
                   (9, 11), (9, 12), (9, 13), (10, 15), (9, 14), (10, 16), (10, 17)]:
        if g[y][x] == '2':
            base.put(g, x, y, '3')
    # ---- 尾焰黄芯 ----
    for (x, y) in [(25, 16), (26, 16), (24, 17), (25, 17), (26, 17), (23, 18), (24, 18),
                   (25, 18), (23, 19), (24, 19), (22, 20), (23, 20), (22, 21), (23, 21),
                   (22, 22), (23, 23), (23, 24)]:
        if g[y][x] == '2':
            base.put(g, x, y, '5')
    return g


if __name__ == '__main__':
    g = build_fill_v2()
    base.auto_outline(g)
    rows = base.to_rows(g)
    errs, cnt, bbox = base.validate(rows)
    for i, r in enumerate(rows):
        print('%2d %s' % (i, r))
    print('colors:', cnt, 'bbox:', bbox)
    if errs:
        print('CHECK FAIL:', len(errs)); [print('  -', e) for e in errs[:10]]; sys.exit(1)
    print('CHECK OK')
    out = os.path.join(HERE, 'vis2-fire-sample.png')
    print('sample:', base.make_sample(rows, out))
