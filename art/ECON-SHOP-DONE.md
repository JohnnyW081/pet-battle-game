# ECON-SHOP DONE · 经济闭环（移除补给站 / 击败掉金币+体力药水 / 补给商店 / 自然回血）

日期：2026-12-25　任务简报：`art/ECON-SHOP-BRIEF.md`
状态：**本地实现 + 全量验收 + 文档同步全部完成；未 commit、未 push**（等用户拍板上线）。

## 0. 交付指纹

| 项 | 值 |
|---|---|
| `index.html` | **5,033 行 / 588,288 字节**（改动前 4,814 行 / 580,768 字节） |
| sha256 | `fdf8ca7f0be1e031c6ca81d7e93a84c08cbb893f583e84f5857503b31f107560` |
| 备份 | `index.html.bak-econ-shop`（580,768 B）；验收脚本备份 `art/_ref/verify_poc.py.bak-econ`（142,416 B） |
| 新增验收 | `art/_ref/verify_econ_shop.py`（36 项）+ 报告 `art/_ref/econ-shop-report.json` |
| 日志 | `art/_ref/verify-econ-{shop,poc,battle_exit,lowzoom,hefei_style,allstyle,species-db-verify,verify,frames-verify}.log` |
| 截图 | `art/econ-shop.png`、`art/econ-hud-coins.png`、`art/econ-pets-potion.png`、`art/p1-shop-balls.png` |

## 1. 改动点（`index.html`）

### A. 补给站整体移除
- 删除 `refreshPoi()` 的补给站生成段、`STOP_NAMES`、`STOP_ART` / `ICON_STOP_CV` / `ICON_STOP`、`POI_PALETTES.stop`、`popupHtml()` 的 stop 分支、`claimStop()` / `stopCooldownLeft()`、`updateBonusHud()`、`#bonusPill` 与其 CSS、`catchChanceFor()` 的 `+STOP_CATCH_BONUS` 加成、`throwBall()` 里 `catchBonus` 的消耗、`[data-act="stop"]` 事件委派分支。
- 删除配置：`STOP_GRID_DEG` / `STOP_CHANCE` / `STOP_COOLDOWN_MS` / `STOP_CATCH_BONUS` / `STOP_BALL_REWARD` / `BALLS_INIT`。
- `state` 删掉 `stops` / `catchBonus` 两个字段；旧存档带这两个字段时**直接忽略不报错**（`loadState` 注释已注明）。
- 顺带清掉三处残留文案/注释：遭遇面板日志「先回补给站回复！」→「先用药水或走两步自然回血！」、POI 图标注释、第 16 节标题。

### B. 击败掉落
- 新增 `wildCoinReward(level, rarity)` / `rollPotionDrop()`；`finishBattle(true)` 里结算：
  - 野生战：金币 `round((8 + 敌等级×2) × 稀有度倍率)`；药水 35% 掉 1 瓶，连续 3 场未掉 → 第 4 场必掉（`state.potionPity`：掉后归 0、未掉递增）。
  - 道馆战：金币 `30 + 出战宠等级×2`，**不掉药水、不动 `potionPity`**。
  - 捕捉成功：不掉任何经济产出（代码路径无产出，验收有反证）。
- 结算文案：战斗日志 `获得 N 经验，N 金币`（掉药水再追加「掉落体力药水 ×1！」）；横幅 `胜利！ +EXP · +N 金币 · 药水+1`；toast 同步。
- 野生战对手改为「身边最近的野生宠」（物种 / 等级 / 稀有度 / 个体与地图一致，`cfg.rarity` 可覆盖），因此金币倍率跟真实稀有度走；没有野生宠时回退随机普通对手。

### C. 体力药水
- `state.potions` 持久化；新档 2 瓶，旧档缺字段补 1 瓶。
- 「我的宠物」每行新增「药水 N」按钮：满血 / 0 瓶 / 战斗中 / 遭遇结算中禁用；回复 `ceil(maxHp×0.5)` 封顶 maxHp，**HP=0 可救回**；用后 `potions--` + `saveState()` + 重渲染 + toast。
- 导出 `__mapPoc.usePotion(uid)`（另有 `petHp` / `potionBlocked` 逻辑内联）。

