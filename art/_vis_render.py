#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""渲染 VIS-ART 验收对比图（最近邻整数倍放大，不插值）：
  art/vis-fire-sample.png  火精灵 旧 vs 新（32 / 64 / 128px）
  art/vis-5-sheet.png      5 只并排（32px 一行 + 64px 一行）
"""
import io
import json
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
BG = (16, 19, 27)
CELL = (26, 31, 44)
BORDER = (58, 66, 88)
FG = (226, 232, 240)
IDS = ['metal', 'wood', 'water', 'fire', 'earth']
EN = {'metal': 'METAL / JIN', 'wood': 'WOOD / MU', 'water': 'WATER / SHUI',
      'fire': 'FIRE / HUO', 'earth': 'EARTH / TU'}


def load(name):
    with io.open(os.path.join(HERE, name), encoding='utf-8') as f:
        return {s['id']: s for s in json.load(f)}


def draw_sprite(d, sp, ox, oy, scale):
    for y, row in enumerate(sp['grid']):
        for x, ch in enumerate(row):
            if ch == '.':
                continue
            col = sp['palette'][ch]
            d.rectangle([ox + x * scale, oy + y * scale,
                         ox + x * scale + scale - 1, oy + y * scale + scale - 1], fill=col)


def font(sz=14):
    try:
        return ImageFont.load_default(size=sz)
    except TypeError:
        return ImageFont.load_default()


def cell(d, ox, oy, size, label, sp=None, scale=None):
    d.rectangle([ox, oy, ox + size - 1, oy + size - 1], fill=CELL, outline=BORDER)
    if sp is not None:
        draw_sprite_centered(d, sp, ox, oy, size, scale)
    d.text((ox + 4, oy + 3), label, fill=FG, font=font(12))


def draw_sprite_centered(d, sp, ox, oy, size, scale):
    w = 32 * scale
    draw_sprite(d, sp, ox + (size - w) // 2, oy + (size - w) // 2, scale)


def main():
    old = load('sprites.json.bak-vis-art')
    new = load('sprites.json')

    # ---------- 火精灵对比图
    sizes = [32, 64, 128]
    pad, gap, lab = 16, 16, 20
    W = pad * 2 + sum(sizes) + gap * 2
    H = pad * 2 + lab + 2 * (max(sizes) + lab + gap)
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img)
    d.text((pad, pad - 2), 'FIRE sprite: OLD (top) vs NEW (bottom) | 32 / 64 / 128 px, nearest-neighbor',
           fill=FG, font=font(14))
    y = pad + lab
    for tag, sp in (('OLD', old['fire']), ('NEW', new['fire'])):
        x = pad
        for s in sizes:
            cell(d, x, y, s, '%s %dpx' % (tag, s), sp, s // 32)
            x += s + gap
        y += max(sizes) + lab + gap
    img.save(os.path.join(HERE, 'vis-fire-sample.png'))
    print('[png] vis-fire-sample.png %dx%d' % img.size)

    # ---------- 5 只并排表（32 一行 / 64 一行）
    pad, gap, lab = 16, 12, 18
    colw = 76
    W = pad * 2 + 5 * colw + 4 * gap
    H = pad * 2 + lab + 2 * (colw + lab + gap)
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img)
    d.text((pad, pad - 2), '5 elements style sheet: top 32px / bottom 64px, nearest-neighbor',
           fill=FG, font=font(14))
    y = pad + lab
    for s, scale in ((32, 1), (64, 2)):
        x = pad
        for sid in IDS:
            cell(d, x, y, colw, '%dpx' % s, new[sid], scale)
            d.text((x, y + colw + 2), EN[sid].split(' / ')[0], fill=FG, font=font(11))
            x += colw + gap
        y += colw + lab + gap
    img.save(os.path.join(HERE, 'vis-5-sheet.png'))
    print('[png] vis-5-sheet.png %dx%d' % img.size)


if __name__ == '__main__':
    main()
