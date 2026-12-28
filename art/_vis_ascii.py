#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 sprites.json 渲染成 ASCII 网格 + 统计，供无视觉验收（输出到 art/_vis_ascii.txt）。"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MAP = {'.': ' ', '1': '#', '2': 'o', '3': '+', '4': 'W', '5': '*'}


def main():
    with io.open(os.path.join(HERE, 'sprites.json'), encoding='utf-8') as f:
        sprites = json.load(f)
    out = []
    for sp in sprites:
        g = sp['grid']
        cnt = {}
        for r in g:
            for c in r:
                cnt[c] = cnt.get(c, 0) + 1
        xs = [x for y, r in enumerate(g) for x, c in enumerate(r) if c != '.']
        ys = [y for y, r in enumerate(g) for x, c in enumerate(r) if c != '.']
        out.append('== %s (%s) bbox=(%d,%d,%d,%d) cx=%.1f bottom=%d' %
                   (sp['id'], sp['element'], min(xs), min(ys), max(xs), max(ys),
                    (min(xs) + max(xs)) / 2.0, max(ys)))
        out.append('   colors: ' + ' '.join('%s:%d' % (k, cnt.get(k, 0)) for k in '12345'))
        for y, r in enumerate(g):
            out.append('%02d %s' % (y, ''.join(MAP.get(c, '?') for c in r)))
        out.append('')
    with io.open(os.path.join(HERE, '_vis_ascii.txt'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(out))
    print('ascii -> art/_vis_ascii.txt (%d lines)' % len(out))


if __name__ == '__main__':
    main()
