#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""火系样例 v3：小圆萌宠比例（不是方柱）。大圆头 + 矮胖身 + 4x4 大眼 + 头顶三焰。
输出 art/vis2-fire-v3.png（OLD vs NEW）
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vis2_fire_sample as base


def fill(g, y, a, b, c='2'):
    base.fill_span(g, y, a, b, c)


def build_fill_v3():
    g = base.blank()
    # ---------- 火焰冠：rows 2~9（主焰 cols 13~18，左右侧焰 cols 8~11 / 20~23）----------
    for (y, (a, b)) in [(3, (15, 16)), (4, (14, 17)), (5, (13, 18)), (5, (13, 18)),
                      (6, (13, 18)), (7, (12, 19)), (8, (12, 19)), (9, (12, 19))]:
        fill(g, y, a, b)
    for (y, (a, b)) in [(4, (9, 10)), (5, (8, 11)), (5, (8, 11)), (6, (8, 11)),
                      (7, (8, 11)), (8, (8, 11)), (9, (8, 11))]:
        fill(g, y, a, b)
        fill(g, y, 31 - b, 31 - a)
    # 主焰黄芯
    for (y, (a, b)) in [(4, (15, 16)), (5, (14, 17)), (6, (14, 17)), (7, (14, 17)),
                      (7, (15, 16)), (8, (14, 17))]:
        fill(g, y, a, b, '5')
    # 侧焰黄芯
    for (y, (a, b)) in [(4, (9, 10)), (5, (9, 10)), (6, (9, 10))]:
        fill(g, y, a, b, '5')
        fill(g, y, 31 - b, 31 - a, '5')

    # ---------- 头：大圆瓜 rows 10~20, cols 6~25 ----------
    head = {10: (11, 20), 11: (9, 22), 12: (8, 23), 13: (8, 23), 14: (7, 24),
            15: (7, 24), 16: (7, 24), 17: (7, 24), 18: (8, 23), 19: (8, 23),
            20: (10, 21)}
    for y, (a, b) in head.items():
        fill(g, y, a, b)

    # ---------- 身：矮胖 rows 20~28, cols 9~22 ----------
    body = {20: (10, 21), 21: (10, 21), 22: (10, 21), 23: (10, 21), 24: (10, 21),
            25: (10, 21), 26: (10, 21), 27: (11, 20), 28: (11, 20)}
    for y, (a, b) in body.items():
        fill(g, y, a, b)
    # 小脚 cols 12~15 / 16~19 rows 29~30（与底描边相连）
    for y in (28, 29):
        fill(g, y, 12, 15)
        fill(g, y, 16, 19)

    # ---------- 尾焰 rows 18~25, cols 23~28 ----------
    tail = {18: (24, 26), 19: (23, 27), 20: (22, 28), 21: (22, 28), 22: (22, 27),
            23: (22, 26), 24: (23, 25), 25: (24, 24)}
    for y, (a, b) in tail.items():
        fill(g, y, a, b)
    for (x, y) in [(25, 19), (25, 20), (24, 21), (26, 21), (24, 22), (25, 22),
                   (24, 23), (25, 23), (24, 24)]:
        if 0 <= y < 32 and 0 <= x < 32 and g[y][x] == '2':
            base.put(g, x, y, '5')

    # ---------- 眼睛 4x4：眼白 + 瞳孔；y 14~17 ----------
    for y in (14, 17):
        for x in list(range(9, 13)) + list(range(19, 23)):
            base.put(g, x, y, '4')
    for y in (15, 16):
        for x in list(range(9, 13)) + list(range(19, 23)):
            base.put(g, x, y, '4')
        for x in (10, 21):
            base.put(g, x, y, '1')
    # 小嘴（1 个深色点，居中 cols 15~16 row 21）
    base.put(g, 15, 21, '1')

    # ---------- 亮部（左上受光面）----------
    for (x, y) in [(11, 10), (12, 10), (10, 11), (11, 11), (9, 12), (10, 12),
                   (8, 13), (9, 13), (8, 14), (9, 14), (8, 15), (9, 15),
                   (8, 21), (9, 22), (10, 23)]:
        if 0 <= x < 32 and 0 <= y < 32 and g[y][x] == '2':
            base.put(g, x, y, '3')
    return g


if __name__ == '__main__':
    g = build_fill_v3()
    base.auto_outline(g)
    rows = base.to_rows(g)
    errs, cnt, bbox = base.validate(rows)
    for i, r in enumerate(rows):
        print('%2d %s' % (i, r))
    print('colors:', cnt, 'bbox:', bbox)
    if errs:
        print('CHECK FAIL:', len(errs)); [print('  -', e) for e in errs[:10]]; sys.exit(1)
    print('CHECK OK')
    out = os.path.join(HERE, 'vis2-fire-v3.png')
    print('sample:', base.make_sample(rows, out))
