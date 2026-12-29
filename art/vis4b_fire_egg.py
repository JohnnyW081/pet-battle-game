#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""VIS4B：以 VIS-ART 第一版火兔（art/sprites.json.bak-vis-art 的 fire）为基础做少量精修。

精修内容：
  1. 外轮廓改为**四邻域 1px 干净描边**（原版是 8 邻域，斜边会描成 2px 厚、发灰发糊）
  2. 保留原版全部内部细节（双耳黄芯、圆脸、四脚、火焰尾、眼、嘴、高光）
  3. 眼睛瞳孔保持清晰（原版 3x3 眼 + 2x1 瞳孔）
  4. 配色不变（5 色契约）

产出：
  art/vis4b-fire-egg.png   第一版原样 vs 精修版（32/64/128px 最近邻）
  art/vis4b-orig-5.png     第一版 5 只原样并排（32/64px，供对比参考）
不改 sprites.json / frames.json。
"""
import io
import json
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
BG = '#0B1020'
N = 32


def load_old():
    with io.open(os.path.join(HERE, 'sprites.json.bak-vis-art'), encoding='utf-8') as f:
        return {s['id']: s for s in json.load(f)}


def strip_and_outline(grid):
    """去掉原版「外部 8 邻域粗描边」，重画四邻域 1px 干净描边。
    内部细节（眼/嘴/耳芯/尾纹，即四周都是非空的 '1'）保留。
    迭代到收敛：原版 8 邻域描边会在填充边缘留下残余 '1'，需反复清一次再描一次。"""
    g = [list(r) for r in grid]
    for _ in range(4):
        # 1) 标记「外部描边」：'1' 且四邻域有 '.' → 是外轮廓，删除
        ext = [[False] * N for _ in range(N)]
        for y in range(N):
            for x in range(N):
                if g[y][x] != '1':
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < N and 0 <= ny < N and g[ny][nx] == '.':
                        ext[y][x] = True
                        break
        changed = False
        for y in range(N):
            for x in range(N):
                if ext[y][x]:
                    g[y][x] = '.'
                    changed = True
        # 2) 重画四邻域 1px 描边（只填 '.' 位置）
        body = [(x, y) for y in range(N) for x in range(N) if g[y][x] not in '.1']
        for x, y in body:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < N and 0 <= ny < N and g[ny][nx] == '.':
                    g[ny][nx] = '1'
                    changed = True
        if not changed:
            break
    return [''.join(r) for r in g]


def render(rows, size, palette):
    img = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
    px = img.load()
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != '.':
                c = palette[ch]
                px[x, y] = (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16), 255)
    return img.resize((size, size), Image.NEAREST)


def font(sz):
    try:
        return ImageFont.load_default(size=sz)
    except TypeError:
        return ImageFont.load_default()


def make_pair(old_rows, new_rows, palette, out_png, tag):
    sizes = [32, 64, 128]
    pad, gap = 16, 24
    row_h = max(sizes) + pad * 2
    Wt = 120 + sum(pad + s + pad for s in sizes)
    Ht = row_h * 2 + 40
    img = Image.new('RGBA', (Wt, Ht), BG)
    d = ImageDraw.Draw(img)
    for i, (label, rows) in enumerate((('OLD 第一版原样', old_rows), ('NEW 精修版 ' + tag, new_rows))):
        y0 = i * row_h
        d.text((14, y0 + 20), label, fill='#8FA9D6')
        x = 120
        for s in sizes:
            img.paste(render(rows, s, palette), (x + pad, y0 + pad + (128 - s) // 2))
            d.text((x + pad, y0 + pad - 12), '%dpx' % s, fill='#6B7FA8')
            x += pad + s + pad
    img.save(out_png)
    return img.size


def make_5sheet(old, out_png):
    """第一版 5 只原样并排：32px 一行 + 64px 一行。"""
    IDS = ['metal', 'wood', 'water', 'fire', 'earth']
    EN = {'metal': 'METAL 金', 'wood': 'WOOD 木', 'water': 'WATER 水',
          'fire': 'FIRE 火', 'earth': 'EARTH 土'}
    pad, gap, lab = 16, 12, 18
    colw = 76
    W = pad * 2 + 5 * colw + 4 * gap
    H = pad * 2 + lab + 2 * (colw + lab + gap)
    img = Image.new('RGB', (W, H), (11, 16, 32))
    d = ImageDraw.Draw(img)
    d.text((pad, pad - 2), 'VIS-ART 第一版 5 只原样（art/sprites.json.bak-vis-art）',
           fill=(226, 232, 240), font=font(13))
    y = pad + lab
    for s, scale in ((32, 1), (64, 2)):
        x = pad
        for sid in IDS:
            sp = old[sid]
            d.rectangle([x, y, x + colw - 1, y + colw - 1], fill=(26, 31, 44), outline=(60, 72, 100))
            for gy, row in enumerate(sp['grid']):
                for gx, ch in enumerate(row):
                    if ch == '.':
                        continue
                    col = sp['palette'][ch]
                    d.rectangle([x + gx * scale, y + gy * scale,
                                 x + gx * scale + scale - 1, y + gy * scale + scale - 1], fill=col)
            d.text((x, y + colw + 2), EN[sid], fill=(226, 232, 240), font=font(11))
            x += colw + gap
        y += colw + lab + gap
    img.save(out_png)
    return img.size


def main():
    old = load_old()
    fire = old['fire']
    old_rows = fire['grid']
    new_rows = strip_and_outline(old_rows)
    pal = fire['palette']

    # 自检
    errs = []
    cnt = {c: sum(r.count(c) for r in new_rows) for c in '12345'}
    for c in '12345':
        if cnt[c] == 0:
            errs.append('色 %s 未用' % c)
    xs = [x for r in new_rows for x, ch in enumerate(r) if ch != '.']
    ys = [y for y, r in enumerate(new_rows) if any(ch != '.' for ch in r)]
    bb = (min(xs), min(ys), max(xs), max(ys))
    if bb[3] != 30:
        errs.append('脚底 y=%d != 30' % bb[3])
    # 描边厚度
    for y in range(32):
        for x in range(32):
            if new_rows[y][x] != '1':
                continue
            nb = [new_rows[y + dy][x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                  if 0 <= x + dx < 32 and 0 <= y + dy < 32]
            if '.' in nb and not any(c in '2345' for c in nb):
                errs.append('粗描边 (%d,%d)' % (x, y))

    xs_old = [x for r in old_rows for x, ch in enumerate(r) if ch != '.']
    ys_old = [y for y, r in enumerate(old_rows) if any(ch != '.' for ch in r)]
    bb_old = (min(xs_old), min(ys_old), max(xs_old), max(ys_old))
    print('旧版 fire bbox=%s' % (bb_old,))
    print('新版 fire bbox=%s colors=%s' % (bb, cnt))
    print('校验: %s' % ('通过' if not errs else '失败 %d: %s' % (len(errs), errs[:6])))

    out1 = os.path.join(HERE, 'vis4b-fire-egg.png')
    out2 = os.path.join(HERE, 'vis4b-orig-5.png')
    print('对比图:', make_pair(old_rows, new_rows, pal, out1, '火兔'))
    print('5 只原样:', make_5sheet(old, out2))

    # 留档 ASCII
    MAP = {'.': ' ', '1': '#', '2': 'o', '3': '+', '4': 'W', '5': '*'}
    with io.open(os.path.join(HERE, '_vis4b.txt'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('=== 第一版火兔 原样 ===\n')
        for y, r in enumerate(old_rows):
            f.write('%2d %s\n' % (y, ''.join(MAP[c] for c in r)))
        f.write('\n=== 精修版（四邻域 1px 描边）===\n')
        for y, r in enumerate(new_rows):
            f.write('%2d %s\n' % (y, ''.join(MAP[c] for c in r)))
    print('ascii -> art/_vis4b.txt')


if __name__ == '__main__':
    main()