### D. 补给商店
- 顶栏新增「商店」按钮（`#btnShop`，6 个按钮 390px 实测不溢出/不重叠），弹窗 `#shopModal` 复用现有 `.modal/.sheet` 像素样式。
- 商品：体力药水 20 / 普通球 15 / 高级球 45 金币；显示当前金币 + 每件库存与价格；金币不足按钮 `disabled` 且 `buyItem()` 直接拒绝。
- 逻辑：`shopStock(kind)` / `buyItem(kind)` / `renderShop()` / `openShop()`，购买扣币 → 加库存 → `saveState()` → 刷新弹窗与 HUD → toast。

### E. 自然回血
- `regen = { walkM, lastAt }` + `regenTick()`：全队有宠未满血时，累计行走 ≥100m 或距上次 ≥90s → 全队 +1 HP（封顶），`saveState()`，宠物面板打开时重渲染，静默不 toast。
- 行走距离在 `applyPosition()` 里按 `haversine` 增量累计（0.5m~5km 之间才计，演示定位不计）；1s 心跳 `hudTick()` = `updateCoinHud()` + `regenTick()`。

### F. HP=0 语义
维持原规则（不能出战/开战/出手，可换活着的宠），恢复途径改为药水 / 自然回血。

## 2. `CONFIG` 新数值（单点可调）

| 键 | 值 | 含义 |
|---|---|---|
| `COIN_BASE` / `COIN_PER_LEVEL` | 8 / 2 | 野生战金币 = `round((8 + 敌等级×2) × 倍率)` |
| `COIN_RARITY_MULT` | `{common:1, rare:1.5, epic:2, legend:3}` | 稀有度倍率（键名沿用现有 `RARITY`） |
| `GYM_COIN_BASE` / `GYM_COIN_PER_LEVEL` | 30 / 2 | 道馆战金币 |
| `POTION_DROP_CHANCE` | 0.35 | 野生战掉药水概率 |
| `POTION_PITY` | 3 | 连续 3 场未掉 → 下一场必掉 |
| `POTION_HEAL_PCT` | 0.5 | 药水回复 maxHp 的 50%（向上取整） |
| `INITIAL_POTIONS` | 2 | 新档药水 |
| `INITIAL_BALLS` | `{normal:5, great:1}` | 新档球（替代 `BALLS_INIT`） |
| `SHOP` | 药水 20 / 普通球 15 / 高级球 45 | 商店价格 |
| `REGEN_DISTANCE_M` / `REGEN_INTERVAL_MS` / `REGEN_HP_PER_TICK` | 100 / 90000 / 1 | 自然回血 |

## 3. 验收（本地 8099，Playwright + 系统 Chrome headless，390×844 移动视口）

### 3.1 新增 `art/_ref/verify_econ_shop.py`：**36 / 36 PASS**

