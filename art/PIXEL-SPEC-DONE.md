# PIXEL-SPEC-DONE · 锚点补齐 + 多帧素材

日期：2026-12-22 ｜ 执行：ARTworker ｜ 依据：`art/PIXEL-SPEC-BRIEF.md` + `art/pixel-art-skill.md` v1.1.0
状态：**锚点 5/5 达标，frames.json 45 帧落盘，两个校验脚本全绿** ｜ 未 commit / 未 push

> ## ⚠️ index.html 内嵌 `SPRITE_DATA` 需重同步
> 本轮为对齐锚点 `(16,30)` 对 5 只精灵做了**整数平移**（纯位移，像素数与调色盘不变，造型不变），
> `art/sprites.json` 网格已变 → `index.html:706` 里内嵌的 `SPRITE_DATA` **已与 sprites.json 不一致**，
> 需由 UIworker/LEADworker 从 `art/sprites.json` 重新内联同步（本轮按规则未改 `index.html`）。

---

## 1. 产出文件清单（全部在 `art/` 内）

| 文件 | 类型 | 说明 |
|---|---|---|
| `art/build_frames.py` | 新增 | 多帧派生脚本（基于 sprites.json，确定性可复现）→ 写 frames.json + preview-frames.html |
| `art/frames.json` | 新增 | 5 只 × (idle 4 + attack 4 + hit 1) = **45 帧**，每帧 32×32 字符网格 + anchor |
| `art/preview-frames.html` | 新增 | 单文件离线预览，内联 frames 数据，64px(2×)/96px(3×)，pixelated，深色底 |
| `art/preview-frames.png` | 新增 | 预览页无头 Chrome 截图（1280×900 全页），供人眼验收 |
| `art/frames-verify.py` | 新增 | frames.json 校验器（标准库，10 项检查） |
| `art/build_sprites.py` | 改 | 加 `ANCHOR=(16,30)` + `align_anchor()` 整数平移对齐 + 输出 `anchor` 字段 |
| `art/sprites.json` | 改 | 每只加 `"anchor": [16, 30]`；网格按锚点平移（像素数/调色盘不变） |
| `art/sprites.json.bak-frames` | 备份 | 改动前原始 sprites.json（8085 B） |
| `art/verify.py` | 改 | 新增锚点检查（bbox 底边 30±1、|cx−16| ≤1、anchor 字段格式/取值） |

未动：`index.html`、`PROGRESS.md`、`art/preview.html`、`art/pixel-art-skill.md`、其它 BRIEF/DONE。
（`git status` 里 `PROGRESS.md` 的改动是**本轮之前就存在**的，非本轮产物。）

---

## 2. 锚点核对结果（改前不达标 → 平移对齐）

改前 5 只中只有 metal 的 cx 达标，底边 y 在 26~29 之间乱飘：

| id | 改前 bbox | 改前底边 / cx | 平移 | 改后 bbox | 改后底边 / cx |
|---|---|---|---|---|---|
| metal | (6, 1, 26, 29) | 29 / 16.0 | dx=+0 dy=+1 | (6, 2, 26, 30) | **30 / 16.0** |
| wood | (6, 1, 30, 29) | 29 / 18.0 | dx=−2 dy=+1 | (4, 2, 28, 30) | **30 / 16.0** |
| water | (5, 1, 29, 27) | 27 / 17.0 | dx=−1 dy=+3 | (4, 4, 28, 30) | **30 / 16.0** |
| fire | (7, 1, 30, 29) | 29 / 18.5 | dx=−2 dy=+1 | (5, 2, 28, 30) | **30 / 16.5**（容差内） |
| earth | (1, 8, 29, 26) | 26 / 15.0 | dx=+1 dy=+4 | (2, 12, 30, 30) | **30 / 16.0** |

- 只做整数平移，**未改任何造型/描边/调色盘**；每只平移前后非透明像素数完全相同
  （metal 471 / wood 505 / water 437 / fire 495 / earth 379），`align_anchor()` 内有 assert 防裁切。
- fire 的 bbox 宽 24（偶数），水平中心只能是 16.5，在规范 ±1 容差内。
- 四周留边仍 ≥1px（最贴边的是 earth，max x=30、max y=30）。

---

## 3. 帧设计（程序派生，全部脚底 y≈30，±1px）

| 状态 | 帧数 | 派生方式 |
|---|---|---|
| idle | 4 | `idle_0` 基础帧 / `idle_1` 呼吸上浮 1px（底边 29）/ `idle_2` 眨眼（眼白 4→描边 1）/ `idle_3` 点缀 5 上移 1px |
| attack | 4 | `attack_0` 蓄力后缩 1px + 压暗（3→2）/ `attack_1` 蓄力顶点 + 点缀发光（5→3）/ `attack_2` 前冲 1px + 亮部闪白（3→4）/ `attack_3` 前冲峰值（上移 1px）+ 点缀全亮（5→4） |
| hit | 1 | **纯白剪影：所有非透明像素 → 4（白），含 1 描边一起白化**（闪烁期不保留内部明暗，代码侧再配容器震动） |

