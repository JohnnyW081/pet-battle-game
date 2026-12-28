#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""VIS2 5 只新精灵体检：逐只输出 ASCII + 3m 剪影 + 连通性 + 描边 + 配色。"""
import io
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
with io.open(os.path.join(HERE, 'sprites.json'), encoding='utf-8') as f:
    SPR = {s['id']: s for s in json.load(f)}
MAP = {'.': ' ', '1': '#', '2': 'o', '3': '+', '4': 'W', '5': '*'}


def check(sid):
    sp = SPR[sid]
    g = sp['grid']
    print('=' * 60)
    print('%s (%s)  %s' % (sid, sp['element'], sp['name']))
    print('palette:', sp['palette'])
    cnt = {c: sum(r.count(c) for r in g) for c in '12345'}
    print('colors 1:%d 2:%d 3:%d 4:%d 5:%d' % (cnt['1'], cnt['2'], cnt['3'], cnt['4'], cnt['5']))
    xs = [x for r in g for x, c in enumerate(r) if c != '.']
    ys = [y for y, r in enumerate(g) if any(c != '.' for c in r)]
    bb = (min(xs), min(ys), max(xs), max(ys))
    foot = [x for x, c in enumerate(g[bb[3]]) if c != '.']
    print('bbox=%s foot_cx=%.1f bottom=%d' % (bb, (min(foot) + max(foot)) / 2.0, bb[3]))

    # ASCII
    print('    ' + ''.join(str(i % 10) for i in range(32)))
    for y, r in enumerate(g):
        print('%2d  %s' % (y, ''.join(MAP[c] for c in r)))

    # 连通性
    seen = set()

    def flood(sx, sy):
        st = [(sx, sy)]
        n = 0
        while st:
            x, y = st.pop()
            if (x, y) in seen or not (0 <= x < 32 and 0 <= y < 32) or g[y][x] == '.':
                continue
            seen.add((x, y))
            n += 1
            st += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
        return n

    total = sum(1 for r in g for c in r if c != '.')
    n = flood(15, 22)
    print('connected: %d/%d' % (n, total), 'OK' if n == total else 'FAIL')

    # 描边厚度
    thick = []
    for y in range(32):
        for x in range(32):
            if g[y][x] != '1':
                continue
            nb = [g[y + dy][x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                  if 0 <= x + dx < 32 and 0 <= y + dy < 32]
            if '.' in nb and not any(c in '2345' for c in nb):
                thick.append((x, y))
    print('thick outline pts: %d %s' % (len(thick), 'OK' if not thick else thick[:6]))

    # 3m 剪影
    print('3m silhouette:')
    for y in range(0, 32, 4):
        line = ''
        for x in range(0, 32, 4):
            block = [g[yy][xx] for yy in (y, y + 1, y + 2, y + 3)
                     for xx in (x, x + 1, x + 2, x + 3) if 0 <= xx < 32 and 0 <= yy < 32]
            line += '#' if any(c != '.' for c in block) else ' '
        print('   ' + line)
    print()


for sid in ('metal', 'wood', 'water', 'fire', 'earth'):
    check(sid)