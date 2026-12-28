# -*- coding: utf-8 -*-
"""VIS2 样例：火（fire）单只重画。只产出 art/vis2-fire-sample.png + 网格文本，不动 sprites.json。
设计法：先画填充剪影（无描边）→ 自动生成 1px 深色有色外轮廓 → 校验硬指标 → 渲染对比图。
"""
import json, os, sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
PAL = {'1': '#7c2d12', '2': '#f97316', '3': '#fdba74', '4': '#ffffff', '5': '#fde047'}
BG = '#0B1020'
W = H = 32

# ---------- 剪影（只写左半，自动镜像；镜像轴 = col 15|16 之间）----------
def mirror(left16):
    assert len(left16) == 16, (left16, len(left16))
    return left16 + left16[::-1]

# 填充层（字符：'.'空 2主色 3亮部 4眼白 5点缀）
FILL = [
    # y0..y1
    "................................",
    "................................",
    # y2 耳尖
    "..........11........11..........",
    # y3 耳
    "..........1551....1551..........",
    "..........1551....1551..........",
    "..........1551....1551..........",
    "..........125521125521..........",
    "..........125521125521..........",
    # y8 耳根接头顶
    "..........125521125521..........",
    ".........1222222222221..........",
]
# 上面是占位；正式网格由下面的坐标定义生成（见 build()）
del FILL


def blank():
    return [['.' for _ in range(W)] for _ in range(H)]


def put(g, x, y, c):
    if 0 <= x < W and 0 <= y < H:
        g[y][x] = c


def fill_span(g, y, x0, x1, c='2'):
    for x in range(x0, x1 + 1):
        put(g, x, y, c)


def sym_span(g, y, x0, x1, c='2'):
    """左半 (x0..x1) 及其镜像。"""
    fill_span(g, y, x0, x1, c)
    fill_span(g, y, W - 1 - x1, W - 1 - x0, c)


def build_fill():
    g = blank()
    # ---- 火焰剪影：中央主舌 + 左右两瓣侧焰（尖顶、留凹口，3 米外认得出火）----
    # 中央主舌（左半 cols，自动镜像到右半；轴在 col 15|16 之间；顶行 y=3，留 2px 边）
    central = [(3, (13, 15)), (4, (12, 15)), (5, (11, 15)), (6, (11, 15)),
               (7, (11, 15)), (8, (11, 15)), (9, (11, 15))]
    for y, (a, b) in central:
        sym_span(g, y, a, b)
    # 左右侧焰：与主舌之间留 3px 凹口（1px 插值后仍看得见缺口）；第 8 行底部相接，保证整只连通
    side = [(4, (6, 7)), (5, (5, 7)), (6, (5, 7)), (7, (5, 7)), (8, (5, 9))]
    for y, (a, b) in side:
        sym_span(g, y, a, b)
    # 焰芯（黄，主舌中央 + 侧焰根部）
    for y, (a, b) in [(4, (14, 15)), (5, (13, 15)), (6, (12, 15)),
                      (7, (12, 15)), (8, (12, 15))]:
        sym_span(g, y, a, b, '5')
    for y, (a, b) in [(6, (6, 7)), (7, (6, 7)), (8, (7, 8))]:
        sym_span(g, y, a, b, '5')
    # ---- 头（rows 9..20）----
    head = {9: (9, 15), 10: (10, 15), 11: (9, 15), 12: (9, 15), 13: (9, 15),
            14: (9, 15), 15: (9, 15), 16: (9, 15), 17: (9, 15), 18: (10, 15),
            19: (11, 15), 20: (12, 15)}
    for y, (a, b) in head.items():
        sym_span(g, y, a, b)
    # ---- 身体（rows 19..29）----
    body = {19: (12, 15), 20: (11, 15), 21: (11, 15), 22: (11, 15), 23: (11, 15),
            24: (11, 15), 25: (11, 15), 26: (11, 15), 27: (11, 15), 28: (9, 15),
            29: (9, 15)}
    for y, (a, b) in body.items():
        sym_span(g, y, a, b)
    # ---- 尾焰（右侧，贴住身体 col 20）----
    flame = {
        15: (25, 26), 16: (24, 27), 17: (23, 27), 18: (22, 28), 19: (22, 28),
        20: (21, 27), 21: (21, 27), 22: (21, 26), 23: (21, 25), 24: (21, 24),
        25: (22, 23),
    }
    for y, (a, b) in flame.items():
        fill_span(g, y, a, b)
    # ---- 五官 ----
    # 眼：左 10..12 / 右 19..21，rows 11..14
    for y in (11, 14):
        for x in (10, 11, 12, 19, 20, 21):
            put(g, x, y, '4')
    for y in (12, 13):
        put(g, 10, y, '4'); put(g, 11, y, '1'); put(g, 12, y, '4')
        put(g, 19, y, '4'); put(g, 20, y, '1'); put(g, 21, y, '4')
    # 鼻（2px）+ 嘴
    put(g, 15, 16, '1'); put(g, 16, 16, '1')
    put(g, 14, 17, '1'); put(g, 17, 17, '1')
    # ---- 亮部（左上受光）----
    for (x, y) in [(10, 9), (11, 9), (12, 9), (9, 10), (10, 10), (11, 10),
                   (9, 11), (9, 12), (9, 13), (10, 15), (9, 14)]:
        if g[y][x] == '2':
            put(g, x, y, '3')
    # 肚皮亮部
    for y in range(22, 28):
        for x in (13, 14, 15):
            if g[y][x] == '2':
                put(g, x, y, '3')
    # ---- 尾焰配色：外橙 内黄 ----
    for y in range(15, 26):
        for x in range(21, 29):
            if g[y][x] == '2':
                pass
    for (x, y) in [(25, 16), (26, 16), (24, 17), (25, 17), (26, 17), (23, 18), (24, 18),
                   (25, 18), (23, 19), (24, 19), (22, 20), (23, 20), (22, 21), (23, 21),
                   (22, 22), (23, 23), (23, 24)]:
        if g[y][x] == '2':
            put(g, x, y, '5')
    return g


