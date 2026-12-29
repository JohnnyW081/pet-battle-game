#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""VIS4C：第一版圆润造型语言统一 5 只（火兔 + 木鸡/土龟/金猴/水鲨）。

火兔 = VIS4B 精修版（第一版 fire 的 fill + 四邻域 1px 描边，原样保留）。
其余 4 只按用户指定形象重画，共用火兔的头/身/脚/尾比例：
  - 冠/顶饰 rows 2~10
  - 圆身 rows 11~28
  - 3x3 眼 rows 18~20（视平线统一）
  - 脚垫 rows 29~30（cols 7~12 / 19~24）
  - 右侧尾 rows 22~28
  - 四邻域 1px 有色描边、5 色契约、脚底 y=30、锚点 (16,30)

产出（均不改 sprites.json / frames.json）：
  art/vis4c-5-sheet.png   旧 v3 5 只 vs 新 5 只（32px+64px 两行）
  art/vis4c-fire.png      火兔 第一版原样 vs 精修版（32/64/128px）
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw, ImageFont
import build_sprites as B  # 复用 Canvas（四邻域 1px outline / ell / poly / rect / line / spans / rim）

N = 32
BG = '#0B1020'


# ---------------------------------------------------------------- 火兔（VIS4B 精修版）
def load_fire_refined():
    """从 sprites.json.bak-vis-art 的 fire fill 重算精修版（与 VIS4B 同一算法）。"""
    old = {s['id']: s for s in json.load(
        io.open(os.path.join(HERE, 'sprites.json.bak-vis-art'), encoding='utf-8'))}
    rows = old['fire']['grid']
    g = [list(r) for r in rows]
    for _ in range(4):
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
        ch = False
        for y in range(N):
            for x in range(N):
                if ext[y][x]:
                    g[y][x] = '.'
                    ch = True
        body = [(x, y) for y in range(N) for x in range(N) if g[y][x] not in '.1']
        for x, y in body:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < N and 0 <= ny < N and g[ny][nx] == '.':
                    g[ny][nx] = '1'
                    ch = True
        if not ch:
            break
    return [''.join(r) for r in g]


# ---------------------------------------------------------------- 通用零件
def eye3(cv, x, y):
    """3x3 眼：眼白 + 2x2 瞳孔（右下），与火兔同款。"""
    cv.rect(x, y, x + 2, y + 2, '4')
    cv.px(x + 1, y + 1, '1')
    cv.px(x + 2, y + 1, '1')
    cv.px(x + 1, y + 2, '1')
    cv.px(x + 2, y + 2, '1')


def common_body(cv, c='2'):
    """圆身 rows 11~27 + 脚垫 rows 29~30（与火兔同款：outline 后 cols 7~12 / 19~24）。"""
    cv.ell(16, 19, 8, 8, c)
    cv.rect(8, 29, 11, 30, c)
    cv.rect(20, 29, 23, 30, c)


def common_tail(cv, c='2'):
    """右侧小尾（与火兔尾位置相近，rows 22~28）—— 各形象再自行覆盖。"""
    cv.ell(25, 25, 2.2, 2.5, c)


def common_eyes(cv):
    eye3(cv, 9, 18)
    eye3(cv, 15, 18)


def common_mouth(cv, c='1'):
    cv.px(14, 21, c)
    cv.px(15, 21, c)
    cv.px(16, 21, c)


# ---------------------------------------------------------------- 4 只新形象

def wood_chick():
    """木 = 小鸡：绿身 + 黄嘴 + 顶上三片小叶冠（绒羽感）+ 嫩芽点缀。"""
    cv = B.Canvas()
    # 三片小叶冠（rows 5~12，与圆身相接）
    cv.ell(16, 8, 2.5, 3.5, '2')
    cv.ell(11, 9, 2, 3, '2')
    cv.ell(21, 9, 2, 3, '2')
    # 嫩芽黄尖
    cv.ell(16, 5.5, 0.8, 1, '5')
    cv.ell(11, 6.5, 0.6, 0.8, '5')
    cv.ell(21, 6.5, 0.6, 0.8, '5')
    # 圆身（与火兔同款）
    cv.ell(16, 19, 8, 8, '2')
    # 嘴（黄三角，小鸡特征）
    cv.poly([(15, 21), (17, 21), (16, 23)], '5')
    # 3x3 眼（视平线 18~20）
    common_eyes(cv)
    # 脚（黄，小鸡爪感）
    cv.rect(8, 29, 11, 30, '5')
    cv.rect(20, 29, 23, 30, '5')
    # 尾（小绿 tuft）
    cv.ell(25, 25, 2, 2.5, '2')
    cv.rim(top=1, left=1)
    return cv


