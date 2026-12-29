# -*- coding: utf-8 -*-
"""art/species-db.json 校验（标准库，零依赖）。

校验项：
  1  schemaVersion / updatedAt 合法
  2  恰好 5 只；speciesId / dexNo / code 唯一且连续（dexNo 1..N，code No.001..No.00N）
  3  palette 恰好 5 个合法 #RRGGBB
  4  baseStats 四项均为正整数；spd 在全部物种间互异
  5  moves 恰好 3 个且都存在于 index.html 的招式表（CONFIG.MOVES）
  6  与 art/sprites.json 的 id / name / palette / anchor 一致
  7  与 art/frames.json 的物种集合 / anchor 一致
  8  index.html 内联的 SPECIES_DB 与本 JSON 逐字段深相等

用法：python art/species-db-verify.py
退出码：0 = 全通过，1 = 有失败项
"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
DB_JSON = os.path.join(ROOT, 'species-db.json')
SPRITES = os.path.join(ROOT, 'sprites.json')
FRAMES = os.path.join(ROOT, 'frames.json')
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


db = load(DB_JSON)
sprites = load(SPRITES)
frames = load(FRAMES)
html = io.open(HTML, encoding='utf-8', newline='').read()

# 1) schema
check('schemaVersion == 1 且 updatedAt 合法',
      db.get('schemaVersion') == 1 and re.match(r'^\d{4}-\d{2}-\d{2}$', str(db.get('updatedAt', ''))),
      {'schemaVersion': db.get('schemaVersion'), 'updatedAt': db.get('updatedAt')})

species = db.get('species') or []
check('物种恰好 5 只', len(species) == 5, {'n': len(species)})

# 2) 唯一 + 连续
ids = [s.get('speciesId') for s in species]
nos = [s.get('dexNo') for s in species]
codes = [s.get('code') for s in species]
check('speciesId 唯一', len(set(ids)) == len(ids), ids)
check('dexNo 唯一且为 1..5 连续', sorted(nos) == list(range(1, len(species) + 1)), nos)
check('code 唯一且与 dexNo 对齐（No.001..）',
      len(set(codes)) == len(codes)
      and all(c == 'No.%03d' % n for c, n in zip(codes, nos)), codes)

# 3) 调色盘
PAL_RE = re.compile(r'^#[0-9a-fA-F]{6}$')
bad_pal = [s['speciesId'] for s in species
           if set((s.get('palette') or {}).keys()) != {'1', '2', '3', '4', '5'}
           or not all(PAL_RE.match(v) for v in (s.get('palette') or {}).values())]
check('每只 palette 恰好 5 色且都是合法 #RRGGBB', not bad_pal, {'bad': bad_pal})

# 4) 种族值
KEYS = ['hp', 'atk', 'def', 'spd']
bad_stats = []
for s in species:
    bs = s.get('baseStats') or {}
    if set(bs.keys()) != set(KEYS) or not all(isinstance(bs[k], int) and bs[k] > 0 for k in KEYS):
        bad_stats.append(s['speciesId'])
spds = [(s.get('baseStats') or {}).get('spd') for s in species]
check('baseStats 四项均为正整数', not bad_stats, {'bad': bad_stats})
check('spd 在 5 只之间互异', len(set(spds)) == len(spds) and None not in spds, spds)

# 5) 招式
moves_table = set(re.findall(r"id: '(m_[a-z]+_\d)'", html))
bad_moves = []
for s in species:
    mv = s.get('moves') or []
    if len(mv) != 3 or len(set(mv)) != 3 or not all(m in moves_table for m in mv):
        bad_moves.append({'id': s['speciesId'], 'moves': mv,
                          'missing': [m for m in mv if m not in moves_table]})
check('每只 3 个互异招式且都在招式表里（%d 个招式 id）' % len(moves_table),
      not bad_moves and len(moves_table) == 15, {'bad': bad_moves, 'tableSize': len(moves_table)})

# 6) 与 sprites.json 一致
sp_by_id = {s['id']: s for s in sprites}
diff = []
for s in species:
    sp = sp_by_id.get(s['speciesId'])
    if not sp:
        diff.append({'id': s['speciesId'], 'why': 'sprites.json 无此物种'})
        continue
    for field in ('name', 'palette', 'anchor'):
        if s.get(field) != sp.get(field):
            diff.append({'id': s['speciesId'], 'field': field,
                         'db': s.get(field), 'sprites': sp.get(field)})
check('与 art/sprites.json 的 id / name / palette / anchor 一致', not diff, {'diff': diff})

# 7) 与 frames.json 一致
fr_keys = set(frames.keys())
db_keys = set(ids)
anchor_diff = [s['speciesId'] for s in species
               if frames.get(s['speciesId'], {}).get('anchor') != s.get('anchor')]
check('与 art/frames.json 的物种集合一致', fr_keys == db_keys,
      {'frames': sorted(fr_keys), 'db': sorted(db_keys)})
check('与 art/frames.json 的 anchor 一致', not anchor_diff, {'diff': anchor_diff})

# 8) 内联深相等
m = re.search(r'  const SPECIES_DB = (\{.*?\});\n', html, re.S)
inline = None
if m:
    try:
        inline = json.loads(m.group(1))
    except Exception as exc:
        inline = {'__parse_error__': str(exc)}
check('index.html 内联 SPECIES_DB 与 species-db.json 深相等', inline == db,
      {'inlineBytes': len(m.group(1)) if m else 0,
       'inlineSpecies': len((inline or {}).get('species', [])) if isinstance(inline, dict) else None})

# 9) 个体 ID 规则（源码层）
check('源码含 PET-<dexNo>-<base36> 个体 ID 规则',
      'PET-' in html and '[0-9A-Z]{6}' in html and 'function nextPetUid' in html, None)

# 10) 进化链（VIS9 路线1）：每只基础物种挂 evolution{lv2,lv3}，引用 sprites-evolve.json 且闭合
EVO_JSON = os.path.join(ROOT, 'sprites-evolve.json')
evo = {e['id']: e for e in load(EVO_JSON)} if os.path.exists(EVO_JSON) else {}
evo_rows = []
bad_evo = []
for s in species:
    sid = s['speciesId']
    ev = s.get('evolution')
    if not isinstance(ev, dict) or set(ev.keys()) != {'lv2', 'lv3'}:
        bad_evo.append({'id': sid, 'why': 'evolution 缺 lv2/lv3'})
        continue
    for key, lv in (('lv2', 2), ('lv3', 3)):
        e = ev[key]
        eid = e.get('speciesId')
        want = '%s_lv%d' % (sid, lv)
        if eid != want:
            bad_evo.append({'id': sid, 'key': key, 'why': 'speciesId 应为 ' + want, 'got': eid})
        if eid not in evo:
            bad_evo.append({'id': sid, 'key': key, 'why': 'sprites-evolve.json 无此形态', 'speciesId': eid})
            continue
        src = evo[eid]
        if src.get('name') != e.get('name'):
            bad_evo.append({'id': sid, 'key': key, 'why': 'name 与 sprites-evolve.json 不一致'})
        if src.get('level') != lv or e.get('level') != lv:
            bad_evo.append({'id': sid, 'key': key, 'why': 'level 不一致'})
        if src.get('element') != s.get('element'):
            bad_evo.append({'id': sid, 'key': key, 'why': 'element 与基础物种不一致'})
        evo_rows.append(e)
check('每只基础物种都有 evolution{lv2,lv3}，且 speciesId/name/level/element 与 art/sprites-evolve.json 一致',
      not bad_evo and len(evo_rows) == 10, {'bad': bad_evo, 'evolveRows': len(evo_rows)})

# 11) 进化链闭合
chain_bad = []
for s in species:
    ev = s.get('evolution') or {}
    l2 = (ev.get('lv2') or {}).get('speciesId')
    l3 = (ev.get('lv3') or {}).get('speciesId')
    src2 = evo.get(l2) or {}
    src3 = evo.get(l3) or {}
    if src2.get('evolvesFrom') != s['speciesId']:
        chain_bad.append({'id': l2, 'why': 'lv2.evolvesFrom != 基础 speciesId'})
    if src2.get('evolveTo') != l3:
        chain_bad.append({'id': l2, 'why': 'lv2.evolveTo != lv3 speciesId'})
    if src3.get('evolvesFrom') != l2:
        chain_bad.append({'id': l3, 'why': 'lv3.evolvesFrom != lv2 speciesId'})
    if src3.get('evolveTo') is not None:
        chain_bad.append({'id': l3, 'why': 'lv3.evolveTo 应为 null'})
check('进化链闭合（基础→lv2→lv3，lv3 为链尾）', not chain_bad, {'bad': chain_bad})

# 12) 进化形态 dexNo 6..15 唯一连续
int_nos = [n for n in (e.get('dexNo') for e in evo_rows) if isinstance(n, int)]
check('进化形态 dexNo 唯一且为 6..15 连续（10 只）',
      sorted(int_nos) == list(range(6, 16)) and len(set(int_nos)) == 10, int_nos)

passed = sum(1 for _, ok, _ in results if ok)
failed = [n for n, ok, _ in results if not ok]
print('\n=== SPECIES DB VERIFY: %d/%d PASS ===' % (passed, len(results)))
if failed:
    print('FAILED:', failed)
sys.exit(0 if not failed else 1)