- 字符仍只用 `. 1 2 3 4 5`，颜色全部来自 `sprites.json` 各物种 palette（**未新增颜色**）。
- 帧内水平位移 ±1px 是 attack 前冲/后缩的设计意图（cx 16→15 / 17），帧级校验放宽到 ±2px，底边严格 ±1px。
- 每只 9 帧 × 5 = 45 帧；帧间无重复帧（已用脚本比对相邻帧，0 处重复）。

---

## 4. 真实输出（贴原文摘要）

### `python art/verify.py`（39 项 OK，退出码 0）
```
[OK] metal: 四周留边 ≥1px, bbox=(6, 2, 26, 30)
[OK] metal: 锚点对齐 底部居中 bottom=30 cx=16.0
[OK] metal: anchor 字段 = [16, 30]
[OK] wood: 锚点对齐 底部居中 bottom=30 cx=16.0
[OK] water: 锚点对齐 底部居中 bottom=30 cx=16.0
[OK] fire: 锚点对齐 底部居中 bottom=30 cx=16.5
[OK] earth: 锚点对齐 底部居中 bottom=30 cx=16.0
[OK] 5 只主体色互不相同: metal=#94a3b8, wood=#4ade80, water=#38bdf8, fire=#f97316, earth=#b07d3f
结果: 全部校验通过（5/5 只精灵）
```

### `python art/build_frames.py`
```
metal  idle=4 attack=4 hit=1 合计=9
wood   idle=4 attack=4 hit=1 合计=9
water  idle=4 attack=4 hit=1 合计=9
fire   idle=4 attack=4 hit=1 合计=9
earth  idle=4 attack=4 hit=1 合计=9
总帧数: 45
[html] -> D:\Agent\pet-battle-game\art\preview-frames.html
```

### `python art/frames-verify.py`（24 项 OK，退出码 0）
```
[OK] 顶层含 5 个 id: metal, wood, water, fire, earth
[OK] metal: anchor=[16, 30]
[OK] metal: 帧数 idle=4 attack=4 hit=1
[OK] metal: palette 与规范 5 色一致
[OK] metal: 9 帧网格/基线/调色盘检查完成
...（wood / water / fire / earth 同上 4 行）
[OK] 可复现: build_frames.py 重算结果与 frames.json 完全一致
[OK] preview-frames.html 存在且内联 frames 数据 + image-rendering: pixelated
结果: 全部校验通过（5 只 × idle/attack/hit）
```
`frames-verify.py` 覆盖：JSON 合法 / 5 个 id / anchor 字段与取值 / 帧数区间（idle2~4、attack2~4、hit1）/
32×32 与字符合法 / 底边基线 29~31 / 像素数守恒（防越界裁切）/ palette 与规范 5 色一致 /
hit 帧纯白剪影 / 与 build_frames.py 重算结果逐字节一致 / preview-frames.html 内联数据。

### 预览页实测（无头 Chrome，非 `--version` 式自证）
```
sections(物种)=5 | canvas 总数=30 | 尺寸=[64, 96] | 最少非透明像素=1516 | JS 错误: 无
shot -> art/preview-frames.png
```
截图 `art/preview-frames.png` 已确认：5 个物种区、每区 idle/attack/hit 三态 × 64px/96px 两档、
深色底、像素清晰无模糊；hit 帧为白色剪影，idle/attack 帧与基础帧可区分且不突兀。

---

## 5. 未完成 / 限制 / 下一步

1. **`index.html` 内嵌 `SPRITE_DATA` 未同步**（见文首 ⚠️）：5 只精灵整体平移（dx/dy 见第 2 节表），
   需要 UIworker/LEADworker 从 `art/sprites.json` 重新内联；**在此之前线上画面仍是旧对齐**（视觉差异：精灵在地图/面板里略微偏移，最多 4px）。
2. 多帧动画**未接入代码**：`frames.json` 只落盘 + 预览；`index.html` 的待机呼吸/眨眼仍是 CSS + 派生帧，attack/hit 动画需代码侧按 `frames.json` 播放（建议 fps：idle 4 / attack 7 / hit 12，与预览页一致）。
3. 帧设计为**程序派生的机械位移 + 颜色重映射**，未做逐帧手绘；若后续要更强的攻击特效（拖影、粒子、拉伸），需要新增图元或在 `build_frames.py` 里扩变换（脚本已留好 `shift/remap/accent_shift/silhouette` 四个原语）。
4. 非整数倍显示（地图 marker 44px、玩家 26px、宠物面板 44px）属规范第 4 节遗留项，本轮未涉及。
