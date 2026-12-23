# LEADworker 完工报告 · 地图宠物缩小一半 + 精灵数据库（species-db.json / 个体身份 ID）

工作目录：`D:/Agent/pet-battle-game`
任务简报：`art/SPECIES-DB-BRIEF.md`
结论：**地图宠物 marker 64→32 已生效；`art/species-db.json` 成为物种单一真源（内联 `SPECIES_DB` 逐字段深相等）；新宠个体 ID 统一为 `PET-xxx-xxxxxx`；本地验收 175 项通过 / 0 失败，DB 校验脚本 14/14 通过。未 commit / 未 push。**

备份：`index.html.bak-db`（258,885 字节 / 3,753 行 = 改动前）→ 现 `index.html` 263,232 字节 / 3,798 行。

---

## 一、地图宠物缩小一半

| 项目 | 改动前 | 改动后 |
|---|---|---|
| `CONFIG.SPRITE_DISPLAY` | 64 | **32** |
| `PET_DISPLAY` | 64 | **32** |
| `PET_ANCHOR` | `[32, 60]` | **`[16, 30]`**（= `[w/2, h*30/32]`，底边基线不变） |
| CSS `.marker-pet` | `width:64px;height:64px` | **`32px`**（阴影 `0 3px 3px` → `0 2px 2px` 随尺寸收敛） |
| 附近列表卡片 `.pet-card img` | 32 | 32（不变） |
| 我的宠物 `.pet-row img` / 图鉴 `.dex-item img` / 对战 `.fighter img` | 64 | 64（不变） |
| 玩家定位点 `.marker-me` | 48 | 48（不变） |

显示尺寸断言仍是「∈ {32, 64, 96}」整数倍集合，地图 marker 现在要求全为 32。

---

## 二、物种数据库 `art/species-db.json`

- `schemaVersion: 1`、`updatedAt: "2026-12-23"`、`species[]` 5 条（`metal/wood/water/fire/earth` → `dexNo 1..5` → `code No.001..No.005`）
- 数值全部取自现有代码/素材（不新造）：
  - `baseStats` ← `ELEMENT_STATS`（脚本正则解析，非手抄）
  - `catchRate` ← `ELEMENT_STATS[el].chance`
  - `moves` ← `CONFIG.MOVES` 的 15 个招式 id，按物种取 3 个（脚本正则解析）
  - `palette` / `anchor` / `name` ← `art/sprites.json`
  - `framesSource` 的 `anchor` 与 `art/frames.json` 交叉校验一致
- 单条样例（`speciesId: metal`）：

```json
{
  "speciesId": "metal", "dexNo": 1, "code": "No.001", "name": "金甲兽",
  "element": "metal", "elementName": "金",
  "baseStats": { "hp": 48, "atk": 13, "def": 14, "spd": 8 },
  "catchRate": 0.55,
  "moves": ["m_metal_1", "m_metal_2", "m_metal_3"],
  "palette": { "1": "#1f2937", "2": "#94a3b8", "3": "#e2e8f0", "4": "#ffffff", "5": "#fbbf24" },
  "anchor": [16, 30],
  "spriteSource": "art/sprites.json", "framesSource": "art/frames.json"
}
```

### index.html 侧

- 在 `FRAMES_DATA` 之后内联 `const SPECIES_DB = {...}`（1,911 字节紧凑 JSON，运行时不 fetch），与 JSON **逐字段深相等**。
- `CONFIG.SPECIES` 改为从 `SPECIES_DB.species` 派生，新增 `dexNo` / `code` / `elementName` / `moves` / `anchor` 字段；名称、属性、种族值、捕捉率、招式、调色盘、锚点**不再在代码里手抄**。
- `SPRITE_DATA` / `FRAMES_DATA` 保留（帧位图与向后兼容），`grid` 仍从 `SPRITE_DATA` 取；`ELEMENT_STATS` 保留（DB 是它的一致性快照，供脚本解析）。
- 新增 `SPECIES_BY_DEXNO` 与 `dexCode(sid)`，供列表/图鉴/遭遇面板统一取编号。

### 以后加新宠（不改代码结构）

1. 在 `art/species-db.json` 的 `species[]` 追加一条（`dexNo` 递增、`code` 跟着 `No.00N`、填 `baseStats`/`catchRate`/`moves`/`palette`/`anchor`）；
2. 在 `art/sprites.json` + `art/frames.json` 加同名 `id` 的素材；
3. 跑 `python art/_ref/apply_species_db.py`（重新生成 JSON + 重内联 `SPECIES_DB`）；
4. 跑 `python art/species-db-verify.py` 校验。
> `ELEMENT_STATS` 里的数值需与新物种同步（它仍是页面运行时读取的表）；`CONFIG.SPECIES` 本身无需改一行。

