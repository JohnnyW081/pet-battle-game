# VIS-BRIEF · UIworker（目标 C：战斗面板不再土 + 精灵内联接入）

> 依据：`docs/VISUAL-UPGRADE.html`（桌面《视觉翻修指导文档》原文归档）第 2 节目标 C + 3.3 + 第 6 节验收。
> 规则：先读 `AGENTS.md` 和 `PI-ROSTER.md` 的 UIworker 一节；改动前 `index.html` 已备份为 `index.html.bak-visual-upgrade`；**不 commit/push**；**不改 CONFIG 数值、不改捕捉/伤害/克制公式、不改定位与战斗状态机**。

## 现状（实测 2026-12-28）
- `index.html` 5,033 行 / 588,288 字节，含未提交的经济闭环改动（金币/药水/商店/自然回血），**必须保留，不要回滚**。
- 已有：`#encModal` 遭遇面板（`.battle-sheet` / `.battle-arena` / `.fighter` / `.hpbar` / `.pball` 摇球 / `.enc-actions`）、`#battleModal` 道馆对战（`.move-grid` / `.move-btn` / `.dmg-float` / `.battle-banner` / `hitFlash` / `hitShake` / `victoryJump` / `.fighter.hit`）、内联像素字体 FusionPixel。
- 用户判定“战斗面板土”：像临时表单、信息挤、层级弱、按钮丑、反馈闷、缺对战仪式感。

## 任务（在 `index.html` 内改，只动显示层）
1. **信息层级**：双方（名字/等级/属性）一眼可见；HP 条最醒目（加粗描边/内高光、残血变色与脉冲）；招式区名称/属性/PP/威力可懂可点；战斗日志次要但不丢。
2. **组件质感（保持 16-bit / SNES 像素风，禁止现代扁平/毛玻璃/大圆角/拟物炫光）**：面板、按钮、血条、经验条统一像素描边与内高光；主操作按钮（攻击/招式）视觉权重大于次要按钮；禁用态、选中态、危险态（残血）区分明确。
3. **反馈强化（不改数值，只加表现）**：
   - 出手时至少两种可读反馈（攻击位移 / 闪白 / 短震动 中选 ≥2）
   - 受击短促抖动或闪烁（已有 `hitShake`/`hitFlash`，可增强）
   - 伤害/克制强弱用颜色区分（已有 `.dmg-float` class 可增强，不改公式）
   - 捕捉摇球更有“悬念节奏”（`.pball` / `.pball.shaking` 动画节奏，不改摇球次数与捕获率）
4. **布局**：手机竖屏 390×844 优先，战斗弹窗不溢出、不挡死关键按钮。
5. **精灵内联（与 ARTworker 配合）**：ARTworker 产出新 `art/sprites.json` / `art/frames.json` 后，由你把 `SPRITE_DATA` / `FRAMES_DATA` 重内联进 `index.html`，保证地图 marker / 图鉴 / 我的宠物 / 战斗四处显示一致（32/64 整数倍、透明底、`image-rendering:pixelated`）。**先看 `art/VIS-ART-DONE.md` 是否已写好；没写好先做 1~4，不要等。**

## 验收（自检，贴结果）
- [ ] 不懂玩法的人能看出“我该点哪里”
- [ ] 残血、克制、胜负反馈 0.5 秒内可感知
- [ ] 不再像后台管理表单
- [ ] 竖屏 390×844 截图（`art/vis-ui-*.png`）无溢出
- [ ] 回归：`python art/_ref/verify_poc.py`、`art/_ref/verify_battle_exit.py`、`art/_ref/verify_econ_shop.py`、`art/_ref/verify_lowzoom.py` 均通过（启动 `python -m http.server 8099 --bind 127.0.0.1` 跑，用完关服务；输出重定向日志只取汇总行）

## 禁止
- 不改 `CONFIG` 任何数值、不改 `captureChance`/伤害/克制/先手/PP/状态机 `phase`。
- 不引入 React/Vue 或新库。
- 不 commit / 不 push。
- 失败熔断：同一问题 3 次不过停下汇报。

## 完工回报
写 `art/VIS-UI-DONE.md` 后执行：
`C:/Users/Johnny/AppData/Local/Programs/herdr-core/hc.exe send t4k "VIS-UI DONE: ..."`
