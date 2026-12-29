# VIS3 样图：定位中心点（旧圆靶 vs 新像素人物），48px / 96px 最近邻，双背景
# 用法：python art/_ref/vis3_me_sample.py [out.png]
import sys
from PIL import Image, ImageDraw

OUT = sys.argv[1] if len(sys.argv) > 1 else 'art/vis3-me-sample.png'

OLD_GRID = [
    '..1111..', '.1wwww1.', '1wwbbww1', '1wbbbbw1',
    '1wbbbbw1', '1wwbbww1', '.1wwww1.', '..1111..'
]
OLD_PAL = {'1': '#05070f', 'w': '#e8f1ff', 'b': '#2f7bf0'}

NEW_GRID = [
    '....hhhhhhhh....',
    '...hhhhhhhhhh...',
    '...hhhhhhhhhh...',
    '...hssssssssh...',
    '...hseesseesh...',
    '...hssssssssh...',
    '....ssssssss....',
    '.....ssssss.....',
    '...cccccccccc...',
    '..cccccccccccc..',
    '..sccccccccccs..',
    '..sccccccccccs..',
    '...pppppppppp...',
    '...pppp..pppp...',
    '....ee....ee....',
    '................',
]
NEW_PAL = {
    'h': '#6b4a2a',   # 头发（深棕）
    's': '#f2c48a',   # 皮肤
    'e': '#05070f',   # 眼睛 / 鞋（同时作 1px 描边）
    'c': '#c9452e',   # 上衣（红）
    'p': '#2f6fd0',   # 裤子（蓝）
}
BG1 = (11, 16, 32)        # #0B1020
BG2 = (139, 168, 60)      # 地图草地色


def draw_grid(grid, pal, cell):
    n = len(grid)
    w = len(grid[0])
    img = Image.new('RGBA', (w * cell, n * cell), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch == '.' or ch == ' ':
                continue
            col = pal.get(ch)
            if col:
                d.rectangle([x * cell, y * cell, x * cell + cell - 1, y * cell + cell - 1], fill=col)
    return img


def outline(grid, pal, cell):
    """给非空像素外圈补 1 格深色描边（透明底不变）"""
    n = len(grid)
    w = len(grid[0])
    img = draw_grid(grid, pal, cell)
    d = ImageDraw.Draw(img)
    oc = (5, 7, 15, 255)
    for y in range(n):
        for x in range(w):
            if grid[y][x] != '.':
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < n and grid[ny][nx] != '.':
                    d.rectangle([x * cell, y * cell, x * cell + cell - 1, y * cell + cell - 1], fill=oc)
                    break
    return img


def make(grid, pal, size, add_outline=True):
    cell = size // len(grid)
    img = outline(grid, pal, cell) if add_outline else draw_grid(grid, pal, cell)
    return img


CW, CH = 760, 520
canvas = Image.new('RGB', (CW, CH), BG1)
d = ImageDraw.Draw(canvas)
# 第二块地图色背景
d.rectangle([0, 250, CW, CH], fill=BG2)

old48 = make(OLD_GRID, OLD_PAL, 48, add_outline=False)
old96 = make(OLD_GRID, OLD_PAL, 96, add_outline=False)
new48 = make(NEW_GRID, NEW_PAL, 48)
new96 = make(NEW_GRID, NEW_PAL, 96)

d.text((16, 8), 'OLD  target 48px / 96px  (on #0B1020)', fill=(232, 241, 255))
canvas.paste(old48, (16, 30), old48)
canvas.paste(old96, (90, 30), old96)
d.text((16, 258), 'OLD  target 48px / 96px  (on map grass)', fill=(20, 15, 7))
canvas.paste(old48, (16, 280), old48)
canvas.paste(old96, (90, 280), old96)

d.text((300, 8), 'NEW  hero 48px / 96px  (on #0B1020)', fill=(232, 241, 255))
canvas.paste(new48, (300, 30), new48)
canvas.paste(new96, (380, 30), new96)
d.text((300, 258), 'NEW  hero 48px / 96px  (on map grass)', fill=(20, 15, 7))
canvas.paste(new48, (300, 280), new48)
canvas.paste(new96, (380, 280), new96)

# 右列：直接贴到真实地图截图上的效果（48px）
try:
    shot = Image.open('art/vis3-diag-before-z17.png').convert('RGB')
    base = shot.crop((760, 200, 1000, 240))
except Exception:
    base = Image.new('RGB', (240, 40), BG2)
d.text((560, 8), 'on real map shot (48px)', fill=(232, 241, 255))
canvas.paste(base.resize((240, 40)), (560, 30))
canvas.paste(old48, (600, 26), old48)
canvas.paste(new48, (660, 26), new48)
d.text((560, 78), 'old', fill=(232, 241, 255))
d.text((720, 78), 'new', fill=(232, 241, 255))

canvas.save(OUT)
print('saved', OUT, canvas.size)
