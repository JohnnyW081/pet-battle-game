# VIS8-MAP · MAPworker 完工报告（定位人物走路动态）

日期：2026-12-29 ｜ 依据 `art/VIS8-BRIEF-MAP.md`
串行：动手前 `hc ls` 确认 t67 uiworker 已 done、`index.html` 连续 11 分钟未变（17:42:05 后无写入）。
备份：`index.html.bak-vis8-map`（617,597 字节，17:55）。不 commit / 不 push。

## 一、改了什么（index.html 6 处 + 验收 1 条）

1. **走路帧生成**（紧跟 `ME_SPRITES`）
   - `meWalkGrid(art, phase)`：从静态 16×16 网格**派生**走路帧 —— 取最底行（脚）按最大间隙分成左右两组，
     第 1 帧左脚上抬 1 行 / 右脚踩下 1 行，第 2 帧反过来（步幅 2 格，32px 下看得出来）。
   - `ME_WALK`（5 角色 × 2 帧，均 16×16）+ `ME_WALK_SPRITES`（`pixelIconCanvas(..., 2)` → 32px dataURL）。
   - 仍 ≤5 色 / 透明底 / 1px `#05070f` 描边；**iconSize [32,32] / iconAnchor [16,16] / className 未动**。
2. **走路播放器**（`meWalk` + `meWalkEl/meWalkApply/meWalkTick/meWalkKick/meWalkStop`）
   - 只改 `<img>` 的 `src`（**不 setIcon、不动 iconSize/anchor/className**），`icon.options.iconUrl` 始终是静态帧。
   - 220ms 切一帧（2 帧交替）；`Date.now() - lastMoveAt > 3000` → 回静态并停表。
3. **触发**：`applyPosition()` 里 `if (prevPos && moved > 1) meWalkKick();`（位移 > 1m 视为在走）。
4. **CSS**：`.marker-me.walking { animation: meWalkBob .44s steps(2) infinite; }` + `@keyframes meWalkBob`（`translate: 0 → -1px`，
   用独立 `translate` 属性不碰 Leaflet 的内联 transform）；`prefers-reduced-motion` 里加入 `.marker-me`。
5. **切角色**：`setMeRole()` 在走路中调用 `meWalkApply()` → 立刻换成新角色的走路帧（静止时仍用 setIcon 静态帧）。
6. **导出**：`__mapPoc.meWalkSprites / meWalkGrids / meWalk() / meWalkKick / meWalkStop`。
7. **`art/_ref/verify_poc.py` 加严 1 条**（等价/加严，未放宽其它项）：VIS8 断言 —— 5 角色 × 2 帧、网格 16×16、
   与静态帧不同、走动时切帧（walk0/walk1 都出现）、带 `.walking` 类、3s 后回静态、iconSize/anchor 不变。检查数 175 → 176。

**没动**：CONFIG 玩法数值、`regionAt()`、定位/刷宠/战斗/存档逻辑、精灵/物种数据、其它显示层。

## 二、验收证据

- 样图 `art/vis8-me-walk.png`：上 5 行 = 5 角色 ×（静态 / 走 A / 走 B）32px；下 = 96px 网格（行 = 静态/A/B，列 = 角色 0~4）。
- 实测 `art/vis8-me-walk-map.png`（真实地图 5× 放大，玩家点周围 80×80）：STATIC → 走 walk1 → 走 walk0 → 3s 后 static，
  帧确实在变、静止后回到静态（标注的帧名取自 `img.src` 实际值）。图里的蓝圈是 **GPS 精度圈**（大小取决于 accuracy 参数），不是 200m 捕捉圈。
- 机器自检 `art/vis8-me-walk.json`：`tags = [static, walk1, walk0, static]`、`on_after_3s = false`、`pageerrors = []`。
- 交互自检（Playwright）：走 3m 后 12 次 120ms 采样 —— walk0/walk1 交替、`on` 保持 true；3s 后自动停。

## 三、回归（`python -m http.server 8099 --bind 127.0.0.1`，用完已关）

| 脚本 | 结果 |
|---|---|
| `verify_poc.py` | **175 通过 / 1 失败**（见下，与本任务无关） |
| `verify_lowzoom.py` | 38 通过 / 0 失败 |
| `verify_hefei_style.py` | 15 通过 / 0 失败 |
| `verify_allstyle.py` | 14 通过 / 0 失败 |

**唯一失败项**：`SPECIES_DB 与 art/species-db.json 深相等` —— 不是本次改动引起：
- 我的改动 vs `index.html.bak-vis8-map`：`SPECIES_DB` 相关行 **diff 为空**（没碰）。
- `art/species-db.json` 的 mtime = **18:12:14**（我的备份在 17:55，晚于备份 → 是 ARTworker 在写 art/ 时改的）。
- 差异内容：json 里 5 个 species 各多了 `evolution` 字段、`updatedAt` 2026-12-23 → 2026-12-29；index.html 内联副本还是旧的。
- 处理建议：由 UIworker/LEAD 把新的 `art/species-db.json` 重新内联进 index.html（属物种数据域，我没动）。

VIS8 新断言本身：`[PASS] VIS8：走路帧… -> {'n':5,'frames':[2,2,2,2,2],'diff':[true×5],'grids':[true×5],'before':'static','seen':{'static':1,'walk1':4,'walk0':3},'walkingClass':true,'after':'static','iconSize':[32,32],'iconAnchor':[16,16],'iconUrlStatic':true}`。

## 四、风险 / 遗留
- 走路帧是 2 帧、每帧 220ms（约 4.5 帧/秒），偏“像素步频”；要更慢可调 `setInterval(meWalkTick, 220)` 的 220。
- 静止判定用 3s 超时（常量写死在 `meWalkTick` 里）。
- 走路时 `img.src` 在静态/走路帧之间切换，但 `icon.options.iconUrl` 始终是静态帧（验收断言不受影响）。
- 遗留：`SPECIES_DB` 内联同步（见上，非本任务）。
