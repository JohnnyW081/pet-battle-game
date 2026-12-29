# VIS5-MAP · MAPworker 完工报告（定位人物缩小到 ~70%）

日期：2026-12-29 ｜ 依据 `art/VIS5-BRIEF-MAP.md`
串行：等 `art/VIS5-UI-DONE.md` 出现后才动 `index.html`；等待期只读诊断见 `art/VIS5-MAP-NOTES.md`。
备份：`index.html.bak-vis5-map`（改动前）。不 commit / 不 push。

## 一、改了什么（index.html 4 处 + 验收 3 处）

| 位置 | 改前 | 改后 |
|---|---|---|
| `ME_SPRITES` 生成（L2607） | `pixelIconCanvas(r.art, r.pal, 3)` → 16 格 × 3px = **48px** | `scale 2` → 16 格 × 2px = **32px**（48×70%≈33.6，取整数倍 32 = 66.7%，不糊） |
| 玩家 marker 创建（L5137） | `iconSize [48,48]`、`iconAnchor [24,24]` | `iconSize [32,32]`、`iconAnchor [16,16]`（居中） |
| 切换角色 `setMeRole` 的 `setIcon`（L4341） | 同上 48 / 24 | 同上 32 / 16 |
| CSS `.marker-me`（L482） | `width:48px; height:48px` | `width:32px; height:32px`（保留 `image-rendering:pixelated` + 描边阴影） |

5 个角色共用同一生成路径，全部同步缩小（`ME_SPRITES[5]` 每张 32×32）。

**`art/_ref/verify_poc.py`（等价调整，未放宽其它项）**：
- L960 玩家定位点断言 → 32px / `iconSize [32,32]` / `iconAnchor [16,16]`
- L1005 VIS4 五角色断言 → 精灵 `w==32 && h==32`、`iconSize [32,32]`、`iconAnchor [16,16]`（仍校验 16×16 网格 / ≤5 色 / 透明底 / 切换 + 持久化）
- L2508 定位点断言（`8 格 × 6px` 那条）→ 32px / `[32,32]` / `[16,16]`

**没动**：CONFIG 玩法数值、`regionAt()`、定位/刷宠/战斗状态机、迷雾/灵圈/路名/灵域等其它显示层。

## 二、验收证据

- 对照图：`art/vis5-me-shrink.png`（同一视角 2× 放大：BEFORE 48px / AFTER 32px）、`art/vis5-me-shrink-full.png`（1280×800 原尺寸并排）
  —— 32px 下像素块仍是 2px 整数倍，无模糊/无重采样毛边。
- 5 角色切换自检（`art/vis5-me-shrink.json`）：`roles_32px_widths = [32,32,32,32,32]`、`all_switched_ok = true`、`pageerrors = []`。

## 三、回归（`python -m http.server 8099 --bind 127.0.0.1`，用完已关）

| 脚本 | 结果 |
|---|---|
| `verify_poc.py` | 175 通过 / 0 失败 |
| `verify_lowzoom.py` | 38 通过 / 0 失败 |
| `verify_hefei_style.py` | 15 通过 / 0 失败 |
| `verify_allstyle.py` | 14 通过 / 0 失败 |

## 四、风险 / 遗留
- `art/vis4-me-roles.png` 是 VIS4 时的 48px 样图（历史产物，未改）；当前实际显示尺寸以 `art/vis5-me-shrink.png` 为准。
- 32px 比 48px 小一圈，低缩放（z<12）本来就不显示定位点，不受影响。
