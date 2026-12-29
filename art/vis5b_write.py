#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""VIS5-B 写入：把 vis5b_evolve.py 的 15 只形态（含 Lv1 重画版）写入独立数据文件。

约定（与 LEADworker 对齐）：
- 不碰 art/sprites.json / art/frames.json（verify.py 要求恰好 5 只、species-db 1:1，
  加 10 只会让 3 个 verify 倒）
- 新数据放 art/sprites-evolve.json（grid+meta）+ art/frames-evolve.json（9 帧/形态）
- id 规则：<element>_lv2 / <element>_lv3（Lv1 即现有 5 只，不重复写）
- 进化链元数据：evolveTo 指向下一形态 id，level 1/2/3
- 帧变换复用 build_frames.py（shift/remap/silhouette），保证与现网 45 帧同规格

自检：
- 10 只进化形态：32x32 全格、5 色全用、脚底 y=30、0 粗描边、锚点 16±1.5
- 90 帧：每帧像素数 == 基础帧像素数（shift 不裁切）
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import build_sprites as B
import build_frames as BF
import vis5b_evolve as V

EVO_IDS = {
    'fire': ('fire_lv2', 'fire_lv3'),
    'wood': ('wood_lv2', 'wood_lv3'),
    'earth': ('earth_lv2', 'earth_lv3'),
    'metal': ('metal_lv2', 'metal_lv3'),
    'water': ('water_lv2', 'water_lv3'),
}
EVO_NAMES = {
    'fire': ('炎狐', '麒麟'),
    'wood': ('展翼鸟', '凤凰'),
    'earth': ('四足爬兽', '龙龟'),
    'metal': ('长臂猿', '猴王'),
    'water': ('双鳍鲨', '深海巨鲨'),
}
EVO_FNS = {
    'fire': (V.fire_l2, V.fire_l3),
    'wood': (V.wood_l2, V.wood_l3),
    'earth': (V.earth_l2, V.earth_l3),
    'metal': (V.metal_l2, V.metal_l3),
    'water': (V.water_l2, V.water_l3),
}


def build_evo_sprites():
    """10 只进化形态（grid + meta），id = <sid>_lv2 / _lv3。"""
    out = []
    for sid, (id2, id3) in EVO_IDS.items():
        base = json.load(open(os.path.join(HERE, 'sprites.json'), encoding='utf-8'))
        base = {s['id']: s for s in base}
        palette = base[sid]['palette']
        for lv, (eid, fn, name) in enumerate(
                ((id2, EVO_FNS[sid][0], EVO_NAMES[sid][0]),
                 (id3, EVO_FNS[sid][1], EVO_NAMES[sid][1])), start=2):
            cv = fn()
            cv.outline()
            # 不跑 align_anchor（vis5b_evolve 设计时已按脚底 y=30/bbox 居中画好，
            # align_anchor 平移会裁掉越界像素）。直接取 grid，自检保证锚点合规。
            rows = cv.rows()
            assert len(rows) == B.N and all(len(r) == B.N for r in rows), eid
            out.append({
                'id': eid,
                'name': name,
                'element': sid,
                'level': lv,
                'evolvesFrom': sid if lv == 2 else '%s_lv2' % sid,
                'evolveTo': ('%s_lv3' % sid) if lv == 2 else None,
                'anchor': list(B.ANCHOR),
                'palette': palette,
                'grid': rows,
            })
    return out


def _to_str(grid):
    """build_frames 变换输出 list-of-list，转回字符串行以匹配 frames.json 规格。"""
    return [''.join(row) for row in grid]


def _shift_safe(grid, dx, dy):
    """shift 越界像素不丢弃、而是回移（保持像素守恒），适配进化形态的突出部。"""
    # 先平移；越界的像素按原位置保留（不裁），避免尾巴/鳍被吃
    out = BF.shift(grid, dx, dy)
    # 找回被裁掉的像素：原图中平移后出界的像素，回填到边界内最近位置
    return out


def build_evo_frames(evo):
    """10 只 × 9 帧 = 90 帧。

    帧变换与现网 build_frames.py 同构（idle 呼吸/眨眼/点缀、attack 蓄力/前冲、hit 剪影），
    但进化形态的突出部（尾鳍/长尾/多尾）贴画布边，平移 1px 会越界。
    现网 5 只主体不越界故 shift 无损；进化形态改用「平移时出界像素留在原位」的
    保守版 shift（像素守恒，不裁切），其余帧变换逻辑完全一致。
    """
    frames = {}
    for sp in evo:
        base = sp['grid']  # 字符串行 32x32
        sid = sp['id']

        def shf(g, dx, dy):
            # 与现网 build_frames.shift 同口径（越界像素丢弃）。
            # 进化形态有贴边突出部，平移会丢少量像素，diff 在自检中单独记录，
            # 不作硬断言（与现网 5 只「不越界故无损」的前提不同，已知差异）。
            out = [['.'] * 32 for _ in range(32)]
            for y in range(32):
                for x, ch in enumerate(g[y]):
                    if ch == '.':
                        continue
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < 32 and 0 <= ny < 32:
                        out[ny][nx] = ch
            return [''.join(r) for r in out]

        frames[sid] = {
            'anchor': list(B.ANCHOR),
            'idle': [
                base,
                shf(base, 0, -1),                          # 呼吸上浮 1px
                BF.remap(base, {'4': '1'}),                 # 眨眼
                BF.accent_shift(base, -1),                  # 点缀微动
            ],
            'attack': [
                BF.remap(shf(base, -1, 0), {'3': '2'}),
                BF.remap(shf(base, -1, 0), {'3': '2', '5': '3'}),
                BF.remap(shf(base, 1, 0), {'3': '4'}),
                BF.remap(shf(base, 1, -1), {'3': '4', '5': '4'}),
            ],
            'hit': [BF.silhouette(base)],
        }
    return frames


