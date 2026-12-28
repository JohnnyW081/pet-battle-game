# VIS2-BRIEF · LEADworker（宠物按稀有度+等级综合卖金币）

> 日期：2026-12-29 ｜ 用户要求：**宠物可以卖成金币，按稀有度和等级综合计算**。
> 规则：先读 `AGENTS.md` 与 `PI-ROSTER.md` 的 LEADworker 一节；**等 UIworker 的 `art/VIS2-UI-DONE.md` 出现后再改 `index.html`（串行，同一时间只有一个人写 index.html）**；等待期间只做只读设计与写简报内公式。
> 备份 `index.html.bak-vis2-sell` 后才动手；**不 commit/push**。

## 现状（实测 2026-12-29）
- 经济闭环已在 `index.html`：`state.coins`、`CONFIG.SHOP`（药水 20 / 普通球 15 / 高级球 45）、`CONFIG.COIN_BASE/COIN_PER_LEVEL`、`CONFIG.RARITY`（普通/稀有/史诗/传说 权重 70/20/8/2）。
- 「我的宠物」弹窗 `#petsModal` → `renderPets()`，每行 `.pet-row` 带 `.pact`（出战 / 药水按钮）。
- 宠物实例 `state.pets`，字段含 `uid/sid/level/rarity/shiny/iv/nature/hp/exp`；`state.active` 出战中。`saveState()` 落盘。

## 任务：卖宠
1. `CONFIG` 新增卖价表（单点可调），建议公式（可微调，写清理由）：
   - `SELL_BASE`（普通保底，如 10）
   - `SELL_LEVEL_COEF`（每级加成，如 3 × level）
   - `SELL_RARITY_MULT`：普通 1 / 稀有 1.5 / 史诗 2.5 / 传说 4
   - `SELL_SHINY_MULT`（闪光 ×1.5，可选）
   - 价格 = `round((SELL_BASE + SELL_LEVEL_COEF × level) × SELL_RARITY_MULT × (shiny ? SELL_SHINY_MULT : 1))`
   - **给用户确认时**列一张价目示例表（Lv1~5 × 4 稀有度 × 是否闪光）。
2. 界面：「我的宠物」每行 `.pact` 增加「卖出 +N 金币」按钮（次要按钮样式，与出战/药水区分；二次确认，避免误点）。
3. 逻辑：确认后从 `state.pets` 移除该宠（**永久移除：该个体 ID 不再占用，不可恢复、不可重新获得**——不新增也不留 `sold` 标记在宠物列表）。用户 2026-12-29 明示：「ID 卖掉了就永久移除了」。随后 `state.coins += 价`、`saveState()`、`renderPets()` 刷新、`toast('卖出获得 N 金币','ok')`。
4. 约束：
   - **出战中（`state.active === uid`）的宠物不可卖**：按钮禁用并给 title 说明，先换宠再卖。
   - 若 `state.pets` 卖空，`state.active` 清空；`activePet()` / 战斗开战逻辑必须容错（不崩、不报错）。
   - 已拥有图鉴 `owned` 记录**不删**（卖宠不影响图鉴已抓计数——或者你判断该减，写明并和用户确认）。
   - 不改捕捉率/伤害/克制/掉落公式（卖宠是新增经济出口，不改原有掉落/商店价格）。
5. 验收（写进 `art/VIS2-SELL-DONE.md`）：
   - 新增/扩展验收脚本（如 `art/_ref/verify_vis2_sell.py`）：卖一只 → 金币增加 == 公式值 → 宠物数 -1 → 刷新后仍生效（localStorage 持久化）；出战中按钮禁用；卖空后开战不崩。
   - 回归：`verify_poc.py` 174 + `verify_econ_shop.py` 36 + `verify_battle_exit.py` 12 通过（`python -m http.server 8099 --bind 127.0.0.1`，用完关）。
   - 截图 1~2 张（卖宠按钮 + 确认后金币变化）。

## 禁止
- 不改原有掉落/商店/捕捉/伤害数值；不改状态机核心。
- 等 UIworker 完工再动 `index.html`，不 commit/push，失败熔断 3 次。

## 完工回报
写 `art/VIS2-SELL-DONE.md` 后执行：
`C:/Users/Johnny/AppData/Local/Programs/herdr-core/hc.exe send t4k "VIS2-SELL DONE: ..."`