def earth_turtle():
    """土 = 龟：穹顶石壳（甲片缝）+ 浅色头（ integrated 于壳前）+ 4 只厚脚 + 苔藓。"""
    cv = B.Canvas()
    # 穹顶石壳（主体，rows 14~30）
    cv.ell(16, 22, 9, 8, '2')
    # 浅色头（覆盖壳前方，rows 10~26，眼在 18~20）
    cv.ell(16, 18, 7, 6, '3')
    # 壳沿（厚边）
    cv.rect(4, 29, 28, 30, '2')
    # 甲片缝（深色，只在壳上、头下方 rows 21~27）
    cv.line(10, 21, 10, 27, '1')
    cv.line(22, 21, 22, 27, '1')
    cv.line(8, 24, 24, 24, '1')
    # 3x3 眼（在浅色头上，视平线 18~20）
    cv.rect(11, 18, 13, 20, '4')
    cv.px(12, 19, '1'); cv.px(13, 19, '1')
    cv.px(12, 20, '1'); cv.px(13, 20, '1')
    cv.rect(17, 18, 19, 20, '4')
    cv.px(18, 19, '1'); cv.px(19, 19, '1')
    cv.px(18, 20, '1'); cv.px(19, 20, '1')
    # 厚脚（4 只，粗壮，rows 29~30）
    cv.rect(6, 29, 11, 30, '2')
    cv.rect(12, 29, 16, 30, '2')
    cv.rect(17, 29, 21, 30, '2')
    cv.rect(23, 29, 27, 30, '2')
    # 尾（短）
    cv.ell(26, 27, 2, 2, '2')
    # 苔藓点缀
    cv.px(13, 25, '5')
    cv.px(19, 23, '5')
    cv.px(24, 26, '5')
    cv.rim(top=1, left=1)
    return cv


def metal_monkey():
    """金 = 猴：猴脸（圆脸+深色眼圈）+ 金毛 + 长尾（金箍感）。整体左移 1px 保证 bbox 居中。"""
    cv = B.Canvas()
    # 猴耳（两侧圆耳，rows 4~10）
    cv.ell(9, 8, 2.5, 3.5, '2')
    cv.ell(21, 8, 2.5, 3.5, '2')
    # 脸（圆，rows 11~23，眼在 18~20）
    cv.ell(15, 17, 7, 5.5, '2')
    # 身（圆，rows 18~28）
    cv.ell(15, 24, 7, 6, '2')
    # 猴脸深色眼圈
    cv.ell(11, 18, 1.8, 1.6, '1')
    cv.ell(19, 18, 1.8, 1.6, '1')
    # 3x3 眼（在眼圈里，视平线 18~20）
    cv.rect(10, 18, 12, 20, '4')
    cv.px(11, 19, '1'); cv.px(12, 19, '1')
    cv.px(11, 20, '1'); cv.px(12, 20, '1')
    cv.rect(18, 18, 20, 20, '4')
    cv.px(19, 19, '1'); cv.px(20, 19, '1')
    cv.px(19, 20, '1'); cv.px(20, 20, '1')
    # 嘴（弧）
    cv.line(13, 22, 15, 23, '1')
    cv.line(17, 22, 15, 23, '1')
    # 金箍点缀（头顶一圈 5）
    cv.ell(15, 7, 4, 1.2, '5')
    # 手臂（从身体伸出）
    cv.ell(8, 23, 2, 2.5, '2')
    cv.ell(22, 23, 2, 2.5, '2')
    # 脚
    cv.rect(7, 29, 10, 30, '2')
    cv.rect(19, 29, 22, 30, '2')
    # 长尾（金毛，向上翘，rows 15~27）
    cv.poly([(23, 25), (26, 21), (28, 19), (27, 23), (24, 27)], '2')
    cv.poly([(25, 23), (27, 20), (28, 19), (26, 24)], '5')
    cv.rim(top=1, left=1)
    return cv