| # | 检查 | 实测 |
|---|---|---|
| E01 | 新档初始：金币 0 / 药水 2 / 普通球 5 / 高级球 1 / 保底 0 | ✅ |
| E02 | 地图 POI 只剩道馆（stop=0 / gym>0，z13 视野） | stop 0 / gym 17 |
| E03 | 无补给站 popup / 无领取按钮 / `claimStop`·`stopCooldownLeft` 已删 | ✅ |
| E04 | `CONFIG` 无 `STOP_*`、POI 调色板只剩 `gym` | ✅ |
| E05 | `state` 无 `stops` / `catchBonus` | ✅ |
| E06 | HUD 无补给冷却 pill、有金币 pill + 商店按钮 | ✅ |
| E07 | 捕捉率无补给 +15%（硬写 `catchBonus` 也不生效） | a=b |
| E08 | 老存档迁移：缺 potions→1 / 缺 coins→0 / 球 7·2 保留 / pity 0 / 旧字段忽略 | ✅ |
| E09 | `CONFIG` 数值单点全部符合简报 | ✅ |
| E10 | 野生(普通/Lv5) 金币 = `round((8+10)×1)=18` + 横幅/toast 文案 | +18 |
| E11 | 传说×3：Lv3 → 42 | +42 |
| E12 | 史诗×2：Lv3 → 28 | +28 |
| E13 | 稀有×1.5：Lv4 → 24 | +24 |
| E14 | 金币持久化 + HUD 同步（state / localStorage / `#coinCount`） | 一致 |
| E15 | 掉药水分支（rand 0.01 < 0.35）：+1 瓶 + 文案 | ✅ |
| E16 | 未掉药水：`potionPity` 1→2→3 递增 | ✅ |
| E17 | 保底：连续 3 场未掉，第 4 场 rand=0.9 也必掉、pity 归 0 | ✅ |
| E18 | `potionPity` 持久化 | ✅ |
| E19 | 道馆胜利：金币 `30+等级×2`、不掉药水、不动 pity | Lv11 → +52 |
| E20 | 捕捉成功不掉金币/药水（宠物 +1、encounter 关闭） | ✅ |
| E21 | 药水回复 `ceil(maxHp×0.5)` 且封顶、扣 1 瓶并持久化 | ✅ |
| E22 | HP=0 用药水救回（≥1 HP） | ✅ |
| E23 | 满血拒绝（why=full，不扣库存） | ✅ |
| E24 | 0 瓶拒绝（why=no-potion） | ✅ |
| E25 | 战斗中拒绝（why=busy，不扣瓶不回血） | ✅ |
| E26 | 商店弹窗 390×844 不溢出、3 件商品按钮可点 | sheet 366×333、docScrollW 390 |
| E27 | 买药水 20 / 普通球 15 / 高级球 45：扣币加库存并持久化 | 100 → 20 |
| E28 | 金币不足：按钮全禁用 + 点击被拒 | ✅ |
| E29 | 顶栏 6 按钮（含商店）+ 金币 pill 不溢出/不重叠 | 6 个、docScrollW 390 |
| E30 | 我的宠物面板每行「药水」按钮且不溢出 | 2 行 2 按钮 |
| E31 | 无触发条件（0m / 0s）不回血 | healed 0 |
| E32 | 行走 100m 触发：全队 +1（HP=0 也回到 1）并落盘 | ✅ |
| E33 | 时间触发：距上次 ≥90s 全队 +1 | ✅ |
| E34 | 回血封顶 maxHp、满血时不动 | ✅ |
| E35/E36 | 全程 console error 0 / pageError 0 | 0 / 0 |

截图证据：`art/econ-shop.png`（商店 + 顶栏 390×844）、`art/econ-hud-coins.png`（金币 pill 裁剪）、`art/econ-pets-potion.png`（我的宠物药水按钮）。

### 3.2 全量回归（全部 exit 0）

| 套件 | 结果 |
|---|---|
| `verify_poc.py` | **174 / 174**（改写后，原 173） |
| `verify_econ_shop.py` | **36 / 36**（新增） |
| `verify_battle_exit.py` | 12 / 12 |
| `verify_lowzoom.py` | 38 / 38 |
| `verify_hefei_style.py` | 15 / 15 |
| `verify_allstyle.py` | 14 / 14 |
| `art/species-db-verify.py` | 14 / 14 |
| `art/verify.py` / `art/frames-verify.py` | 全部校验通过 |

验收重跑产生的 tracked 截图/报告已用 `git checkout -- <file>` 还原（26 个文件），本轮新增文件保留。

## 4. `verify_poc.py` 断言改写清单（旧 → 新，未删覆盖）

