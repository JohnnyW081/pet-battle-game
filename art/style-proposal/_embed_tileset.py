# -*- coding: utf-8 -*-
"""合肥试点 · 图集校验 + 内嵌常量生成器（只读 art/，绝不写 index.html）

用法（ART 交付 tileset.png/tileset.json/props.png/props.json 之后）：
    python art/style-proposal/_embed_tileset.py

输出：
    art/style-proposal/_embed_out.js     可直接粘进 index.html 的 4 个常量
    art/style-proposal/_embed_report.txt 校验明细 + 体积 + 色数统计

退出码：0 通过 / 1 校验失败（缺文件、缺 KEY、尺寸不符、alpha 不合规、超体积）
"""
import base64
import json
import os
import sys
from io import BytesIO

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
# 允许用环境变量指向其它目录（自测/回放用）；默认就是脚本所在目录
ART_DIR = os.environ.get('PILOT_ART_DIR', HERE)
TILESET_PNG = os.path.join(ART_DIR, 'tileset.png')
TILESET_JSON = os.path.join(ART_DIR, 'tileset.json')
PROPS_PNG = os.path.join(ART_DIR, 'props.png')
PROPS_JSON = os.path.join(ART_DIR, 'props.json')
OUT_JS = os.path.join(ART_DIR, '_embed_out.js')
OUT_REPORT = os.path.join(ART_DIR, '_embed_report.txt')

TILE = 16
# 简报「必需 KEY」硬契约（不能改名，缺一个即失败）
REQ_TILES = [
    'GRASS_A', 'GRASS_B', 'GRASS_C', 'GRASS_D', 'WOOD_FLOOR', 'FARM', 'PAVE', 'BARE',
    'WATER_A', 'WATER_B', 'SHORE_DEEP', 'SHORE_SAND',
    'ROAD_DIRT', 'ROAD_STONE', 'ROAD_SMALL', 'PATH_DIRT',
    'WALL_TOP', 'WALL_ROW_A', 'WALL_ROW_B', 'WALL_EDGE',
]
REQ_PROPS = ['TREE_GREEN', 'TREE_AUTUMN', 'TREE_MIX', 'BUSH', 'ROCK', 'FLOWER']
OPTIONAL_PROPS = ['HOUSE_S', 'HOUSE_L', 'TREE_SMALL']

# 体积硬约束（简报：总增量 ≤60KB）
MAX_TILESET_B64 = 45 * 1024
MAX_PROPS_B64 = 25 * 1024
MAX_TOTAL = 60 * 1024

lines = []
fails = []


def log(s):
    lines.append(s)
    print(s)


def fail(s):
    fails.append(s)
    log('[FAIL] ' + s)


def ok(s):
    log('[ OK ] ' + s)


def load_json(path):
    if not os.path.exists(path):
        fail('缺文件: ' + os.path.basename(path))
        return None
    with open(path, 'r', encoding='utf-8') as f:
        try:
            return json.load(f)
        except Exception as e:
            fail('%s 不是合法 JSON: %s' % (os.path.basename(path), e))
            return None


def load_png(path):
    if not os.path.exists(path):
        fail('缺文件: ' + os.path.basename(path))
        return None
    try:
        return Image.open(path).convert('RGBA')
    except Exception as e:
        fail('%s 打不开: %s' % (os.path.basename(path), e))
        return None


def b64_of(img):
    buf = BytesIO()
    img.save(buf, format='PNG', optimize=True)
    return base64.b64encode(buf.getvalue()).decode('ascii')


def tile_colors(img, x, y):
    """返回该 16×16 格的「不透明」颜色集合（去重后按 RGBA 元组）"""
    box = img.crop((x * TILE, y * TILE, x * TILE + TILE, y * TILE + TILE))
    return set(p for p in box.getdata() if p[3] != 0)


def check_alpha(img, name, allow_semi=False):
    """alpha 只允许 0/255（除非明确光晕，简报规范）"""
    alphas = set(p[3] for p in img.getdata())
    bad = set(a for a in alphas if a not in (0, 255))
    if bad and not allow_semi:
        fail('%s alpha 非法值 %s（只允许 0/255）' % (name, sorted(bad)))
    elif bad:
        log('[WARN] %s 含半透明 %s' % (name, sorted(bad)))
    else:
        ok('%s alpha 仅 0/255' % name)


