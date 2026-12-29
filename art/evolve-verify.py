# -*- coding: utf-8 -*-
"""art/sprites-evolve.json + art/frames-evolve.json + species-db 进化字段 校验（标准库，零依赖）。

VIS9 路线1：species-db.json 仍只放 5 只可捕捉基础物种（与 sprites.json 1:1），
10 只进化形态的元数据 + 图形在 sprites-evolve.json / frames-evolve.json，
species-db 里每只基础物种挂 evolution{lv2,lv3} 引用。

校验项：
  1  sprites-evolve.json 恰好 10 只，id = <基础speciesId>_lv2 / _lv3，覆盖 5 个基础元素
  2  进化链闭合（基础 → lv2 → lv3，lv3 链尾）+ 与 species-db.evolution 引用互相一致
  3  进化形态 dexNo 为 6..15 唯一连续，code 对齐 No.006..No.015
  4  sprites-evolve 每只：grid 32×32、字符全部在 palette 内、5 色全用、palette 合法 #RRGGBB、anchor=[16,30]
  5  frames-evolve：10 个 id 全覆盖，每只 idle4/attack4/hit1，帧形 32×32 且字符合法，anchor 一致
  6  index.html 内联 SPRITE_DATA_EVOLVE / FRAMES_DATA_EVOLVE / SPECIES_DB 与三份 JSON 深相等
  7  内联 SPRITE_DATA_EVOLVE 与基础 SPRITE_DATA 无 id 冲突
  8  index.html 含 EVOLVE_LV2 / EVOLVE_LV3 与 evolvePet 源码

用法：python art/evolve-verify.py
退出码：0 = 全通过，1 = 有失败项
"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
EVO_SPR = os.path.join(ROOT, 'sprites-evolve.json')
EVO_FRM = os.path.join(ROOT, 'frames-evolve.json')
DB_JSON = os.path.join(ROOT, 'species-db.json')
SPRITES = os.path.join(ROOT, 'sprites.json')
HTML = os.path.join(os.path.dirname(ROOT), 'index.html')

results = []


def check(name, ok, detail=None):
    results.append((name, bool(ok), detail))
    line = ('[PASS] ' if ok else '[FAIL] ') + name
    if detail is not None:
        line += '  -> ' + json.dumps(detail, ensure_ascii=False)
    try:
        print(line)
    except UnicodeEncodeError:
        print(line.encode('gbk', 'replace').decode('gbk'))


def load(p):
    return json.load(io.open(p, encoding='utf-8'))


def inline_json(html, name):
    """从 index.html 抽 const <name> = <json>; 并解析。"""
    m = re.search(r'const ' + name + r' = (\{|\[)', html)
    if not m:
        return None, None
    i = m.end() - 1
    op = html[i]
    close = {'{': '}', '[': ']'}[op]
    depth = 0
    for j in range(i, len(html)):
        if html[j] == op:
            depth += 1
        elif html[j] == close:
            depth -= 1
            if depth == 0:
                blob = html[i:j + 1]
                try:
                    return json.loads(blob), blob
                except Exception as exc:
                    return {'__parse_error__': str(exc)}, blob
    return {'__parse_error__': 'unbalanced'}, ''


db = load(DB_JSON)
spr = load(EVO_SPR)
frm = load(EVO_FRM)
base_spr = load(SPRITES)
html = io.open(HTML, encoding='utf-8', newline='').read()

# 1) 10 只 + id 规则
base_ids = [s['speciesId'] for s in db.get('species') or []]
want_ids = sorted(['%s_lv%d' % (b, lv) for b in base_ids for lv in (2, 3)])
got_ids = sorted([e.get('id') for e in spr])
check('sprites-evolve.json 恰好 10 只且 id = <基础>_lv2/_lv3（覆盖 5 基础）',
      len(spr) == 10 and got_ids == want_ids, {'got': got_ids, 'want': want_ids})
check('基础 species-db 仍恰好 5 只（路线1：不进 species-db）',
      len(base_ids) == 5 and len(set(base_ids)) == 5, base_ids)

# 2) 链闭合 + 与 species-db.evolution 一致
by_id = {e['id']: e for e in spr}
chain_bad = []
for s in db.get('species') or []:
    sid = s['speciesId']
    ev = s.get('evolution') or {}
    l2 = (ev.get('lv2') or {}).get('speciesId')
    l3 = (ev.get('lv3') or {}).get('speciesId')
    e2 = by_id.get(l2) or {}
    e3 = by_id.get(l3) or {}
    if e2.get('evolvesFrom') != sid:
        chain_bad.append({'id': l2, 'why': 'evolvesFrom != ' + sid})
    if e2.get('evolveTo') != l3:
        chain_bad.append({'id': l2, 'why': 'evolveTo != ' + str(l3)})
    if e3.get('evolvesFrom') != l2:
        chain_bad.append({'id': l3, 'why': 'evolvesFrom != ' + str(l2)})
    if e3.get('evolveTo') is not None:
        chain_bad.append({'id': l3, 'why': 'evolveTo 应为 null'})
    if (ev.get('lv2') or {}).get('name') != e2.get('name') or (ev.get('lv3') or {}).get('name') != e3.get('name'):
        chain_bad.append({'id': sid, 'why': 'evolution.name 与 sprites-evolve 不一致'})
    if (ev.get('lv2') or {}).get('level') != 2 or (ev.get('lv3') or {}).get('level') != 3:
        chain_bad.append({'id': sid, 'why': 'evolution.level 应为 2/3'})
check('进化链闭合（基础→lv2→lv3，lv3 链尾）且与 species-db.evolution 引用一致', not chain_bad, {'bad': chain_bad})

# 3) dexNo 6..15
nos = []
for s in db.get('species') or []:
    for key in ('lv2', 'lv3'):
        n = ((s.get('evolution') or {}).get(key) or {}).get('dexNo')
        if isinstance(n, int):
            nos.append(n)
check('进化形态 dexNo 唯一且为 6..15 连续', sorted(nos) == list(range(6, 16)) and len(set(nos)) == 10, nos)

# 4) grid 可渲染
PAL_RE = re.compile(r'^#[0-9a-fA-F]{6}$')
grid_bad = []
for e in spr:
    g = e.get('grid') or []
    pal = e.get('palette') or {}
    ok = (len(g) == 32 and all(isinstance(r, str) and len(r) == 32 for r in g)
          and set(pal.keys()) == {'1', '2', '3', '4', '5'}
          and all(PAL_RE.match(v) for v in pal.values()))
    chars = set(''.join(g)) if ok else set()
    used = set(chars) - {'.', ' '}
    if ok and not used <= set(pal.keys()):
        ok = False
    if ok and used != set(pal.keys()):
        ok = False
    if ok and e.get('anchor') != [16, 30]:
        ok = False
    if not ok:
        grid_bad.append({'id': e.get('id'), 'rows': len(g), 'used': sorted(used)})
check('sprites-evolve 每只 32×32、字符全在 palette 内、5 色全用、anchor=[16,30]', not grid_bad, {'bad': grid_bad})

# 5) frames-evolve
frm_bad = []
for eid in want_ids:
    f = frm.get(eid)
    if not f:
        frm_bad.append({'id': eid, 'why': '缺帧'})
        continue
    if set(f.keys()) - {'anchor', 'idle', 'attack', 'hit'}:
        frm_bad.append({'id': eid, 'why': '多余帧类别', 'keys': sorted(f.keys())})
    for st, n in (('idle', 4), ('attack', 4), ('hit', 1)):
        arr = f.get(st) or []
        if len(arr) != n:
            frm_bad.append({'id': eid, 'state': st, 'why': '帧数应为 %d' % n, 'got': len(arr)})
            continue
        for idx, g in enumerate(arr):
            if len(g) != 32 or any(not isinstance(r, str) or len(r) != 32 for r in g):
                frm_bad.append({'id': eid, 'state': st, 'idx': idx, 'why': '帧形不是 32×32'})
            elif not (set(''.join(g)) - {'.', ' '}) <= set((by_id[eid].get('palette') or {}).keys()):
                frm_bad.append({'id': eid, 'state': st, 'idx': idx, 'why': '帧字符越出 palette'})
    if f.get('anchor') != by_id[eid].get('anchor'):
        frm_bad.append({'id': eid, 'why': 'anchor 与 sprites-evolve 不一致'})
check('frames-evolve：10 只 × (idle4/attack4/hit1)，帧形 32×32 且字符合法，anchor 一致',
      not frm_bad and set(frm.keys()) == set(want_ids), {'bad': frm_bad[:6], 'keys': len(frm)})

# 6) 内联深相等
in_spr, blob_spr = inline_json(html, 'SPRITE_DATA_EVOLVE')
in_frm, blob_frm = inline_json(html, 'FRAMES_DATA_EVOLVE')
in_db, blob_db = inline_json(html, 'SPECIES_DB')
check('index.html 内联 SPRITE_DATA_EVOLVE 与 art/sprites-evolve.json 深相等',
      in_spr == spr, {'inlineBytes': len(blob_spr or '')})
check('index.html 内联 FRAMES_DATA_EVOLVE 与 art/frames-evolve.json 深相等',
      in_frm == frm, {'inlineBytes': len(blob_frm or '')})
check('index.html 内联 SPECIES_DB 与 art/species-db.json 深相等',
      in_db == db, {'inlineBytes': len(blob_db or '')})

# 7) 内联无 id 冲突
in_base, _ = inline_json(html, 'SPRITE_DATA')
base_inline_ids = set(e.get('id') for e in (in_base or [])) if isinstance(in_base, list) else set()
check('内联 SPRITE_DATA_EVOLVE 与基础 SPRITE_DATA 无 id 冲突',
      isinstance(in_spr, list) and not (set(got_ids) & base_inline_ids),
      {'base': sorted(base_inline_ids), 'overlap': sorted(set(got_ids) & base_inline_ids)})

# 8) 源码层：门槛常量 + evolvePet
check('index.html 含 EVOLVE_LV2 / EVOLVE_LV3 与 evolvePet 源码',
      'EVOLVE_LV2' in html and 'EVOLVE_LV3' in html and 'function evolvePet' in html, None)

passed = sum(1 for _, ok, _ in results if ok)
failed = [n for n, ok, _ in results if not ok]
print('\n=== EVOLVE VERIFY: %d/%d PASS ===' % (passed, len(results)))
if failed:
    print('FAILED:', failed)
sys.exit(0 if not failed else 1)
