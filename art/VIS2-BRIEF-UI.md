# VIS2-BRIEF · UIworker（文字大小统一 12px + UI 边框统一）

> 日期：2026-12-29 ｜ 用户两项要求：**① UI 所有文字统一大小（用户拍板：12px）**；**② UI 边框统一**。
> 规则：先读 `AGENTS.md` 与 `PI-ROSTER.md` 的 UIworker 一节；备份 `index.html.bak-vis2-ui` 后改；
> **只改显示层**（CSS/字号/边框），**不改 CONFIG 数值、公式、状态机**；**不 commit/push**；不放宽验收标准。

## 任务 A：文字统一 12px
- 当前 `index.html` 字号极杂（实测 9/10/11/12/13/14/15/16/18/19/22px 共 75 处）。
- 要求：**全部正文/按钮/标签统一 12px**（含内联 `style="font-size:..."`、`.pet-row .pact .btn`、`.pstat`、`.dmg-float.weak/.crit` 等）。
- **保留例外**（用户同意：飘字这类特效保留大号）：
  - `.dmg-float` 普通 16px / 克制 19px / 暴击 22px / 抵抗 14px / miss 15px 保留（伤害飘字是特效，不是普通文字）
  - 页面标题 `.hud-title` 13px、战斗面板标题 13px 可保留或统一到 12px——二选一，在 DONE 里写明并截图。
  - 像素字体 FusionPixel 是 12px 设计尺寸，12px 正好整数倍最清晰，**不要用 11px/13px 这类半档**。
- 改法自检：`grep -o 'font-size:[^;]*' index.html` 逐条核对，确认没有遗漏的非例外字号。

## 任务 B：UI 边框统一
- 当前边框杂：`2px solid #05070f`（面板/按钮/卡片）和 `1px solid #1a2542`（部分内框）以及 `box-shadow inset` 混用。
- 要求定**一套**并全部套用：
  - 外框统一 `2px solid #05070f`；
  - 内高光统一 `inset 0 0 0 1px` 可用统一色（如 `#4a5b80` 或保留原有 `inset 0 0 0 1px #d8a53a` 仅金币/徽章）；
  - `border-radius` 保持 0（像素直角）；`.pball` 圆形与 `border-radius:50%` 保留（球是特例）。
- 覆盖范围：`.sheet` / `.btn` / `.hud-pill` / `.pet-card` / `.dex-item` / `.pet-row` / `.move-btn` / `.shop-item` / `.fighter` / 弹窗标题等。**不得改布局导致溢出**。

## 验收（自检，写进 `art/VIS2-UI-DONE.md`）
- [ ] 全页非例外文字字号 = 12px（列出 grep 结果与例外清单）
- [ ] 边框外框统一 2px `#05070f`、内高光统一、无 `border-radius` 新引入
- [ ] 390×844 截图无溢出（`art/vis2-ui-*.png`）
- [ ] 回归：`art/_ref/verify_poc.py`、`art/_ref/vis_ui_shots.py`、`art/_ref/verify_econ_shop.py`、`art/_ref/verify_battle_exit.py` 通过（`python -m http.server 8099 --bind 127.0.0.1`，用完关；日志重定向只取汇总行）

## 禁止
- 不改 `CONFIG`、捕获/伤害/克制公式、`phase` 状态机、定位刷宠。
- 不引入新库，不 commit/push，失败熔断 3 次。

## 完工回报
写 `art/VIS2-UI-DONE.md` 后执行：
`C:/Users/Johnny/AppData/Local/Programs/herdr-core/hc.exe send t4k "VIS2-UI DONE: ..."`