def main():
    log('=== 合肥试点图集校验 ===')

    tmeta = load_json(TILESET_JSON)
    tpng = load_png(TILESET_PNG)
    pmeta = load_json(PROPS_JSON)
    ppng = load_png(PROPS_PNG)

    # ---------- 1. tileset.json 结构 ----------
    tiles = anims = None
    if tmeta is not None:
        if tmeta.get('tileSize') != TILE:
            fail('tileset.json tileSize=%r，必须 %d' % (tmeta.get('tileSize'), TILE))
        else:
            ok('tileSize = %d' % TILE)
        tiles = tmeta.get('tiles') or {}
        anims = tmeta.get('anims') or {}
        miss = [k for k in REQ_TILES if k not in tiles]
        if miss:
            fail('tileset 缺必需 KEY: ' + ', '.join(miss))
        else:
            ok('地表必需 KEY 齐全（%d/%d）' % (len(REQ_TILES), len(REQ_TILES)))
        extra = [k for k in tiles if k not in REQ_TILES]
        if extra:
            log('[INFO] 额外 tile KEY（可接受）: ' + ', '.join(sorted(extra)))

    # ---------- 2. tileset.png 尺寸与每 tile 内容 ----------
    if tpng is not None:
        W, H = tpng.size
        if W % TILE or H % TILE:
            fail('tileset.png %dx%d 不是 %d 的整数倍' % (W, H, TILE))
        else:
            ok('tileset.png %dx%d = %d列 × %d行' % (W, H, W // TILE, H // TILE))
        check_alpha(tpng, 'tileset.png')
        if tiles:
            cols, rows = W // TILE, H // TILE
            over = []
            empty = []
            for k, v in sorted(tiles.items()):
                x, y = v.get('x'), v.get('y')
                if not isinstance(x, int) or not isinstance(y, int):
                    fail('tile %s 坐标非法: %r' % (k, v))
                    continue
                if x < 0 or y < 0 or x >= cols or y >= rows:
                    fail('tile %s 坐标 (%d,%d) 越出图集 %dx%d' % (k, x, y, cols, rows))
                    continue
                cs = tile_colors(tpng, x, y)
                if not cs:
                    empty.append(k)
                elif len(cs) > 16:
                    over.append('%s=%d色' % (k, len(cs)))
            if empty:
                fail('以下 tile 全透明（没画）: ' + ', '.join(empty))
            else:
                ok('全部 tile 非空')
            if over:
                fail('色数 >16 的 tile: ' + ', '.join(over))
            else:
                ok('每 tile 独立色数 ≤16')
            # 坐标重复检查
            seen = {}
            dup = []
            for k, v in tiles.items():
                key = (v.get('x'), v.get('y'))
                if key in seen:
                    dup.append('%s/%s@%s' % (seen[key], k, key))
                seen[key] = k
            if dup:
                fail('tile 坐标重复: ' + ', '.join(dup))

    # ---------- 3. anims ----------
    if anims is not None:
        if not anims:
            log('[WARN] anims 为空（水波纹会退化成单帧）')
        for name, members in anims.items():
            if not isinstance(members, list) or not members:
                fail('anims.%s 不是非空数组' % name)
                continue
            for m in members:
                if tiles is not None and m not in tiles:
                    fail('anims.%s 成员 %s 不在 tiles 里' % (name, m))
            if name == 'WATER' and tiles is not None and all(m in tiles for m in members):
                ok('WATER 动画帧齐全: ' + ', '.join(members))

    # ---------- 4. props ----------
    if pmeta is not None:
        miss = [k for k in REQ_PROPS if k not in pmeta]
        if miss:
            fail('props 缺必需 KEY: ' + ', '.join(miss))
        else:
            ok('props 必需 KEY 齐全（%d/%d）' % (len(REQ_PROPS), len(REQ_PROPS)))
        opt = [k for k in OPTIONAL_PROPS if k in pmeta]
        if opt:
            ok('可选 props 已提供: ' + ', '.join(opt))
    if ppng is not None and pmeta:
        check_alpha(ppng, 'props.png')
        PW, PH = ppng.size
        ok('props.png %dx%d' % (PW, PH))
        bad = []
        for k, v in sorted(pmeta.items()):
            try:
                x, y, w, h = int(v['x']), int(v['y']), int(v['w']), int(v['h'])
            except Exception:
                fail('prop %s 字段不全（需 x/y/w/h）' % k)
                continue
            if x < 0 or y < 0 or x + w > PW or y + h > PH:
                fail('prop %s 区域 (%d,%d,%d,%d) 越出 %dx%d' % (k, x, y, w, h, PW, PH))
                continue
            a = v.get('anchor')
            if not (isinstance(a, list) and len(a) == 2):
                fail('prop %s 缺 anchor [ax,ay]' % k)
                continue
            if not (0 <= a[0] <= w and 0 <= a[1] <= h):
                fail('prop %s anchor %r 不在 %dx%d 内' % (k, a, w, h))
            # 非空检查
            box = ppng.crop((x, y, x + w, y + h))
            if not any(p[3] != 0 for p in box.getdata()):
                fail('prop %s 全透明' % k)
        if not bad:
            ok('props 区域与 anchor 全部合法')

    # ---------- 5. 体积 ----------
    t_b64 = p_b64 = ''
    if tpng is not None:
        t_b64 = b64_of(tpng)
        log('tileset.png → base64 %d 字节（上限 %d）' % (len(t_b64), MAX_TILESET_B64))
        if len(t_b64) > MAX_TILESET_B64:
            fail('tileset base64 超限：%d > %d（建议减色/减 tile）' % (len(t_b64), MAX_TILESET_B64))
    if ppng is not None:
        p_b64 = b64_of(ppng)
        log('props.png → base64 %d 字节（上限 %d）' % (len(p_b64), MAX_PROPS_B64))
        if len(p_b64) > MAX_PROPS_B64:
            fail('props base64 超限：%d > %d（建议减色/减尺寸）' % (len(p_b64), MAX_PROPS_B64))
    total = len(t_b64) + len(p_b64)
    log('合计 %d 字节（含 JSON 另计；上限 %d）' % (total, MAX_TOTAL))
    if total > MAX_TOTAL:
        fail('总增量超限：%d > %d' % (total, MAX_TOTAL))

    # ---------- 6. 输出 ----------
    log('')
    if fails:
        log('=== 校验失败 %d 项，未生成 _embed_out.js ===' % len(fails))
        for f in fails:
            log('  - ' + f)
        write_report()
        return 1

    js = []
    js.append('/* ===== 暖色 SNES 图集（合肥试点）· 由 art/style-proposal/_embed_tileset.py 生成，勿手改 ===== */')
    js.append("const SNES_TILESET_PNG = 'data:image/png;base64," + t_b64 + "';")
    js.append('const SNES_TILESET_META = ' + json.dumps(tmeta, ensure_ascii=False, separators=(',', ':')) + ';')
    js.append("const SNES_PROPS_PNG = 'data:image/png;base64," + p_b64 + "';")
    js.append('const SNES_PROPS_META = ' + json.dumps(pmeta, ensure_ascii=False, separators=(',', ':')) + ';')
    with open(OUT_JS, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(js) + '\n')
    log('=== 校验通过 ===')
    log('生成 %s（%d 字节）' % (os.path.basename(OUT_JS), os.path.getsize(OUT_JS)))
    log('tile 数 %d / prop 数 %d / 体积 %d 字节' % (len(tiles or {}), len(pmeta or {}), total))
    write_report()
    return 0


def write_report():
    with open(OUT_REPORT, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    print('报告: ' + OUT_REPORT)


def self_test():
    """生成一组合成的合规图集（写到 PILOT_ART_DIR），验证脚本 happy path。
    不碰项目里真正的 tileset.png / props.png。"""
    d = ART_DIR
    os.makedirs(d, exist_ok=True)
    cols, rows = 6, 4          # 24 格，够放 20 个必需 tile
    img = Image.new('RGBA', (cols * TILE, rows * TILE), (0, 0, 0, 0))
    px = img.load()
    tiles = {}
    for i, k in enumerate(REQ_TILES):
        cx, cy = i % cols, i // cols
        tiles[k] = {'x': cx, 'y': cy}
        for yy in range(TILE):
            for xx in range(TILE):
                if (xx + yy) % 5 == 0:
                    px[cx * TILE + xx, cy * TILE + yy] = (90, 140, 60, 255)
                else:
                    px[cx * TILE + xx, cy * TILE + yy] = (120, 170, 80, 255)
    img.save(TILESET_PNG)
    json.dump({'tileSize': TILE, 'tiles': tiles,
               'anims': {'WATER': ['WATER_A', 'WATER_B']}},
              open(TILESET_JSON, 'w', encoding='utf-8'), ensure_ascii=False)
    pin = Image.new('RGBA', (128, 128), (0, 0, 0, 0))
    pp = pin.load()
    props = {}
    for i, k in enumerate(REQ_PROPS):
        w, h = (32, 40) if k.startswith('TREE') else (16, 16)
        x, y = (i % 4) * 32, (i // 4) * 48
        for yy in range(h):
            for xx in range(w):
                pp[x + xx, y + yy] = (40, 90, 40, 255)
        props[k] = {'x': x, 'y': y, 'w': w, 'h': h, 'anchor': [w // 2, h]}
    pin.save(PROPS_PNG)
    json.dump(props, open(PROPS_JSON, 'w', encoding='utf-8'), ensure_ascii=False)
    print('[self-test] 合成图集已写入 ' + d)


if __name__ == '__main__':
    if '--self-test' in sys.argv:
        self_test()
    sys.exit(main())