| 旧断言 | 新断言 |
|---|---|
| 文件头「道馆补给站」 | 道馆（补给站已移除） |
| POI 图标 4 条按 `('stop','gym')` 校验 | 改为只校验 `gym`（4 条保留）；**新增**「补给站图标资产已移除（`POI_ICON.stop` 不存在）」 |
| 「POI 图标 32×32 + marker 锚点」（marker 可能为 None 而误判） | 图标尺寸/锚点仍校验；marker 断言移到「道馆已生成」处并**新增**「道馆 marker 用 32×32 图标 + 锚点」 |
| `道馆/补给站已生成` | `道馆已生成、补给站为 0`（z13 城域视野取数后复位 z17，避免污染后续覆盖层断言） |
| `道馆/补给站可点出名称+类型` | `道馆可点出名称+类型、无补给站领取按钮` |
| `补给站「领取补给」→ +15% 小标 + localStorage` | `补给站已移除：POI 只剩道馆 / 无领取按钮 / 无冷却小标 / API 与 STOP_* 删除` |
| `领取后 popup 变冷却剩余、按钮消失` | `捕捉率不再含补给 +15%（旧存档 catchBonus 也不生效）` |
| `冷却期内重复领取被拒` | `新存档不再写 stops / catchBonus；金币 HUD pill 就位` |
| `加成提升实际成功率` + `加成用掉后 HUD 转冷却` | `捕获率严格等于 catchChanceFor（无偏移）` + `随机数落在 chance+0.05 时确实失败（反证无隐藏加成）` |
| `P1-1 补给站领球（+2 普通球…）` | `补给站已删：球改从补给商店买（扣 15 金币 +1 普通球并持久化）`；截图 `art/p1-stop-balls.png` → `art/p1-shop-balls.png` |
| `P1-1 补给 +15% 计入面板捕获率且投球后消耗` | `P1-1 面板捕获率严格等于 catchChanceFor` |
| `P1-6 HP=0 禁止开战（…先去补给站回复）` | 文案改「先用药水或走两步自然回血」 |
| `P1-6 补给站领取后全体宠物 HP 回满` | `P1-6 体力药水：只回目标宠 ceil(maxHp×50%)、HP=0 救回、扣 1 瓶并持久化` |
| `P1-6 旧存档迁移：缺 hp 补满血…` | 追加断言「补给站字段被忽略（potions→1 / coins→0）」 |
| `城内：…POI 重新生成` | `城内：…POI 只有道馆（补给站 0）` |
| P1-1 fixture 里 `P.state.catchBonus = false` | 删除（字段已不存在） |

净变化：173 → 174 项（改写 14 处 + 新增 3 处，未删除任何覆盖方向）。

## 5. 文档同步

- `DESIGN.md`：POI 只写道馆；捕捉去掉补给加成与发球；HP 段改为药水/自然回血；**新增**经济闭环、补给商店、自然回血 3 条；`CONFIG` 清单补经济数值。
- `ROADMAP.md`：日常玩法改为「道馆 + 经济闭环」；玩法清单 4 条补给站相关改写；**新增**一条经济闭环 `[x]`。
- `GAMEPLAY-ANALYSIS.md`：捕捉/养成两行改写；短板 #3「无任务/金币/商店」改为「无任务/日常目标」（金币商店已闭环）；真机验收项补「补给商店」。
- `PROGRESS.md`：顶部更新行、本地代码快照（5,033 行 / 588,288 字节 / 新 sha256 / 新备份名）、最新验收、版本含；玩法段 3 条改写 + **新增** 3 条经济条目；记录表追加 2026-12-25 一行（历史行未改）。
- `PROJECT-MAP.md`：线上/本地快照、版本内容、验收演进 174、脚本表新增 `verify_econ_shop.py` + `econ-shop-report.json`、常用命令补一行。

## 6. 未测项 / 已知问题（如实记录）

1. **真机未测**：iOS Safari / 安卓真机的商店弹窗、药水按钮触控、长距离行走的自然回血。
2. **掉落长期分布未测**：只验证了概率分支（Math.random 固定值）与保底逻辑，未做千场统计（期望 35%）。
3. **旧存档极端情况**：仅覆盖「缺 potions/coins/potionPity + 残留 stops/catchBonus」，未覆盖存档损坏/超配额场景。
4. **发现一个既有问题（本轮未改，避免范围外改动）**：面板捕获率 `curCatchChance()` 会把稀有度 `catchMult` 算进去，而 `throwBall()` 判定时调用 `catchChanceFor(sp, hp, maxHp, ball.mult)` **没传 rarity**，所以稀有宠的实际成功率高于面板显示。属补给站时代之前就存在的口径不一致，建议下一轮单独修（改 `throwBall` 传 `e.wild.rarity` 并同步 verify_poc 断言）。
5. **POI 变稀疏**：补给站移除后 z17 单屏有时 0 个道馆（`GYM_GRID_DEG 0.02 × 45%`），验收改用 z13 城域视野；若用户觉得地图太空，可后续调 `GYM_CHANCE`/`GYM_GRID_DEG`（本轮未擅自改设计）。
6. 未 commit / 未 push（按简报要求）；线上仍是 `1a134eb` 版本。
