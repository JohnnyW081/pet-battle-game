# VIS10-MAP · 只读诊断（等 art/VIS10-UI-DONE.md）

依据 `art/VIS10-BRIEF-MAP.md`（用户：人物要和野生宠一样在地图上有「同态效果」）。
等待期间**未改 index.html**，以下全部是实测。

## 一、野生宠 `.marker-pet` 在地图上的「动态」到底是什么

| 查的东西 | 实测结果 |
|---|---|
| CSS animation | `getComputedStyle(.marker-pet).animationName = none`、`animationDuration = 0s`（**没有持续 CSS 动画**；只有 `.marker-pet.hl` 点击高亮的 1.2s 一次性 `hlRing`） |
| `animation-delay` | 内联 `im.style.animationDelay = '-' + Math.random()*2.4 + 's'`（实测 -2.37s）——**这是早先 CSS 呼吸动画的遗留值**，现在没有任何 animation 消费它（`index.html` 注释也写了「待机呼吸改由 art/frames.json 的 idle 帧驱动」） |
| 真正的动态 | **帧轮播**：`startIdleLoop()`（L2571）每 `1000/IDLE_FPS = 250ms` 把所有 `img[data-sid]` 切到下一个 idle 帧；`art/frames.json` 每只宠 4 个 idle 帧，帧 1 = 帧 0 整体上移 1 行 → **1px 上下呼吸浮动** |
| 采样验证 | 120ms × 10 次采样：野生宠 src 出现 4 个不同值（在动），玩家 `.marker-me` 只有 1 个值（静止） |

## 二、玩家 `.marker-me` 现状

- `ME_SPRITES[5]`（16×16 网格 × 2px = 32px，静态帧）+ `ME_WALK_SPRITES[5][2]`（VIS8 走路帧，220ms 切帧、3s 无位移回静态）。
- `iconSize [32,32]` / `iconAnchor [16,16]` / `className 'marker-me'` / `zIndexOffset 1000`。
- 静止时只有静态帧 → 和野生宠的「持续动态」不一致（用户反馈的点）。

## 三、改动计划（等 UIworker 完工后执行）

1. **玩家 idle 帧**：新增 `ME_IDLE_SPRITES[5][2]` —— 帧 0 = 静态帧，帧 1 = 整只下移 1 行（呼吸帧，最底行原本为空，不裁边）。
   仍 16×16 / ≤5 色 / 透明底 / 1px 描边，显示尺寸不变。
2. **复用同一套 idle 节奏**：在 `startIdleLoop()` 的同一个 250ms tick 里驱动玩家（走路时不抢帧），
   即与野生宠**同一个定时器、同一个 IDLE_FPS=4**（真正的“同态”）。
3. **走路叠加**：走路帧仍是 VIS8 那 2 帧，但把切帧间隔从 220ms 调成 250ms（与宠一致）；走路时 `.marker-me.walking` 的 CSS 步频继续。
4. **不变**：`iconSize [32,32]`、`iconAnchor [16,16]`、`className`、`zIndexOffset`、`icon.options.iconUrl`（仍静态帧，验收断言不受影响）。
5. **reduced-motion**：`startIdleLoop()` 在 `REDUCED_MOTION` 时根本不启动 → 玩家自然静止；CSS 里已有 `.marker-me { animation:none }` 规则。
6. **验收**：新增 VIS10 断言（5 角色 × 2 idle 帧、与静态帧不同、`.marker-me` 与 `.marker-pet` 的 animationName/时长一致、玩家与野生宠 src 都在同一 tick 内变化）；
   VIS8 断言的 `tag()` 需要把 idle 帧算作「非走路」（等价调整）。
7. 样图 `art/vis10-me-same-state.png`（野生宠 vs 玩家，动画各截一帧）+ 回归四套 + `art/VIS10-MAP-DONE.md` + `hc send t4k`。
