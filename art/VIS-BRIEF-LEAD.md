# VIS-BRIEF · LEADworker（视觉翻修 · 验收汇总 / 文档 / 上线准备）

> 依据：`docs/VISUAL-UPGRADE.html`（桌面《视觉翻修指导文档》原文归档）第 6 节验收清单 + 第 9 节完成定义。
> 规则：先读 `AGENTS.md` 和 `PI-ROSTER.md` 的 LEADworker 一节；**不 commit/push 除非我在后续明确说“上线”**；改动前 `index.html` 已备份为 `index.html.bak-visual-upgrade`。

## 现状（实测 2026-12-28）
- 本地 HEAD `1a134eb` 与 `origin/main` 一致；工作区有 27 项未提交改动：`index.html` 经济闭环（金币/体力药水/商店/自然回血）+ 文档更新 + `art/ECON-SHOP-*` + `art/_ref/verify_econ_shop.py`，`art/_ref/verify_poc.py` 已改为 174 项。
- `docs/VISUAL-UPGRADE.html` 已归档（视觉翻修指导文档原文）。
- 三个 worker 并行/串行分工：ARTworker（精灵，只写 art/）、UIworker（战斗面板 + 精灵内联，先改 index.html）、MAPworker（地图段，等 UIworker 完工后再改 index.html）。

## 任务
1. **不碰 `index.html`**，不做视觉改动；只做验收汇总和文档。
2. 等 ARTworker / UIworker / MAPworker 的 DONE 报告（`art/VIS-ART-DONE.md` / `art/VIS-UI-DONE.md` / `art/VIS-MAP-DONE.md`）到位后：
   - 重跑全部回归验收并汇总结果：`art/_ref/verify_poc.py`、`art/_ref/verify_battle_exit.py`、`art/_ref/verify_econ_shop.py`、`art/_ref/verify_lowzoom.py`、`art/_ref/verify_hefei_style.py`、`art/_ref/verify_allstyle.py`、`art/species-db-verify.py`、`art/verify.py`、`art/frames-verify.py`（每项输出重定向日志，只取汇总行；验收服务 `python -m http.server 8099 --bind 127.0.0.1` 用完关）。
   - 核对「未改玩法数值与核心逻辑」：`git diff index.html` 中 `CONFIG` 数值、捕获/伤害/克制公式、`phase` 状态机、定位/刷宠逻辑无改动；如有，列出并标红。
   - 按第 6 节验收清单（精灵/地图/战斗面板/回归）逐条给出通过证据（截图名/日志行）。
   - 写 `art/VIS-VERIFY-DONE.md`：汇总表 + 未通过项 + 风险 + 是否满足第 9 节完成定义。
3. 更新 `PROGRESS.md` / `DESIGN.md` 的现状快照（行数、字节数、验收总数）——只写实测数字；**不改玩法描述**。
4. 写一页上线准备摘要 `art/VIS-DEPLOY-PENDING.md`（不 commit / 不 push）：改动文件清单、建议提交信息、线上待验证项；等我明确说“上线”再执行部署。

## 验收（自检）
- [ ] 所有回归脚本通过或如实列出未通过项
- [ ] `git diff` 核对无玩法数值改动（或已列出）
- [ ] `art/VIS-VERIFY-DONE.md` 含逐条验收证据
- [ ] `PROGRESS.md` 数字为实测

## 禁止
- 不改 `index.html` 任何逻辑/样式（视觉归 ART/UI/MAP）。
- 不 commit / 不 push（除非后续明确上线指令）。
- 不删任何文件，不放宽验收标准。
- 失败熔断：同一问题 3 次不过停下汇报。

## 完工回报
写 `art/VIS-VERIFY-DONE.md` 后执行：
`C:/Users/Johnny/AppData/Local/Programs/herdr-core/hc.exe send t4k "VIS-LEAD DONE: ..."`
