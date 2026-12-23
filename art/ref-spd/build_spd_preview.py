#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""拆解 Shattered Pixel Dungeon（SPD）美术资源 → 生成可看截图。

输入：本地临时源码树 D:/tmp/spd-src/core/src/main/assets/**（由 GitHub API + jsDelivr 下载，
      只含 PNG 与少量 Java 参考文件；源码不落 art/）
输出：同目录 5 张 PNG + index.html 画廊（全部最近邻放大，深色棋盘底，16px 网格线）

⚠️ SPD 为 GPL-3.0：本脚本只读取其素材用于「观察/分析」，不复制、不嵌入我们的游戏。

用法:
    python build_spd_preview.py            # 生成 5 张 PNG + index.html
    python build_spd_preview.py --only 02  # 只生成某张
"""
import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SRC = Path('D:/tmp/spd-src/core/src/main/assets')
OUT = Path(__file__).resolve().parent

# ---- 视觉常量
BG = (11, 16, 32, 255)          # 深色底 #0b1020（与我们项目一致）
CHECK = [(11, 16, 32, 255), (17, 24, 44, 255)]  # 透明区的棋盘两色
GRID = (58, 76, 112, 255)       # 16px 网格线
GRID_MAJOR = (96, 120, 168, 255)
TEXT = (219, 231, 255, 255)
DIM = (143, 169, 214, 255)
ACCENT = (251, 191, 36, 255)
MAX_W = 1590                    # 单张最大宽度（规范上限 1600）
MAX_H = 2000                    # 单张最大高度
GAP = 14
HEAD_H = 40
PAD = 16


def font(size=14, bold=False):
    for name in ('Dengb.ttf' if bold else 'Deng.ttf', 'arial.ttf'):
        p = Path('C:/Windows/Fonts') / name
        if p.exists():
            try:
                return ImageFont.truetype(str(p), size)
            except Exception:  # noqa: BLE001
                pass
    return ImageFont.load_default()


def load(rel):
    p = SRC / rel
    if not p.exists():
        raise FileNotFoundError(p)
    return Image.open(p).convert('RGBA')


def checker(w, h, cell=8):
    im = Image.new('RGBA', (w, h), CHECK[0])
    d = ImageDraw.Draw(im)
    for y in range(0, h, cell):
        for x in range(0, w, cell):
            if ((x // cell) + (y // cell)) % 2:
                d.rectangle([x, y, x + cell - 1, y + cell - 1], fill=CHECK[1])
    return im


def fit_text(d, text, f, max_w):
    """按可用宽度截断文本，避免窄 panel 标题溢出。"""
    if d.textlength(text, font=f) <= max_w:
        return text
    while text and d.textlength(text + '…', font=f) > max_w:
        text = text[:-1]
    return text + '…'


def draw_grid(d, w, h, step, minor=GRID, major=GRID_MAJOR, every=8):
    x = 0
    while x <= w:
        d.line([x, 0, x, h], fill=major if (x // step) % every == 0 else minor)
        x += step
    y = 0
    while y <= h:
        d.line([0, y, w, y], fill=major if (y // step) % every == 0 else minor)
        y += step


def render_sheet(rel, scale, note='', grid=True, rulers=False, split=None, bg=None):
    """把一张图集渲染成带标题条的 panel。scale 可为 float（大图缩小用）。
    split=N：把过高/过宽的图按 N 段竖切，并排拼接（避免单张图把版面拉爆）。"""
    img = load(rel)
    ow, oh = img.size
    w, h = max(1, round(img.width * scale)), max(1, round(img.height * scale))
    img = img.resize((w, h), Image.NEAREST)
    if split and split > 1:
        seg = h // split
        parts = [img.crop((0, i * seg, w, (i + 1) * seg)) for i in range(split)]
        gapx = 10
        merged = Image.new('RGBA', (w * split + gapx * (split - 1), seg), (0, 0, 0, 0))
        for i, p in enumerate(parts):
            merged.alpha_composite(p, (i * (w + gapx), 0))
        img = merged
        w, h = img.size
    cell = 16 * scale

    m_l = 20 if rulers else 0
    m_t = 28 if rulers else 0
    pw, ph = w + m_l, h + m_t + HEAD_H
    panel = Image.new('RGBA', (pw, ph), BG)
    base = Image.new('RGBA', (w, h), bg) if bg else checker(w, h)
    base.alpha_composite(img)
    if grid and cell >= 8:
        draw_grid(ImageDraw.Draw(base), w, h, int(round(cell)))
    panel.alpha_composite(base, (m_l, HEAD_H + m_t))

    d = ImageDraw.Draw(panel)
    f1, f2 = font(13, True), font(12)
    title = '%s  ·  %dx%d px  ·  %d×%d 格(16px)  ·  ×%s' % (
        rel, ow, oh, ow // 16, oh // 16, ('%g' % scale))
    d.text((PAD // 2, 3), fit_text(d, title, f1, pw - PAD), font=f1, fill=TEXT)
    if note:
        d.text((PAD // 2, 21), fit_text(d, note, f2, pw - PAD), font=f2, fill=DIM)
    # 外框
    d.rectangle([0, HEAD_H, pw - 1, ph - 1], outline=(36, 48, 77, 255))

    if rulers:
        cols, rows = img.width // 16, img.height // 16
        f3 = font(10)
        for c in range(cols):
            d.text((m_l + c * cell + 2, HEAD_H + m_t - 13), str(c), font=f3, fill=DIM)
        for r in range(rows):
            d.text((2, HEAD_H + m_t + r * cell + 1), str(r), font=f3, fill=DIM)
    return panel


def compose(rows, title=None, subtitle=None, max_w=MAX_W, gap=GAP):
    """按显式行分组拼图：rows = [[panel, ...], [...]]，超宽自动再换行。"""
    final = []
    for r in rows:
        cur, cur_w = [], 0
        for p in r:
            if cur and cur_w + gap + p.width > max_w:
                final.append(cur)
                cur, cur_w = [], 0
            cur.append(p)
            cur_w += (gap if cur_w else 0) + p.width
        if cur:
            final.append(cur)
    top = 62 if title else 0
    W = max([sum(p.width for p in r) + gap * (len(r) - 1) for r in final] + [1]) + PAD * 2
    H = top + sum(max(p.height for p in r) for r in final) + gap * (len(final) - 1) + PAD * 2
    canvas = Image.new('RGBA', (W, H), BG)
    d = ImageDraw.Draw(canvas)
    if title:
        d.text((PAD, 8), title, font=font(20, True), fill=TEXT)
        if subtitle:
            d.text((PAD, 34), subtitle, font=font(13), fill=DIM)
    y = PAD + top
    for r in final:
        x = PAD
        rh = max(p.height for p in r)
        for p in r:
            canvas.alpha_composite(p, (x, y))
            x += p.width + gap
        y += rh + gap
    return canvas


def pack(panels, max_w=MAX_W, gap=GAP, title=None, subtitle=None):
    """按行 wrap 排布 panels，返回拼好的整图。"""
    rows, cur, cur_w = [], [], 0
    for p in panels:
        if cur and cur_w + gap + p.width > max_w:
            rows.append(cur)
            cur, cur_w = [], 0
        cur.append(p)
        cur_w += (gap if cur_w else 0) + p.width
    if cur:
        rows.append(cur)

    top = 0
    if title:
        top = 62
    W = max([sum(p.width for p in r) + gap * (len(r) - 1) for r in rows] + [1]) + PAD * 2
    H = top + sum(max(p.height for p in r) for r in rows) + gap * (len(rows) - 1) + PAD * 2
    canvas = Image.new('RGBA', (W, H), BG)
    d = ImageDraw.Draw(canvas)
    if title:
        d.text((PAD, 8), title, font=font(20, True), fill=TEXT)
        if subtitle:
            d.text((PAD, 34), subtitle, font=font(13), fill=DIM)
    y = PAD + top
    for r in rows:
        x = PAD
        rh = max(p.height for p in r)
        for p in r:
            canvas.alpha_composite(p, (x, y))
            x += p.width + gap
        y += rh + gap
    return canvas


def save(canvas, name):
    path = OUT / name
    canvas.convert('RGB').save(path, optimize=True, compress_level=9)
    kb = path.stat().st_size / 1024
    flag = ''
    if canvas.width > 1600 or canvas.height > MAX_H:
        flag = '  ⚠️ 超尺寸'
    if kb > 1536:
        flag += '  ⚠️ 体积偏大'
    print('[png] %-26s %4dx%-5d %7.0f KB%s' % (name, canvas.width, canvas.height, kb, flag))
    return path


# ---------------------------------------------------------------- 各张截图

def build_00(paths):
    """总览：把 4 张成品缩略并排，宽 ≤1600。"""
    thumbs = []
    box_w, box_h = 760, 900
    for p, cap in paths:
        im = Image.open(p).convert('RGBA')
        k = min(box_w / im.width, box_h / im.height)
        im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.NEAREST)
        wrap = Image.new('RGBA', (im.width + 8, im.height + 26), BG)
        wrap.alpha_composite(im, (4, 4))
        ImageDraw.Draw(wrap).text((8, im.height + 8), cap, font=font(12, True), fill=ACCENT)
        thumbs.append(wrap)
    return pack(thumbs, title='Shattered Pixel Dungeon · 美术资源总览（GPL-3.0，仅供观察）',
                subtitle='4 张分图缩略：01 物品 / 02 地形 / 03 特效与角色 / 04 UI·图标·标题画')


def build_01():
    ps = [render_sheet('sprites/items.png', 3, '道具/物品主图集：16 列 × 32 行，每格 16×16', rulers=True),
          render_sheet('sprites/item_icons.png', 4, '同一物品的小图标版（背包/UI 用，8×8 格）', rulers=True)]
    return pack(ps, title='01 · 物品图集 items.png（×3，含 16px 网格与格坐标）',
                subtitle='items.png 256×512 = 512 格 · item_icons.png 128×64 = 32 格（每格 8×8）')


def build_02():
    big = [render_sheet('environment/%s.png' % t, 2, '256×256 = 16×16 瓦片')
           for t in ('tiles_sewers', 'tiles_prison', 'tiles_caves', 'tiles_city',
                     'tiles_halls', 'terrain_features')]
    small = [render_sheet('environment/%s.png' % t, 2)
             for t in ('custom_tiles/carpet', 'raised_terrain', 'occlusion_shadows', 'visual_grid')]
    return compose([big[:3], big[3:], small],
                   title='02 · 地形瓦片（environment 六套主图集 + 派生/特效层，×2）',
                   subtitle='每格 16×16；同一套图集按地形层（地面/墙/门/水）排列，配色决定关卡氛围')


def build_03():
    heroes = [render_sheet('sprites/%s.png' % s, 2, '英雄：16 列帧 × 8 行状态')
              for s in ('warrior', 'huntress', 'mage', 'rogue', 'duelist', 'cleric')]
    mobs = [render_sheet('sprites/%s.png' % s, 2)
            for s in ('rat', 'piranha', 'statue', 'crab', 'mimic', 'crystal_guardian')]
    fx = [render_sheet('effects/fireball-tall.png', 1, '火球特效条：256×512 = 16 帧 × 32 行'),
          render_sheet('effects/fireball-short.png', 1, '256×256 = 16 帧 × 16 行')]
    return compose([heroes[:3], heroes[3:], mobs[:3], mobs[3:], fx],
                   title='03 · 特效图集 + 角色/怪物精灵（×2 / 特效 ×1）',
                   subtitle='角色表：列=动画帧，行=动画状态（待机/移动/攻击/受击…）；特效表：连续帧横向排')


def build_04():
    r1 = [render_sheet('interfaces/icons.png', 2, '属性/状态小图标 256×128 = 16×8 格'),
          render_sheet('interfaces/talent_icons.png', 2, '天赋图标 512×128 = 32×8 格')]
    r2 = [render_sheet('interfaces/buffs.png', 3, 'buff 图标 128×64'),
          render_sheet('interfaces/badges.png', 2, '徽章 128×256'),
          render_sheet('interfaces/change_icons.png', 1, '变身图标 128×1024（16×64 格）', split=2)]
    r3 = [render_sheet('interfaces/banners.png', 2, '横幅 512×256')]
    r4 = [render_sheet('splashes/title/front_small.png', 0.5, '标题分层 front_small 1024×512（×0.5，光效层叠加用）', bg=(74, 78, 92, 255)),
          render_sheet('splashes/title/archs.png', 0.5, '标题分层 archs 1024×256（×0.5，拱门光影层）', bg=(74, 78, 92, 255)),
          render_sheet('splashes/title/mid_mixed.png', 0.25, '背景 mid_mixed 2048×1024（×0.25）', bg=(74, 78, 92, 255))]
    return compose([r1, r2, r3, r4],
                   title='04 · UI / 图标 / 标题画面分层（×0.5~×3）',
                   subtitle='标题画（splashes/title）是 4 张分层图叠加：back_clusters / mid_mixed / archs / front_small')


def build_index(paths):
    rows = []
    desc = {
        '01-items-sheet.png': ('物品/道具主图集', 'items.png 256×512 → 16 列 × 32 行 = 512 格 16×16；附 item_icons.png（8×8 格）'),
        '02-environment.png': ('地形瓦片', 'environment 六套主图集（每套 16×16=256 格）+ custom_tiles / 阴影 / 网格等派生层'),
        '03-effects-sprites.png': ('特效与角色', '火球特效帧条 + 6 名英雄 + 6 种怪物精灵表'),
        '04-ui-icons-splashes.png': ('UI/图标/标题', 'icons、talent_icons、buffs、badges、change_icons、banners、标题画分层'),
        '00-overview.png': ('总览', '以上 4 张缩略拼图'),
    }
    for p in paths:
        n = p.name
        t, s = desc.get(n, (n, ''))
        im = Image.open(p)
        rows.append('<section><h2>%s <code>%s</code></h2><p>%s<br><span class=dim>%d×%d px · %.0f KB</span></p>'
                    '<a href="%s" target="_blank"><img src="%s" alt="%s"></a></section>'
                    % (t, n, s, im.width, im.height, p.stat().st_size / 1024, n, n, n))
    html = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><title>SPD 美术资源拆解 · 画廊</title>
<style>
body{margin:0;padding:28px;background:#0b1020;color:#dbe7ff;font:14px/1.65 "Segoe UI","Microsoft YaHei",sans-serif}
h1{font-size:20px;margin:0 0 6px}p.lead{margin:0 0 22px;color:#8fa9d6;font-size:13px}
section{background:#131b2f;border:1px solid #24304d;border-radius:10px;padding:14px 16px;margin-bottom:16px}
h2{font-size:15px;margin:0 0 6px}code{color:#fbbf24;font-weight:400;font-size:12px}
.dim{color:#6b7fa8;font-size:12px}
img{display:block;max-width:100%;margin-top:10px;border:1px solid #24304d;border-radius:6px;image-rendering:pixelated}
a{color:#8fa9d6}
</style></head><body>
<h1>Shattered Pixel Dungeon · 美术资源拆解</h1>
<p class="lead">素材来源：github.com/00-Evan/shattered-pixel-dungeon（<b>GPL-3.0</b>，仅供观察学习，<b>不要搬运进我们的项目</b>）｜
截图由 <code>build_spd_preview.py</code> 最近邻放大 + 16px 网格生成｜详细数字见 <code>SPD-ANALYSIS.md</code></p>
<!--ROWS-->
</body></html>
""".replace('<!--ROWS-->', '\n'.join(rows))
    (OUT / 'index.html').write_text(html, encoding='utf-8')
    print('[html] index.html')


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    OUT.mkdir(parents=True, exist_ok=True)
    only = sys.argv[sys.argv.index('--only') + 1] if '--only' in sys.argv else None
    made = []
    if only in (None, '01'):
        made.append(save(build_01(), '01-items-sheet.png'))
    if only in (None, '02'):
        made.append(save(build_02(), '02-environment.png'))
    if only in (None, '03'):
        made.append(save(build_03(), '03-effects-sprites.png'))
    if only in (None, '04'):
        made.append(save(build_04(), '04-ui-icons-splashes.png'))
    if only in (None, '00'):
        made.append(save(build_00([(OUT / '01-items-sheet.png', '01 物品图集'),
                                   (OUT / '02-environment.png', '02 地形瓦片'),
                                   (OUT / '03-effects-sprites.png', '03 特效与角色'),
                                   (OUT / '04-ui-icons-splashes.png', '04 UI/图标/标题')]),
                         '00-overview.png'))
    made = [p for p in made if p.exists()]
    if made and only is None:
        build_index([p for p in made])


if __name__ == '__main__':
    main()
