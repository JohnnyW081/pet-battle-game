#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
gen_proposal.py — SNES/GBA 暖色顶视像素风 · Phase 0 风格样张生成器（可复现）

产出（都在 art/style-proposal/）：
  proposal.png          640×480 = 320×240 逻辑 ×2 的 mock 场景
                        含：草×3、水×2 帧、土路、崖壁、树×2、灌木、花草石块、
                            五行宠（火兔）新风格 1 帧、玩家 1 帧、左上 HP/SP HUD
  proposal-tileset.png  640×480 资源条（中文标注，给 MAP/UI 看规格与帧数）

用法：python art/style-proposal/gen_proposal.py
约束：只读 art/_ref/fonts/ 的字体（运行时转 ttf 到系统 temp）；
      不碰 index.html / art/sprites.json / art/frames.json / art/species-db.json
"""
import os
import math
import random
import tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from fontTools.ttLib import TTFont as FTFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_SRC = os.path.normpath(os.path.join(HERE, '..', '_ref', 'fonts', 'fusion-pixel-12px-monospaced-sc.woff2'))
W, H = 320, 240
SCALE = 2
OUT_SCENE = os.path.join(HERE, 'proposal.png')
OUT_SHEET = os.path.join(HERE, 'proposal-tileset.png')

# ---------------------------------------------------------------- 暖色 SNES 盘
P = {
    'g_hi': (0xDC, 0xDF, 0x5C), 'g_l': (0xC6, 0xD0, 0x46), 'g_m': (0xA8, 0xC0, 0x3C),
    'g_d': (0x88, 0xA5, 0x36), 'g_xd': (0x62, 0x80, 0x2C),
    'w_dp': (0x17, 0x4A, 0x5A), 'w_d': (0x21, 0x69, 0x7C), 'w_m': (0x2E, 0x87, 0x9A),
    'w_l': (0x45, 0xAB, 0xB8), 'w_hi': (0x9A, 0xDD, 0xDE),
    's_hi': (0xE4, 0xC8, 0x86), 's_l': (0xCD, 0xAB, 0x6C), 's_m': (0xB0, 0x8C, 0x52),
    's_d': (0x8A, 0x6C, 0x3C),
    'r_hi': (0xD6, 0xC9, 0xA6), 'r_l': (0xB6, 0xA7, 0x82), 'r_m': (0x93, 0x84, 0x62),
    'r_d': (0x70, 0x63, 0x48), 'r_xd': (0x4B, 0x42, 0x32),
    'f_hi': (0xEC, 0xE3, 0x62), 'f_l': (0xC8, 0xD1, 0x45), 'f_m': (0x96, 0xB2, 0x38),
    'f_d': (0x55, 0x7C, 0x2A), 'f_o': (0x2E, 0x46, 0x18),
    'a_hi': (0xF7, 0xB0, 0x44), 'a_l': (0xE0, 0x88, 0x2E), 'a_m': (0xB4, 0x60, 0x1E),
    'a_d': (0x74, 0x3C, 0x14), 'a_o': (0x46, 0x24, 0x0C),
    'tr_l': (0x8A, 0x5C, 0x33), 'tr_d': (0x5C, 0x3A, 0x1F),
    'pt_hi': (0xFF, 0xD9, 0xA0), 'pt_l': (0xFF, 0x9E, 0x46), 'pt_m': (0xE8, 0x5A, 0x24),
    'pt_d': (0xB8, 0x3A, 0x14), 'pt_o': (0x5E, 0x1E, 0x0C),
    'fl_hi': (0xFF, 0xE8, 0x8A), 'fl_l': (0xF7, 0xB0, 0x44), 'fl_m': (0xE0, 0x88, 0x2E),
    'fl_d': (0xB4, 0x60, 0x1E), 'fl_o': (0x6B, 0x30, 0x10),
    'eye': (0xFF, 0xFA, 0xE8), 'pup': (0x2B, 0x14, 0x0C),
    'h_d': (0x2A, 0x4A, 0xB4), 'h_l': (0x5F, 0x8D, 0xE8), 'h_o': (0x14, 0x1C, 0x46),
    'sk': (0xF2, 0xC7, 0x9A), 'sk_d': (0xD3, 0x9F, 0x74), 'sk_o': (0x6B, 0x44, 0x2A),
    'bt_d': (0x24, 0x2E, 0x64), 'bt_l': (0x46, 0x5A, 0xA8),
    'pnl': (0x24, 0x1B, 0x2E), 'pnl_l': (0x3A, 0x2A, 0x46),
    'brd': (0xE6, 0xC2, 0x6E), 'brd_d': (0x9C, 0x76, 0x36),
    'hp': (0xE8, 0x3B, 0x36), 'hp_d': (0x5A, 0x22, 0x24),
    'sp': (0x3F, 0x84, 0xE6), 'sp_l': (0x7F, 0xAF, 0xF2), 'sp_d': (0x22, 0x38, 0x6A),
    'txt': (0xF6, 0xEE, 0xD8), 'shd': (0x2A, 0x3C, 0x18), 'shd_s': (0x8A, 0x6C, 0x3C),
    'wht': (0xFF, 0xFF, 0xFF), 'bar_g': (0x7A, 0xD0, 0x3A), 'bar_gd': (0x2A, 0x40, 0x1A),
}


# ---------------------------------------------------------------- 基础工具
def px(im, x, y, c):
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), c)


def rect(im, x0, y0, x1, y1, c):
    ImageDraw.Draw(im).rectangle([x0, y0, x1, y1], fill=c)


_fonts = {}


def font(size):
    if size not in _fonts:
        tmp = os.path.join(tempfile.gettempdir(), 'fusion-pixel-12px-sc.ttf')
        if not os.path.exists(tmp):
            f = FTFont(FONT_SRC)
            f.flavor = None
            f.save(tmp)
        _fonts[size] = ImageFont.truetype(tmp, size)
    return _fonts[size]


def text(im, x, y, s, c, size=12, shadow=None, align='lt'):
    """像素字：灰度渲染后阈值二值化，保证硬边（无抗锯齿灰边）"""
    ft = font(size)
    tw = int(ft.getlength(s))
    if align == 'rt':
        x -= tw
    elif align == 'ct':
        x -= tw // 2
    layer = Image.new('L', im.size, 0)
    ImageDraw.Draw(layer).text((x, y), s, font=ft, fill=255)
    mask = layer.point(lambda a: 255 if a >= 128 else 0)
    if shadow:
        im.paste(shadow, (1, 1), mask)
    im.paste(c, (0, 0), mask)
    return tw


# ---------------------------------------------------------------- 蒙版精灵（3~4 阶明暗 + 彩色深描边）
def m_new(w, h):
    return Image.new('L', (w, h), 0)


def m_ell(m, cx, cy, rx, ry):
    ImageDraw.Draw(m).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255)


def m_rect(m, x0, y0, x1, y1):
    ImageDraw.Draw(m).rectangle([x0, y0, x1, y1], fill=255)


def shade(img, mask, ox, oy, pal, outline=True, dither=0.0, rnd=None):
    """按「距边缘左上距离」分阶上色：hi/l/m/d + 1px 彩色深描边（SNES 手绘感）"""
    w, h = mask.size
    md = mask.load()
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))

    def solid(dx, dy):
        xx, yy = ox * 0 + dx, dy  # 占位，实际在循环内用闭包变量
        return False

    for y in range(h):
        for x in range(w):
            if not md[x, y]:
                continue

            def s(dx, dy, x=x, y=y):
                xx, yy = x + dx, y + dy
                return 0 <= xx < w and 0 <= yy < h and md[xx, yy] > 0

            if not s(-1, -1):
                c = pal['hi']
            elif not s(-2, -2):
                c = pal['l']
            elif not s(1, 2) or not s(2, 1):
                c = pal['d']
            else:
                c = pal['m']
                if dither and rnd and rnd.random() < dither:
                    c = pal['l']
            out.putpixel((x, y), (c[0], c[1], c[2], 255))
    if outline:
        dil = mask.filter(ImageFilter.MaxFilter(3)).load()
        for y in range(h):
            for x in range(w):
                if dil[x, y] and not md[x, y]:
                    c = pal['o']
                    out.putpixel((x, y), (c[0], c[1], c[2], 255))
    img.paste(out, (ox, oy), out)


def fill_region(img, mask, region, ox, oy, c):
    """在 mask 内、region 覆盖处填色（肚子/内耳/腮红等细节）"""
    w, h = mask.size
    md, rd = mask.load(), region.load()
    for y in range(h):
        for x in range(w):
            if md[x, y] and rd[x, y]:
                px(img, ox + x, oy + y, c)


# ---------------------------------------------------------------- tile
def grass_area(im, x0, y0, x1, y1, base, rnd, flower=True):
    rect(im, x0, y0, x1, y1, P[base])
    hi = {'g_hi': 'g_hi', 'g_m': 'g_l', 'g_d': 'g_m'}[base]
    dk = {'g_hi': 'g_l', 'g_m': 'g_d', 'g_d': 'g_xd'}[base]
    n = max(1, (x1 - x0) * (y1 - y0) // 26)
    # 成簇抖动（不是均匀噪点）
    for _ in range(n):
        cx = rnd.randint(x0, x1)
        cy = rnd.randint(y0, y1)
        c = P[hi] if rnd.random() < 0.6 else P[dk]
        for dx in range(rnd.randint(1, 2)):
            for dy in range(rnd.randint(1, 2)):
                px(im, cx + dx, cy + dy, c)
    for _ in range(max(1, n // 5)):        # 草叶短线
        x = rnd.randint(x0, x1 - 1)
        y = rnd.randint(y0, y1 - 2)
        px(im, x, y, P[dk])
        px(im, x, y + 1, P[dk])
    if flower:
        for _ in range(max(1, (x1 - x0) * (y1 - y0) // 1200)):
            x = rnd.randint(x0 + 2, x1 - 2)
            y = rnd.randint(y0 + 2, y1 - 2)
            c = rnd.choice([(0xF7, 0xF2, 0xC8), (0xF7, 0xD0, 0x50), (0xEE, 0x8C, 0x3C)])
            px(im, x, y, c)
            px(im, x + 1, y, c)
            px(im, x, y + 1, P['f_d'])


def water_area(im, x0, y0, x1, y1, phase, rnd):
    rect(im, x0, y0, x1, y1, P['w_m'])
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            v = (x - y + phase) % 12
            u = (x + y * 2 + phase) % 16
            if v < 4:
                px(im, x, y, P['w_d'])
            elif v == 6 and u < 6:
                px(im, x, y, P['w_l'])
            elif v == 7 and u < 4:
                px(im, x, y, P['w_l'])
    for _ in range(max(1, (x1 - x0) * (y1 - y0) // 150)):   # 高光亮斑
        x = rnd.randint(x0, max(x0, x1 - 3))
        y = rnd.randint(y0, y1 - 1)
        px(im, x, y, P['w_hi'])
        px(im, x + 1, y, P['w_hi'])
        px(im, x + 2, y, P['w_l'])
        if rnd.random() < 0.5:
            px(im, x + 1, y + 1, P['w_l'])


def water_mask(im, mask, phase, rnd):
    """只在蒙版内铺水（斜格纹 + 亮斑 + 深色岸边），不产生矩形边界"""
    md = mask.load()
    for y in range(mask.size[1]):
        for x in range(mask.size[0]):
            if not md[x, y]:
                continue
            v = (x - y + phase) % 12
            u = (x + y * 2 + phase) % 16
            c = P['w_m']
            if v < 4:
                c = P['w_d']
            elif v == 6 and u < 6:
                c = P['w_l']
            elif v == 7 and u < 4:
                c = P['w_l']
            px(im, x, y, c)
    for y in range(mask.size[1]):
        for x in range(mask.size[0]):
            if not md[x, y]:
                continue
            edge = False
            for (dx, dy) in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                xx, yy = x + dx, y + dy
                if not (0 <= xx < mask.size[0] and 0 <= yy < mask.size[1] and md[xx, yy]):
                    edge = True
            if edge:
                px(im, x, y, P['w_dp'])
            elif rnd.random() < 0.05:
                px(im, x, y, P['w_hi'])


def sand_area(im, x0, y0, x1, y1, rnd):
    rect(im, x0, y0, x1, y1, P['s_l'])
    for _ in range(max(1, (x1 - x0) * (y1 - y0) // 22)):
        cx = rnd.randint(x0, x1)
        cy = rnd.randint(y0, y1)
        c = P['s_hi'] if rnd.random() < 0.55 else P['s_m']
        px(im, cx, cy, c)
        if rnd.random() < 0.4:
            px(im, cx + 1, cy, c)
    for _ in range(max(1, (x1 - x0) * (y1 - y0) // 420)):
        x = rnd.randint(x0, x1 - 1)
        y = rnd.randint(y0, y1 - 1)
        px(im, x, y, P['s_d'])
        px(im, x + 1, y, P['s_d'])


def cliff_band(im, x0, x1, top_fn, height, rnd, grass_above=True, taper=False):
    """岩壁：草顶 → 亮顶面 2px → 深缝 1px → 分层立面（高度随 x 起伏）→ 深缝 + 苔土 + 投影"""
    for x in range(x0, x1 + 1):
        t = int(top_fn(x))
        h = int(height + 3 * math.sin(x / 27.0) + 2 * math.sin(x / 9.0))
        if taper:
            k = (x1 - x) / max(1.0, (x1 - x0) * 0.22)
            if k < 1:
                h = max(3, int(h * max(0.15, k)))
        if h < 3:
            continue
        if grass_above:
            px(im, x, t - 1, P['g_d'])
            if rnd.random() < 0.12:                      # 顶边垂下的草穗
                px(im, x, t - 2, P['g_xd'])
        px(im, x, t, P['r_hi'])
        px(im, x, t + 1, P['r_l'])
        px(im, x, t + 2, P['r_xd'])
        for dy in range(3, h):
            yy = t + dy
            if dy % 5 == 0:
                c = P['r_d']
            elif dy % 5 == 3:
                c = P['r_m']
            else:
                c = P['r_l'] if rnd.random() < 0.42 else P['r_m']
            px(im, x, yy, c)
        px(im, x, t + h - 1, P['r_xd'])
        if x % 21 == 0:                                  # 竖向裂缝
            for dy in range(4, h - 1):
                px(im, x, t + dy, P['r_xd'])
        if rnd.random() < 0.25:                          # 底部苔/土
            px(im, x, t + h, P['g_xd'])
        else:
            px(im, x, t + h, P['shd'])


def pebble(im, x, y, rnd, big=False):
    px(im, x, y, P['r_hi'])
    px(im, x + 1, y, P['r_hi'])
    px(im, x, y + 1, P['r_l'])
    px(im, x + 1, y + 1, P['r_m'])
    px(im, x + 2, y + 1, P['r_d'])
    px(im, x, y + 2, P['r_d'])
    if big:
        px(im, x + 2, y, P['r_l'])
        px(im, x + 1, y + 2, P['r_d'])
        px(im, x - 1, y + 1, P['r_m'])
        px(im, x + 3, y + 2, P['shd'])


# ---------------------------------------------------------------- 精灵（蒙版法）
def tree(im, bx, by, pref, rnd, scale=1.0):
    """3/4 顶视树：短影 + 树干（可见）+ 5~6 叶团树冠（深→亮，左上受光）"""
    pal = {k: P[pref + k] for k in ('hi', 'l', 'm', 'd', 'o')}
    s = scale
    # 投影（短而深，偏右下）
    ImageDraw.Draw(im).ellipse([bx - 10 * s, by - 3 * s, bx + 12 * s, by + 3 * s], fill=P['shd'])
    # 树干（4px 宽 + 左侧亮边 + 根部外扩）
    tw = max(2, int(4 * s))
    top = by - int(12 * s)
    rect(im, bx - tw // 2, top, bx - tw // 2 + tw - 1, by - 1, P['tr_d'])
    rect(im, bx - tw // 2, top, bx - tw // 2, by - 2, P['tr_l'])
    rect(im, bx - tw // 2 - 1, by - 2, bx - tw // 2 + tw, by - 1, P['tr_d'])
    px(im, bx - tw // 2 - 1, by - 1, P['tr_d'])
    # 树冠：多个叶团组成（云状剪影）
    m = m_new(48, 44)
    cx, cy = 24, 22
    m_ell(m, cx, cy + int(7 * s), 14 * s, 8 * s)
    m_ell(m, cx - int(11 * s), cy + int(2 * s), 10 * s, 8 * s)
    m_ell(m, cx + int(11 * s), cy + int(2 * s), 10 * s, 8 * s)
    m_ell(m, cx - int(6 * s), cy - int(6 * s), 10 * s, 8 * s)
    m_ell(m, cx + int(6 * s), cy - int(6 * s), 10 * s, 8 * s)
    m_ell(m, cx, cy - int(11 * s), 9 * s, 7 * s)
    shade(im, m, bx - 24, top - 35 + int(6 * s), pal, outline=True, dither=0.16, rnd=rnd)


def bush(im, bx, by, pref, rnd):
    pal = {k: P[pref + k] for k in ('hi', 'l', 'm', 'd', 'o')}
    ImageDraw.Draw(im).ellipse([bx - 6, by - 1, bx + 8, by + 3], fill=P['shd'])
    m = m_new(20, 16)
    m_ell(m, 10, 9, 7, 5)
    m_ell(m, 6, 7, 4, 3)
    m_ell(m, 13, 7, 4, 3)
    shade(im, m, bx - 10, by - 12, pal, outline=True, dither=0.2, rnd=rnd)


def fire_rabbit(im, ox, oy):
    """火焰兔 32×32（idle 1 帧）：圆润体积感 + 3 阶明暗 + 深红描边 + 头顶火苗"""
    pal = {k: P['pt_' + k] for k in ('hi', 'l', 'm', 'd', 'o')}
    m = m_new(32, 32)
    m_ell(m, 11, 9, 3, 7)          # 左耳
    m_ell(m, 20, 8, 3, 7)          # 右耳
    m_rect(m, 10, 12, 12, 14)      # 耳根连接
    m_rect(m, 19, 11, 21, 13)
    m_ell(m, 16, 16, 7, 6)         # 头
    m_ell(m, 16, 24, 9, 7)         # 身体
    m_ell(m, 9, 29, 4, 2)          # 左脚
    m_ell(m, 23, 29, 4, 2)         # 右脚
    m_ell(m, 25, 25, 3, 3)         # 尾巴
    shade(im, m, ox, oy, pal, outline=True, dither=0.0)
    # 腹部浅色
    reg = m_new(32, 32)
    m_ell(reg, 16, 26, 5, 4)
    fill_region(im, m, reg, ox, oy, P['pt_hi'])
    # 内耳
    reg = m_new(32, 32)
    m_ell(reg, 11, 8, 1, 5)
    m_ell(reg, 20, 7, 1, 5)
    fill_region(im, m, reg, ox, oy, P['fl_hi'])
    # 眼（白 + 瞳孔）
    rect(im, ox + 12, oy + 15, ox + 13, oy + 17, P['eye'])
    rect(im, ox + 18, oy + 15, ox + 19, oy + 17, P['eye'])
    px(im, ox + 13, oy + 16, P['pup'])
    px(im, ox + 18, oy + 16, P['pup'])
    px(im, ox + 16, oy + 18, P['pup'])          # 鼻
    px(im, ox + 15, oy + 19, P['pt_d'])
    px(im, ox + 17, oy + 19, P['pt_d'])
    # 头顶火苗（2 阶 + 深描边）
    flame = [(16, 0), (15, 1), (16, 1), (17, 1), (14, 2), (15, 2), (16, 2), (17, 2), (18, 2),
             (15, 3), (16, 3), (17, 3)]
    for (fx, fy) in flame:
        px(im, ox + fx, oy + fy, P['fl_m'])
    for (fx, fy) in [(16, 0), (15, 1), (16, 1), (15, 2), (16, 2)]:
        px(im, ox + fx, oy + fy, P['fl_hi'])
    for (fx, fy) in [(14, 2), (18, 2), (14, 3), (18, 3), (16, 4), (15, 4), (17, 4)]:
        px(im, ox + fx, oy + fy, P['fl_o'])


def hero(im, ox, oy):
    """玩家 16×24：蓝发小勇者（3 阶明暗 + 深蓝描边 + 短影）"""
    ImageDraw.Draw(im).ellipse([ox + 2, oy + 20, ox + 14, oy + 24], fill=P['shd'])
    m = m_new(16, 24)
    m_ell(m, 8, 6, 6, 6)        # 头发
    m_ell(m, 8, 11, 5, 4)       # 脸
    m_rect(m, 3, 13, 12, 19)    # 上衣
    m_rect(m, 4, 19, 11, 22)    # 裤
    m_rect(m, 4, 22, 5, 23)     # 左靴
    m_rect(m, 10, 22, 11, 23)   # 右靴
    pal = {'hi': P['h_l'], 'l': P['h_l'], 'm': P['h_d'], 'd': P['h_o'], 'o': P['h_o']}
    shade(im, m, ox, oy, pal, outline=True, dither=0.0)
    # 脸
    rect(im, ox + 4, oy + 10, ox + 11, oy + 13, P['sk'])
    rect(im, ox + 4, oy + 10, ox + 11, oy + 10, P['h_d'])
    rect(im, ox + 5, oy + 14, ox + 10, oy + 14, P['sk_d'])
    px(im, ox + 5, oy + 11, P['pup'])
    px(im, ox + 10, oy + 11, P['pup'])
    px(im, ox + 4, oy + 13, P['sk_d'])
    px(im, ox + 11, oy + 13, P['sk_d'])
    # 衣服（蓝衣 + 亮面 + 腰带）
    rect(im, ox + 4, oy + 15, ox + 11, oy + 19, P['bt_d'])
    rect(im, ox + 4, oy + 15, ox + 6, oy + 18, P['bt_l'])
    rect(im, ox + 4, oy + 19, ox + 11, oy + 19, P['tr_d'])
    rect(im, ox + 4, oy + 20, ox + 11, oy + 21, P['bt_d'])
    px(im, ox + 3, oy + 16, P['sk_d'])
    px(im, ox + 12, oy + 16, P['sk_d'])
    px(im, ox + 3, oy + 17, P['sk'])
    px(im, ox + 12, oy + 17, P['sk'])


def hp_bar(im, x, y, w, ratio, fg, bg):
    rect(im, x, y, x + w + 1, y + 3, P['wht'])
    rect(im, x + 1, y + 1, x + w, y + 2, bg)
    fw = int((w - 1) * ratio)
    if fw > 0:
        rect(im, x + 1, y + 1, x + fw, y + 2, fg)


# ---------------------------------------------------------------- HUD
def hud(im, x, y):
    A = P
    w, h = 116, 34
    rect(im, x + 1, y, x + w - 2, y + h - 1, A['pnl'])
    rect(im, x, y + 1, x + w - 1, y + h - 2, A['pnl'])
    for xx in range(x + 1, x + w - 1):
        px(im, xx, y, A['brd'])
        px(im, xx, y + h - 1, A['brd_d'])
    for yy in range(y + 1, y + h - 1):
        px(im, x, yy, A['brd'])
        px(im, x + w - 1, yy, A['brd_d'])
    for i in range(8):                                   # 右上切角
        px(im, x + w - 2 - i, y + 1 + i, A['pnl_l'])
    rect(im, x + 2, y + 2, x + 24, y + h - 3, A['pnl_l'])
    blob_c = (0x3C, 0x4E, 0x7A)
    ImageDraw.Draw(im).ellipse([x + 5, y + 7, x + 23, y + 25], fill=A['brd_d'])
    ImageDraw.Draw(im).ellipse([x + 6, y + 8, x + 22, y + 24], fill=blob_c)
    rect(im, x + 10, y + 12, x + 18, y + 15, A['h_d'])
    rect(im, x + 11, y + 12, x + 15, y + 13, A['h_l'])
    rect(im, x + 11, y + 16, x + 17, y + 19, A['sk'])
    px(im, x + 12, y + 17, A['pup'])
    px(im, x + 16, y + 17, A['pup'])
    rect(im, x + 10, y + 20, x + 18, y + 22, A['bt_l'])
    text(im, x + 28, y + 3, 'HP', A['hp'], 12, shadow=(0x14, 0x0C, 0x18))
    text(im, x + 46, y + 3, '61', A['txt'], 12, shadow=(0x14, 0x0C, 0x18))
    hp_bar(im, x + 28, y + 16, 44, 0.82, A['hp'], A['hp_d'])
    text(im, x + 76, y + 3, 'SP', A['sp_l'], 12, shadow=(0x14, 0x0C, 0x18))
    for i in range(4):
        bx = x + 76 + i * 10
        rect(im, bx, y + 17, bx + 8, y + 20, A['sp_d'])
        if i < 3:
            rect(im, bx, y + 17, bx + 8, y + 19, A['sp'])
            rect(im, bx, y + 17, bx + 8, y + 17, A['sp_l'])


# ---------------------------------------------------------------- 场景
def shore_x(y):
    return 200 + 26 * math.sin(y / 52.0) + 9 * math.sin(y / 15.0)


def ridge_y(x):
    return 96 + 13 * math.sin(x / 58.0) + 5 * math.sin(x / 19.0)


def build_scene():
    rnd = random.Random(20261223)
    im = Image.new('RGB', (W, H), P['g_m'])

    # 1) 先铺水（帧A），再按水岸曲线盖回陆地
    water_area(im, 120, 0, W - 1, H - 1, 0, rnd)
    for y in range(0, H):
        sx = int(shore_x(y))
        base = P['g_hi'] if y <= 120 else P['g_m']
        for x in range(0, sx):
            px(im, x, y, base)

    # 2) 陆地手绘纹理（成簇抖动 + 草叶 + 小野花）
    for _ in range(1500):
        y = rnd.randint(0, H - 1)
        sx = int(shore_x(y))
        x = rnd.randint(0, max(1, sx - 2))
        c = P['g_l'] if y <= 120 else P['g_d']
        if rnd.random() < 0.35:
            c = P['g_d'] if y <= 120 else P['g_xd']
        px(im, x, y, c)
        if rnd.random() < 0.45:
            px(im, x + 1, y, c)
    for _ in range(360):
        x = rnd.randint(0, 200)
        y = rnd.randint(0, H - 2)
        if x < int(shore_x(y)) - 2:
            c = P['g_d'] if y <= 120 else P['g_xd']
            px(im, x, y, c)
            px(im, x, y + 1, c)
    for _ in range(90):                       # 草丛簇（3~5 根草叶成团）
        cx = rnd.randint(2, 195)
        cy = rnd.randint(2, H - 6)
        if cx > int(shore_x(cy)) - 8:
            continue
        c = P['g_d'] if cy <= 120 else P['g_xd']
        for k in range(rnd.randint(3, 5)):
            bx_ = cx + rnd.randint(-3, 3)
            by_ = cy + rnd.randint(-2, 2)
            px(im, bx_, by_, c)
            px(im, bx_, by_ + 1, c)
            px(im, bx_ + rnd.choice([-1, 1]), by_ + 2, c)
    for _ in range(120):                      # 野花簇
        x = rnd.randint(2, 190)
        y = rnd.randint(2, H - 4)
        if x > int(shore_x(y)) - 6:
            continue
        c = rnd.choice([(0xF7, 0xF2, 0xC8), (0xF7, 0xD0, 0x50), (0xEE, 0x8C, 0x3C)])
        px(im, x, y, c)
        px(im, x + 1, y, c)
        px(im, x, y + 1, P['f_d'])

    # 3) 水岸：深色边 + 白色泡沫
    for y in range(0, H):
        sx = int(shore_x(y))
        px(im, sx - 1, y, P['w_dp'])
        px(im, sx, y, P['w_dp'])
        if rnd.random() < 0.55:
            px(im, sx + 1, y, P['w_hi'])
        if rnd.random() < 0.3:
            px(im, sx + 2, y, P['w_l'])

    # 4) 帧B 小水湾（右上，展示「同 tile 两帧」）
    pond = m_new(W, H)
    ImageDraw.Draw(pond).ellipse([134, 26, 184, 56], fill=255)
    water_mask(im, pond, 6, rnd)
    for _ in range(9):                       # 岸边白色泡沫
        y = rnd.randint(28, 54)
        x = rnd.randint(135, 183)
        if pond.getpixel((x, y)) and not pond.getpixel((x - 1, y)):
            px(im, x + 1, y, P['w_hi'])

    # 5) 左上高地台地边缘（崖壁 + 台地下投影）
    cliff_band(im, 0, 206, ridge_y, 15, rnd, taper=True)

    # 6) 沙地滩（沿岸有机形状，边缘抖动咬合）
    for y in range(122, 190):
        sx = int(shore_x(y))
        left = sx - 48 + int(10 * math.sin(y / 9.0)) + int(4 * math.sin(y / 3.7))
        for x in range(left, sx):
            if rnd.random() < 0.95:
                px(im, x, y, P['s_l'])
    # 沙面纹理（成簇 + 碎石），只在沙带内撒
    for y in range(122, 190):
        sx = int(shore_x(y))
        left = sx - 48 + int(10 * math.sin(y / 9.0)) + int(4 * math.sin(y / 3.7))
        for _ in range(max(1, (sx - left) // 2)):
            x = rnd.randint(left, sx - 1)
            c = P['s_hi'] if rnd.random() < 0.55 else P['s_m']
            px(im, x, y, c)
            if rnd.random() < 0.35:
                px(im, x + 1, y, c)
        for _ in range(max(1, (sx - left) // 14)):
            x = rnd.randint(left, sx - 2)
            px(im, x, y, P['s_d'])
            px(im, x + 1, y, P['s_d'])
    # 沙-草咬合：边界抖动
    for y in range(122, 190):
        sx = int(shore_x(y))
        left = sx - 48 + int(10 * math.sin(y / 9.0)) + int(4 * math.sin(y / 3.7))
        for dx in range(-2, 2):
            if rnd.random() < 0.5:
                px(im, left + dx, y, P['g_d'] if y <= 160 else P['g_xd'])
    for y in range(126, 186):                 # 沙岸再压回水面暗边
        sx = int(shore_x(y))
        for x in range(sx - 1, sx + 1):
            px(im, x, y, P['w_dp'])

    # 7) 土路（斜穿草地到沙滩，带碎石）
    path = [(44, 239), (62, 222), (80, 206), (100, 190), (122, 176),
            (146, 166), (170, 156), (188, 148)]
    for i in range(len(path) - 1):
        (x0, y0), (x1, y1) = path[i], path[i + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0))
        for s_ in range(steps + 1):
            t = s_ / steps
            cx = int(x0 + (x1 - x0) * t)
            cy = int(y0 + (y1 - y0) * t)
            w = 6 + int(2 * math.sin(t * 9))
            for dx in range(-w, w + 1):
                if rnd.random() < 0.92:
                    px(im, cx + dx, cy + rnd.randint(-1, 1), P['s_l'])
    for _ in range(280):
        i = rnd.randrange(len(path) - 1)
        (x0, y0), (x1, y1) = path[i], path[i + 1]
        t = rnd.random()
        cx = int(x0 + (x1 - x0) * t)
        cy = int(y0 + (y1 - y0) * t)
        px(im, cx + rnd.randint(-8, 8), cy + rnd.randint(-3, 3),
           rnd.choice([P['s_hi'], P['s_m'], P['s_d']]))

    # 8) 树 / 灌木 / 石块
    tree(im, 56, 88, 'f_', rnd)                 # 绿黄阔叶树（台地上）
    tree(im, 126, 92, 'a_', rnd)                # 秋橙阔叶树（台地边缘）
    tree(im, 30, 196, 'a_', rnd, scale=0.8)     # 小秋树（低地）
    bush(im, 88, 176, 'a_', rnd)
    bush(im, 146, 118, 'f_', rnd)
    pebble(im, 70, 190, rnd, True)
    pebble(im, 100, 214, rnd)
    pebble(im, 160, 190, rnd, True)
    pebble(im, 26, 150, rnd)

    # 9) 精灵：玩家 + 火焰兔（新风格 1 帧）+ HP 条
    hero(im, 124, 168)
    fire_rabbit(im, 168, 152)
    hp_bar(im, 168, 142, 30, 1.0, P['bar_g'], P['bar_gd'])
    text(im, 183, 130, 'Lv5', P['txt'], 12, shadow=(0x14, 0x0C, 0x18), align='ct')

    # 10) HUD
    hud(im, 6, 6)
    return im


# ---------------------------------------------------------------- 资源条
def build_sheet():
    im = Image.new('RGB', (W, H), (0x14, 0x18, 0x22))

    def t_grass(base, seed):
        t = Image.new('RGB', (16, 16), P[base])
        grass_area(t, 0, 0, 15, 15, base, random.Random(seed))
        return t

    tiles = [('草1', t_grass('g_hi', 1)), ('草2', t_grass('g_m', 2)), ('草3', t_grass('g_d', 3))]
    for ph, sd, lab in ((0, 11, '水A'), (6, 12, '水B')):
        w = Image.new('RGB', (16, 16), P['w_m'])
        water_area(w, 0, 0, 15, 15, ph, random.Random(sd))
        tiles.append((lab, w))
    s1 = Image.new('RGB', (16, 16), P['s_l'])
    sand_area(s1, 0, 0, 15, 15, random.Random(13))
    tiles.append(('土路', s1))
    c1 = Image.new('RGB', (16, 16), P['g_m'])
    cliff_band(c1, 0, 15, lambda x: 2, 12, random.Random(14), grass_above=True)
    tiles.append(('崖壁', c1))
    st = Image.new('RGB', (16, 16), P['g_hi'])
    grass_area(st, 0, 0, 15, 15, 'g_hi', random.Random(15), flower=False)
    pebble(st, 4, 7, random.Random(16), True)
    tiles.append(('石块', st))
    fl = Image.new('RGB', (16, 16), P['g_hi'])
    grass_area(fl, 0, 0, 15, 15, 'g_hi', random.Random(17), flower=False)
    for (x, y, c) in [(4, 5, (0xF7, 0xF2, 0xC8)), (10, 9, (0xF7, 0xD0, 0x50)), (6, 11, (0xEE, 0x8C, 0x3C))]:
        px(fl, x, y, c)
        px(fl, x + 1, y, c)
        px(fl, x, y + 1, P['f_d'])
    tiles.append(('花草', fl))

    for i, (label, t) in enumerate(tiles):
        x = 8 + i * 34
        rect(im, x - 1, 15, x + 16, 32, (0x3A, 0x2A, 0x46))
        im.paste(t, (x, 16))
        text(im, x + 8, 34, label, P['txt'], 12, align='ct')

    items = []
    for (pref, seed, lab) in (('f_', 21, '树绿'), ('a_', 22, '树秋')):
        tr = Image.new('RGB', (44, 46), (0x2C, 0x3A, 0x22))
        grass_area(tr, 0, 0, 43, 45, 'g_hi', random.Random(seed), flower=False)
        tree(tr, 22, 44, pref, random.Random(seed + 1))
        items.append((lab, tr))
    bs = Image.new('RGB', (32, 32), (0x2C, 0x3A, 0x22))
    grass_area(bs, 0, 0, 31, 31, 'g_hi', random.Random(31), flower=False)
    bush(bs, 16, 27, 'a_', random.Random(32))
    items.append(('灌木', bs))
    pr = Image.new('RGB', (32, 32), (0x2C, 0x3A, 0x22))
    grass_area(pr, 0, 0, 31, 31, 'g_hi', random.Random(33), flower=False)
    fire_rabbit(pr, 0, 0)
    items.append(('火兔', pr))
    hr = Image.new('RGB', (32, 32), (0x2C, 0x3A, 0x22))
    grass_area(hr, 0, 0, 31, 31, 'g_m', random.Random(34), flower=False)
    hero(hr, 8, 5)
    items.append(('玩家', hr))

    x = 10
    for label, it in items:
        im.paste(it, (x, 56))
        text(im, x + it.width // 2, 104, label, P['txt'], 12, align='ct')
        x += it.width + 10

    hud(im, 8, 126)
    text(im, 132, 126, 'HP/SP 面板', P['txt'], 12)
    text(im, 132, 142, '深紫底+暖金斜切边', (0xB8, 0xC4, 0xD8), 12)
    text(im, 132, 158, '圆头像+白框血条', (0xB8, 0xC4, 0xD8), 12)
    text(im, 8, 174, '水A/B：同 tile 两帧，波纹相位错 6px', (0xB8, 0xC4, 0xD8), 12)
    text(im, 8, 190, '崖壁：亮顶2px+深缝1px+分层立面', (0xB8, 0xC4, 0xD8), 12)
    text(im, 8, 206, '精灵：3~4阶明暗+彩色深描边+短影', (0xB8, 0xC4, 0xD8), 12)
    text(im, 8, 222, '规格：tile 16×16 → 2× = 32px 显示', (0xB8, 0xC4, 0xD8), 12)
    return im


def main():
    scene = build_scene()
    scene.resize((W * SCALE, H * SCALE), Image.NEAREST).save(OUT_SCENE)
    sheet = build_sheet()
    sheet.resize((W * SCALE, H * SCALE), Image.NEAREST).save(OUT_SHEET)
    for path in (OUT_SCENE, OUT_SHEET):
        im = Image.open(path).convert('RGB')
        print(os.path.basename(path), im.size, 'colors=', len(im.getcolors(maxcolors=1 << 20) or []))


if __name__ == '__main__':
    main()
