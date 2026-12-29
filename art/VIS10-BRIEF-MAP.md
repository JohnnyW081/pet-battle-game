# VIS10-BRIEF · MAPworker（人物走路要和野生宠一样的「同态效果」）

> 日期：2026-12-29 ｜ 用户原话：**「人物要和野生宠一样 在地图上有同态效果」**
> 规则：`AGENTS.md` + `PI-ROSTER.md` MAPworker；备份 `index.html.bak-vis10-map`；只动地图显示层/角色动画；不改 CONFIG 玩法数值、定位/刷宠/战斗状态机；不 commit/push；失败熔断 3 次。
> **串行：t67 UIworker 正在改 VIS10-UI（顶部方框粗细/音效/文案/金币徽章符号），等 `art/VIS10-UI-DONE.md` 出现后再动 `index.html`**；等待期间只做只读诊断 + 写 `art/VIS10-MAP-NOTES.md`。

## 现状（实测）
- 野生宠 marker：`.marker-pet`（32px，图标用 `spriteFrameURL(idle 帧)`），**带动画**：`marker-pet` 有 idle 帧动画/`animationDelay`（`im.style.animationDelay = '-' + Math.random()*2.4 + 's'`），CSS 里 `.marker-pet` 有 animation（关键是野生宠**在地图上有动态**）。
- 玩家 marker：`.marker-me`（32px），VIS8 刚加了走路帧（`ME_WALK`，位移>1m 用 `setInterval` 220ms 换 `img.src`、3s 静止回静态）——**是换帧，不是和野生宠那种动画**。
- 用户说「同态效果」= 人物要像野生宠那样在地图上**有动态**（不仅走路/帧切换，还要有 wild pet 那种持续的 idle 动画效果：呼吸/上下浮动/动画节奏一致）。

## 任务
1. 先查清楚野生宠 `.marker-pet` 在地图上的「动态」到底是什么（CSS animation keyframes 叫什么、时长、怎么作用在 img/容器上；`animationDelay` 的随机错开）。写进 NOTES。
2. 让玩家角色 `.marker-me`**复用同一套视觉效果**：同样的 idle 动画（呼吸/浮动/闪烁等），节奏一致、同样错开相位（或玩家居中不随机）；走路时切走路帧 + 同样动画叠加。
3. 注意：玩家 marker 的 `zIndexOffset:1000`、锚点、`iconSize 32`、`className 'marker-me'` 不变；不要让它飘到别的位置（动画只能 transform ±1px，不能影响锚点点击）。
4. `prefers-reduced-motion` 时静止（已有规则要覆盖到 `.marker-me`）。
5. 自检：`art/vis10-me-same-state.png`（野生宠 vs 玩家 在地图上对比，动画状态各截一帧）；实测（或 CSS 断言）：`.marker-me` 的 animationName 与 `.marker-pet` 相同、时长相同。
6. 回归：`verify_poc.py` / `verify_lowzoom.py` / `verify_hefei_style.py` / `verify_allstyle.py`（`python -m http.server 8099 --bind 127.0.0.1`，用完关；日志只取汇总行）。注意 `verify_poc` 对 marker 的断言只允许等价/加严。
7. 写 `art/VIS10-MAP-DONE.md` + 截图，完工 `hc send t4k`。

## 禁止
- 不改 CONFIG 玩法数值、`regionAt()`、定位/刷宠/战斗/存档逻辑；不 commit/push。
