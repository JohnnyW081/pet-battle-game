# VIS9-BRIEF · LEADworker（进化形态接入：species-db evolution 字段 + 进化玩法 + UI 触发）

> 日期：2026-12-29 ｜ 用户拍板：**「做接入」**（把 VIS5-B 落盘的 10 只进化形态接到游戏里，真的能进化）
> 规则：`AGENTS.md` + `PI-ROSTER.md` LEADworker；**动手前先 `hc ls` 确认 t69 mapworker（VIS8 人物走路）已 done、没有别人在写 `index.html`**；备份 `index.html.bak-vis9-lead`、`art/species-db.json.bak-vis9`、`*.bak-vis9-*`；不 commit/push；失败熔断 3 次。

## 现状（已落盘，实测）
- `art/sprites-evolve.json`：10 只进化形态，id=`fire_lv2/fire_lv3/wood_lv2/...`，含 `level/evolvesFrom/evolveTo/palette/anchor/grid`（调色盘复用该系基础 5 色）。
- `art/frames-evolve.json`：90 帧（10 形态 × idle4/attack4/hit1）。
- `art/vis5b_write.py` 可重跑；`art/VIS5B-WRITE-REPORT.md` 写了接法。
- 现有三个校验不能倒：`art/verify.py`(5只)、`art/frames-verify.py`(5 id)、`art/species-db-verify.py`(1:1)。
- 现有 `art/species-db.json`：5 只（speciesId=metal/wood/water/fire/earth，dexNo 1~5）。
- `index.html` 里 `SPECIES_DB` 内联一份（与 species-db.json 深相等被 verify 断言）；`SPRITE_DATA`/`FRAMES_DATA` 内联 5 只基础。
- 精灵 URL 走 `spriteFrameURL(sid, state, idx, shiny)`，读 `FRAMES_DATA[sid]` + `SPRITE_DATA`。个体 `p.sid` 是物种 id；`state.pets` 里每只带 `level/exp/hp/...`。

## 任务
### A. 数据层：species-db 加进化字段 + 内联
1. `art/species-db.json`：给 5 只基础物种加 `evolution` 字段（按 `VIS5B-WRITE-REPORT.md` 的建议），例如：
   `"evolution": { "lv2": { "speciesId": "fire_lv2", "dexNo": 6 }, "lv3": { "speciesId": "fire_lv3", "dexNo": 7 } }`
   （dexNo 6~15 分配好，别重复）。**注意 species-db-verify.py 现在要求 1:1 与 sprites.json，你会加 10 只吗？**
   - 若把 10 只加进 species-db（15 只）→ 现有 `species-db-verify.py` 的「与 sprites.json 1:1」会倒。你要**二选一**并说明：
     - 路线 1：species-db 只留 5 只 + 每只挂 `evolution`（10 只进化形态的元数据结构写在 `sprites-evolve.json`），`species-db-verify.py` 加进化链检查（引用的 speciesId 必须在 sprites-evolve.json 存在、闭合）；
     - 路线 2：species-db 扩到 15 只，同时改 `species-db-verify.py`/`verify.py`/`frames-verify.py` 让它们兼容（**只许等价/加严，不许放宽**）。
   - 选哪条你定，DONE 里写清理由。
2. `index.html` 内联：`SPECIES_DB` 同步（与 json 深相等）；`SPRITE_DATA`/`FRAMES_DATA` 仍 5 只基础或扩展——`spriteFrameURL` 要能取到 `*_lv2/*_lv3` 的帧（把 `sprites-evolve.json`/`frames-evolve.json` 内联成 `SPRITE_DATA_EVOLVE`/`FRAMES_DATA_EVOLVE`，`spriteFrameURL` 查两张表）。
3. 新增 `art/evolve-verify.py`（姊妹脚本，现有 3 个 verify 不动）：进化链闭合、dexNo 6~15 唯一、evolve 数据可渲染、内联与 json 深相等。

### B. 玩法逻辑：怎么进化（按你判断的合理方案，写清理由）
1. **门槛**：建议 Lv 门槛 **Lv.16 → Lv2，Lv.32 → Lv3**（t66 建议示例，单点写进 `CONFIG`：`EVOLVE_LV2: 16, EVOLVE_LV3: 32`）。
2. **触发**：两种可选（你选并说明）：
   - ① 达到等级后**自动进化**（在加经验/升级的地方检测）；
   - ② 在「我的宠物」里出现「进化」按钮，玩家点确认（更有仪式感，像宝可梦；推荐）。
   - 进化后：`p.sid = evolution.lv2.speciesId`，等级/经验/HP/IV/性格保留；HP 按新物种重新计算（`statsFor`）；`saveState()`；toast/banner「进化了！」。
   - **进化应保留原个体 ID**（uid 不变，还是同一只宠物）——只在 `sid` 换；图鉴 owned 不减（它是同一只）。
3. 进化后的宠物在战斗/图鉴/队伍/地图/附近列表里要能正确显示进化形态的图（`spriteFrameURL` 用 `p.sid` 取 `*_lv2/*_lv3`）。
4. `dex` 图鉴是否显示进化形态（可作为图鉴里基础物种的「已进化」标记，或增加条目）——你定，写清。
5. 数值：`CONFIG` 新增 `EVOLVE_LV2/EVOLVE_LV3` 两个键；**不改**捕捉率/伤害/克制/稀有度/闪光等原有数值。`statsFor` 对 `*_lv2/*_lv3` 怎么算（用 species-db 的 baseStats 还是继承基础 ×系数）——写明。

### C. 验收
- 新增 `art/_ref/verify_vis9_evolve.py`：① 进化前 fired 是 fire 基础形态；② 手动/自动让等级到门槛 → 进化后 `sid=fire_lv2`、uid 不变、外观切到进化帧；③ 再升到 Lv32 → `fire_lv3`；④ 刷新后仍生效（localStorage）；⑤ 进化前后战斗/属性不崩；⑥ console/pageError 0。
- 回归全套：`verify_poc.py`、`verify_econ_shop.py`、`verify_battle_exit.py`、`verify_lowzoom.py`、`vis_ui_shots.py`、`art/evolve-verify.py`、`art/verify.py`、`art/frames-verify.py`、`art/species-db-verify.py`（`python -m http.server 8099 --bind 127.0.0.1`，用完关；日志只取汇总行）。
- 写 `art/VIS9-EVOLVE-DONE.md`：改了哪些文件/行、定下的门槛与触发方式、species-db 走的哪条路线、验收证据、风险。
- **先做方案 + 数据层（A），动手改玩法前若发现需要改 UI 结构较多，可以在 DONE 里写明需要 UIworker 配合的部分**；但 UI 能自己顺手做的（如「我的宠物」里加个进化按钮）就做了。

## 禁止
- 不改捕捉率/伤害/克制/稀有度/闪光/掉落等原有玩法数值；不改 `regionAt()`、定位/刷宠核心；不 commit/push。
