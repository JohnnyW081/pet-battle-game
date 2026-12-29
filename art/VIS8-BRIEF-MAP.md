# VIS8-BRIEF · MAPworker（人物定位角色加走路动态）

> 日期：2026-12-29 ｜ 用户原话：**「人物也要有走路的动态」**
> 规则：`AGENTS.md` + `PI-ROSTER.md` MAPworker；备份 `index.html.bak-vis8-map` 后改；只动地图显示层/角色动画；不改 CONFIG 玩法数值、定位/刷宠/战斗状态机；不 commit/push；失败熔断 3 次。

## 现状（实测）
- 玩家 marker：`meMarker = L.marker(ll, { icon: L.icon({ iconUrl: meSpriteURL(), iconSize:[32,32], iconAnchor:[16,16], className:'marker-me' }), zIndexOffset:1000 })`；5 个角色来自 `ME_ROLES[5]`（16×16 字符网格，`ME_SPRITES[5]` 是 5 张 32px dataURL，`pixelIconCanvas(art, pal, 2)`）。
- 角色目前没有行走帧，只是 static 图标；`applyPosition()` 里有 `meLatLng` 更新、`step = haversine(prevPos, ll)`（自然回血用的步行距离）。
- 精灵帧动画在 `FRAMES_DATA` / `spriteFrameURL()` 里（`me` 不用它）。

## 任务：人物走路动态
1. **每个角色 2~3 帧走路序列**（16×16 网格，脚交替抬起/落下或身体轻微上下 1px 交替，横向 2 帧即可；5 角色 × 2~3 帧）。保持 5 色 / 透明底 / 1px 深色描边、48px→32px 显示不变（iconSize/anchor 不动）。
2. **触发逻辑**：`applyPosition` 里用 `step`（移动距离），或新增一个"最近是否在动"的标志：
   - 当玩家位置在变（两次定位间 `step > 阈值`，如 >1m）→ 播放走路帧（每 ~200~300ms 切一帧，2 帧交替）；
   - 静止（一段时间无位移，如 3s）→ 回静态帧。
   - 实现方式自选（`setInterval` 换 `meMarker.setIcon` 的 dataURL，或 CSS `steps()` 对 `.marker-me` 做 background-position 精灵条——后者更好：不反复 `setIcon`）。**注意 `image-rendering:pixelated` 与 `.marker-me` 尺寸 32px 不变**；别影响 `verify_poc` 对 marker 的断言（iconSize/anchor/className）。
   - 5 个角色切换后走路帧也要跟着换（`meRole` 变了 → 用对应角色的走路帧图）。
3. 可选加分：走路时 `.marker-me` 加一个极轻的 `transform: translateY(±1px)` 的像素步频（`steps(2)`），不要现代平滑动画。
4. 静止/定位未开始时不能报错（`meSpriteURL` 初始状态）。
5. 自检：`art/vis8-me-walk.png`（5 角色 × 走路 2 帧 并排 32px/96px）；实测截图：走动时帧确实在变、静止时停。

## 回归
- `verify_poc.py` / `verify_lowzoom.py` / `verify_hefei_style.py` / `verify_allstyle.py`（`python -m http.server 8099 --bind 127.0.0.1`，用完关）。注意 `verify_poc` 里有针对 marker 类名/尺寸/图标的断言，只允许等价调整。
- 写 `art/VIS8-MAP-DONE.md` + 截图，完工 `hc send t4k`。

## 禁止
- 不改 CONFIG 玩法数值、`regionAt()`、定位/刷宠/战斗/存档逻辑；不 commit/push。
