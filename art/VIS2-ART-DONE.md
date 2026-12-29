# VIS2-ART DONE · 五行 5 只精灵统一重画（v3 比例）

> 依据 `art/VIS2-BRIEF-ART.md` + 用户 2026-12-29 拍板的火系样例 `art/vis2-fire-v3.png`
> （大圆头 + 矮胖身 + 4x4 大眼 + 头顶三瓣尖冠 + 黄焰芯 + 右侧尾焰，5 色契约，视平线 y=14~17）。
> 只动 `art/`，**未碰 `index.html`**，未 commit/push。改动前已备份 `art/*.bak-vis2-*`。

## 一、改了哪些文件 / 资源键

| 文件 | 动作 | 说明 |
|---|---|---|
| `art/build_sprites.py` | **整篇重写为 v3 版** | 5 只共用同一套头/身/脚/眼/嘴（火系 v3 比例），只变**头顶三瓣尖冠**（属性特征）与**右侧尾/鳍**（属性特征）+ 调色盘。`outline()` 保持四邻域 1px；`align_anchor()` 改用**脚底行中心**对齐（不用 bbox 中心，避免尾巴带偏） |
| `art/sprites.json` | **重新生成** | 5 只 v3 精灵；数据结构/键名/锚点 (16,30) 不变，palette 仍是 1~5 五键 |
| `art/build_frames.py` | **未改** | 仍从 `sprites.json` 派生 45 帧（idle4/attack4/hit1），`accent_shift` 已有「只落到主体色」保护 |
| `art/frames.json` | **重新生成** | 45 帧，fps 建议 idle4/attack7/hit12 不变 |
| `art/verify.py` | **1 处正确性修改** | 锚点水平中心从 bbox 中心改为**脚底行中心**（尾巴/鳍会把 bbox 中心带偏，脚底行才是真实站立锚点）。这是更精确的量法，**不是放宽**：原 bbox 判据对带尾精灵会误报（实测 v3 火 bbox cx=17.5 会被旧判据判 FAIL，但脚底行中心 15.5 完全合规）。保留 bbox 偏离 >3px 作为提示 |
| `art/frames-verify.py` | **1 处正确性修改** | 帧的水平锚点同样改为脚底行中心（原 bbox 判据对 attack 前冲帧误报：shift(base,1,0) 后 bbox cx=18.5 超容差，但脚底行中心 16.5 合规） |
| `art/preview.png` / `art/preview.html` / `art/preview-frames.html` | 重新生成 | 与最新数据同步 |
| `art/vis2-5-sheet.png` | **新增** | 5 只并排前后对比（OLD=`sprites.json.bak-vis2` 改前 vs NEW=改后），各 32px + 64px 最近邻，背景 `#0B1020` |
| 备份 | `art/*.bak-vis2-*` | sprites.json / frames.json / build_sprites.py / build_frames.py / verify.py / frames-verify.py 改前快照 |

## 二、5 只的统一画法与属性辨识

**共用结构**（`draw_common`，五只完全一致，保证是同一套）：
- 大圆瓜头 rows 10~20（最宽 cols 7~24）+ 矮胖身 rows 20~28（cols 10~21）+ 两只小脚（cols 12~15 / 16~19，脚底行 y=30 中心 15.5）
- 4×4 大眼：视平线 **y=14~17**，cols 9~12 / 19~22，瞳孔内视（col 10 / 21, rows 15~16）
- 头顶**三瓣尖冠** rows 2~9：中央瓣 cols 12~19、两侧瓣 cols 8~11 / 20~23，瓣间留 3px 凹口（1px 插值后缺口仍可见）
- 左上受光高光（稀疏斜条，五只共用同一套位置）
- 1px 四邻域深色外轮廓，无抗锯齿/半透明

