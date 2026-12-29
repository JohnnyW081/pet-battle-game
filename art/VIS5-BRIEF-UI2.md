# VIS5-BRIEF · UIworker（底部附近宠物卡片：只有「选中锁定的」才用粗框）

> 日期：2026-12-29 ｜ 用户原话：「底部那个粗文本框 应该是选择哪个就锁定哪个 才粗框」
> 规则：`AGENTS.md` + `PI-ROSTER.md` UIworker；备份 `index.html.bak-vis5-ui2` 后改；只动显示层；不改 CONFIG 玩法数值/公式/状态机；不 commit/push；失败熔断 3 次。

## 现状（实测）
- 底部抽屉 `#nearbyList` 里每个附近宠物是 `.pet-card`：
  - 基础样式（L108-113）：`border:2px solid #05070f; box-shadow:inset 0 0 0 1px #4a5b80;` → 所有卡片都有「粗框」观感。
  - 选中 `.pet-card.sel`（L115）：`background:#161d33; box-shadow:inset 0 0 0 1px #fbbf24;`
  - 稀有度/闪光（L373-376）：`.pet-card.shiny/.r-legend { border-color:#fbbf24; }` `.r-epic { border-color:#c084fc; }` `.r-rare { border-color:#6b7fa8; }` —— 也会让卡片显示有色粗边。
  - 点击卡片时 `renderNearbyList()` 里已 `classList.toggle('sel', c === el)`（L 附近）。

## 需求
**只有被选中/锁定的那张卡片才显示「粗框」（金色），其余卡片用细框/普通框。**

具体建议：
1. 未选中的 `.pet-card`：外框改细（如 `1px solid #1a2542` 或 `1px #4a5b80`），不要 `inset 0 0 0 1px` 这种加粗内描边；视觉上比选中态明显细一档。
2. 选中的 `.pet-card.sel`：保留粗框（金色）——比如 `border:2px solid #fbbf24` 或 `box-shadow: inset 0 0 0 2px #fbbf24`（选一个并保持一致），背景 `#161d33` 保留；可加 `outline` 或外发光让它更「锁定」。
3. 稀有度/闪光颜色区分（shiny/r-legend/r-epic/r-rare）如果与「粗框=选中」冲突：**别让它们也显示成粗框**——改到其它位置体现（如名字/标签文字颜色 或 细框颜色），别抢「粗框」这个选中语义。具体你把握，并在 DONE 里说明。
4. 如果「锁定」还应有交互语义：点卡片选中 → 该卡片 `.sel` + 只有它粗框；再点别的切换（现有 toggle 逻辑已有）。
5. 390×844 下不溢出，验证选中/未选中截图对比。

## 回归
- `verify_poc.py` / `vis_ui_shots.py` / `verify_econ_shop.py`（E29 已知 35/1 因按钮数 6→7，不归你）/ `verify_battle_exit.py`（`python -m http.server 8099 --bind 127.0.0.1`，用完关）。
- 写 `art/VIS5-UI2-DONE.md` + 截图 `art/vis5-ui2-*.png`，完工 `hc send t4k`。

## 禁止
- 不改 CONFIG 玩法数值、公式、状态机；不 commit/push。
