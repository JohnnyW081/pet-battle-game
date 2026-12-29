#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""VIS5 任务 A：把 VIS4C 5 只正式写入 art/sprites.json + 生成 frames.json 45 帧。
备份 *.bak-vis5-*，跑 verify / frames-verify / species-db-verify 全过，出 vis5-5-sheet.png。
不碰 index.html，不 commit/push。
"""
import io
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

# 备份
for src, dst in [('sprites.json', 'sprites.json.bak-vis5'),
                 ('frames.json', 'frames.json.bak-vis5')]:
    s = os.path.join(HERE, src)
    d = os.path.join(HERE, dst)
    if os.path.exists(s):
        shutil.copy2(s, d)
        print('backup ->', dst)

# 构建 VIS4C 5 只
import vis4c_build as V4

IDS = ['metal', 'wood', 'water', 'fire', 'earth']
NAMES = {'metal': '金甲兽', 'wood': '木芽灵', 'water': '水泡鱼',
         'fire': '火兔', 'earth': '土壳龟'}
ELEMENT = {'metal': '金', 'wood': '木', 'water': '水', 'fire': '火', 'earth': '土'}

sprites = []
for sid in IDS:
    r = V4.BUILDERS[sid][1]()
    rows = r if isinstance(r, list) and r and isinstance(r[0], str) else V4.to_rows(r)
    sprites.append({
        'id': sid,
        'name': NAMES[sid],
        'element': {'metal': '金', 'wood': '木', 'water': '水', 'fire': '火', 'earth': '土'}[sid],
        'anchor': [16, 30],
        'palette': V4.PALETTES[sid],
        'grid': rows,
    })

out = os.path.join(HERE, 'sprites.json')
with io.open(out, 'w', encoding='utf-8') as f:
    json.dump(sprites, f, ensure_ascii=False, indent=2)
    f.write('\n')
print('wrote sprites.json:', len(sprites), 'sprites')

# 生成 frames.json
r = subprocess.run([sys.executable, os.path.join(HERE, 'build_frames.py')],
                   capture_output=True, text=True, cwd=HERE,
                   encoding='utf-8', errors='replace')
print('build_frames:', r.returncode)
print('(build_frames output omitted)')
if r.returncode != 0:
    print('STDERR:', r.stderr[-500:])
    sys.exit(1)

# 跑三道验收
for script in ('verify.py', 'frames-verify.py', 'species-db-verify.py'):
    r = subprocess.run([sys.executable, os.path.join(HERE, script)],
                       capture_output=True, text=True, cwd=HERE,
                       encoding='utf-8', errors='replace')
    lines = r.stdout.strip().split('\n')
    last = lines[-1] if lines else '(no output)'
    ok_flag = 'PASS' if r.returncode == 0 else 'FAIL'
    print('%-22s exit=%d  %s' % (script, r.returncode, ok_flag))
    if r.returncode != 0:
        try:
            print('  FAIL detail:', [l for l in lines if 'FAIL' in l][:5])
        except UnicodeEncodeError:
            print('  FAIL detail: see log file')
        sys.exit(1)

# 出 vis5-5-sheet.png（旧 v3 vs 新 VIS4C）
from PIL import Image, ImageDraw, ImageFont

old = {s['id']: s for s in json.load(
    io.open(os.path.join(HERE, 'sprites.json.bak-vis2'), encoding='utf-8'))}

EN = {'metal': '金甲兽', 'wood': '木芽灵', 'water': '水泡鱼', 'fire': '火兔', 'earth': '土壳龟'}
pad, gap, lab = 12, 8, 14
colw = 64
W = pad * 2 + 5 * colw + 4 * gap
H = pad * 2 + lab + 2 * (colw + lab + gap)
img = Image.new('RGB', (W, H), (11, 16, 32))
d = ImageDraw.Draw(img)
try:
    f = ImageFont.load_default(size=12)
except TypeError:
    f = ImageFont.load_default()
d.text((pad, pad - 2), 'VIS5: OLD v3 (top) vs NEW VIS4C 第一版圆润 5 只 (bottom)  32/64px',
       fill=(226, 232, 240), font=f)
y = pad + lab
for tag, src in (('OLD', old), ('NEW', {s['id']: s for s in sprites})):
    x = pad
    for sid in IDS:
        sp = src[sid]
        pal = sp['palette']
        grid = sp['grid']
        d.rectangle([x, y, x + colw - 1, y + colw - 1], fill=(26, 31, 44), outline=(60, 72, 100))
        for gy, row in enumerate(grid):
            for gx, ch in enumerate(row):
                if ch == '.':
                    continue
                d.rectangle([x + gx, y + gy, x + gx, y + gy], fill=pal[ch])
        d.text((x, y + colw + 1), '%s %s' % (tag, EN[sid]), fill=(226, 232, 240), font=f)
        x += colw + gap
    y += colw + lab + gap
out_png = os.path.join(HERE, 'vis5-5-sheet.png')
img.save(out_png)
print('->', out_png, img.size)
print('VIS5 task A done')