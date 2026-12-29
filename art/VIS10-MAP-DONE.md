# VIS10-MAP · MAPworker 完工报告（人物与野生宠「同态」）

日期：2026-12-29 ｜ 依据 `art/VIS10-BRIEF-MAP.md`（用户：人物要和野生宠一样在地图上有同态效果）
串行：等 `art/VIS10-UI-DONE.md` 出现后才动 `index.html`；等待期只读诊断见 `art/VIS10-MAP-NOTES.md`。
备份：`index.html.bak-vis10-map`。不 commit / 不 push。

## 一、诊断结论（实测，详见 NOTES）

| 项 | 结果 |
|---|---|
| `.marker-pet` 的 CSS 动画 | `animationName: none`、`animationDuration: 0s`（**没有持续 CSS 动画**；只有点击高亮 `.hl` 的 1.2s 一次性 `hlRing`） |
| `animation-delay` | 内联 `-随机 0~2.4s` —— 早期 CSS 呼吸动画的遗留值，现在没有 animation 消费它 |
| 野生宠真正的「动态」 | **帧轮播**：`startIdleLoop()` 每 `1000/IDLE_FPS = 250ms` 切下一个 idle 帧；`art/frames.json` 每只 4 帧，帧 1 = 帧 0 整体上移 1 行 → **1px 上下呼吸浮动** |
| 采样 | 野生宠 src 4 个不同值（在动），玩家 `.marker-me` 只有 1 个（静止） |

## 二、改了什么（index.html 5 处 + 验收 2 处）

1. **玩家 idle 帧**：`meIdleGrid(art)` 把整只下移 1 行（最底行原本为空，不裁边）→ `ME_IDLE_SPRITES[5][2]`
   （帧 0 = 静态帧，帧 1 = 呼吸帧）；仍 16×16 / ≤5 色 / 透明底 / 1px 描边 / 32px。
2. **复用同一个 tick**：在 `startIdleLoop()` 的 250ms 定时器里调用 `meIdleTick()` —— 玩家与野生宠
   **同一个定时器、同一个 `IDLE_FPS=4`**（真正的“同态”）；`meIdleTick` 在走路中（`meWalk.on`）自动让位给走路帧。
   顺手放宽该循环的早退条件（`&& !meWalkEl()`），避免没宠物时玩家不呼吸。
3. **走路节奏对齐**：走路帧切帧间隔 220ms → **250ms**（与野生宠 idle 一致）；`.marker-me.walking` 的 CSS 步频保留。
4. **不变**：`iconSize [32,32]`、`iconAnchor [16,16]`、`className 'marker-me'`、`zIndexOffset 1000`、
   `icon.options.iconUrl`（仍静态帧，验收断言不受影响）。
5. **reduced-motion**：`startIdleLoop()` 在 `REDUCED_MOTION` 时根本不启动 → 玩家静止；CSS 里 `.marker-me { animation:none !important }` 已有。
6. **验收**：
   - `verify_poc.py` 新增 VIS10 断言（idle 帧 5×2、与静态帧不同、`.marker-me` 与**未带 `.hl` 的** `.marker-pet` 的 `animationName`/`animationDuration` 一致、双方 src 都在变）。检查数 176 → **177**。
   - VIS8 断言的 `tag()` 等价调整：idle 帧记为 `'idle'`（不再算 `'other'`），`before/after` 允许 `static` 或 `idle`（未放宽其它项）。

## 三、验收证据

- `art/vis10-me-same-state.png`：同一时刻两帧（+130ms）—— 野生宠 t0/t1、玩家 t0/t1，5× 最近邻放大。
  野生宠帧在变；玩家帧 t0→t1 整只下移 1 格（呼吸）。
- `art/vis10-me-same-state.json`：`petStyle {name:none, dur:0s}` == `meStyle {name:none, dur:0s}`，
  `petDistinct 4` / `meDistinct 2`（双方都在动）、`pageerrors []`。

## 四、回归（`python -m http.server 8099 --bind 127.0.0.1`，用完已关）

| 脚本 | 结果 |
|---|---|
| `verify_poc.py` | **177 通过 / 0 失败** |
| `verify_lowzoom.py` | 38 通过 / 0 失败 |
| `verify_hefei_style.py` | 15 通过 / 0 失败 |
| `verify_allstyle.py` | 14 通过 / 0 失败 |

如实说明：第一轮跑 `verify_lowzoom` / `verify_allstyle` 时出现过瓦片加载不全的失败（z3/z6/z8/z11 的 `loaded` 不足、
`vec` 回落），重跑即全过（瓦片服务器当时慢；非本次改动引起，`verify_poc` 的瓦片断言一直是过的）。
VIS10 断言第一版失败是因为基准宠当时带着 `.hl`（点击高亮的一次性动画），已改为取不带 `.hl` 的宠做基准。

## 五、风险 / 遗留
- 玩家呼吸幅度 = 1 格 = 2px（16 格网格 2px/格）；野生宠是 1px（32×32 原生像素）。节奏一致，幅度略大。
- 玩家 idle 只有 2 帧（静态/下移 1 行），野生宠是 4 帧。
- 走路时用走路帧（2 帧，250ms）+ CSS 步频，不叠 idle 呼吸帧。