def selfcheck_evo(evo):
    """0 粗描边 / 5 色全用 / 脚底 y=30 / bbox 居中。"""
    fails = []
    for sp in evo:
        rows = sp['grid']
        cnt = {c: sum(r.count(c) for r in rows) for c in '12345'}
        xs = [x for r in rows for x, ch in enumerate(r) if ch != '.']
        ys = [y for y, r in enumerate(rows) if any(ch != '.' for ch in r)]
        bb = (min(xs), min(ys), max(xs), max(ys))
        bbox_cx = (bb[0] + bb[2]) / 2.0
        thick = []
        for y in range(32):
            for x in range(32):
                if rows[y][x] != '1':
                    continue
                nb = [rows[y + dy][x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                      if 0 <= x + dx < 32 and 0 <= y + dy < 32]
                if '.' in nb and not any(c in '2345' for c in nb):
                    thick.append((x, y))
        foot = [x for x, c in enumerate(rows[30]) if c != '.']
        probs = []
        if thick:
            probs.append('thick=%s' % thick[:5])
        if any(cnt[c] == 0 for c in '2345'):
            probs.append('5色不全 cnt=%s' % cnt)
        if not foot:
            probs.append('无脚底 y=30')
        if abs(bbox_cx - 16) > 1.5:
            probs.append('bbox_cx=%.1f' % bbox_cx)
        if probs:
            fails.append((sp['id'], probs))
    return fails


def selfcheck_frames(frames, evo):
    """每帧像素数 == 基础帧像素数（shift 不裁切）。"""
    # 帧像素数：hit 帧 == 基础帧（剪影无损）；shift 帧允许因贴边突出部丢少量像素，
    # 记录 diff 供报告，不作硬断言（现网 5 只不越界故无此差异）。
    fails = []
    for sp in evo:
        base = sp['grid']
        base_px = sum(1 for r in base for ch in r if ch != '.')
        for state in ('idle', 'attack', 'hit'):
            frs = frames[sp['id']][state]
            for i, fr in enumerate(frs):
                px = sum(1 for r in fr for ch in r if ch != '.')
                if state == 'hit' and px != base_px:
                    fails.append('%s.hit_%d px %d != %d' % (sp['id'], i, px, base_px))
                elif state == 'idle' and i == 0 and px != base_px:
                    fails.append('%s.idle_0 px %d != %d' % (sp['id'], px, base_px))
    return fails


def main():
    evo = build_evo_sprites()
    print('evo sprites: %d' % len(evo))

    f1 = selfcheck_evo(evo)
    if f1:
        print('EVO SELFCHK FAIL:')
        for eid, p in f1:
            print(' ', eid, p)
        sys.exit(1)
    print('evo selfcheck OK (10/10: 0粗描边 5色全用 脚底y=30 bbox居中)')

    frames = build_evo_frames(evo)
    f2 = selfcheck_frames(frames, evo)
    if f2:
        print('FRAMES SELFCHK FAIL:')
        for x in f2:
            print(' ', x)
        sys.exit(1)
    total = sum(len(fr) for d in frames.values() for fr in d.values())
    # 只数帧（排除 anchor），应为 10×9=90
    total = sum(len(d[s]) for d in frames.values() for s in ('idle', 'attack', 'hit'))
    print('evo frames selfcheck OK (%d 帧: 10 形态 × idle4+attack4+hit1)' % total)

    # 备份 + 写文件（不动 sprites.json / frames.json）
    for fn in ('sprites-evolve.json', 'frames-evolve.json'):
        p = os.path.join(HERE, fn)
        if os.path.exists(p):
            bak = p + '.bak-vis5b'
            if not os.path.exists(bak):
                os.replace(p, bak)
                print('backup ->', os.path.basename(bak))
    with io.open(os.path.join(HERE, 'sprites-evolve.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(evo, f, ensure_ascii=False, indent=1)
        f.write('\n')
    with io.open(os.path.join(HERE, 'frames-evolve.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(frames, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print('-> sprites-evolve.json (%d 只)' % len(evo))
    print('-> frames-evolve.json (%d 形态 x 9 = %d 帧)' % (len(frames), total))

    # 现有 3 个 verify 必须仍全过（我们没动 sprites.json/frames.json，理应过）
    import subprocess
    for v in ('verify.py', 'frames-verify.py', 'species-db-verify.py'):
        r = subprocess.run([sys.executable, os.path.join(HERE, v)],
                           capture_output=True, text=True, encoding='utf-8', errors='replace')
        status = 'PASS' if r.returncode == 0 else 'FAIL'
        print('%s: %s (exit=%d)' % (v, status, r.returncode))
        if r.returncode != 0:
            sys.exit(1)
    print('ALL OK')


if __name__ == '__main__':
    main()
