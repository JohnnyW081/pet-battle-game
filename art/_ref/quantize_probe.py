# 底图量化降噪对比探针
# v1 = 当前线上（7 档灰度 + 低亮反相提亮到 INK）
# v2 = 候选 A（6→5 档，0.44~0.60 不再提亮成 ROAD_DIM）
# v3 = 候选 B（同 A，但 0.44~0.62 保留 ROAD_DIM 中调）
# 输出：art/_ref/tile_<name>_px.png（v1，改前）/ tile_after_<name>.png（v2，改后）/ tile_alt_<name>.png（v3）
import collections
from PIL import Image

VOID        = (5, 7, 15)
LAND        = (11, 16, 32)
BLOCK       = (19, 27, 47)
LAND_MID    = (26, 37, 66)
LAND_HIGH   = (38, 51, 90)
ROAD_DIM    = (107, 127, 168)
ROAD        = (143, 169, 214)
INK         = (219, 231, 255)
WATER_DEEP  = (10, 42, 68)
WATER_MID   = (18, 63, 99)
WATER_LIGHT = (43, 127, 168)
GREEN_DEEP  = (16, 50, 31)
GREEN       = (27, 92, 52)
GREEN_LIGHT = (42, 122, 69)
GOLD_DIM    = (138, 100, 32)
GOLD        = (216, 165, 58)

NAMES = {VOID: 'void', LAND: 'land', BLOCK: 'block', LAND_MID: 'land_mid', LAND_HIGH: 'land_high',
         ROAD_DIM: 'road_dim', ROAD: 'road', INK: 'ink', WATER_DEEP: 'water_deep',
         WATER_MID: 'water_mid', WATER_LIGHT: 'water_light', GREEN_DEEP: 'green_deep', GREEN: 'green',
         GREEN_LIGHT: 'green_light', GOLD_DIM: 'gold_dim', GOLD: 'gold'}


def hue_of(mx, mn, d, r, g, b):
    if not d:
        return 0.0
    if mx == r:
        h = 60 * (((g - b) / d) % 6)
    elif mx == g:
        h = 60 * ((b - r) / d + 2)
    else:
        h = 60 * ((r - g) / d + 4)
    return h + 360 if h < 0 else h


def quant_v1(r, g, b):
    mx, mn = max(r, g, b), min(r, g, b)
    d, l = mx - mn, (max(r, g, b) + min(r, g, b)) / 510
    if d >= 22 and l < 0.94:
        h = hue_of(mx, mn, d, r, g, b)
        if 165 <= h < 275:
            return WATER_LIGHT if l > 0.88 else (WATER_MID if l > 0.5 else WATER_DEEP)
        if 75 <= h < 165:
            return GREEN_LIGHT if l > 0.74 else (GREEN if l > 0.6 else GREEN_DEEP)
        if 30 <= h < 75:
            return GOLD if l > 0.72 else GOLD_DIM
        return LAND_HIGH
    if l >= 0.985: return ROAD
    if l >= 0.95:  return LAND
    if l >= 0.90:  return BLOCK
    if l >= 0.78:  return LAND_MID
    if l >= 0.60:  return LAND_HIGH
    if l >= 0.42:  return ROAD_DIM
    if l >= 0.22:  return INK
    return VOID


def quant_v2(r, g, b, mid_road=False):
    mx, mn = max(r, g, b), min(r, g, b)
    d, l = mx - mn, (max(r, g, b) + min(r, g, b)) / 510
    if d >= 22 and l < 0.94:
        h = hue_of(mx, mn, d, r, g, b)
        if 165 <= h < 275:
            return WATER_LIGHT if l > 0.86 else (WATER_MID if l > 0.55 else WATER_DEEP)
        if 75 <= h < 165:
            return GREEN_LIGHT if l > 0.70 else GREEN
        if 30 <= h < 75:
            return GOLD if l > 0.75 else GOLD_DIM
        return LAND_HIGH
    # 近灰：5 档。大地 + 街区合并到 LAND，暗部不再提亮成白点
    if l >= 0.985: return ROAD
    if l >= 0.90:  return LAND
    if l >= 0.80:  return LAND_MID
    if l >= 0.62:  return ROAD_DIM if mid_road else LAND_HIGH
    if l >= 0.24:  return ROAD_DIM if mid_road and l >= 0.44 else LAND_HIGH
    return INK


def pixelate(im, fn, block=4):
    small = im.resize((256 // block, 256 // block), Image.NEAREST)
    px = small.load()
    w, h = small.size
    for y in range(h):
        for x in range(w):
            px[x, y] = fn(*px[x, y][:3])
    return small.resize((256, 256), Image.NEAREST), small


def speckles(small):
    """孤立噪点：与上下左右四邻都不同色的像素数"""
    w, h = small.size
    px = small.load()
    n = 0
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            c = px[x, y]
            if c != px[x-1, y] and c != px[x+1, y] and c != px[x, y-1] and c != px[x, y+1]:
                n += 1
    return n


def lum(im):
    px = list(im.convert('RGB').getdata())
    return sum(0.2126 * r + 0.7152 * g + 0.0722 * b for r, g, b in px) / len(px)


for name in ('urban', 'park', 'water', 'ring', 'suburb', 'sea'):
    im = Image.open(f'art/_ref/tile_{name}.png').convert('RGB')
    for tag, fn, suffix in (('v1(改前)', quant_v1, '_px'), ('v2(改后)', quant_v2, '_after'),
                            ('v3(备选)', lambda *a: quant_v2(*a, mid_road=True), '_alt')):
        out, small = pixelate(im, fn)
        out.save(f'art/_ref/tile_{name}{suffix}.png')
        c = collections.Counter(small.getdata())
        print(f'{name:7s} {tag}: 平均亮度 {lum(im):3.0f}->{lum(out):3.0f} | 颜色数 {len(c):2d} | 孤立噪点 {speckles(small):4d} | '
              + ', '.join(f'{NAMES[k]}{v*100//(64*64)}%' for k, v in c.most_common(4)))
    print()