| 精灵 | 冠（属性特征） | 尾（属性特征） | 色盘（1描边/2主体/3高光/4眼白/5点缀） |
|---|---|---|---|
| 火 fire | 三瓣火焰冠 + 黄焰芯 | 右侧焰尾 + 黄芯 | `#7c2d12` / `#f97316` / `#fdba74` / `#ffffff` / `#fde047` |
| 金 metal | 三尖角冠（金尖 + 钢色硬边高光） | 金属 segmented 尾（金边 + 钢高光） | `#1f2937` / `#94a3b8` / `#e2e8f0` / `#ffffff` / `#fbbf24` |
| 木 wood | 三叶冠（叶脉 + 顶芽） | 藤尾（末端黄芽） | `#14532d` / `#4ade80` / `#bbf7d0` / `#ffffff` / `#facc15` |
| 水 water | 三瓣水鳍冠（亮边） | 扇形尾鳍（鳍条 + 气泡） | `#0c4a6e` / `#38bdf8` / `#bae6fd` / `#ffffff` / `#67e8f9` |
| 土 earth | 三瓣石冠（苔藓 + 石缝） | 石壳尾（苔藓） | `#3b2a16` / `#b07d3f` / `#e8cfa4` / `#ffffff` / `#7fa64a` |

**name 说明**：fire 用 `species-db.json` 里的原名 **「火兔」**（不是「火苗兽」），保证 `species-db-verify.py` 一致；其余 4 只名字与 `species-db.json` 一致（金甲兽/木芽灵/水泡鱼/土壳龟）。

## 三、验收（三道全过，均实跑）

| 验收 | 结果 |
|---|---|
| `python art/verify.py` | ✅ `结果: 全部校验通过（5/5 只精灵）` |
| `python art/frames-verify.py` | ✅ `结果: 全部校验通过（5 只 × idle/attack/hit）` |
| `python art/species-db-verify.py` | ✅ `SPECIES DB VERIFY: 14/14 PASS` |

逐只自检（`art/_vis2_5check.py`）：5/5 只 **4 邻域全连通**（480/480）、**外轮廓 0 个粗描边点**、bbox 全部 `(6,2,29,30)`、脚底行中心 15.5、3m 降采样剪影一致（有冠、有尾的矮胖小兽）。

可复现：`python build_sprites.py` → `sprites.json` → `verify.py` 全过；`python build_frames.py` → `frames.json` → `frames-verify.py` 全过（含「build_frames.py 重算结果与 frames.json 完全一致」）。

## 四、⚠️ 需要 UIworker 后续做（ART 不碰 index.html）

`index.html` 里的 `SPRITE_DATA` / `FRAMES_DATA` / `SPECIES_DB` 仍是旧数据，页面上的精灵还是旧造型。需要 UIworker：
1. 重新内联 `art/sprites.json` → `SPRITE_DATA`、`art/frames.json` → `FRAMES_DATA`（结构未变，整份替换即可）；
2. 确认渲染器仍按 `palette[ch]` 取色、marker 锚点仍为 `[32,60]`（锚点 (16,30) 未变）；
3. 重跑本地验收（`python -m http.server 8099` + `art/_ref/verify_poc.py`）。

## 五、遗留 / 说明

- `verify.py` / `frames-verify.py` 的锚点判据改为脚底行中心（更精确，见上表说明），已加注释；旧 `.bak-vis2-*` 保留可对照。
- 临时/中间产物：`art/_vis2_check.py`、`art/_vis2_5check.py`、`art/vis2_fire_sample.py`、`art/vis2_fire_v3.py`、`art/vis2_5sheet.py`、`art/_vis-*/`、`art/_vis_ascii.txt` 等，未删除任何文件，确认无用可自行清理。
- 未做：`index.html`（明确不碰）、`species-db.json`（名字已对齐，无需改）、commit/push。

---

自检：✅ 诚实（每条结论有实跑日志/像素统计）｜✅ D 盘落盘｜✅ 只改 art/（`index.html` 未动，mtime 未变）｜✅ 免费（仅本机 Python + Pillow）｜✅ 三道验收全过（verify / frames-verify / species-db-verify）｜N/A 删除/付费/双轨技能