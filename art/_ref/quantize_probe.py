# 像素化调色盘探针：验证「64x64 最近邻 + 16 色暗夜霓虹量化 + 4x 放大」的成品观感
# 只读本地已下载瓦片，输出 *_px.png 供人工比对
import collections
from PIL import Image

# 16 色「暗夜霓虹」调色盘（与 index.html 中 PALETTE 必须一致）
VOID       = (5, 7, 15)      # #05070f
LAND       = (11, 16, 32)    # #0b1020
BLOCK      = (19, 27, 47)    # #131b2f
LAND_MID   = (26, 37, 66)    # #1a2542
LAND_HIGH  = (38, 51, 90)    # #26335a
LAND_X     = (61, 79, 122)   # #3d4f7a
ROAD_DIM   = (107, 127, 168) # #6b7fa8
ROAD       = (143, 169, 214) # #8fa9d6
INK        = (219, 231, 255) # #dbe7ff
WATER_DEEP = (10, 42, 68)    # #0a2a44
WATER_MID  = (18, 63, 99)    # #123f63
WATER_LIGHT= (43, 127, 168)  # #2b7fa8
GREEN_DEEP = (16, 50, 31)    # #10321f
GREEN      = (27, 92, 52)    # #1b5c34
GREEN_LIGHT= (42, 122, 69)   # #2a7a45
GOLD_DIM   = (138, 100, 32)  # #8a6420
GOLD       = (216, 165, 58)  # #d8a53a

NAMES = {VOID:'void',LAND:'land',BLOCK:'block',LAND_MID:'land_mid',LAND_HIGH:'land_high',
         LAND_X:'land_x',ROAD_DIM:'road_dim',ROAD:'road',INK:'ink',WATER_DEEP:'water_deep',
         WATER_MID:'water_mid',WATER_LIGHT:'water_light',GREEN_DEEP:'green_deep',GREEN:'green',
         GREEN_LIGHT:'green_light',GOLD_DIM:'gold_dim',GOLD:'gold'}


def quant(r, g, b):
    mx = max(r, g, b); mn = min(r, g, b); d = mx - mn
    l = (mx + mn) / 2.0 / 255.0
    s = 0.0 if d == 0 else d / (255.0 - abs(mx + mn - 255.0))
    h = 0.0
    if d:
        if mx == r: h = 60.0 * (((g - b) / d) % 6)
        elif mx == g: h = 60.0 * ((b - r) / d + 2)
        else: h = 60.0 * ((r - g) / d + 4)
    if d >= 22 and l < 0.94:
        if 165 <= h < 275:                      # 水（浅蓝）
            return WATER_LIGHT if l > 0.88 else (WATER_MID if l > 0.5 else WATER_DEEP)
        if 75 <= h < 165:                       # 绿地
            return GREEN_LIGHT if l > 0.74 else (GREEN if l > 0.6 else GREEN_DEEP)
        if 30 <= h < 75:                        # 黄/橙/棕：主干道或裸地
            return GOLD if l > 0.72 else GOLD_DIM
        return LAND_X                           # 其它彩色（紫/红）压到灰蓝
    # 近灰：城市底图几乎全在 0.9~1.0，用窄阈值区分道路/街区/底色；低亮度反向提亮当文字
    if l >= 0.985: return ROAD                  # 254,254,254 道路
    if l >= 0.95: return LAND                   # 252,249,242 大地
    if l >= 0.90: return BLOCK                  # 238,236,231 街区
    if l >= 0.78: return LAND_MID
    if l >= 0.60: return LAND_HIGH
    if l >= 0.42: return ROAD_DIM
    if l >= 0.22: return INK                    # 深灰文字 → 亮色霓虹
    if l >= 0.10: return LAND_X
    return VOID


def pixelate(im, block=4):
    small = im.resize((256 // block, 256 // block), Image.NEAREST)
    px = small.load()
    w, h = small.size
    for y in range(h):
        for x in range(w):
            px[x, y] = quant(*px[x, y][:3])
    return small.resize((256, 256), Image.NEAREST), small


def lum(im):
    px = list(im.convert('RGB').getdata())
    return sum(0.2126 * r + 0.7152 * g + 0.0722 * b for r, g, b in px) / len(px)


for name in ('urban', 'water', 'park', 'ring', 'suburb', 'sea'):
    im = Image.open(f'art/_ref/tile_{name}.png').convert('RGB')
    out, small = pixelate(im)
    out.save(f'art/_ref/tile_{name}_px.png')
    c = collections.Counter(small.getdata())
    tot = sum(c.values())
    print(f'{name}: meanLum {lum(im):.0f} -> {lum(out):.0f} | colors {len(c)}')
    print('   ', ', '.join(f'{NAMES[k]} {v*100//tot}%' for k, v in c.most_common(6)))