def water_shark():
    """水 = 鲨鱼：背鳍 + 鳃 + 尖牙 + 尾鳍，青蓝。"""
    cv = B.Canvas()
    # 背鳍（rows 2~9，三角）
    cv.poly([(15, 2), (12, 9), (18, 9)], '2')
    # 身（流线圆，rows 12~30，cols 7~23）
    cv.ell(15, 21, 8, 9, '2')
    cv.rect(11, 29, 19, 30, '2')  # 补满脚底行
    # 鳃（身体侧面 3 条短弧，深色，只在身内）
    cv.line(10, 17, 9, 20, '1')
    cv.line(10, 20, 9, 23, '1')
    cv.line(10, 23, 9, 26, '1')
    # 尖牙（嘴部，rows 20~22）
    cv.px(13, 21, '1'); cv.px(14, 22, '1'); cv.px(15, 21, '1')
    cv.px(17, 21, '1'); cv.px(16, 22, '1'); cv.px(15, 21, '1')
    # 3x3 眼（小，锐利，视平线 18~20）
    cv.rect(11, 18, 13, 20, '4')
    cv.px(12, 19, '1')
    cv.rect(17, 18, 19, 20, '4')
    cv.px(18, 19, '1')
    # 腹鳍（下方）
    cv.poly([(12, 29), (14, 30), (10, 30)], '2')
    # 尾鳍（右侧大扇形，rows 16~28，不超过 col 28）
    cv.poly([(21, 17), (27, 14), (28, 22), (24, 28), (20, 26)], '2')
    cv.poly([(22, 19), (26, 17), (27, 22), (24, 26)], '5')
    # 气泡点缀
    cv.ell(9, 8, 1.2, 1.2, '5')
    cv.ell(22, 10, 0.8, 0.8, '5')
    # 青蓝高光
    cv.rim(top=1, left=1)
    return cv


BUILDERS = {
    'fire': ('火兔', load_fire_refined),
    'wood': ('小鸡', wood_chick),
    'earth': ('龟', earth_turtle),
    'metal': ('猴', metal_monkey),
    'water': ('鲨鱼', water_shark),
}

PALETTES = {
    'fire': {'1': '#7c2d12', '2': '#f97316', '3': '#fdba74', '4': '#ffffff', '5': '#fde047'},
    'wood': {'1': '#14532d', '2': '#4ade80', '3': '#bbf7d0', '4': '#ffffff', '5': '#facc15'},
    'earth': {'1': '#3b2a16', '2': '#b07d3f', '3': '#e8cfa4', '4': '#ffffff', '5': '#7fa64a'},
    'metal': {'1': '#1f2937', '2': '#94a3b8', '3': '#e2e8f0', '4': '#ffffff', '5': '#fbbf24'},
    'water': {'1': '#0c4a6e', '2': '#38bdf8', '3': '#bae6fd', '4': '#ffffff', '5': '#67e8f9'},
}


def to_rows(cv):
    return cv.rows()