def auto_outline(g):
    """填充外 4 邻域补 1 描边。"""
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
        errs.append('行数 %d != 32' % len(rows))
    for i, r in enumerate(rows):
        if len(r) != 32:
            errs.append('第 %d 行宽度 %d != 32' % (i, len(r)))
        bad = set(r) - set('.12345')
        if bad:
            errs.append('第 %d 行非法字符 %s' % (i, sorted(bad)))
    if errs:
        return errs
    cnt = {c: sum(r.count(c) for r in rows) for c in '12345'}
    for c in '12345':
        if cnt[c] == 0:
            errs.append('颜色 %s 未使用' % c)
    xs = [x for r in rows for x, ch in enumerate(r) if ch != '.']
    ys = [y for y, r in enumerate(rows) if any(ch != '.' for ch in r)]
    bbox = (min(xs), min(ys), max(xs), max(ys))
    if bbox[0] < 2 or bbox[1] < 2 or bbox[2] > 29 or bbox[3] > 30:
        errs.append('留边不足 2px 或超出画布: bbox=%s' % (bbox,))
    if bbox[3] != 30:
        errs.append('脚底基线 y=%d != 30' % bbox[3])
    # 外轮廓：所有非 1 像素的 4 邻域必须都是同类或 1？检查「剪影最外圈必须是 1」
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch == '.':
                continue
            border = False
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if not (0 <= nx < 32 and 0 <= ny < 32) or rows[ny][nx] == '.':
                    border = True
            if border and ch != '1':
                errs.append('(%d,%d)=%s 位于剪影边界但不是描边 1' % (x, y, ch))
    # 孤立像素
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch == '.':
                continue
            n = 0
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < 32 and 0 <= ny < 32 and rows[ny][nx] != '.':
                    n += 1
            if n == 0:
                errs.append('孤立像素 (%d,%d)' % (x, y))
    return errs, cnt, bbox


def render(rows, size):
    img = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
    px = img.load()
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != '.':
                c = PAL[ch]
                px[x, y] = (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16), 255)
    return img.resize((size, size), Image.NEAREST)


def make_sample(new_rows, out_png):
    old = json.load(open(os.path.join(HERE, 'sprites.json'), encoding='utf-8'))
    old_fire = [s for s in old if s['id'] == 'fire'][0]
    old_rows = old_fire['grid']
    sizes = [32, 64, 128]
    pad, gap = 16, 24
    row_h = max(sizes) + pad * 2
    col_w = [pad + s + pad for s in sizes]
    Wt = 120 + sum(col_w)
    Ht = row_h * 2 + 40
    img = Image.new('RGBA', (Wt, Ht), BG)
    d = ImageDraw.Draw(img)
    for i, (label, rows) in enumerate((('OLD', old_rows), ('NEW', new_rows))):
        y0 = i * row_h
        d.text((14, y0 + 20), label, fill='#8FA9D6')
        x = 120
        for s in sizes:
            im = render(rows, s)
            # 基线参考线 y=30 (1x) 对应的位置
            img.paste(im, (x + pad, y0 + pad + (128 - s) // 2), im)
            d.text((x + pad, y0 + pad - 12), '%dpx' % s, fill='#6B7FA8')
            x += pad + s + pad
    img.save(out_png)
    return Wt, Ht


if __name__ == '__main__':
    g = build_fill()
    auto_outline(g)
    rows = to_rows(g)
    res = validate(rows)
    errs, cnt, bbox = res
    print('--- NEW fire grid ---')
    for i, r in enumerate(rows):
        print('%2d %s' % (i, r))
    print('色数统计:', cnt)
    print('bbox:', bbox, '脚底基线 y=%d' % bbox[3])
    if errs:
        print('校验失败 %d 项:' % len(errs))
        for e in errs[:20]:
            print('  -', e)
        sys.exit(1)
    print('校验通过')
    out = os.path.join(HERE, 'vis2-fire-sample.png')
    print('对比图:', make_sample(rows, out))
