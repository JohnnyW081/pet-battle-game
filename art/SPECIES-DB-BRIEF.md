# LEADworker 任务简报 · 地图宠物缩小一半 + 建立精灵数据库（物种/个体身份 ID）

工作目录：`D:/Agent/pet-battle-game`；本地改好并验证，**不 commit / 不 push**。
先守 `AGENTS.md`（上下文效率）；**动手前先备份**：`cp index.html index.html.bak-db`（另如需改 sprites/frames 先备份）。
先读（grep/定向读，别整份塞）：`art/pixel-art-skill.md`（v1.2.0）、`art/PIXEL-SPEC-DONE.md` 摘要、`index.html` 的 `CONFIG.SPECIES / ELEMENT_STATS / MOVES / SPRITE_DATA / FRAMES_DATA / newPet / renderPets / renderDex / addPetMarker / PET_DISPLAY / PET_ANCHOR`、`art/sprites.json`、`art/frames.json`。

## 需求（用户拍板，两件事）

### 1. 地图上的宠物太大 → 缩小一半
- 地图宠物 marker `PET_DISPLAY` 64 → **32**（`iconSize [32,32]`、`iconAnchor [16,30]` 保持底边基线 = 高×30/32；附近列表卡片 32 不变；对战/图鉴/面板 64 不变）
- 原子尺寸断言（marker 64 / iconAnchor [32,60]）按新值改写；显示尺寸 ∈ {32,64,96} 仍成立

### 2. 建立精灵数据库（以后每只宠物都需要身份 ID）
- **物种数据库** `art/species-db.json`（schemaVersion 1，单一真源；JSON 方便以后直接搬到后端 SQLite/云数据库，字段不变）：
  ```json
  {
    "schemaVersion": 1,
    "updatedAt": "2026-12-23",
    "species": [
      {
        "speciesId": "metal",          // 稳定主键，永不复用/改名
        "dexNo": 1,                    // 图鉴编号，稳定，新增宠物递增不复用
        "code": "No.001",
        "name": "金甲兽",
        "element": "metal", "elementName": "金",
        "baseStats": { "hp": 48, "atk": 13, "def": 14, "spd": 8 },
        "catchRate": 0.55,
        "moves": ["...", "...", "..."],    // 3 个招式 id，必须都存在于招式表
        "palette": { "1": "...", "2": "...", "3": "...", "4": "...", "5": "..." },
        "anchor": [16, 30],
        "spriteSource": "art/sprites.json",
        "framesSource": "art/frames.json"
      }
    ]
  }
  ```
  - 数值以当前代码/ sprites.json / frames.json 为准（metal/wood/water/fire/earth 5 只，dexNo 1~5，种族值取自现有 `ELEMENT_STATS`，捕捉率、招式 id 照现有 `CONFIG.MOVES`）
  - `index.html` 内联 `SPECIES_DB`（从该 json 写入，脚本/apply 方式，**逐字段深相等**）；`CONFIG.SPECIES`/名称/属性/种族值/捕捉率/招式名等由 DB 派生，不再多处手抄（保留必要兼容结构，避免大改其它逻辑）
  - 新增校验脚本 `art/species-db-verify.py`（标准库）：schema 合法、5 只、speciesId/dexNo/code 唯一且连续、调色盘 5 色合法 #RRGGBB、baseStats 为正数且 spd 5 只互异、moves 3 个都在招式表、与 sprites.json / frames.json 的 id / palette / anchor 一致；先写文件再执行，输出真实结果
- **每只宠物实例的身份 ID（个体 ID）**：
  - 规范：`uid` 形如 **`PET-<3位dexNo>-<6位大写base36>`**（例 `PET-001-K9F3QZ`）；`newPet()` 生成，**全局唯一**（碰撞重试；`state.pets` 内不重复），一经创建**不可变**，存档 round-trip 不变
  - 旧存档/旧宠迁移：旧 uid 保留（不强制改），但新宠全部用新格式；图鉴/宠物数据里能按 uid 唯一索引
  - UI 展示：「我的宠物」面板显示 `No.001 · ID PET-001-K9F3QZ`（每只）；图鉴显示 `No.001` 编号；遭遇面板显示野生 `No.xxx`（可选但推荐）
- 以后加新宠只需在 `species-db.json` 追加一条 + sprites/frames 素材，不改代码结构（把这条写进报告）

## 验收（必须真实执行）
- 起本地服务 `python -m http.server 8099 --bind 127.0.0.1`（用完关闭），重跑 `python art/_ref/verify_poc.py`（当前 166 项）：因 marker 尺寸/物种数据结构变化失效的断言按新设计改写并逐条说明；其余不许放宽
- 新增断言至少覆盖：
  1) `SPECIES_DB` 内联与 `art/species-db.json` 深相等；5 只齐全、dexNo/code 连续唯一
  2) DB 与 sprites/frames/moves 一致性（脚本 + 页面都验）
  3) 地图 marker 32px + 底边锚点（iconAnchor [16,30]）生效
  4) `newPet` 生成的个体 ID 符合 `PET-\d{3}-[0-9A-Z]{6}` 且连续抓 20 只互不重复
  5) 个体 ID 存档往返不变、旧宠 uid 保留迁移正常
  6) 「我的宠物」面板显示 `No.` 与 `ID`；图鉴显示编号
  7) console 0 error、pageErrors 0
- 新截图：`art/db-map-small.png`（地图 32px 宠物）、`art/db-pets-id.png`（我的宠物面板带 No./ID）、`art/db-dex-no.png`（图鉴编号）
- 脚本/报告同步更新到 `art/_ref/`，不加外部依赖

## 硬规则
- 只改 `index.html`（+备份）与 `art/` 下新增/产物（`species-db.json`、`species-db-verify.py`、截图、报告）；**不改** `art/sprites.json`、`art/frames.json`、`art/pixel-art-skill.md`、其它 BRIEF/DONE、`PROGRESS.md` 以外文档
- 不 commit / 不 push；不删文件；同错最多 3 次
- 完工：写 `art/SPECIES-DB-DONE.md`（DB schema + ID 规则 + verify 结果 + 断言变更逐条 + 未完成项），`PROGRESS.md` 记录表追加一行，并尝试
  `C:/Users/Johnny/AppData/Local/Programs/herdr-core/hc.exe send t4k "SPECIES DB DONE: 宠物缩小+精灵数据库已落盘，见 art/SPECIES-DB-DONE.md"`（发不出去跳过，以落盘为准）
