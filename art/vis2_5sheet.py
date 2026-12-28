#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""渲染 art/vis2-5-sheet.png：5 只并排，每只「前后对比」32px + 64px 最近邻。
OLD = sprites.json.bak-vis2（改前），NEW = sprites.json（改后）。背景 #0B1020。
"""
import io
import json
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
IDS = ['metal', 'wood', 'water', 'fire', 'earth']
NAMES = {'metal': '金甲兽', 'wood': '木芽灵', 'water': '水泡鱼',
         'fire': '火苗兽', 'earth': '土壳龟'}
BG = (11, 16, 32)
PANEL = (22, 28, 46)
LINE = (60, 72, 100)
TXT = (226, 232, 240)
DIM = (140, 152, 178)


def load(name):
    with io.open(os.path.join(HERE, name), encoding='utf-8') as f:
        return {s['id']: s for s in json.load(f)}


def draw(d, sp, ox, oy, scale):
    for y, row in enumerate(sp['grid']):
        for x, ch in enumerate(row):
            if ch == '.':
                continue
            col = sp['palette'][ch]
            d.rectangle([ox + x * scale, oy + y * scale,
                         ox + x * scale + scale - 1, oy + y * scale + scale - 1], fill=col)


def font(sz):
    try:
        return ImageFont.load_default(size=sz)
    except TypeError:
        return ImageFont.load_default()


def main():
    old = load('sprites.json.bak-vis2')
    new = load('sprites.json')
    sizes = [32, 64]
    pad, gap, lab = 10, 8, 16
    card_w = max(sizes) * 2 + gap * 3 + 16   # 旧32+旧64 / 新32+新64 两行
    card_h = lab + 2 * (max(sizes) + gap + lab)
    W = pad * 2 + 5 * card_w + 4 * gap
    H = pad * 2 + card_h + lab + 8
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img)
    d.text((pad, pad - 2), 'VIS2 5-sheet: OLD (top) vs NEW (bottom) | 32px + 64px, nearest-neighbor',
           fill=TXT, font=font(13))
    x = pad
    for sid in IDS:
        d.rectangle([x, pad + lab - 2, x + card_w - 1, pad + lab - 2 + card_h + 1],
                    fill=PANEL, outline=LINE)
        d.text((x + 6, pad + lab + 2), '%s  %s' % (sid.upper(), NAMES[sid]), fill=TXT, font=font(12))
        y = pad + lab + 16
        for tag, sp in (('OLD', old[sid]), ('NEW', new[sid])):
            d.text((x + 6, y - 12), tag, fill=DIM, font=font(11))
            cx = x + 8
            for s in sizes:
                d.rectangle([cx, y, cx + s - 1, y + s - 1], fill=(14, 18, 30), outline=LINE)
                draw(d, sp, cx, y, s // 32)
                d.text((cx + 2, y + s + 1), '%dpx' % s, fill=DIM, font=font(10))
                cx += s + gap
            y += max(sizes) + gap + lab
        x += card_w + gap
    out = os.path.join(HERE, 'vis2-5-sheet.png')
    img.save(out)
    print('[png] ->', out, img.size)


if __name__ == '__main__':
    main()