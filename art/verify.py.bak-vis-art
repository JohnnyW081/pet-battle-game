#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校验 art/sprites.json —— 只依赖 Python 标准库。

检查项（任一失败即退出码 1）：
  1. JSON 合法，顶层为数组，且恰好 5 个对象
  2. id 为 metal / wood / water / fire / earth，齐全且不重复
  3. name 为非空字符串；element 为 金/木/水/火/土 之一
  4. grid 为 32 行，每行 32 个字符
  5. grid 字符只允许 . 1 2 3 4 5
  6. palette 含 1~5 五个键，值为合法 #RRGGBB
  7. 每只精灵主体四周留边 ≥ 1px（32x32 内不贴边）
  8. 锚点：底部居中 (16, 30) —— bbox 底边 30±1、水平中心 |cx-16| ≤ 1；
     若带 anchor 字段则必须等于 [16,30]（或 {x:16,y:30}）
附加提示（不判失败）：palette 里有颜色未被使用、主体色与其它精灵重复。
"""
import json
import os
import re
import sys

# Windows 控制台默认 GBK，中文输出会崩；统一走 UTF-8
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

N = 32
ANCHOR = (16, 30)  # 规范锚点：脚底基线 y=30、水平中心 x=16
BOTTOM_TOL = 1
CENTER_TOL = 1.0
IDS = ['metal', 'wood', 'water', 'fire', 'earth']
ELEMENTS = ['金', '木', '水', '火', '土']
ALLOWED_CHARS = set('.12345')
HEX = re.compile(r'^#[0-9a-fA-F]{6}$')

fails = []
notes = []


def ok(msg):
    print('[OK] ' + msg)


def bad(msg):
    print('[FAIL] ' + msg)
    fails.append(msg)


def note(msg):
    print('[note] ' + msg)
    notes.append(msg)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, 'sprites.json')
    print('校验文件: ' + path)

    try:
        with open(path, encoding='utf-8') as f:
            data = json.load(f)
    except FileNotFoundError:
        bad('文件不存在')
        return finish()
    except json.JSONDecodeError as e:
        bad('JSON 解析失败: %s' % e)
        return finish()
    ok('JSON 解析成功')

    if not isinstance(data, list):
        bad('顶层必须是数组，实际是 %s' % type(data).__name__)
        return finish()
    if len(data) != 5:
        bad('顶层数组必须恰好 5 个对象，实际 %d 个' % len(data))
    else:
        ok('顶层为数组，共 5 个对象')

    ids = [sp.get('id') for sp in data if isinstance(sp, dict)]
    if ids == IDS:
        ok('id 齐全且顺序正确: ' + ', '.join(ids))
    elif sorted(ids) == sorted(IDS) and len(set(ids)) == 5:
        ok('id 齐全且不重复: ' + ', '.join(ids))
    else:
        bad('id 不符合要求（应为 %s，实际 %s）' % (IDS, ids))

    main_colors = {}
    for i, sp in enumerate(data):
        tag = sp.get('id') or ('#%d' % i)
        if not isinstance(sp, dict):
            bad('%s: 精灵项必须是对象' % tag)
            continue

        # --- 基本字段
        if not (isinstance(sp.get('name'), str) and sp['name'].strip()):
            bad('%s: name 必须是非空字符串' % tag)
        if sp.get('element') not in ELEMENTS:
            bad('%s: element 必须是 %s 之一，实际 %r' % (tag, ELEMENTS, sp.get('element')))

        # --- 网格
        grid = sp.get('grid')
        if not isinstance(grid, list):
            bad('%s: grid 必须是数组' % tag)
            continue
        if len(grid) != N:
            bad('%s: grid 必须 %d 行，实际 %d 行' % (tag, N, len(grid)))
        bad_rows = [(y, len(r)) for y, r in enumerate(grid)
                    if not isinstance(r, str) or len(r) != N]
        if bad_rows:
            bad('%s: 行宽必须 %d 字符，异常行: %s' % (tag, N, bad_rows[:5]))
        else:
            ok('%s: 网格 %d 行 × %d 字符' % (tag, N, N))

        chars = set(''.join(r for r in grid if isinstance(r, str)))
        illegal = sorted(chars - ALLOWED_CHARS)
        if illegal:
            bad('%s: 出现非法字符 %s（只允许 . 1 2 3 4 5）' % (tag, illegal))
        else:
            ok('%s: 字符仅含 . 1 2 3 4 5' % tag)

        # --- 调色盘
        pal = sp.get('palette')
        if not isinstance(pal, dict):
            bad('%s: palette 必须是对象' % tag)
        else:
            missing = [c for c in '12345' if c not in pal]
            extra = [c for c in pal if c not in '12345']
            if missing:
                bad('%s: palette 缺少键 %s' % (tag, missing))
            if extra:
                bad('%s: palette 含多余键 %s' % (tag, extra))
            bad_hex = [c for c, v in pal.items()
                       if not (isinstance(v, str) and HEX.match(v))]
            if bad_hex:
                bad('%s: palette 非法十六进制色 %s' % (tag, bad_hex))
            if not missing and not extra and not bad_hex:
                ok('%s: palette 5 色且均为合法 #RRGGBB' % tag)
            # 用色统计
            counts = {c: 0 for c in '12345'}
            for r in grid:
                if isinstance(r, str):
                    for ch in r:
                        if ch in counts:
                            counts[ch] += 1
            unused = [c for c, n in counts.items() if n == 0]
            if unused:
                note('%s: palette 有未使用的颜色 %s' % (tag, unused))
            else:
                ok('%s: 5 色全部被使用 (1:%d 2:%d 3:%d 4:%d 5:%d)' %
                   (tag, counts['1'], counts['2'], counts['3'], counts['4'], counts['5']))
            main_colors[tag] = pal.get('2')

        # --- 留边（主体不贴画布边）
        if all(isinstance(r, str) and len(r) == N for r in grid):
            xs = [x for y, r in enumerate(grid) for x, ch in enumerate(r) if ch != '.']
            ys = [y for y, r in enumerate(grid) for x, ch in enumerate(r) if ch != '.']
            if not xs:
                bad('%s: 网格全透明，没有主体' % tag)
            else:
                box = (min(xs), min(ys), max(xs), max(ys))
                if min(xs) < 1 or min(ys) < 1 or max(xs) > N - 2 or max(ys) > N - 2:
                    bad('%s: 主体贴边（bbox=%s），四周需留 ≥1px 边距' % (tag, box))
                else:
                    ok('%s: 四周留边 ≥1px, bbox=%s' % (tag, box))

                # --- 锚点：底部居中 (16,30)
                bottom = box[3]
                cx = (box[0] + box[2]) / 2.0
                if abs(bottom - ANCHOR[1]) > BOTTOM_TOL:
                    bad('%s: 脚底基线偏离锚点 y=%d（实测 y=%d，容差±%d）' %
                        (tag, ANCHOR[1], bottom, BOTTOM_TOL))
                elif abs(cx - ANCHOR[0]) > CENTER_TOL:
                    bad('%s: 水平未居中（cx=%.1f，应为 %d±%d）' %
                        (tag, cx, ANCHOR[0], CENTER_TOL))
                else:
                    ok('%s: 锚点对齐 底部居中 bottom=%d cx=%.1f' % (tag, bottom, cx))

        # --- anchor 字段（元数据，可选；有则必须等于规范值）
        anc = sp.get('anchor')
        if anc is None:
            note('%s: 缺 anchor 字段（建议写入 [16, 30]）' % tag)
        else:
            pair = None
            if isinstance(anc, list) and len(anc) == 2:
                pair = (anc[0], anc[1])
            elif isinstance(anc, dict) and 'x' in anc and 'y' in anc:
                pair = (anc['x'], anc['y'])
            if pair is None:
                bad('%s: anchor 字段格式非法（应为 [16,30] 或 {x,y}），实际 %r' % (tag, anc))
            elif not (isinstance(pair[0], (int, float)) and isinstance(pair[1], (int, float))):
                bad('%s: anchor 坐标必须是数字，实际 %r' % (tag, anc))
            elif abs(pair[0] - ANCHOR[0]) > CENTER_TOL or abs(pair[1] - ANCHOR[1]) > BOTTOM_TOL:
                bad('%s: anchor 字段 %r 与规范 %s 不一致' % (tag, anc, ANCHOR))
            else:
                ok('%s: anchor 字段 = %r' % (tag, anc))

    # --- 5 只主色互不相同（色调区分）
    vals = [v for v in main_colors.values() if v]
    if len(vals) == len(main_colors) and len(set(v.lower() for v in vals)) == len(vals):
        ok('5 只主体色互不相同: ' + ', '.join('%s=%s' % kv for kv in main_colors.items()))
    else:
        note('存在相同主体色: %s' % main_colors)

    return finish()


def finish():
    print('-' * 52)
    if fails:
        print('结果: 失败 %d 项' % len(fails))
        for m in fails:
            print('  - ' + m)
        return 1
    print('结果: 全部校验通过（5/5 只精灵）' + ('，%d 条提示' % len(notes) if notes else ''))
    return 0


if __name__ == '__main__':
    sys.exit(main())