def validate(rows, sid):
    errs = []
    cnt = {c: sum(r.count(c) for r in rows) for c in '12345'}
    for c in '12345':
        if cnt[c] == 0:
            errs.append('色 %s 未用' % c)
    xs = [x for r in rows for x, ch in enumerate(r) if ch != '.']
    ys = [y for y, r in enumerate(rows) if any(ch != '.' for ch in r)]
    bb = (min(xs), min(ys), max(xs), max(ys))
    if bb[1] < 1 or bb[3] != 30:
        errs.append('留边/脚底 %s' % (bb,))
    # 锚点：bbox 水平中心 ≈ 16（与第一版同一判据）
    bbox_cx = (bb[0] + bb[2]) / 2.0
    if abs(bbox_cx - 16) > 1.5:
        errs.append('bbox 未居中 cx=%.1f' % bbox_cx)
    # 描边厚度
    for y in range(32):
        for x in range(32):
            if rows[y][x] != '1':
                continue
            nb = [rows[y + dy][x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                  if 0 <= x + dx < 32 and 0 <= y + dy < 32]
            if '.' in nb and not any(c in '2345' for c in nb):
                errs.append('粗描边 (%d,%d)' % (x, y))
    # 眼视平线：4 的最小行
    ey = [y for y, r in enumerate(rows) for ch in r if ch == '4']
    return errs, cnt, bb, (min(ey) if ey else None)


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


def main():
    # 构建 5 只
    grids = {}
    for sid, (nm, fn) in BUILDERS.items():
        result = fn()
        if isinstance(result, list) and result and isinstance(result[0], str):
            grids[sid] = result  # fire：已是对 rows
        else:
            grids[sid] = to_rows(result)

    # 自检
    report = []
    eye_lines = {}
    for sid in ('fire', 'wood', 'earth', 'metal', 'water'):
        rows = grids[sid]
        errs, cnt, bb, ey = validate(rows, sid)
        eye_lines[sid] = ey
        report.append('=== %s %s bbox=%s colors=%s eye_top=%s' % (sid, BUILDERS[sid][0], bb, cnt, ey))
        report.append('校验: %s' % ('通过' if not errs else '失败 %d: %s' % (len(errs), errs[:6])))

    # 视平线一致性
    tops = set(eye_lines.values())
    report.append('视平线集合: %s %s' % (sorted(tops), '一致' if len(tops) == 1 else '不一致!'))

    # 渲染 5-sheet（旧 v3 vs 新 5）
    old = {s['id']: s for s in json.load(
        io.open(os.path.join(HERE, 'sprites.json'), encoding='utf-8'))}
    IDS = ['metal', 'wood', 'water', 'fire', 'earth']
    EN = {'metal': '金猴', 'wood': '木鸡', 'water': '水鲨', 'fire': '火兔', 'earth': '土龟'}
    pad, gap, lab = 12, 8, 14
    colw = 64
    W = pad * 2 + 5 * colw + 4 * gap
    H = pad * 2 + lab + 2 * (colw + lab + gap)
    img = Image.new('RGB', (W, H), (11, 16, 32))
    d = ImageDraw.Draw(img)
    d.text((pad, pad - 2), 'VIS4C: OLD v3 (top) vs NEW 第一版圆润 5 只 (bottom)  32/64px',
           fill=(226, 232, 240), font=font(12))
    y = pad + lab
    for tag, src in (('OLD', old), ('NEW', grids)):
        x = pad
        for sid in IDS:
            sp = src[sid]
            pal = sp['palette'] if tag == 'OLD' else PALETTES[sid]
            grid = sp['grid'] if tag == 'OLD' else sp
            d.rectangle([x, y, x + colw - 1, y + colw - 1], fill=(26, 31, 44), outline=(60, 72, 100))
            for gy, row in enumerate(grid):
                for gx, ch in enumerate(row):
                    if ch == '.':
                        continue
                    d.rectangle([x + gx, y + gy, x + gx, y + gy], fill=pal[ch])
            d.text((x, y + colw + 1), '%s %s' % (tag, EN[sid]), fill=(226, 232, 240), font=font(10))
            x += colw + gap
        y += colw + lab + gap
    img.save(os.path.join(HERE, 'vis4c-5-sheet.png'))
    print('5-sheet ->', img.size)

    # 火兔对比图（第一版原样 vs 精修版）
    old_fire = {s['id']: s for s in json.load(
        io.open(os.path.join(HERE, 'sprites.json.bak-vis-art'), encoding='utf-8'))}['fire']
    sizes = [32, 64, 128]
    pad2, gap2 = 16, 24
    row_h = max(sizes) + pad2 * 2
    W2 = 120 + sum(pad2 + s + pad2 for s in sizes)
    H2 = row_h * 2 + 40
    img2 = Image.new('RGBA', (W2, H2), BG)
    d2 = ImageDraw.Draw(img2)
    for i, (label, rows) in enumerate((('OLD 第一版原样', old_fire['grid']), ('NEW 精修版', grids['fire']))):
        y0 = i * row_h
        d2.text((14, y0 + 20), label, fill='#8FA9D6')
        x = 120
        for s in sizes:
            img2.paste(render(rows, s, PALETTES['fire']), (x + pad2, y0 + pad2 + (128 - s) // 2))
            d2.text((x + pad2, y0 + pad2 - 12), '%dpx' % s, fill='#6B7FA8')
            x += pad2 + s + pad2
    img2.save(os.path.join(HERE, 'vis4c-fire.png'))
    print('fire ->', img2.size)

    # ASCII 留档
    MAP = {'.': ' ', '1': '#', '2': 'o', '3': '+', '4': 'W', '5': '*'}
    with io.open(os.path.join(HERE, '_vis4c.txt'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(report))
        f.write('\n\n')
        for sid in IDS:
            f.write('=== %s %s\n' % (sid, BUILDERS[sid][0]))
            for y, r in enumerate(grids[sid]):
                f.write('%2d %s\n' % (y, ''.join(MAP[c] for c in r)))
            f.write('\n')
    print('ascii -> art/_vis4c.txt')


if __name__ == '__main__':
    main()