---

## 三、个体身份 ID

| 规则 | 实现 |
|---|---|
| 格式 | `PET-<3 位 dexNo>-<6 位大写 base36>`，例 `PET-001-K9F3QZ` / `PET-004-55KLZ2` |
| 生成 | `nextPetUid(sid)`：按 `SPECIES_BY_ID[sid].dexNo` 定前缀，随机 6 位；与 `state.pets` 内已有 uid 比对，**碰撞重试最多 64 次**，仍冲突则退化为时间戳尾部 |
| 不可变 | 只在 `newPet()` 创建时写一次；`loadState` / `saveState` / 出战切换 / 升级都不改 `uid` |
| 旧存档迁移 | 旧格式 uid（`p<时间戳><随机>`）**原样保留**，不强制改写；新旧格式在同一 `state.pets` 内共存 |
| 唯一索引 | 现存逻辑已按 `p.uid` 查找（`activePet()` / 出战按钮 / `data-uid`），新格式同样可用 |

UI 展示：
- 「我的宠物」每只新增一行 `No.001 · ID PET-001-K9F3QZ`（`.pid`，带 `data-petid`）
- 图鉴每格新增 `No.001` 编号（`.dno`，未抓也显示编号，名称仍是 `???`）
- 遭遇面板野生名称前缀 `No.xxx`

---

## 四、验收结果（真实执行）

### 1) 物种库校验脚本 `python art/species-db-verify.py` → **14 / 14 PASS**

```
[PASS] schemaVersion == 1 且 updatedAt 合法            {"schemaVersion": 1, "updatedAt": "2026-12-23"}
[PASS] 物种恰好 5 只                                   {"n": 5}
[PASS] speciesId 唯一                                  ["metal","wood","water","fire","earth"]
[PASS] dexNo 唯一且为 1..5 连续                        [1,2,3,4,5]
[PASS] code 唯一且与 dexNo 对齐                        ["No.001"..."No.005"]
[PASS] 每只 palette 恰好 5 色且都是合法 #RRGGBB        {"bad": []}
[PASS] baseStats 四项均为正整数                        {"bad": []}
[PASS] spd 在 5 只之间互异                             [8, 11, 10, 14, 5]
[PASS] 每只 3 个互异招式且都在招式表里（15 个招式 id） {"bad": [], "tableSize": 15}
[PASS] 与 art/sprites.json 的 id / name / palette / anchor 一致   {"diff": []}
[PASS] 与 art/frames.json 的物种集合一致               frames == db
[PASS] 与 art/frames.json 的 anchor 一致               {"diff": []}
[PASS] index.html 内联 SPECIES_DB 与 species-db.json 深相等       {"inlineSpecies": 5}
[PASS] 源码含 PET-<dexNo>-<base36> 个体 ID 规则
```

### 2) 主验收 `python art/_ref/verify_poc.py`（本地 8099，用完已关闭）→ **175 项通过 / 0 项失败**

- console：2 条 **warning**（测试自身 `getImageData` 提示）、**0 条 error**；`pageErrors` **0**
- 原有 166 项中 **3 条按新设计改写**（见下），其余 163 项未放宽，全部保持通过
- 新增 9 项断言（DB / ID / UI）

### 3) 断言变更逐条说明

| # | 断言 | 变更 | 理由 |
|---|---|---|---|
| 1 | `所有宠物精灵显示尺寸 ∈ {32,64,96}（卡片 32 / 地图 32 / 我的宠物 64 / 对战 64 / 图鉴 64）` | 地图 marker 判据 `== 64` → **`== 32`**；标题写明各位置 | 本轮需求：地图宠物缩小一半。集合 {32,64,96} 约束**未放宽**，`rows == 64` 仍强制 |
| 2 | `地图宠物 marker 32px（缩小一半）+ 底边居中锚点 [w/2, h*30/32] = [16,30]` | 原「64px + [32,60]」→ 新值，并补 `PET_DISPLAY == 32` / `PET_ANCHOR == [16,30]` 双断言 | 尺寸减半后锚点公式结果从 60 变 30；语义（脚底基线 = h×30/32）不变 |
| 3 | `marker 底边居中锚点定位准确（中心 x / 锚点 y 误差 ≤3px）` | 期望偏移 `h-60` → **`h-30`** | 同一公式，锚点 y 随高度变 |
| 4 | 受击断言前的注释 | 同步为 `[16,30]`、中心比锚点高 14px | 仅注释 |

新增的 9 项（全部 PASS）：

