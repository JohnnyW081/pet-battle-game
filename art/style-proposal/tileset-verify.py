#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
tileset-verify.py — 合肥试点最小 tileset 自检

检查项：
  1. tileset.json 结构（tileSize=16、columns、tiles、anims）
  2. **必需 KEY 齐全**（简报硬清单，不许改名；可选 KEY 只报告不判失败）
  3. 每个 tile 的矩形在 tileset.png 内、且正好 16×16
  4. alpha 仅 0/255（主体硬边；WALL_EDGE 下部允许 0）
  5. 全图无纯黑 #000000（彩色深描边要求）
  6. 每类独立小盘 ≤16 色（按 tileset.json 的 classes 分组）
  7. 无缝平铺：水平/垂直接缝的色差不超过内部平均色差的容差
  8. props.json / props.png：KEY 齐全、矩形在界内、anchor 合法、透明底存在、每类 ≤16 色
  9. 幂等性提示（由 gen_tileset.py 复跑比对，见 STYLE-PROPOSAL.md）

用法：python art/style-proposal/tileset-verify.py     # 全绿 exit 0
"""
import os
import sys
import json
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
TILESET_PNG = os.path.join(HERE, 'tileset.png')
TILESET_JSON = os.path.join(HERE, 'tileset.json')
PROPS_PNG = os.path.join(HERE, 'props.png')
PROPS_JSON = os.path.join(HERE, 'props.json')

REQUIRED_TILES = ['GRASS_A', 'GRASS_B', 'GRASS_C', 'GRASS_D', 'WOOD_FLOOR', 'FARM', 'PAVE', 'BARE',
                  'WATER_A', 'WATER_B', 'SHORE_DEEP', 'SHORE_SAND',
                  'ROAD_DIRT', 'ROAD_STONE', 'ROAD_SMALL', 'PATH_DIRT',
                  'WALL_TOP', 'WALL_ROW_A', 'WALL_ROW_B', 'WALL_EDGE']
REQUIRED_PROPS = ['TREE_GREEN', 'TREE_AUTUMN', 'TREE_MIX', 'BUSH', 'ROCK', 'FLOWER']
OPTIONAL_PROPS = ['TREE_SMALL', 'HOUSE_S', 'HOUSE_L']

PASS = 0
FAIL = 0
FAILED = []


def ok(msg):
    global PASS
    PASS += 1


def bad(msg):
    global FAIL
    FAIL += 1
    FAILED.append(msg)
    print('  FAIL  ' + msg)


def note(msg):
    print('  note  ' + msg)


def alpha_set(img):
    return set(img.getchannel('A').getdata())


def opaque_colors(img):
    out = set()
    for (r, g, b, a) in img.getdata():
        if a > 0:
            out.add((r, g, b))
    return out


def _pairs(img, axis):
    """返回 (接缝相邻色对集合, 内部相邻色对集合)，色对无序"""
    w, h = img.size
    d = list(img.getdata())

    def at(x, y):
        return d[y * w + x]

    seam, inner = set(), set()
    if axis == 'h':
        for y in range(h):
            seam.add(frozenset((at(w - 1, y), at(0, y))))
        for x in range(1, w):
            for y in range(h):
                inner.add(frozenset((at(x - 1, y), at(x, y))))
    else:
        for x in range(w):
            seam.add(frozenset((at(x, h - 1), at(x, 0))))
        for y in range(1, h):
            for x in range(w):
                inner.add(frozenset((at(x, y - 1), at(x, y))))
    return seam, inner


def main():
    print('== 合肥试点 tileset 自检 ==')
    for f in (TILESET_PNG, TILESET_JSON, PROPS_PNG, PROPS_JSON):
        if not os.path.exists(f):
            bad('缺文件 %s（先跑 gen_tileset.py）' % os.path.basename(f))
    if FAIL:
        return finish()

    with open(TILESET_JSON, encoding='utf-8') as f:
        meta = json.load(f)
    with open(PROPS_JSON, encoding='utf-8') as f:
        pmeta = json.load(f)
    sheet = Image.open(TILESET_PNG).convert('RGBA')
    psheet = Image.open(PROPS_PNG).convert('RGBA')

    # 1. 结构
    if meta.get('tileSize') == 16:
        ok('tileSize = 16')
    else:
        bad('tileSize 应为 16，实际 %r' % meta.get('tileSize'))
    cols = meta.get('columns')
    if isinstance(cols, int) and cols > 0 and sheet.width == cols * 16:
        ok('图集宽度与 columns 一致（%d×16=%d）' % (cols, sheet.width))
    else:
        bad('columns 与图集宽度不符（columns=%r, width=%d）' % (cols, sheet.width))
    if sheet.height % 16 == 0:
        ok('图集高度为 16 的整数倍（%d）' % sheet.height)
    else:
        bad('图集高度 %d 不是 16 的整数倍' % sheet.height)

    tiles = meta.get('tiles', {})
    # 2. 必需 KEY
    missing = [k for k in REQUIRED_TILES if k not in tiles]
    if missing:
        bad('缺必需 tile KEY: %s' % ', '.join(missing))
    else:
        ok('必需 tile KEY 齐全（%d 个）' % len(REQUIRED_TILES))
    anims = meta.get('anims', {})
    if anims.get('WATER') == ['WATER_A', 'WATER_B']:
        ok('WATER 动画帧声明正确')
    else:
        bad('anims.WATER 应为 ["WATER_A","WATER_B"]，实际 %r' % anims.get('WATER'))

    # 3. 矩形在界内 + 16×16
    bad_rect = []
    for k, v in tiles.items():
        x, y = v.get('x'), v.get('y')
        if not isinstance(x, int) or not isinstance(y, int):
            bad_rect.append(k + '(坐标非法)')
            continue
        if (x + 1) * 16 > sheet.width or (y + 1) * 16 > sheet.height:
            bad_rect.append(k + '(越界)')
    if bad_rect:
        bad('tile 矩形越界/非法: %s' % ', '.join(bad_rect))
    else:
        ok('全部 %d 个 tile 矩形在界内且为 16×16' % len(tiles))

    # 4~6 逐 tile：alpha / 纯黑 / 类内色数
    classes = meta.get('classes', {})
    class_colors = {}
    alpha_bad, black_bad = [], []
    for k, v in tiles.items():
        if k not in classes:
            continue
        t = sheet.crop((v['x'] * 16, v['y'] * 16, v['x'] * 16 + 16, v['y'] * 16 + 16))
        al = alpha_set(t)
        if not al <= {0, 255}:
            alpha_bad.append('%s(%s)' % (k, sorted(al)[:4]))
        cols_set = opaque_colors(t)
        if (0, 0, 0) in cols_set:
            black_bad.append(k)
        class_colors.setdefault(classes[k], set()).update(cols_set)
    if alpha_bad:
        bad('alpha 非 0/255: %s' % ', '.join(alpha_bad))
    else:
        ok('全部 tile alpha ∈ {0,255}')
    if black_bad:
        bad('含纯黑像素（应为彩色深描边）: %s' % ', '.join(black_bad))
    else:
        ok('无纯黑像素（彩色深描边）')

    too_many = [(c, len(v)) for c, v in class_colors.items() if len(v) > 16]
    if too_many:
        bad('类内色数 >16: %s' % ', '.join('%s=%d' % x for x in too_many))
    else:
        note('各类色数: ' + ', '.join('%s=%d' % (c, len(v)) for c, v in sorted(class_colors.items())))
        ok('每类独立小盘 ≤16 色（共 %d 类）' % len(class_colors))

    # 7. 无缝平铺（严格：接缝相邻色对必须都出现在 tile 内部，等价于「周期一致」）
    seam_flags = meta.get('seamless', {})
    seam_bad = []
    checked = 0
    for k, vv in tiles.items():
        fl = seam_flags.get(k)
        if fl is None:
            continue
        if isinstance(fl, bool):
            fl = {'h': fl, 'v': fl}
        t = sheet.crop((vv['x'] * 16, vv['y'] * 16, vv['x'] * 16 + 16, vv['y'] * 16 + 16))
        for axis in ('h', 'v'):
            if not fl.get(axis):
                continue
            seam, inner = _pairs(t, axis)
            # 同色相接的接缝天然平滑，不计入判定
            seam = {p for p in seam if len(p) > 1}
            extra = seam - inner
            if extra:
                seam_bad.append('%s-%s(%d 种接缝色对内部未出现)' % (k, axis.upper(), len(extra)))
        checked += 1
    if seam_bad:
        bad('平铺接缝不平滑: %s' % '; '.join(seam_bad))
    else:
        ok('无缝平铺通过（%d 个 tile，接缝色对 ⊆ 内部色对）' % checked)

    # 8. props
    nonprop = [k for k, vv in pmeta.items()
               if not (isinstance(vv, dict) and all(f in vv for f in ('x', 'y', 'w', 'h')))]
    if nonprop:
        bad('props.json 顶层混入非 prop 条目（MAP embed 会 FAIL）: %s' % ', '.join(nonprop))
    else:
        ok('props.json 顶层只含 prop 条目（无 classes/palettes 等元数据）')
    pmissing = [k for k in REQUIRED_PROPS if k not in pmeta]
    if pmissing:
        bad('缺必需 prop KEY: %s' % ', '.join(pmissing))
    else:
        ok('必需 prop KEY 齐全（%d 个）' % len(REQUIRED_PROPS))
    have_opt = [k for k in OPTIONAL_PROPS if k in pmeta]
    note('可选 prop 已提供: %s' % (', '.join(have_opt) if have_opt else '无'))

    pclass = meta.get('propsClasses', {})
    pcolors = {}
    pbad = []
    for k, v in pmeta.items():
        if not isinstance(v, dict) or 'w' not in v:
            continue
        x, y, w, h = v['x'], v['y'], v['w'], v['h']
        if x + w > psheet.width or y + h > psheet.height:
            pbad.append(k + '(越界)')
            continue
        if w <= 0 or h <= 0:
            pbad.append(k + '(尺寸非法)')
            continue
        ax, ay = v.get('anchor', [None, None])
        if not (0 <= ax <= w and 0 <= ay <= h):
            pbad.append(k + '(anchor 非法)')
        im = psheet.crop((x, y, x + w, y + h))
        al = alpha_set(im)
        if not al <= {0, 255}:
            pbad.append(k + '(alpha 非 0/255)')
        if 0 not in al:
            pbad.append(k + '(无透明底)')
        if (0, 0, 0) in opaque_colors(im):
            pbad.append(k + '(含纯黑)')
        if k in pclass:
            pcolors.setdefault(pclass[k], set()).update(opaque_colors(im))
    if pbad:
        bad('props 问题: %s' % '; '.join(pbad))
    else:
        ok('props 全部：界内 / anchor 合法 / alpha 0-255 / 有透明底 / 无纯黑')
    ptoo = [(c, len(v)) for c, v in pcolors.items() if len(v) > 16]
    if ptoo:
        bad('props 类内色数 >16: %s' % ', '.join('%s=%d' % x for x in ptoo))
    else:
        note('props 各类色数: ' + ', '.join('%s=%d' % (c, len(v)) for c, v in sorted(pcolors.items())))
        ok('props 每类独立小盘 ≤16 色（共 %d 类）' % len(pcolors))

    return finish()


def finish():
    global PASS, FAIL
    total = PASS + FAIL
    print('--')
    print('tileset-verify %d/%d %s' % (PASS, total, 'OK' if FAIL == 0 else 'FAILED'))
    if FAIL:
        print('失败项:')
        for m in FAILED:
            print('  - ' + m)
        sys.exit(1)
    sys.exit(0)


if __name__ == '__main__':
    main()
