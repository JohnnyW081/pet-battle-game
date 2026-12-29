# VIS11-BRIEF · UIworker（顶部 HUD 右对齐 + 按钮/文本框粗细统一）

> 日期：2026-12-30 ｜ 用户原话：**「顶部 UI 应该右边对齐；全国 音效 菜单 商店 对战 文本框太粗 改成一致粗细」**
> 规则：`AGENTS.md` + `PI-ROSTER.md` UIworker；备份 `index.html.bak-vis11-ui`；只动显示层；不改 CONFIG 玩法数值/公式/状态机；不 commit/push；失败熔断 3 次。

## ① 顶部 UI 右边对齐
- 现状：`.hud-top` 是 `display:flex; flex-wrap:wrap`，左边是 `.hud-title`（像素精灵）+ 一排 `.hud-pill`（区域/灵域/探索/徽章/金币），右边 `.hud-actions`（全国/音效/菜单/商店/对战，`margin-left:auto`）。
- 用户要「顶部 UI 应该右边对齐」：**把 全国/音效/菜单/商店/对战 这组按钮（`.hud-actions`）在顶栏里右对齐**（靠右贴边，现在是 `margin-left:auto` 应该已经靠右——请实测确认现在是不是右对齐了，若不是（比如被 wrap 换到第二行、或者没贴右），改成右对齐；用户可能看到的是 390×844 下换行/没贴边）。
- 同时如果左边的 pill 组导致换行，让顶栏在一行内尽量排好：窄屏下 `.hud-actions` 靠右不换行（可保留横向滚动），`.hud-top` 用 `justify-content` 等；截图证明右边这组按钮贴右边缘（测 `getBoundingClientRect().right` 接近 390-10）。
- 具体你判断怎么做最稳，写进 DONE 并截图对比。

## ② 全国/音效/菜单/商店/对战 按钮的「文本框太粗」→ 一致粗细
- 现状：`.btn` 是 `border:2px solid #05070f; box-shadow:inset 0 0 0 2px #4a5b80, inset 0 -3px 0 rgba(0,0,0,.45)`（粗）。
- 但 `button.btn` 和 `.hud-pill`（1px #1a2542）、底部 `.pet-card`（1px #1a2542）对比，顶栏的按钮明显更粗。
- 用户要求：这 5 个顶栏按钮（#btnNation/#btnSound/#btnMenu/#btnShop/#btnBattle）的框粗细**改成和其它文本方框一致**（1px #1a2542 + 去粗 inset 高光，或统一成同一档）。
- 注意：`.btn` 这个类被全页很多地方用（弹窗按钮、招式按钮等）——**只改顶栏** `.hud-actions .btn`（或 `.hud-top .btn`）的框，别把整个 `.btn` 的风格都改掉；若用户其实要全页 `.btn` 一致再说，先按顶栏范围做并截图。
- 改后量 computedStyle：`borderWidth`、`borderColor`、`boxShadow`，与 `.hud-pill`/`.pet-card` 一致。

## 回归
- `verify_poc.py` / `vis_ui_shots.py` / `verify_econ_shop.py` / `verify_battle_exit.py` / `verify_vis7_spawn.py` / `vis10_check`（`python -m http.server 8099 --bind 127.0.0.1`，用完关；日志只取汇总行）。若有断言受影响（如顶栏布局/边界），只允许等价改动、记录在 DONE。
- 写 `art/VIS11-UI-DONE.md` + 截图 `art/vis11-ui-*.png`，完工 `hc send t4k`。

## 禁止
- 不改 CONFIG 玩法数值、公式、状态机；不 commit/push。
