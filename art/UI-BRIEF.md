# UIworker 任务简报 · 界面像素化 + 动效 + 玩法闭环 + 技术债（第 2 步）

你是 UIworker，负责本项目的界面体验与手感。工作目录：`D:/Agent/pet-battle-game`
依据：`art/google建议.txt`（已核实部分）+ 上一步已完成的 `art/MAP-POLISH-DONE.md`。
状态要求：**本地改好并验证，不 commit / 不 push / 不碰线上**。

## 先读 & 备份
- 读 `index.html`（当前 1611 行，单文件全部逻辑）、`art/MAP-POLISH-DONE.md`、`art/google建议.txt`
- 备份：`cp index.html index.html.bak-ui`
- 现有验收脚本：`art/_ref/verify_poc.py`（当前 37 项，必须保持能跑）

## A. 统一「像素/掌机 HUD」语言（主视觉，去现代毛玻璃感）
1. 去掉 `.btn` / `.hud-*` / `.modal` / `.sheet` 等处的 `backdrop-filter: blur()`、大圆角、渐变蓝按钮
2. 统一改成像素风：
   - 双层像素描边（外深内亮或 box-shadow 阶梯偏移）+ 切角（`clip-path` 阶梯缺角）或直角硬边
   - 按钮按下位移 1–2px 的像素按压感（`:active` transform）
   - 配色沿用现有暗夜底 + 五行色仅作徽章/高光点缀，不整块糊背景
   - 弹窗/图鉴/我的宠物/对战弹窗全部套同一套样式
3. 像素字体：尽量内嵌开源像素字体（OFL/CC0，如 Fusion Pixel 12px 简体或 Silkscreen/VT323；可内嵌 woff2 base64 或用可达 CDN + 本地 fallback）。报告里注明字体来源与许可；拿不到就用现有等宽字体兜底并写明
4. 底部「附近宠物」卡片：
   - 每张卡加**克制小标**：相对当前出战宠显示「克 / 被克 / 平」，颜色区分（如绿/红/灰）
   - 距离分层级显示（如 <50m / 50–120m / >120m 用不同样式或前缀）
   - 点击卡片仍居中到宠物，并给该宠物 marker 一个短暂高亮环/脉冲

## B. 动效与反馈（全部代码实现，不新增美术素材）
1. **待机**：地图宠物 marker、附近列表/我的宠物/图鉴里的精灵有轻微待机动画（1–2px 上下呼吸或眨眼；眨眼帧可从现有 32×32 网格派生，如把眼睛行临时替换为描边色/透明，别改 `art/sprites.json`）
2. **受击**：对战中受伤方精灵闪白（`filter: brightness(2.2)` 约 120ms）+ 容器短促震动（translateX ±3px 数次）+ **伤害飘字**（普通白、克制金/橙、被抵抗灰；从精灵上方上浮渐隐）
3. **胜利/升级**：小演出（横幅或精灵跳一下，低成本即可）
4. 性能与礼仪：动效走 CSS transform/animation 或独立层，**不要每帧重绘地图 overlay**；`prefers-reduced-motion` 下减弱/关闭

## C. 玩法闭环（轻量，让道馆/补给站有用）
1. **补给站**：点击 popup 里加「领取补给」按钮 → 冷却期内（CONFIG 可配，如 5 分钟）可领一次「捕捉加成」：下一次捕捉成功率 +15%（多层不叠加），状态进 localStorage `state` 持久化；HUD 显示加成小标/冷却剩余；冷却中点击提示还剩多久
2. **道馆**：点击 popup 里加「挑战馆主」→ 进入现有对战弹窗打一名强化对手（等级 = 当前出战宠 +1，带属性）；胜利记入 `state.gyms`（首次攻克徽章）并给额外经验；失败可重打；HUD 显示徽章计数
3. 附近列表克制小标（见 A4）
4. 全部数值写进 `CONFIG`，不引入背包/商店等新系统

## D. 技术债（顺手，范围明确）
1. `overlay.ctx = cv.getContext('2d', { willReadFrequently: true })` → 去掉该选项（overlay 只画不读，避免走 CPU 后端）
2. 瓦片缓存：`tileCache.set(key, processed.toDataURL())` → 改存离屏 canvas 引用或 ImageBitmap（LRU 上限 240 保留），别再存 base64 字符串
3. 定位节流：`applyPosition` 里 `refreshPets()/refreshPoi()/scheduleDraw()` 仅在**位移 >15m 或距上次 >3s** 时执行（首次立即）；`markVisited` 仍每次更新
4. 清死代码：`grantExp` 里的 `evolveTo` 分支与 `EVOLVE_LEVEL`（5 只五行宠无进化）
5. 战斗：`setTimeout` 链 + `atkBtn.onclick` 改写 → 改成简单 `phase: 'IDLE'|'ACTING'|'ENDED'` 状态机统一管理按钮（防连点 / 中途关弹窗状态错乱）

## 验收（必须真实执行）
- 自己起本地服务 `python -m http.server 8099 --bind 127.0.0.1`（用完关掉），重跑 `python art/_ref/verify_poc.py`：**原有 37 项必须全过**，不许放宽标准；如个别旧断言因样式/设计变更失效，按实情改成新设计断言并在报告逐条列明原因
- 新增断言覆盖本次新功能（至少）：HUD 无 blur / 像素样式生效、克制小标存在、补给站领取与冷却、道馆挑战入口与徽章记录、动效 CSS/类存在、瓦片缓存不含 dataURL、节流逻辑、console 0 error
- 新增截图（存 `art/`）：`ui-polish.png`（手机主界面）、`ui-battle.png`（战斗面板 + 飘字/受击）、`ui-poi.png`（补给站领取后/冷却）、`ui-dex.png`、`ui-desktop.png`
- `file://` 直接打开仍正常；不新增外部依赖（字体除外，按上文规则）

## 硬规则
- 只改 `index.html`（+ 备份、`art/` 下验证产物/报告/截图）；**不改** `ART-RESEARCH.md`、`GAMEPLAY-ANALYSIS.md`、`DESIGN.md`、`ROADMAP.md`、`art/sprites.json`、其它 BRIEF/DONE 文档
- 不 commit / 不 push；脚本先写文件再执行；不装大依赖
- 不许自己放宽验收标准或假称完成；未做/做不了的在报告如实列
- 完工：写 `art/UI-POLISH-DONE.md`（改动摘要 + verify 结果 + 断言变更 + 截图 + 未完成项），并尝试
  `C:/Users/Johnny/AppData/Local/Programs/herdr-core/hc.exe send t4k "UI POLISH DONE: 界面像素化/动效/玩法闭环已落盘，见 art/UI-POLISH-DONE.md"`（发不出去就跳过，以落盘为准）
