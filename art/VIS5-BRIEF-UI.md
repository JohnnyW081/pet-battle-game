# VIS5-BRIEF · UIworker（UI 顶部对齐到最顶 + 底部文字小一号）

> 日期：2026-12-29 ｜ 用户试玩反馈（原话）：
> 「UI 顶部文字没有对齐 没有在页面最顶部；底部文字小一号」
> 规则：`AGENTS.md` + `PI-ROSTER.md` UIworker；备份 `index.html.bak-vis5-ui` 后改；只动显示层；不改 CONFIG 玩法数值/公式/状态机；不 commit/push；失败熔断 3 次。

## 任务 A：顶部 HUD 顶到页面最顶部 + 文字对齐
- 现状（实测）：`.hud-top { position:absolute; top:0; padding:8px 10px; padding-top:calc(8px + env(safe-area-inset-top)); }` —— 有 8px 上内边距，用户觉得「没在页面最顶部」；且内部 `.hud-title` / `.hud-pill` / `.hud-actions` 高度不同、文字基线没对齐。
- 要求：
  1. `.hud-top` 贴顶：`padding-top` 减小（如 `2px + env(safe-area-inset-top)` 或 `0` + 小内边距），让顶栏真正从页面最上沿开始；不要被安全区/刘海挡住内容。
  2. 顶栏内所有元素**垂直居中对齐**：`.hud-top` 用 `align-items:center`，字号/行高统一（12px / line-height 1），`.hud-title`、`.hud-pill`、`.hud-actions .btn` 的上下内边距一致，肉眼看上去文字在同一水平线上。
  3. 390×844 下不换行不溢出（`.hud-actions` 现有横向滚动机制保留）。
- 自检：截图标注顶栏顶边 y 坐标与各元素中心线；确认 `.hud-top` top=0 / 文字基线一致。

## 任务 B：底部文字小一号
- `#nearbyList` / `.hud-bottom` 区块的文字统一**缩小一档**：当前 12px → **10px**（`.bottom-head h3`、`.bottom-head span`、`.pet-card .name`、`.pet-card .dist` 等底部抽屉内的文字）。数字/英文同步跟着（已有 `.num` 规则则调整一致），不出现 11px 半档。
- 范围仅限底部抽屉 `.hud-bottom` 内；顶栏、弹窗、战斗面板不动。

## 回归
- `verify_poc.py` / `vis_ui_shots.py`（390×844 断言）/ `verify_econ_shop.py` / `verify_battle_exit.py` 通过（`python -m http.server 8099 --bind 127.0.0.1`，用完关）。
- 写 `art/VIS5-UI-DONE.md` + 截图 `art/vis5-ui-*.png`，完工 `hc send t4k`。

## 禁止
- 不改 CONFIG 玩法数值、公式、状态机；不 commit/push。
