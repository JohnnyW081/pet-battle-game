# LEADworker 任务简报 · 经济闭环（击败掉金币+体力药水 / 补给商店 / 移除补给站 / 自然回血）

工作目录：`D:/Agent/pet-battle-game`
状态：用户已拍板「按推荐来」；**本轮只做本地实现 + 验收 + 文档，不 commit、不 push**。
当前基线：`index.html` 4,814 行 / 580,768 字节（sha256 `7ec4d9ac…e82436`），HEAD `1a134eb`，工作区干净，线上同版本。
遵守 `AGENTS.md`（只读必要片段、输出落大文件只看摘要、阶段成果落盘、回复精简、不改范围外文件、不删文件）。

## 0. 动手前
- 备份：`Copy-Item index.html index.html.bak-econ-shop`
- 先 grep 现有补给站相关代码/验收：`STOP_`、`STOP_ART`、`ICON_STOP`、`STOP_NAMES`、`state.stops`、`catchBonus`、`bonusPill`、`updateBonusHud`、`claimStop`/补给站 popup、`refreshPoi` 里补给站段、`verify_poc.py` 中补给站/catchBonus 断言

## 1. 需求（已确认，全按此实现）
### A. 移除地图所有补给站
- `refreshPoi` 不再生成 stop POI；POI 只剩道馆（`poiData` 中 kind='stop' 为 0，地图/附近列表/explorePill 不再出现补给站）。
- 清掉补给站 popup 与「领取补给」逻辑、5 分钟冷却、全队回满、+2 球、下次捕捉 +15%（`catchBonus`）及 HUD `#bonusPill` 冷却显示、捕捉率里的 `STOP_CATCH_BONUS` 加成。
- 清理 `CONFIG.STOP_*` 与 `state.stops` / `state.catchBonus`（旧存档带这两个字段时直接忽略，不报错）。

### B. 击败掉落（只有战斗胜利掉；捕捉成功不掉）
- **野生战胜利**：
  - 金币必掉：`round((CONFIG.COIN_BASE + 等级*CONFIG.COIN_PER_LEVEL) * 稀有度倍率)`，建议 `COIN_BASE 8` / `COIN_PER_LEVEL 2`；倍率 普通 1 / 稀有 1.5 / 史诗 2 / 传说 3（以代码现有 RARITY key 为准，先 grep 确认）。
  - 体力药水：概率 `CONFIG.POTION_DROP_CHANCE = 0.35`；保底 `CONFIG.POTION_PITY = 3`：连续 3 场野生胜利未掉药水，第 4 场必掉（`state.potionPity` 持久化，掉后清零、未掉递增）。
  - 结算横幅/toast 写明 `+N 金币`，掉药水时写 `+1 体力药水`。
- **道馆战胜利**：金币 `CONFIG.GYM_COIN_BASE 30 + 等级*2`（`GYM_COIN_PER_LEVEL 2`），**不掉药水**，且不影响 `potionPity`。
- `state.coins` 持久化，HUD 显示当前金币数（新 pill 或并入现有 HUD，390px 宽不溢出）。

### C. 体力药水
- `state.potions` 持久化。
- 新档初始：药水 2 瓶（`INITIAL_POTIONS 2`）、普通球 5、高级球 1（`INITIAL_BALLS {normal:5, great:1}`）。
- 老存档迁移：缺 `potions` → 补 1 瓶；缺 `coins` → 0；已有球库存保留；缺 `potionPity` → 0。
- 使用：在「我的宠物」面板每只宠行新增「药水」按钮（显示剩余瓶数；满血/0 瓶禁用）；回复 `ceil(maxHp * CONFIG.POTION_HEAL_PCT 0.5)` 不超过 maxHp；**HP=0 可用（救回 ≥1 HP）**；仅非战斗/非遭遇结算中可用，否则 toast 拒绝；用后 `potions--`、`saveState()`、重渲染面板 + toast。
- 暴露 `__mapPoc.usePotion(uid)` 方便验收；也可暴露购买/回血相关内部状态（`state.coins/potions` 已在 state）。

### D. 补给商店
- 顶栏新增「商店」按钮 `#btnShop`，打开 `#shopModal`（沿用现有 modal / 像素样式；任意时刻可开，不绑地图位置；390×844 下不溢出、无横向滚动、按钮可点）。
- 商品与价格（`CONFIG.SHOP` 单点可调）：体力药水 **20** 金币、普通球 **15** 金币、高级球 **45** 金币。
- 弹窗显示：当前金币、体力药水/普通球/高级球库存、每件价格与购买按钮；金币不足时按钮禁用且点击被拒；购买成功扣金币 + 加库存 + `saveState()` + 刷新弹窗/HUD + toast。
- 顶栏现有 5 个按钮加 1 个共 6 个，若 390px 挤不下：调小间距/字号或把「商店」放到合适位置，但必须实测不溢出、不遮挡、可点（截图为证）。

