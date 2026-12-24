#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
gen_tileset.py — 合肥试点最小暖色 tileset 生成器（16×16 / tile）

产出（都在 art/style-proposal/）：
  tileset.png   tile 图集（8 列 × 3 行，16×16 px/tile，不透明；WALL_EDGE 下部留透明）
  tileset.json  { tileSize, columns, tiles{KEY:{x,y}}, anims, classes, palettes, seamless }
  props.png     props 图集（透明底）
  props.json    { KEY: {x,y,w,h,anchor[ax,ay]} }   —— 顶层只放 prop 条目，无元数据字段
                 （props 的 classes/palettes 放在 tileset.json 的 propsClasses / propsPalettes）

确定性：**不使用 random**，全部由整数哈希 h(a,b,salt) 决定 → 重复运行字节一致（幂等）。
规范：每类独立小盘 ≤16 色；彩色深描边（无纯黑）；alpha 主体仅 0/255；
      地表/水/路/崖壁 tile 用「模 16 周期」绘制 → 水平/垂直均可无缝平铺。

用法：python art/style-proposal/gen_tileset.py
"""
import os
import json
import math
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_TILESET_PNG = os.path.join(HERE, 'tileset.png')
OUT_TILESET_JSON = os.path.join(HERE, 'tileset.json')
OUT_PROPS_PNG = os.path.join(HERE, 'props.png')
OUT_PROPS_JSON = os.path.join(HERE, 'props.json')

TS = 16                     # tile 逻辑尺寸
COLS = 8                    # 图集列数


# ---------------------------------------------------------------- 色盘（每类独立小盘，均 ≤16 色）
def C(s):
    s = s.lstrip('#')
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


# 草地（黄绿 5 档）+ 野花头 3 色 + 茎 1 色 = 9 色
GRASS = {
    'base': C('DCDF5C'), 'l': C('C6D046'), 'm': C('A8C03C'), 'd': C('88A536'), 'xd': C('62802C'),
    'f_cream': C('FFF6C8'), 'f_yellow': C('F7D050'), 'f_orange': C('EE8C3C'), 'stem': C('4C7A24'),
}
# 水面（5 档）
WATER = {
    'dp': C('174A5A'), 'd': C('21697C'), 'm': C('2E879A'), 'l': C('45ABB8'), 'hi': C('9ADDDE'),
}
# 沙 / 土路（4 档）
SAND = {
    'hi': C('E4C886'), 'l': C('CDAB6C'), 'm': C('B08C52'), 'd': C('8A6C3C'),
}
# 石 / 铺装（5 档）
STONE = {
    'hi': C('DCD2BB'), 'l': C('B8AD92'), 'm': C('948870'), 'd': C('6F6450'), 'xd': C('4A4033'),
}
# 岩壁（6 档：含苔/阴影色）
WALL = {
    'hi': C('D9CEB6'), 'l': C('B7AB8C'), 'm': C('95886A'), 'd': C('6F6449'), 'xd': C('4A4030'),
    'moss': C('35421F'),
}
# 木地板（4 档）
WOOD = {
    'hi': C('C89A5E'), 'l': C('A8763F'), 'm': C('7E5530'), 'd': C('5C3A1F'),
}
# 农田（5 档）
FARM = {
    'hi': C('C8A85C'), 'l': C('9C7A42'), 'm': C('7A5C2E'), 'crop': C('6E9E38'), 'crop_d': C('4C7A24'),
}
# 植被：绿（5）+ 秋（5）+ 树干（2）= 12 色（混叶树同时用到两套）
FOLIAGE = {
    'g_hi': C('ECE362'), 'g_l': C('C8D145'), 'g_m': C('96B238'), 'g_d': C('557C2A'), 'g_o': C('2E4618'),
    'a_hi': C('F7B044'), 'a_l': C('E0882E'), 'a_m': C('B4601E'), 'a_d': C('743C14'), 'a_o': C('46240C'),
    'trunk': C('7E5530'), 'trunk_d': C('5C3A1F'),
}
# 石（4 档）
ROCK = {
    'hi': C('C9BFA8'), 'l': C('A89C82'), 'm': C('857A62'), 'd': C('5E5540'),
}
# 花（5 档）
FLOWER = {
    'cream': C('FFF6C8'), 'yellow': C('F7D050'), 'orange': C('EE8C3C'), 'pink': C('E86A7A'),
    'stem': C('4C7A24'),
}
# 房屋（8 档）
HOUSE = {
    'roof': C('C96F4A'), 'roof_d': C('9C4E30'), 'wall': C('F0E4C8'), 'wall_d': C('CBB894'),
    'wood': C('6B4A2E'), 'win': C('3E4A6E'), 'win_l': C('FFF6D8'), 'base': C('8A6C3C'),
}

PALETTES = {
    'grass': {k: '#%02X%02X%02X' % v[:3] for k, v in GRASS.items()},
    'water': {k: '#%02X%02X%02X' % v[:3] for k, v in WATER.items()},
    'sand': {k: '#%02X%02X%02X' % v[:3] for k, v in SAND.items()},
    'stone': {k: '#%02X%02X%02X' % v[:3] for k, v in STONE.items()},
    'wall': {k: '#%02X%02X%02X' % v[:3] for k, v in WALL.items()},
    'wood': {k: '#%02X%02X%02X' % v[:3] for k, v in WOOD.items()},
    'farm': {k: '#%02X%02X%02X' % v[:3] for k, v in FARM.items()},
    'foliage': {k: '#%02X%02X%02X' % v[:3] for k, v in FOLIAGE.items()},
    'rock': {k: '#%02X%02X%02X' % v[:3] for k, v in ROCK.items()},
    'flower': {k: '#%02X%02X%02X' % v[:3] for k, v in FLOWER.items()},
    'house': {k: '#%02X%02X%02X' % v[:3] for k, v in HOUSE.items()},
}


# ---------------------------------------------------------------- 确定性哈希（替代 random）
def h(a, b=0, salt=0):
    n = (a * 374761393 + b * 668265263 + salt * 2654435761 + 0x9E3779B9) & 0xFFFFFFFF
    n = ((n ^ (n >> 15)) * 2246822519) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 3266489917) & 0xFFFFFFFF
    n ^= n >> 16
    return n / 4294967296.0


def hi_(a, b, salt, n):
    return int(h(a, b, salt) * n) % max(1, n)


# ---------------------------------------------------------------- 基础工具（wrap 绘制 → 可无缝平铺）
def new_tile(base=None):
    return Image.new('RGBA', (TS, TS), (0, 0, 0, 0) if base is None else base)


def PX(t, x, y, c):
    t.putpixel((x % TS, y % TS), c)


def fill(t, c):
    ImageDraw.Draw(t).rectangle([0, 0, TS - 1, TS - 1], fill=c)


def band(t, y0, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(TS):
            t.putpixel((x, y % TS), c)


# ---------------------------------------------------------------- 地表 tile
def tile_grass(variant, base, light, dark, flower_n):
    t = new_tile(base)
    seed = 1000 + variant * 37
    for i in range(34):
        x, y = hi_(i, 1, seed, TS), hi_(i, 2, seed, TS)
        c = light if h(i, 3, seed) < 0.66 else dark
        PX(t, x, y, c)
        if h(i, 4, seed) < 0.45:
            PX(t, x + 1, y, c)
    for i in range(6):                      # 草叶短线（成簇）
        x, y = hi_(i, 5, seed, TS), hi_(i, 6, seed, TS)
        PX(t, x, y, dark)
        PX(t, x, y + 1, dark)
        PX(t, x + (1 if h(i, 7, seed) < 0.5 else -1), y + 2, dark)
    for i in range(flower_n):               # 野花（簇；避开边缘，花头+茎不跨接缝）
        x, y = 1 + hi_(i, 8, seed, 13), 1 + hi_(i, 9, seed, 12)
        head = [GRASS['f_cream'], GRASS['f_yellow'], GRASS['f_orange']][hi_(i, 10, seed, 3)]
        PX(t, x, y, head)
        PX(t, x + 1, y, head)
        PX(t, x, y + 1, GRASS['stem'])
    return t


def tile_water(phase):
    t = new_tile(WATER['m'])
    for y in range(TS):
        for x in range(TS):
            v = (x - y + phase) % 16
            u = (x + 2 * y + phase) % 16
            if v < 5:
                c = WATER['d']
            elif v == 8 and u < 7:
                c = WATER['l']
            elif v == 9 and u < 4:
                c = WATER['l']
            else:
                c = WATER['m']
            t.putpixel((x, y), c)
    for i in range(5):                      # 高光亮斑
        x, y = hi_(i, 20, phase, TS), hi_(i, 21, phase, TS)
        PX(t, x, y, WATER['hi'])
        PX(t, x + 1, y, WATER['hi'])
        PX(t, x + 2, y, WATER['l'])
    return t


def tile_shore_deep(phase=0):
    t = tile_water(phase)
    for x in range(TS):                     # 贴岸暗水带 + 泡沫
        PX(t, x, 0, WATER['dp'])
        PX(t, x, 1, WATER['dp'])
        if h(x, 0, 77) < 0.55:
            PX(t, x, 2, WATER['hi'])
        if h(x, 1, 77) < 0.3:
            PX(t, x, 3, WATER['l'])
    return t


def tile_shore_sand(seed=5):
    t = new_tile(SAND['l'])
    for i in range(30):
        x, y = hi_(i, 1, seed, TS), hi_(i, 2, seed, TS)
        PX(t, x, y, SAND['hi'] if h(i, 3, seed) < 0.55 else SAND['m'])
    for x in range(TS):                     # 湿边（顶部深色）
        PX(t, x, 0, SAND['d'])
        PX(t, x, 1, SAND['m'])
        if h(x, 5, seed) < 0.45:
            PX(t, x, 2, SAND['d'])
    for i in range(4):                      # 碎石
        x, y = hi_(i, 6, seed, TS), 5 + hi_(i, 7, seed, TS - 5)
        PX(t, x, y, SAND['d'])
        PX(t, x + 1, y, SAND['d'])
    return t


def tile_dirt(seed, base=None, pebbles=26):
    base = base or SAND['l']
    t = new_tile(base)
    for i in range(pebbles):
        x, y = hi_(i, 1, seed, TS), hi_(i, 2, seed, TS)
        PX(t, x, y, SAND['hi'] if h(i, 3, seed) < 0.5 else SAND['m'])
    for i in range(7):                      # 碎石
        x, y = hi_(i, 4, seed, TS), hi_(i, 5, seed, TS)
        PX(t, x, y, SAND['d'])
        PX(t, x + 1, y, SAND['d'])
        if h(i, 6, seed) < 0.4:
            PX(t, x, y + 1, SAND['m'])
    return t


def tile_road_small(seed=31):
    """次级路：窄土带 + 两侧草边"""
    t = tile_grass(1, GRASS['m'], GRASS['l'], GRASS['d'], 0)
    for y in range(TS):
        for x in range(2, TS - 2):
            if h(x, y, seed) < 0.92:
                t.putpixel((x, y), SAND['l'] if h(x, y, seed + 1) < 0.7 else SAND['m'])
    for y in range(TS):                     # 两侧碎石咬合
        PX(t, 1, y, SAND['m'] if h(y, 3, seed) < 0.5 else GRASS['d'])
        PX(t, TS - 2, y, SAND['m'] if h(y, 4, seed) < 0.5 else GRASS['d'])
    return t


def tile_path_dirt(seed=37):
    """步道：更窄的沙色小道 + 草边"""
    t = tile_grass(2, GRASS['base'], GRASS['l'], GRASS['d'], 1)
    for y in range(TS):
        for x in range(5, TS - 5):
            if h(x, y, seed) < 0.9:
                t.putpixel((x, y), SAND['hi'] if h(x, y, seed + 2) < 0.6 else SAND['l'])
    for y in range(TS):
        PX(t, 4, y, SAND['m'] if h(y, 5, seed) < 0.5 else GRASS['d'])
        PX(t, TS - 5, y, SAND['m'] if h(y, 6, seed) < 0.5 else GRASS['d'])
    return t


def tile_road_stone(seed=41):
    """石板路：4px 板 + 1px 缝，错缝排布（周期 16，可平铺）"""
    t = new_tile(STONE['m'])
    for y in range(TS):
        row = y // 5
        off = 0 if row % 2 == 0 else 4
        for x in range(TS):
            if y % 5 == 0:
                c = STONE['d']                      # 横缝
            elif (x + off) % 8 == 0:
                c = STONE['d']                      # 竖缝
            else:
                tone = [STONE['hi'], STONE['l'], STONE['l'], STONE['m']]
                c = tone[hi_((x + off) // 8, row, seed, 4)]
            t.putpixel((x, y), c)
    for i in range(6):
        x, y = hi_(i, 7, seed, TS), hi_(i, 8, seed, TS)
        PX(t, x, y, STONE['hi'])
    return t


def tile_pave(seed=47):
    """铺装：2px 细格 + 暖灰砖"""
    t = new_tile(STONE['l'])
    for y in range(TS):
        for x in range(TS):
            if x % 8 == 0 or y % 4 == 0:
                c = STONE['m']
            else:
                c = STONE['hi'] if h(x // 8, y // 4, seed) < 0.5 else STONE['l']
            t.putpixel((x, y), c)
    return t


def tile_wood_floor(seed=53):
    """木地板：横板 + 木纹 + 钉点"""
    t = new_tile(WOOD['l'])
    for y in range(TS):
        for x in range(TS):
            if y % 4 == 3:
                c = WOOD['m']                       # 板缝
            elif h(x, y // 4, seed) < 0.12:
                c = WOOD['m']                       # 木纹
            else:
                c = WOOD['l'] if h(x // 4, y // 4, seed) < 0.6 else WOOD['hi']
            t.putpixel((x, y), c)
    for i in range(3):
        x, y = hi_(i, 9, seed, TS), (hi_(i, 10, seed, 4)) * 4 + 3
        PX(t, x, y, WOOD['d'])
    return t


def tile_farm(seed=59):
    """农田：竖垄 + 作物点"""
    t = new_tile(FARM['l'])
    for y in range(TS):
        for x in range(TS):
            if x % 4 == 0:
                c = FARM['m']                       # 垄沟
            elif x % 4 == 2 and h(x, y, seed) < 0.55:
                c = FARM['crop'] if h(x, y, seed + 1) < 0.7 else FARM['crop_d']
            else:
                c = FARM['hi'] if h(x // 4, y // 4, seed) < 0.5 else FARM['l']
            t.putpixel((x, y), c)
    return t


def tile_bare(seed=67):
    """裸土：褐色 + 小石"""
    t = tile_dirt(seed, C('A8845A'), pebbles=20)
    for i in range(5):
        x, y = hi_(i, 11, seed, TS), hi_(i, 12, seed, TS)
        PX(t, x, y, ROCK['l'])
        PX(t, x + 1, y, ROCK['m'])
    return t


# ---------------------------------------------------------------- 崖壁（横向 16×16，水平可平铺；MAP 按行叠 2~3 行）
# 48 行的「宏观岩层剖面」——TOP/ROW_A/ROW_B 各切 16 行，叠放后岩层自然连续（不会出现 16px 周期横纹）
_WALL_BANDS = [(0, 1, 'hi'), (2, 4, 'l'), (5, 7, 'lm'), (8, 8, 'xd'), (9, 14, 'm'),
               (15, 18, 'l'), (19, 19, 'xd'), (20, 27, 'd'), (28, 30, 'm'), (31, 31, 'xd'),
               (32, 37, 'd'), (38, 41, 'xd'), (42, 45, 'd'), (46, 47, 'xd')]


def _macro_rows():
    rows = []
    for (y0, y1, key) in _WALL_BANDS:
        for y in range(y0, y1 + 1):
            rows.append(key)
    return rows


MACRO = _macro_rows()


def _wall_jitter(x):
    """列向层界抖动（与 tile 种类无关 → 上下叠放时接缝连续）"""
    return hi_(x, 9, 909, 3) - 1


def _wall_color(key, x, y):
    if key == 'hi':
        return WALL['hi']
    if key == 'l':
        return WALL['l']
    if key == 'lm':
        return WALL['l'] if h(x, y, 313) < 0.5 else WALL['m']
    if key == 'm':
        return WALL['m']
    if key == 'd':
        return WALL['d'] if h(x, y, 317) < 0.7 else WALL['m']
    return WALL['xd']


def tile_wall(kind, seed=71):
    """崖壁 tile：宏观岩层切片 + 列向抖动 + 碎石点 + 短裂缝 + 苔藓"""
    t = new_tile()
    if kind == 'WALL_EDGE':
        prof = ['d', 'xd', 'xd', 'moss', 'moss', 'moss'] + [None] * 10
    else:
        base = {'WALL_TOP': 0, 'WALL_ROW_A': 16, 'WALL_ROW_B': 32}[kind]
        prof = [MACRO[(base + y) % 48] for y in range(TS)]
    for x in range(TS):
        j = _wall_jitter(x)
        for y in range(TS):
            key = prof[(y - j) % TS]
            if key is None:
                continue
            t.putpixel((x, y), WALL['moss'] if key == 'moss' else _wall_color(key, x, y))
    # 碎石/亮面点
    for i in range(24):
        x, y = hi_(i, 1, seed + len(kind), TS), hi_(i, 2, seed, TS)
        if prof[(y - _wall_jitter(x)) % TS] is None:
            continue
        t.putpixel((x, y), WALL['hi'] if h(i, 3, seed) < 0.42 else WALL['d'])
        if h(i, 7, seed) < 0.3:
            t.putpixel(((x + 1) % TS, y), WALL['m'])
    # 短裂缝（不形成整列 → 不像木板）
    for i in range(3):
        x = hi_(i, 4, seed, TS)
        y0 = hi_(i, 5, seed, TS)
        for k in range(hi_(i, 6, seed, 4) + 2):
            yy = (y0 + k) % TS
            if prof[(yy - _wall_jitter(x)) % TS] is not None:
                t.putpixel((x, yy), WALL['xd'])
    # 苔藓斑（只在中下部岩层）
    if kind != 'WALL_TOP':
        for i in range(7):
            x, y = hi_(i, 8, seed, TS), 4 + hi_(i, 9, seed, TS - 5)
            if prof[(y - _wall_jitter(x)) % TS] is None:
                continue
            t.putpixel((x, y), WALL['moss'])
            if h(i, 10, seed) < 0.55:
                t.putpixel(((x + 1) % TS, y), WALL['moss'])
    return t


# ---------------------------------------------------------------- props（透明底）
def _mask(w, hgt):
    return Image.new('L', (w, hgt), 0)


def _ell(m, cx, cy, rx, ry):
    ImageDraw.Draw(m).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255)


def _rect(m, x0, y0, x1, y1):
    ImageDraw.Draw(m).rectangle([x0, y0, x1, y1], fill=255)


def _shade(canvas, mask, ox, oy, pal, out, hi_c, l_c, m_c, d_c):
    """按「距边缘左上距离」分 4 阶 + 1px 彩色深描边"""
    w, hh = mask.size
    md = mask.load()
    layer = Image.new('RGBA', (w, hh), (0, 0, 0, 0))

    def solid(x, y):
        return 0 <= x < w and 0 <= y < hh and md[x, y] > 0

    for y in range(hh):
        for x in range(w):
            if not md[x, y]:
                continue
            if not solid(x - 1, y - 1):
                c = hi_c
            elif not solid(x - 2, y - 2):
                c = l_c
            elif not solid(x + 1, y + 2) or not solid(x + 2, y + 1):
                c = d_c
            else:
                c = m_c
            layer.putpixel((x, y), c)
    dil = mask.filter(ImageFilter.MaxFilter(3)).load()
    for y in range(hh):
        for x in range(w):
            if dil[x, y] and not md[x, y]:
                layer.putpixel((x, y), out)
    canvas.alpha_composite(layer, (ox, oy))


def _leaf_texture(canvas, mask, ox, oy, main_cols, autumn_cols, seed, mix):
    w, hh = mask.size
    md = mask.load()
    for i in range(26):
        x, y = hi_(i, 1, seed, w), hi_(i, 2, seed, hh)
        if not md[x, y]:
            continue
        if mix and autumn_cols and h(i, 3, seed) < 0.35:
            c = autumn_cols[hi_(i, 4, seed, len(autumn_cols))]
        else:
            c = main_cols[0] if h(i, 5, seed) < 0.45 else main_cols[1]
        canvas.putpixel((ox + x, oy + y), c)
        if h(i, 6, seed) < 0.6:
            canvas.putpixel((ox + (x + 1) % w, oy + y), c)


def prop_tree(w, hgt, season, mix=False, seed=101, small=False):
    """树：树干 + 6 叶团剪影 + 叶缘缺口 + 成簇叶点；anchor = 底部中心"""
    img = Image.new('RGBA', (w, hgt), (0, 0, 0, 0))
    cx = w // 2
    base_y = hgt - 1
    # 投影（不透明深绿，alpha 仍为 255，符合「主体仅 0/255」）
    sh = _mask(w, hgt)
    _ell(sh, cx, base_y - 1, 9 if not small else 6, 2)
    shl = Image.new('RGBA', (w, hgt), (0, 0, 0, 0))
    shl.paste(FOLIAGE['g_o'], (0, 0, w, hgt), sh)
    img.alpha_composite(shl)
    # 树干
    tw = 2 if small else 3
    th = 8 if small else 12
    for y in range(base_y - th, base_y + 1):
        for x in range(cx - tw // 2, cx - tw // 2 + tw):
            img.putpixel((x, y), FOLIAGE['trunk'] if x < cx else FOLIAGE['trunk_d'])
    # 树冠
    cw, ch = w, hgt - th - 2
    m = _mask(cw, ch)
    rx, ry = (7, 5) if small else (12, 9)
    ccx, ccy = cx, ch // 2 + 1
    _ell(m, ccx, ccy + 3, rx, ry - 1)
    _ell(m, ccx - rx + 3, ccy - 1, rx - 4, ry - 2)
    _ell(m, ccx + rx - 3, ccy - 1, rx - 4, ry - 2)
    _ell(m, ccx - 4, ccy - 4, rx - 5, ry - 2)
    _ell(m, ccx + 4, ccy - 4, rx - 5, ry - 2)
    _ell(m, ccx, ccy - 6, rx - 4, ry - 3)
    # 叶缘缺口（只切最外圈）
    dm = ImageDraw.Draw(m)
    for i in range(12 if not small else 7):
        a = 6.2831853 * h(i, 1, seed)
        ex = ccx + math.cos(a) * (rx + 1.6)
        ey = ccy + math.sin(a) * (ry + 1.2)
        rr = 1.2 + h(i, 2, seed) * 1.1
        dm.ellipse([ex - rr, ey - rr, ex + rr, ey + rr], fill=0)
    if season == 'green':
        cols = (FOLIAGE['g_hi'], FOLIAGE['g_l'], FOLIAGE['g_m'], FOLIAGE['g_d'])
        leafpal = ([FOLIAGE['g_hi'], FOLIAGE['g_m']], None)
    else:
        cols = (FOLIAGE['a_hi'], FOLIAGE['a_l'], FOLIAGE['a_m'], FOLIAGE['a_d'])
        leafpal = (None, [FOLIAGE['a_hi'], FOLIAGE['a_m']])
    out = cols[3]
    _shade(img, m, 0, base_y - th - ch + 1, None, out, cols[0], cols[1], cols[2], cols[3])
    if season == 'green':
        _leaf_texture(img, m, 0, base_y - th - ch + 1, [FOLIAGE['g_hi'], FOLIAGE['g_d']],
                      [FOLIAGE['a_hi'], FOLIAGE['a_m']], seed, mix)
    else:
        _leaf_texture(img, m, 0, base_y - th - ch + 1, [FOLIAGE['a_hi'], FOLIAGE['a_d']], None, seed, mix)
    if mix:      # 混叶：下部补秋色
        for i in range(10):
            x, y = hi_(i, 7, seed, cw), ch // 2 + hi_(i, 8, seed, ch // 2)
            if y < ch and m.getpixel((x, y)):
                img.putpixel((x, base_y - th - ch + 1 + y),
                             FOLIAGE[['a_hi', 'a_l', 'a_m'][hi_(i, 9, seed, 3)]])
    return img


def prop_bush(seed=131):
    w, hgt = 20, 16
    img = Image.new('RGBA', (w, hgt), (0, 0, 0, 0))
    m = _mask(w, hgt)
    _ell(m, 10, 11, 8, 4)
    _ell(m, 6, 8, 4, 3)
    _ell(m, 14, 8, 4, 3)
    dm = ImageDraw.Draw(m)
    for i in range(5):
        a = 6.2831853 * h(i, 1, seed)
        ex, ey = 10 + math.cos(a) * 8.6, 10 + math.sin(a) * 4.6
        dm.ellipse([ex - 1.5, ey - 1.5, ex + 1.5, ey + 1.5], fill=0)
    _shade(img, m, 0, 0, None, FOLIAGE['g_d'], FOLIAGE['a_hi'], FOLIAGE['a_l'], FOLIAGE['a_m'], FOLIAGE['a_d'])
    for i in range(10):
        x, y = hi_(i, 2, seed, w), 3 + hi_(i, 3, seed, 12)
        if m.getpixel((x, y)):
            img.putpixel((x, y), FOLIAGE['a_hi'] if h(i, 4, seed) < 0.5 else FOLIAGE['a_m'])
    return img


def prop_rock(seed=137):
    w, hgt = 14, 12
    img = Image.new('RGBA', (w, hgt), (0, 0, 0, 0))
    m = _mask(w, hgt)
    _ell(m, 7, 7, 6, 4)
    _ell(m, 5, 5, 3, 2)
    _shade(img, m, 0, 0, None, ROCK['d'], ROCK['hi'], ROCK['l'], ROCK['m'], ROCK['m'])
    for i in range(5):
        x, y = hi_(i, 1, seed, w), 4 + hi_(i, 2, seed, 7)
        if m.getpixel((x, y)):
            img.putpixel((x, y), ROCK['hi'] if h(i, 3, seed) < 0.5 else ROCK['d'])
    return img


def prop_flower(seed=139):
    w, hgt = 10, 10
    img = Image.new('RGBA', (w, hgt), (0, 0, 0, 0))
    heads = [FLOWER['cream'], FLOWER['yellow'], FLOWER['orange'], FLOWER['pink']]
    for k, (fx, fy) in enumerate([(2, 3), (5, 1), (8, 4), (4, 6)]):
        for sy in range(1, 4):
            if fy + sy < hgt:
                img.putpixel((fx, fy + sy), FLOWER['stem'])
        hc = heads[hi_(k, 1, seed, 4)]
        img.putpixel((fx, fy), hc)
        img.putpixel((fx - 1, fy + 1), hc)
        img.putpixel((fx + 1, fy + 1), hc)
        img.putpixel((fx, fy + 1), FLOWER['yellow'])
    return img


def prop_house(w, hgt, seed, large=False):
    """小屋：三角屋顶（2 色 + 檐口）+ 墙体（砖缝）+ 门 + 窗 + 石基"""
    img = Image.new('RGBA', (w, hgt), (0, 0, 0, 0))
    roof_h = max(5, hgt // 2 - 1)
    wall_y0 = roof_h + 1
    wall_y1 = hgt - 2
    cx = w // 2
    # 屋顶（三角，逐行加宽）
    for i in range(roof_h):
        y = 1 + i
        half = int(round((i + 1) * (w // 2 - 1) / float(roof_h)))
        for x in range(cx - half, cx + half + 1):
            c = HOUSE['roof'] if h(x, y, seed) < 0.62 else HOUSE['roof_d']
            img.putpixel((x, y), c)
    # 檐口（深色横条）
    for x in range(1, w - 1):
        img.putpixel((x, roof_h + 1), HOUSE['roof_d'])
    wall_y0 = roof_h + 2
    # 墙体
    for y in range(wall_y0, wall_y1 + 1):
        for x in range(2, w - 2):
            c = HOUSE['wall'] if h(x // 2, y, seed + 1) < 0.7 else HOUSE['wall_d']
            if x in (2, w - 3) or y == wall_y1:
                c = HOUSE['wood']
            img.putpixel((x, y), c)
    # 石基
    for x in range(2, w - 2):
        img.putpixel((x, wall_y1 + 1), HOUSE['base'])
    # 门
    dw = 1 if not large else 2
    for dx in range(-dw, dw + 1):
        for dy in range(wall_y1 - 2, wall_y1 + 1):
            img.putpixel((cx + dx, dy), HOUSE['wood'] if dy > wall_y1 - 2 else HOUSE['win'])
    img.putpixel((cx, wall_y1 - 1), HOUSE['win_l'])
    # 窗（左右各一）
    for wx in (4, w - 6):
        if 2 < wx < w - 3:
            for dy in range(wall_y0 + 1, wall_y0 + 3):
                for dx in range(2):
                    if wx + dx < w - 2:
                        img.putpixel((wx + dx, dy), HOUSE['win'])
            img.putpixel((wx, wall_y0 + 1), HOUSE['win_l'])
    return img


# ---------------------------------------------------------------- 组装
def build_tiles():
    t = {}
    t['GRASS_A'] = tile_grass(0, GRASS['base'], GRASS['l'], GRASS['d'], 4)
    t['GRASS_B'] = tile_grass(1, GRASS['m'], GRASS['l'], GRASS['d'], 2)
    t['GRASS_C'] = tile_grass(2, GRASS['l'], GRASS['base'], GRASS['xd'], 5)
    t['GRASS_D'] = tile_grass(3, GRASS['d'], GRASS['m'], GRASS['xd'], 1)
    t['WATER_A'] = tile_water(0)
    t['WATER_B'] = tile_water(7)
    t['SHORE_DEEP'] = tile_shore_deep(0)
    t['SHORE_SAND'] = tile_shore_sand()
    t['ROAD_DIRT'] = tile_dirt(11)
    t['ROAD_STONE'] = tile_road_stone()
    t['ROAD_SMALL'] = tile_road_small()
    t['PATH_DIRT'] = tile_path_dirt()
    t['WALL_TOP'] = tile_wall('WALL_TOP')
    t['WALL_ROW_A'] = tile_wall('WALL_ROW_A', 3)
    t['WALL_ROW_B'] = tile_wall('WALL_ROW_B', 5)
    t['WALL_EDGE'] = tile_wall('WALL_EDGE', 7)
    t['WOOD_FLOOR'] = tile_wood_floor()
    t['FARM'] = tile_farm()
    t['PAVE'] = tile_pave()
    t['BARE'] = tile_bare()
    return t


ORDER = ['GRASS_A', 'GRASS_B', 'GRASS_C', 'GRASS_D', 'WATER_A', 'WATER_B', 'SHORE_DEEP', 'SHORE_SAND',
         'ROAD_DIRT', 'ROAD_STONE', 'ROAD_SMALL', 'PATH_DIRT', 'WALL_TOP', 'WALL_ROW_A', 'WALL_ROW_B', 'WALL_EDGE',
         'WOOD_FLOOR', 'FARM', 'PAVE', 'BARE']

CLASS_OF = {
    'GRASS_A': 'grass', 'GRASS_B': 'grass', 'GRASS_C': 'grass', 'GRASS_D': 'grass',
    'WATER_A': 'water', 'WATER_B': 'water', 'SHORE_DEEP': 'water', 'SHORE_SAND': 'sand',
    'ROAD_DIRT': 'sand', 'ROAD_STONE': 'stone', 'ROAD_SMALL': 'sand', 'PATH_DIRT': 'sand',
    'WALL_TOP': 'wall', 'WALL_ROW_A': 'wall', 'WALL_ROW_B': 'wall', 'WALL_EDGE': 'wall',
    'WOOD_FLOOR': 'wood', 'FARM': 'farm', 'PAVE': 'stone', 'BARE': 'sand',
}

PROP_ORDER = ['TREE_GREEN', 'TREE_AUTUMN', 'TREE_MIX', 'TREE_SMALL', 'BUSH', 'ROCK', 'FLOWER',
              'HOUSE_S', 'HOUSE_L']
PROP_CLASS = {
    'TREE_GREEN': 'foliage', 'TREE_AUTUMN': 'foliage', 'TREE_MIX': 'foliage', 'TREE_SMALL': 'foliage',
    'BUSH': 'foliage', 'ROCK': 'rock', 'FLOWER': 'flower', 'HOUSE_S': 'house', 'HOUSE_L': 'house',
}


def build_props():
    p = {}
    p['TREE_GREEN'] = prop_tree(30, 40, 'green', seed=101)
    p['TREE_AUTUMN'] = prop_tree(30, 40, 'autumn', seed=107)
    p['TREE_MIX'] = prop_tree(30, 40, 'green', mix=True, seed=113)
    p['TREE_SMALL'] = prop_tree(20, 26, 'green', seed=119, small=True)
    p['BUSH'] = prop_bush()
    p['ROCK'] = prop_rock()
    p['FLOWER'] = prop_flower()
    p['HOUSE_S'] = prop_house(24, 20, 151)
    p['HOUSE_L'] = prop_house(32, 28, 157, large=True)
    return p


def pack_props(props, sheet_w=96):
    """简单货架装箱：从左到右，换行时高度取本行最大"""
    pos = {}
    x = y = 0
    row_h = 0
    for k in PROP_ORDER:
        im = props[k]
        if x + im.width > sheet_w:
            x = 0
            y += row_h + 1
            row_h = 0
        pos[k] = (x, y)
        x += im.width + 1
        row_h = max(row_h, im.height)
    sheet_h = y + row_h
    sheet = Image.new('RGBA', (sheet_w, sheet_h), (0, 0, 0, 0))
    for k in PROP_ORDER:
        sheet.alpha_composite(props[k], pos[k])
    return sheet, pos


def main():
    tiles = build_tiles()
    rows = (len(ORDER) + COLS - 1) // COLS
    sheet = Image.new('RGBA', (COLS * TS, rows * TS), (0, 0, 0, 0))
    tiles_json = {}
    for i, k in enumerate(ORDER):
        cx, cy = i % COLS, i // COLS
        sheet.alpha_composite(tiles[k], (cx * TS, cy * TS))
        tiles_json[k] = {'x': cx, 'y': cy}
    sheet.save(OUT_TILESET_PNG)

    meta = {
        'tileSize': TS,
        'columns': COLS,
        'rows': rows,
        'tiles': tiles_json,
        'anims': {'WATER': ['WATER_A', 'WATER_B']},
        'classes': CLASS_OF,
        'palettes': PALETTES,
        'propsClasses': PROP_CLASS,          # props 的类映射（props.json 顶层只放 prop 条目，元数据统一放这里）
        'propsPalettes': PALETTES,
        # 无缝声明：h=水平平铺（地图横向），v=垂直平铺。岸线/崖底只横向铺，不参与垂直判定
        'seamless': {k: {'h': True, 'v': k not in ('SHORE_DEEP', 'SHORE_SAND', 'WALL_EDGE')} for k in ORDER},
        'scale': 4,
        'note': '合肥试点最小暖色 tileset；16×16 逻辑 → 4× = 64px 画在 256px 瓦片（沿用 PIXEL_BLOCK:4）',
    }
    with open(OUT_TILESET_JSON, 'w', encoding='utf-8') as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)

    props = build_props()
    psheet, ppos = pack_props(props)
    psheet.save(OUT_PROPS_PNG)
    pmeta = {}                              # 契约：顶层只放 prop 条目（x/y/w/h/anchor），不含任何元数据字段
    for k in PROP_ORDER:
        im = props[k]
        x, y = ppos[k]
        pmeta[k] = {'x': x, 'y': y, 'w': im.width, 'h': im.height, 'anchor': [im.width // 2, im.height]}
    with open(OUT_PROPS_JSON, 'w', encoding='utf-8') as f:
        json.dump(pmeta, f, ensure_ascii=False, indent=1)

    print('tileset.png', sheet.size, 'tiles', len(ORDER))
    print('props.png  ', psheet.size, 'props', len(PROP_ORDER))


if __name__ == '__main__':
    main()
