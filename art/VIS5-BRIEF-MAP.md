# VIS5-BRIEF · MAPworker（地图定位人物缩小到 70%）

> 日期：2026-12-29 ｜ 用户试玩反馈（原话）：「人物稍微小一点 只需 %70 大小」
> 规则：`AGENTS.md` + `PI-ROSTER.md` MAPworker；备份 `index.html.bak-vis5-map` 后改；只动显示层；不改 CONFIG 玩法数值/定位/刷宠/状态机；不 commit/push；失败熔断 3 次。
> **串行：t67 UIworker 正在改 VIS5 的 HUD（顶部/底部文字），等 `art/VIS5-UI-DONE.md` 出现后再动 `index.html`**；等待期间只读诊断。

## 任务：定位角色从 48px 缩到约 70%
- 现状（实测）：`ME_SPRITES[5]` 由 `pixelIconCanvas(art, pal, 3)` 生成（16 格 × 3px = 48px）；marker `iconSize [48,48]`、`iconAnchor [24,24]`、`className 'marker-me'`、`image-rendering:pixelated`。
- 要求：**缩小到约 70%** → 48 × 0.7 ≈ **34px**（保持像素整数块，建议 **16 格 × 2px = 32px**，即 66.7%，最接近 70% 且是整数倍不糊）。若一定 34px，用 2px/格 再 CSS 微调也行，但优先 32px（整数倍、`image-rendering:pixelated` 不糊）。
  - marker `iconSize` / `iconAnchor` 同步改成新尺寸（居中 `[16,16]`）。
  - 5 个角色都同步。
  - `verify_poc.py` 里关于角色尺寸/锚点的断言同步改到新尺寸（只允许等价调整或加严，别放宽其它项）。
- 自检：截图 `art/vis5-me-shrink.png`（旧 48px vs 新 32px，在真实地图上对照）；确认 5 个角色都能正常切换显示；无模糊。

## 回归
- `verify_poc.py` / `verify_lowzoom.py` / `verify_hefei_style.py` / `verify_allstyle.py` 通过（`python -m http.server 8099 --bind 127.0.0.1`，用完关）。
- 写 `art/VIS5-MAP-DONE.md` + 截图，完工 `hc send t4k`。

## 禁止
- 不改 CONFIG 玩法数值、`regionAt()`、定位/刷宠/状态机；不 commit/push。
