#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 frames.json 的 45 帧渲染成一张静态验收图（art/_vis_frames.png，3x 最近邻）。
每只一行：idle4 | attack4 | hit1，方便肉眼检查动作是否可读、有没有抽搐/糊帧。"""
import io
import json
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
IDS = ['metal', 'wood', 'water', 'fire', 'earth']
S = 96  # 每帧 96px = 32*3


def main():
    with io.open(os.path.join(HERE, 'sprites.json'), encoding='utf-8') as f:
        pal = {s['id']: s['palette'] for s in json.load(f)}
    with io.open(os.path.join(HERE, 'frames.json'), encoding='utf-8') as f:
        fr = json.load(f)
    pad, gap, lab = 14, 6, 16
    W = pad * 2 + 9 * S + 8 * gap + 2 * 20
    H = pad * 2 + lab + 5 * (S + lab + gap)
    img = Image.new('RGB', (W, H), (16, 19, 27))
    d = ImageDraw.Draw(img)
    try:
        f = ImageFont.load_default(size=12)
    except TypeError:
        f = ImageFont.load_default()
    d.text((pad, pad - 2), 'frames.json: idle x4 | attack x4 | hit x1  (96px = 3x)', fill=(226, 232, 240), font=f)
    y = pad + lab
    for sid in IDS:
        x = pad
        d.text((x, y + S // 2), sid.upper(), fill=(226, 232, 240), font=f)
        x += 44
        for st in ('idle', 'attack', 'hit'):
            for i, grid in enumerate(fr[sid][st]):
                d.rectangle([x, y, x + S - 1, y + S - 1], fill=(26, 31, 44), outline=(52, 60, 82))
                for gy, row in enumerate(grid):
                    for gx, ch in enumerate(row):
                        if ch == '.':
                            continue
                        d.rectangle([x + gx * 3, y + gy * 3, x + gx * 3 + 2, y + gy * 3 + 2],
                                    fill=pal[sid][ch])
                d.text((x + 2, y + 2), '%s%d' % (st[0].upper(), i), fill=(150, 160, 180), font=f)
                x += S + gap
            x += 20
        y += S + lab + gap
    img.save(os.path.join(HERE, '_vis_frames.png'))
    print('[png] _vis_frames.png %dx%d' % img.size)


if __name__ == '__main__':
    main()
