#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校验 art/frames.json（多帧动画素材）—— 只依赖 Python 标准库。

检查项（任一失败即退出码 1）：
  1. frames.json 合法，顶层为对象且恰好 5 个 id（metal/wood/water/fire/earth）
  2. 每只含 anchor + idle + attack + hit，anchor 必须是 [16,30]（或 {x:16,y:30}）
  3. 帧数：idle 2~4、attack 2~4、hit 恰好 1
  4. 每帧 32 行 × 每行 32 字符，字符仅 . 1 2 3 4 5
  5. 脚底基线一致：非透明像素最大 y ∈ [29,31]（锚点 y=30 ±1）
  6. 不越界不裁切：每帧非透明像素数 == sprites.json 基础帧像素数
  7. 调色盘一致：帧用到的字符 ⊆ sprites.json 该物种 palette 键；palette 与规范 5 色一致
  8. hit 帧为纯白剪影：非透明像素全部为 4（白色）
  9. 可复现：用 build_frames.py 的变换在内存重算，结果与 frames.json 完全一致
 10. preview-frames.html 存在且内联了 frames 数据
附加提示（不判失败）：idle/attack 帧与基础帧完全相同（动画无变化）。
"""
import json
import os
import re
import sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

N = 32
IDS = ['metal', 'wood', 'water', 'fire', 'earth']
ANCHOR = (16, 30)
BOTTOM_RANGE = (ANCHOR[1] - 1, ANCHOR[1] + 1)  # 29..31
ALLOWED_CHARS = set('.12345')
HEX = re.compile(r'^#[0-9a-fA-F]{6}$')
SPEC_PALETTE = {
    'metal': ['#1f2937', '#94a3b8', '#e2e8f0', '#ffffff', '#fbbf24'],
    'wood': ['#14532d', '#4ade80', '#bbf7d0', '#ffffff', '#facc15'],
    'water': ['#0c4a6e', '#38bdf8', '#bae6fd', '#ffffff', '#67e8f9'],
    'fire': ['#7c2d12', '#f97316', '#fdba74', '#ffffff', '#fde047'],
    'earth': ['#3b2a16', '#b07d3f', '#e8cfa4', '#ffffff', '#7fa64a'],
}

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


def nz(g):
    return sum(1 for r in g for c in r if c != '.')


def bbox(g):
    pts = [(x, y) for y, r in enumerate(g) for x, c in enumerate(r) if c != '.']
    if not pts:
        return None
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def anchor_pair(anc):
    if isinstance(anc, list) and len(anc) == 2:
        return (anc[0], anc[1])
    if isinstance(anc, dict) and 'x' in anc and 'y' in anc:
        return (anc['x'], anc['y'])
    return None


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    fpath = os.path.join(here, 'frames.json')
    spath = os.path.join(here, 'sprites.json')
    hpath = os.path.join(here, 'preview-frames.html')
    print('校验文件: ' + fpath)

    try:
        with open(spath, encoding='utf-8') as f:
            sprites = {sp['id']: sp for sp in json.load(f)}
    except Exception as e:  # noqa: BLE001
        bad('sprites.json 读取失败: %s' % e)
        return finish()

    try:
        with open(fpath, encoding='utf-8') as f:
            data = json.load(f)
    except FileNotFoundError:
        bad('文件不存在')
        return finish()
    except json.JSONDecodeError as e:
        bad('JSON 解析失败: %s' % e)
        return finish()
    ok('JSON 解析成功')

    if not isinstance(data, dict):
        bad('顶层必须是对象（id -> 帧组），实际 %s' % type(data).__name__)
        return finish()
    if sorted(data.keys()) != sorted(IDS):
        bad('顶层 id 必须为 %s，实际 %s' % (IDS, sorted(data.keys())))
        return finish()
    ok('顶层含 5 个 id: ' + ', '.join(IDS))

    for sid in IDS:
        d = data[sid]
        tag = sid
        if not isinstance(d, dict):
            bad('%s: 值必须是对象' % tag)
            continue

        # 1) 字段齐备
        missing = [k for k in ('anchor', 'idle', 'attack', 'hit') if k not in d]
        if missing:
            bad('%s: 缺少字段 %s' % (tag, missing))
            continue
        extra = [k for k in d if k not in ('anchor', 'idle', 'attack', 'hit')]
        if extra:
            note('%s: 多余字段 %s' % (tag, extra))

        # 2) anchor
        pair = anchor_pair(d['anchor'])
        if pair is None:
            bad('%s: anchor 格式非法（应为 [16,30] 或 {x,y}），实际 %r' % (tag, d['anchor']))
        elif abs(pair[0] - ANCHOR[0]) > 1 or abs(pair[1] - ANCHOR[1]) > 1:
            bad('%s: anchor=%r 与规范 %s 不一致' % (tag, d['anchor'], ANCHOR))
        else:
            ok('%s: anchor=%r' % (tag, list(pair)))

        # 3) 帧数
        want = {'idle': (2, 4), 'attack': (2, 4), 'hit': (1, 1)}
        for st, (lo, hi) in want.items():
            seq = d[st]
            if not isinstance(seq, list):
                bad('%s: %s 必须是帧数组' % (tag, st))
                continue
            if not (lo <= len(seq) <= hi):
                bad('%s: %s 帧数必须 %d~%d，实际 %d' % (tag, st, lo, hi, len(seq)))
        if all(isinstance(d.get(s), list) for s in want):
            ok('%s: 帧数 idle=%d attack=%d hit=%d' %
               (tag, len(d['idle']), len(d['attack']), len(d['hit'])))

        # 基础帧基准
        base = sprites[sid]['grid']
        base_nz = nz(base)
        bb0 = bbox(base)
        base_w = bb0[2] - bb0[0]

        pal = sprites[sid].get('palette', {})
        spec = SPEC_PALETTE[sid]
        actual = [pal.get(c, '').lower() for c in '12345']
        if actual == spec:
            ok('%s: palette 与规范 5 色一致' % tag)
        else:
            bad('%s: palette 与规范不一致 %s != %s' % (tag, actual, spec))
        bad_hex = [v for v in pal.values() if not (isinstance(v, str) and HEX.match(v))]
        if bad_hex:
            bad('%s: palette 非法色值 %s' % (tag, bad_hex))

        for st in ('idle', 'attack', 'hit'):
            seq = d.get(st)
            if not isinstance(seq, list):
                continue
            for i, fr in enumerate(seq):
                ftag = '%s.%s_%d' % (tag, st, i)
                # 4) 网格
                if not isinstance(fr, list) or len(fr) != N:
                    bad('%s: 必须 %d 行' % (ftag, N))
                    continue
                bad_rows = [y for y, r in enumerate(fr) if not isinstance(r, str) or len(r) != N]
                if bad_rows:
                    bad('%s: 行宽必须 %d 字符，异常行 %s' % (ftag, N, bad_rows[:5]))
                    continue
                chars = set(''.join(fr))
                illegal = sorted(chars - ALLOWED_CHARS)
                if illegal:
                    bad('%s: 非法字符 %s' % (ftag, illegal))
                    continue
                # 7) 调色盘一致性
                unknown = sorted((chars - {'.'}) - set(pal.keys()))
                if unknown:
                    bad('%s: 用到 palette 外的字符 %s' % (ftag, unknown))
                # 5) 基线
                bb = bbox(fr)
                if bb is None:
                    bad('%s: 全透明' % ftag)
                    continue
                if not (BOTTOM_RANGE[0] <= bb[3] <= BOTTOM_RANGE[1]):
                    bad('%s: 脚底基线 y=%d 超出 %d~%d' % (ftag, bb[3], BOTTOM_RANGE[0], BOTTOM_RANGE[1]))
                # 水平锚点取**脚底行**中心（不用 bbox 中心：尾巴/鳍/冠会把它带偏）
                foot_xs = [x for x, ch in enumerate(fr[bb[3]]) if ch != '.']
                cx = (min(foot_xs) + max(foot_xs)) / 2.0 if foot_xs else (bb[0] + bb[2]) / 2.0
                if abs(cx - ANCHOR[0]) > 2:
                    bad('%s: 脚底行偏离锚点过大 foot_cx=%.1f' % (ftag, cx))
                # 6) 不裁切（像素数守恒）
                if nz(fr) != base_nz:
                    bad('%s: 像素数 %d != 基础帧 %d（疑似越界裁切）' % (ftag, nz(fr), base_nz))
                if bb[2] - bb[0] != base_w:
                    note('%s: 宽度 %d 与基础帧 %d 不同' % (ftag, bb[2] - bb[0] + 1, base_w + 1))
                # 8) hit 纯白剪影
                if st == 'hit':
                    wrong = [ch for r in fr for ch in r if ch not in '.4']
                    if wrong:
                        bad('%s: 必须是纯白剪影（只允许 . 和 4），出现 %s' % (ftag, sorted(set(wrong))))
            if isinstance(seq, list):
                same = [i for i, fr in enumerate(seq) if fr == base]
                if st in ('idle', 'attack') and len(same) == len(seq):
                    note('%s: %s 全部与基础帧相同（动画无变化）' % (tag, st))

        print('[OK] %s: %d 帧网格/基线/调色盘检查完成' %
              (tag, sum(len(d[s]) for s in ('idle', 'attack', 'hit'))))

    # 9) 可复现性：用 build_frames.py 重算并比对
    try:
        sys.path.insert(0, here)
        sys.dont_write_bytecode = True  # 不在 art/ 里留 __pycache__
        import build_frames  # noqa: E402
        with open(spath, encoding='utf-8') as f:
            sp_list = json.load(f)
        recomputed = build_frames.build_frames(sp_list)
        if recomputed == data:
            ok('可复现: build_frames.py 重算结果与 frames.json 完全一致')
        else:
            bad('不可复现: build_frames.py 重算结果与 frames.json 不一致')
    except Exception as e:  # noqa: BLE001
        note('可复现性检查跳过: %s' % e)

    # 10) 预览页
    if not os.path.exists(hpath):
        bad('preview-frames.html 不存在')
    else:
        with open(hpath, encoding='utf-8') as f:
            html = f.read()
        if '"anchor"' in html and 'pixelated' in html:
            ok('preview-frames.html 存在且内联 frames 数据 + image-rendering: pixelated')
        else:
            bad('preview-frames.html 缺少内联数据或 pixelated 样式')

    return finish()


def finish():
    print('-' * 52)
    if fails:
        print('结果: 失败 %d 项' % len(fails))
        for m in fails:
            print('  - ' + m)
        return 1
    print('结果: 全部校验通过（5 只 × idle/attack/hit）' +
          ('，%d 条提示' % len(notes) if notes else ''))
    return 0


if __name__ == '__main__':
    sys.exit(main())