### E. 自然回血（防卡死兜底）
- 全队 HP < maxHp 的宠（含 HP=0），满足其一即 **全队 +1 HP**：累计行走距离 ≥ `CONFIG.REGEN_DISTANCE_M 100` 米，或距上次 ≥ `CONFIG.REGEN_INTERVAL_MS 90000` ms（`REGEN_HP_PER_TICK 1`）。
- 有实际回血时 `saveState()`，并刷新「我的宠物」列表/HUD（若已开）；不要刷屏 toast（可静默或极低频）。
- 仅在有宠物 HP 未满时生效；HP 到 max 封顶。

### F. HP=0 语义
- 维持现状：HP=0 不能出战/开战/道馆/出手，可换其他活着的宠；用体力药水或自然回血恢复。

## 2. 代码质量约束
- 数值全部进 `CONFIG` 单点；`state` 迁移向后兼容；不要破坏已有功能（全国缩放 LOD、战斗退场闭环、捕捉/招式/道馆/图鉴/竖屏顶满/存档）。
- 既有验收脚本里补给站/catchBonus 相关断言：**必须改写为新规则（验证补给站已不存在 + 新经济替代），不允许直接删覆盖或放宽其它判据**；改动逐条在 DONE 报告里写清（宏/旧值→新值）。

## 3. 验收
- 新增 `art/_ref/verify_econ_shop.py`（Playwright + 系统 Chrome headless `--no-proxy-server`，390×844 移动视口，本地 8099），目标 **≥25 项**，必须覆盖：
  1. 地图/`poiData` 无补给站；HUD 无补给冷却 pill；无人有 `catchBonus` 加成
  2. 野生胜利掉金币数值公式（含稀有度倍率可测 1 场/固定稀有度种子）、横幅+toast 文案、`state.coins` 持久化、HUD 金币更新
  3. 药水掉落：概率 0.35 分支（Math.random 控制）与三场未掉第 4 场必掉保底、`potionPity` 持久化
  4. 道馆胜利给金币、不掉药水、不改 potionPity
  5. 捕捉成功不掉金币/药水
  6. 药水使用：回复 50% maxHp（向上取整）、封顶、HP=0 救回、满血拒绝、0 瓶拒绝、扣库存并持久化
  7. 商店：买 3 种商品扣币加库存、金币不足禁用/拒绝、弹窗在 390×844 不溢出、持久化
  8. 自然回血：90s 时间触发、100m 距离触发、HP=0 能回到 >0、回满封顶（可在页面内临时缩短 CONFIG 周期/模拟定位验证，不改默认值）
  9. 新档初始值（药水 2 / 普通球 5 / 高级球 1）与老存档迁移（缺字段补 1 药/金币 0/球保留）
  10. console error 0、pageError 0
- 全量回归（本地先起 `python -m http.server 8099 --bind 127.0.0.1`，跑完关掉自己起的进程）：`verify_econ_shop.py`、`verify_poc.py`（更新后）、`verify_battle_exit.py`、`verify_lowzoom.py`、`verify_hefei_style.py`、`verify_allstyle.py`、`species-db-verify.py`、`art/verify.py`、`art/frames-verify.py` 全过。日志落盘 `art/_ref/verify-econ-*.log`（输出重定向，别整屏贴）。
- 新验收需要截图证明：商店弹窗 + 顶栏 390×844、金币/药水 HUD、我的宠物药水按钮；存到 `art/`（如 `art/econ-shop.png`、`art/econ-pets-potion.png`、`art/econ-hud-coins.png`）。
- 验收重新生成的 tracked 截图/报告如需还原：用 `git checkout -- <file>` 还原，保留本轮新增文件。

## 4. 文档同步（改完后一起更新，不改历史记录行）
- `DESIGN.md`：技术/玩法摘要改为：无补给站；击败掉金币+药水；补给商店（价格）；体力药水效果；自然回血；HP=0 规则；确认数字与代码一致。
- `ROADMAP.md`：补给站闭环相应条目改为新经济闭环；已知限制更新。
- `GAMEPLAY-ANALYSIS.md`：现状表/短板相应更新（例如「无金币商店」已不再成立）。
- `PROGRESS.md`：顶部快照（行数/字节/sha256/验收数）、已完成、待办（仍待用户拍板上线）、已知限制/记录表追加 2026-12-25 一行。
- `PROJECT-MAP.md`：快照、脚本表（新增 `verify_econ_shop.py` 与报告）、命令。
- 写 `art/ECON-SHOP-DONE.md`：改动点、`CONFIG` 新数值、验收逐项实测数据、回归结果、断言改写清单、备份名 `index.html.bak-econ-shop`、最终行数/字节/sha256、未测项。

## 5. 交付
- 简短总结；并尝试
  `C:/Users/Johnny/AppData/Local/Programs/herdr-core/hc.exe send t4k "ECON-SHOP DONE: 经济闭环完成，verify_econ_shop N/N，verify_poc N/N，全量回归通过，详见 art/ECON-SHOP-DONE.md（未 commit/push）"`
- **不 commit、不 push**；不删文件；不装依赖；脚本先写文件再执行；同一问题 3 次失败停下汇报（试了什么/卡在哪/2~3 条路线）。