| # | 新增断言 | 实测值 |
|---|---|---|
| 1 | `SPECIES_DB` 内联与 `art/species-db.json` 深相等 | inline 5 / json 5，深相等 |
| 2 | 物种库 5 只 / dexNo 连续唯一 / code 与 dexNo 对齐 | `[1..5]` / `No.001..No.005` |
| 3 | `CONFIG.SPECIES` 由 `SPECIES_DB` 派生（9 字段逐字段一致） | metal：hp48 atk13 def14 spd8 / chance 0.55 / 3 招 / anchor [16,30] |
| 4 | DB 里 15 个招式 id 全部存在于页面招式表 | tableSize 15，bad `[]` |
| 5 | `newPet` 个体 ID 形如 `PET-\d{3}-[0-9A-Z]{6}` 且连抓 20 只互不重复 | 20/20 唯一，前缀全为 `PET-004`（fire=No.004） |
| 6 | 个体 ID 存档往返不变（saveState → loadState） | before == after |
| 7 | 旧存档旧格式 uid 保留迁移正常（新宠新格式共存） | `p1a2b3c4d5e` 保留 1 条 + 新格式 2 条 |
| 8 | 「我的宠物」面板显示 `No.xxx · ID PET-xxx-xxxxxx` | `No.003 · ID PET-003-000000` |
| 9 | 图鉴显示 `No.001~No.005` 编号 | 与 DB `code` 完全一致 |

> 说明：第 8 项里的 `PET-003-000000` 是**测试自身**把 `Math.random` 打成常量（为强制捕捉成功）后生成的确定性 uid，属测试副作用；真实运行随机源正常。20 连抓唯一性已单独验证。

### 4) 新截图

| 文件 | 内容 |
|---|---|
| `art/db-map-small.png` | 地图 32px 宠物 marker |
| `art/db-pets-id.png` | 我的宠物面板带 `No.` / `ID` |
| `art/db-dex-no.png` | 图鉴编号 `No.001~005` |

### 5) 新增脚本（均标准库，无外部依赖）

- `art/_ref/apply_species_db.py`：从 `ELEMENT_STATS` / `MOVES` / `sprites.json` / `frames.json` 生成 DB → 重内联 `SPECIES_DB` → 落地尺寸 / ID / UI 改动（幂等，可重复跑）
- `art/species-db-verify.py`：DB schema + 素材一致性 + 内联深相等校验（14 项）

---

## 五、改动文件清单

| 文件 | 类型 |
|---|---|
| `index.html` | 改（CSS `.marker-pet`、`.pid`/`.dno` 新增、`SPRITE_DISPLAY`、内联 `SPECIES_DB`、`CONFIG.SPECIES` 派生、`dexCode`/`nextPetUid`/`PET_ID_RE`、`newPet`、`renderPets`/`renderDex`/`renderEncounter`、`__mapPoc` 调试出口） |
| `index.html.bak-db` | 备份（被 `.gitignore` 忽略） |
| `art/species-db.json` | 新增（单一真源） |
| `art/species-db-verify.py` | 新增 |
| `art/_ref/apply_species_db.py` | 新增 |
| `art/_ref/verify_poc.py` | 改（3 条断言改写 + 9 条新增 + 3 张截图） |
| `art/_ref/poc-report.json` | 改（验收产物，175 项） |
| `art/db-map-small.png` / `db-pets-id.png` / `db-dex-no.png` | 新增截图 |
| `PROGRESS.md` | 追加一行记录 |

未改：`art/sprites.json`、`art/frames.json`、`art/pixel-art-skill.md`、其它 BRIEF/DONE、`art/SESSION-CONTEXT.md`。未删任何文件。

---

## 六、未完成项 / 已知限制

1. **`ELEMENT_STATS` 与 DB 双写**：DB 是快照，运行时仍读 `ELEMENT_STATS`（为兼容现有逻辑）。加新物种时需同时改 `ELEMENT_STATS`，脚本 `apply_species_db.py` 会以它为源重新生成 DB。彻底单一化（运行时只读 `SPECIES_DB`）留作下一步。
2. **`CONFIG.MOVES` 仍按物种 id 建表**：DB 的 `moves` 字段只做一致性校验，`makeMoveSet()` 仍取 `CONFIG.MOVES[sid]`。招式表迁移进 DB 未做（简报未要求）。
3. **旧 uid 不迁移**：按简报「旧 uid 保留（不强制改）」实现；如需统一格式，要另做一次性迁移脚本。
4. **旧档 uid 可能不符合新正则**：UI 仍能正常显示（`data-uid` 按原值），但若将来有「按新格式校验 uid」的逻辑，需要兼容分支。
5. **未真机验证**：本地 headless Chrome 已验证，未测 iOS Safari / 微信内置浏览器的 `.pid` / `.dno` 换行表现。
6. **未 commit / 未 push**（按简报要求）。
