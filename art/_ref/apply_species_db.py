# -*- coding: utf-8 -*-
"""生成 art/species-db.json 并把 SPECIES_DB 内联进 index.html（单一真源）。
同时落地：地图宠物 marker 64→32、个体身份 ID（PET-xxx-xxxxxx）、UI 显示 No./ID。

只改 index.html 的以下位置，其它一概不动：
  1) CSS .marker-pet 64→32
  2) CONFIG.SPRITE_DISPLAY 64→32
  3) FRAMES_DATA 之后插入 SPECIES_DB
  4) CONFIG.SPECIES 派生块改为从 SPECIES_DB 派生
  5) newPet 的 uid 改为 PET-<dexNo>-<base36>
  6) renderPets / renderDex / renderEncounter 显示 No. 与 ID
用法：python art/_ref/apply_species_db.py
"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HTML = os.path.join(ROOT, 'index.html')
DB_JSON = os.path.join(ROOT, 'art', 'species-db.json')
SPRITES = os.path.join(ROOT, 'art', 'sprites.json')
FRAMES = os.path.join(ROOT, 'art', 'frames.json')

report = []


def note(msg):
    report.append(msg)
    print(msg)


def fail(msg):
    print('FAIL: ' + msg)
    sys.exit(1)


src = io.open(HTML, encoding='utf-8', newline='').read()
sprites = json.load(io.open(SPRITES, encoding='utf-8'))
frames = json.load(io.open(FRAMES, encoding='utf-8'))

# ---------- 1. 从 index.html 解析 ELEMENT_STATS 与 MOVES ----------
m = re.search(r'const ELEMENT_STATS = \{(.*?)\n  \};', src, re.S)
if not m:
    fail('找不到 ELEMENT_STATS 块')
estat = {}
for line in m.group(1).splitlines():
    mm = re.match(r'\s*(\w+):\s*\{ stats: \{ hp: (\d+),\s*atk: (\d+),\s*def: (\d+),\s*spd: (\d+)\s*\}, chance: ([\d.]+)\s*\}', line)
    if mm:
        estat[mm.group(1)] = {
            'stats': {'hp': int(mm.group(2)), 'atk': int(mm.group(3)),
                      'def': int(mm.group(4)), 'spd': int(mm.group(5))},
            'chance': float(mm.group(6)),
        }
if len(estat) != 5:
    fail('ELEMENT_STATS 解析出 %d 条（应为 5）：%s' % (len(estat), list(estat)))

move_ids = {}
for mm in re.finditer(r"id: '(m_([a-z]+)_\d)'", src):
    move_ids.setdefault(mm.group(2), []).append(mm.group(1))
for el in move_ids:
    move_ids[el] = sorted(set(move_ids[el]))
if len(move_ids) != 5 or any(len(v) != 3 for v in move_ids.values()):
    fail('MOVES 解析异常：%s' % {k: len(v) for k, v in move_ids.items()})
note('[1/6] 解析 ELEMENT_STATS 5 条 / MOVES 5×3 = %d 个招式 id' % sum(len(v) for v in move_ids.values()))

# ---------- 2. 生成 species-db.json ----------
ORDER = ['metal', 'wood', 'water', 'fire', 'earth']
by_id = {s['id']: s for s in sprites}
missing = [e for e in ORDER if e not in by_id]
if missing:
    fail('sprites.json 缺物种：%s' % missing)

species_list = []
for i, el in enumerate(ORDER, start=1):
    sp = by_id[el]
    fr = frames.get(el, {})
    if fr.get('anchor') != sp.get('anchor'):
        fail('%s 的 sprites.anchor %s 与 frames.anchor %s 不一致'
             % (el, sp.get('anchor'), fr.get('anchor')))
    species_list.append({
        'speciesId': el,
        'dexNo': i,
        'code': 'No.%03d' % i,
        'name': sp['name'],
        'element': el,
        'elementName': sp['element'],
        'baseStats': estat[el]['stats'],
        'catchRate': estat[el]['chance'],
        'moves': move_ids[el],
        'palette': sp['palette'],
        'anchor': sp['anchor'],
        'spriteSource': 'art/sprites.json',
        'framesSource': 'art/frames.json',
    })

db = {'schemaVersion': 1, 'updatedAt': '2026-12-23', 'species': species_list}
io.open(DB_JSON, 'w', encoding='utf-8', newline='\n').write(
    json.dumps(db, ensure_ascii=False, indent=2) + '\n')
note('[2/6] 写出 art/species-db.json（%d 只 / %d 字节）'
     % (len(species_list), os.path.getsize(DB_JSON)))

db_js = json.dumps(db, ensure_ascii=False, separators=(',', ':'))

# ---------- 3. CSS .marker-pet 64→32 ----------
old_css = (u'  .marker-pet { width:64px; height:64px; background:none; border:none;\n'
           u'                image-rendering:pixelated; filter:drop-shadow(0 3px 3px rgba(0,0,0,.7)); }')
new_css = (u'  /* 地图宠物 64→32（缩小一半）；附近列表卡片 32、图鉴/面板/对战仍 64 */\n'
           u'  .marker-pet { width:32px; height:32px; background:none; border:none;\n'
           u'                image-rendering:pixelated; filter:drop-shadow(0 2px 2px rgba(0,0,0,.7)); }')
if old_css in src:
    src = src.replace(old_css, new_css, 1)
    note('[3/6] CSS .marker-pet 64px → 32px')
elif new_css in src:
    note('[3/6] CSS .marker-pet 已是 32px（跳过）')
else:
    fail('找不到 .marker-pet CSS 块')

# ---------- 4. SPRITE_DISPLAY 64→32 ----------
old_disp = u'    SPRITE_DISPLAY: 64,       // 宠物显示尺寸：只允许整数倍 32 / 64 / 96'
new_disp = u'    SPRITE_DISPLAY: 32,       // 地图宠物显示尺寸（64→32 缩小一半）；只允许整数倍 32 / 64 / 96'
if old_disp in src:
    src = src.replace(old_disp, new_disp, 1)
    note('[4/6] CONFIG.SPRITE_DISPLAY 64 → 32')
elif new_disp in src:
    note('[4/6] SPRITE_DISPLAY 已是 32（跳过）')
else:
    fail('找不到 SPRITE_DISPLAY 配置行')

# ---------- 5. 插入 SPECIES_DB ----------
marker_js = u'  /* 精灵数据库（单一真源 = art/species-db.json，构建时内嵌，运行时不 fetch）\n' \
            u'     schemaVersion 1；字段与将来的后端 SQLite/云数据库一一对应，搬过去不用改结构。\n' \
            u'     新增物种：往 species-db.json 追加一条 + sprites/frames 素材即可，代码无需改。 */\n' \
            u'  const SPECIES_DB = ' + db_js + u';\n'
anchor_js = u'  const SPECIES_DB = '
if anchor_js in src:
    src = re.sub(r"  /\* 精灵数据库.*?\*/\n  const SPECIES_DB = .*?;\n", marker_js, src, count=1, flags=re.S)
    note('[5/6] SPECIES_DB 已存在 → 重写为最新 JSON')
else:
    m2 = re.search(r'(  const FRAMES_DATA = .*\n)', src)
    if not m2:
        fail('找不到 FRAMES_DATA 定义行')
    src = src[:m2.end()] + u'\n' + marker_js + src[m2.end():]
    note('[5/6] 在 FRAMES_DATA 之后插入 SPECIES_DB（%d 字节 JSON）' % len(db_js))

# ---------- 6. CONFIG.SPECIES 改为从 SPECIES_DB 派生 ----------
old_species = u'''  CONFIG.SPECIES = SPRITE_DATA.map(s => {
    const el = s.id;                        // sprites.json 的 id 就是五行 id
    const es = ELEMENT_STATS[el] || ELEMENT_STATS.earth;
    return {
      id: el,
      name: s.name,
      type: el,
      base: true,
      chance: es.chance,
      stats: es.stats,
      grid: s.grid,
      palette: s.palette
    };
  });
  const SPECIES_BY_ID = {};
  CONFIG.SPECIES.forEach(s => { SPECIES_BY_ID[s.id] = s; });
  const BASE_SPECIES = CONFIG.SPECIES.slice();'''
new_species = u'''  /* 物种数据一律由 SPECIES_DB 派生（名称/属性/种族值/捕捉率/招式/调色盘/锚点不再手抄） */
  const SPRITE_GRID_BY_ID = {};
  SPRITE_DATA.forEach(s => { SPRITE_GRID_BY_ID[s.id] = s.grid; });
  CONFIG.SPECIES = SPECIES_DB.species.map(sp => {
    return {
      id: sp.speciesId,
      dexNo: sp.dexNo,
      code: sp.code,
      name: sp.name,
      type: sp.speciesId,                   // 五行 id 与 speciesId 一致
      elementName: sp.elementName,
      base: true,
      chance: sp.catchRate,
      stats: sp.baseStats,
      grid: SPRITE_GRID_BY_ID[sp.speciesId],
      palette: sp.palette,
      moves: sp.moves.slice(),
      anchor: sp.anchor
    };
  });
  const SPECIES_BY_ID = {};
  CONFIG.SPECIES.forEach(s => { SPECIES_BY_ID[s.id] = s; });
  const BASE_SPECIES = CONFIG.SPECIES.slice();
  const SPECIES_BY_DEXNO = {};
  CONFIG.SPECIES.forEach(s => { SPECIES_BY_DEXNO[s.dexNo] = s; });
  /* 图鉴编号（No.001）——宠物列表 / 图鉴 / 遭遇面板统一用它 */
  function dexCode(sid) {
    const sp = SPECIES_BY_ID[sid];
    return (sp && sp.code) ? sp.code : 'No.---';
  }'''
if old_species in src:
    src = src.replace(old_species, new_species, 1)
    note('[6/6] CONFIG.SPECIES 改为从 SPECIES_DB 派生 + 新增 dexCode()')
elif new_species in src:
    note('[6/6] CONFIG.SPECIES 已是派生写法（跳过）')
else:
    fail('找不到 CONFIG.SPECIES 派生块')

# ---------- 7. 个体身份 ID ----------
old_newpet = u'''  function newPet(sid, level, opts) {'''
uid_helpers = u'''  /* ---------- 个体身份 ID（每只宠物唯一、不可变）----------
     规范：PET-<3 位 dexNo>-<6 位大写 base36>，例 PET-001-K9F3QZ
     旧存档里的旧 uid（p<时间戳>）原样保留，只对新宠使用新格式 */
  const PET_ID_RE = /^PET-\\d{3}-[0-9A-Z]{6}$/;
  function petIdRandom6() {
    let s = '';
    for (let i = 0; i < 6; i++) s += Math.floor(Math.random() * 36).toString(36);
    return s.toUpperCase();
  }
  function nextPetUid(sid) {
    const sp = SPECIES_BY_ID[sid] || BASE_SPECIES[0];
    const no = String((sp && sp.dexNo) || 1).padStart(3, '0');
    for (let i = 0; i < 64; i++) {              // 碰撞重试，保证 state.pets 内不重复
      const uid = 'PET-' + no + '-' + petIdRandom6();
      if (!state.pets.some(p => p.uid === uid)) return uid;
    }
    return 'PET-' + no + '-' + Date.now().toString(36).toUpperCase().slice(-6);
  }

  function newPet(sid, level, opts) {'''
old_uid = u"      uid: 'p' + Date.now().toString(36) + Math.random().toString(36).slice(2, 7),"
new_uid = u"      uid: nextPetUid(sid),"
if old_newpet in src and old_uid in src:
    src = src.replace(old_newpet, uid_helpers, 1).replace(old_uid, new_uid, 1)
    note('[+] newPet uid 改为 PET-<dexNo>-<base36>（含碰撞重试）')
elif u'uid: nextPetUid(sid),' in src:
    note('[+] newPet uid 已是新格式（跳过）')
else:
    fail('找不到 newPet / uid 生成代码')

# ---------- 8. UI：我的宠物 显示 No. + ID ----------
old_row = u'''          <div class="pname">'''
new_row = u'''          <div class="pname">'''
old_pid_anchor = u'''          <div class="pstat">HP ${curHp}/${st.hp} · 攻 ${st.atk} · 防 ${st.def} · 速 ${st.spd}</div>'''
new_pid_anchor = u'''          <div class="pid" data-petid="${p.uid}">${sp.code || ''} · ID ${p.uid}</div>
          <div class="pstat">HP ${curHp}/${st.hp} · 攻 ${st.atk} · 防 ${st.def} · 速 ${st.spd}</div>'''
if old_pid_anchor in src:
    src = src.replace(old_pid_anchor, new_pid_anchor, 1)
    note('[+] 我的宠物面板显示 No.xxx · ID PET-...')
else:
    note('[+] 我的宠物面板 ID 行已存在（跳过）')

# ---------- 9. UI：图鉴显示 No. ----------
old_dex = u'''        <div class="dn">${owned ? sp.name : '???'}${owned ? typeTag(sp.type) : ''}</div>'''
new_dex = u'''        <div class="dno">${sp.code || ''}</div>
        <div class="dn">${owned ? sp.name : '???'}${owned ? typeTag(sp.type) : ''}</div>'''
if old_dex in src:
    src = src.replace(old_dex, new_dex, 1)
    note('[+] 图鉴显示图鉴编号 No.xxx')
else:
    note('[+] 图鉴编号已存在（跳过）')

# ---------- 10. UI：遭遇面板显示野生 No. ----------
old_enc = u'''    document.getElementById('encWildName').innerHTML = w.sp.name + typeTag(w.sp.type) +'''
new_enc = u'''    document.getElementById('encWildName').innerHTML = (w.sp.code ? w.sp.code + ' ' : '') +
      w.sp.name + typeTag(w.sp.type) +'''
if old_enc in src:
    src = src.replace(old_enc, new_enc, 1)
    note('[+] 遭遇面板显示野生图鉴编号')
else:
    note('[+] 遭遇面板编号已存在（跳过）')

# ---------- 11. CSS：.pid / .dno ----------
old_css2 = u'''  .pet-row .pstat { color:#9fb4d4; font-size:11px; }'''
new_css2 = u'''  .pet-row .pstat { color:#9fb4d4; font-size:11px; }
  .pet-row .pid { color:#7dd3fc; font-size:10px; letter-spacing:.3px; }
  .dex-item .dno { color:#7dd3fc; font-size:10px; margin-top:3px; }'''
if old_css2 in src:
    src = src.replace(old_css2, new_css2, 1)
    note('[+] 新增 CSS .pid / .dno')
else:
    note('[+] CSS .pid/.dno 已存在（跳过）')

io.open(HTML, 'w', encoding='utf-8', newline='').write(src)
note('写出 index.html：%d 字节 / %d 行' % (len(src.encode('utf-8')), src.count('\n') + 1))
