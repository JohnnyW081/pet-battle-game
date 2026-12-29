# VIS7-BRIEF · UIworker（底部字号跟顶部一致 12px）

> 日期：2026-12-29 ｜ 用户拍板：**「跟底部一致」**（回应 VIS6 的「底部抽屉中文改回 12px 还是保留 10px」→ 用户选：跟顶部/整体一致，即 12px）
> 规则：`AGENTS.md` + `PI-ROSTER.md` UIworker；备份 `index.html.bak-vis7-ui` 后改；只动显示层；不改 CONFIG/公式/状态机；不 commit/push；失败熔断 3 次。

## 事实（VIS6 现状）
- VIS6 已把底部抽屉中文改回 12px（`.bottom-head h3/span`、`.pet-card .name/.dist/.lv`、`.hud-bottom .ctr/type-tag/rarity-badge/shiny-mark`）；数字/英文 `.num` 是 10px。
- 用户拍板：**保持和顶部/整体一致（中文 12px，数字英文 10px）** —— 即确认 VIS6 的现状，不再改回 10px。
- **不要动字号了**；这一轮只做一个收尾确认 + 如果发现底部抽屉里还有残留的 10px 中文，统一到 12px。

## 任务（只做核对 + 收尾）
1. 全量审计底部抽屉 `.hud-bottom` 内的可见中文是否都是 12px（列出文件/行号/数量）；若还有没统一的，统一到 12px。
2. 数字/英文 `.num` 仍 10px，别混进中文。
3. 截图 390×844 底部抽屉确认视觉一致。

## 回归
- `verify_poc.py` / `vis_ui_shots.py`（`python -m http.server 8099 --bind 127.0.0.1`，用完关）。
- 写 `art/VIS7-UI-DONE.md` + 截图 `art/vis7-ui-*.png`，完工 `hc send t4k`。若无需改动任何文件，也要在 DONE 写明「核对结果：全部已 12px，无需改动」。

## 禁止
- 不改 CONFIG、公式、状态机；不 commit/push。
