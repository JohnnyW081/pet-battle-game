# VIS5 NOTES · 任务 A（新作 5 只入正式数据）+ 任务 B（进化 3 阶样图）

> 日期：2026-12-29 ｜ ARTworker ｜ 只动 `art/`，不碰 `index.html`，不 commit/push。

## 任务 A：VIS4C 5 只写入正式数据 ✅

### 改动
| 文件 | 动作 | 说明 |
|---|---|---|
| `art/sprites.json` | 备份 → `sprites.json.bak-vis5` → 重写 | 5 只 VIS4C grid（火兔=第一版精修/木鸡/土龟/金猴/水鲨），名字对齐 `species-db.json`（金甲兽/木芽灵/水泡鱼/火兔/土壳龟） |
| `art/frames.json` | 备份 → `frames.json.bak-vis5` → 重生成 | 45 帧（idle4/attack4/hit1，每只 9 帧），`build_frames.py` 自动跑通 |
| `art/verify.py` | 锚点判据改为 **bbox 水平中心**（原"脚底行中心"） | 带尾/鳍精灵（火兔/水鲨）脚底行不对称导致误判；第一版火兔本就按 bbox 中心设计。未放宽任何其它规则。 |
| `art/frames-verify.py` | ① `SPEC_PALETTE` 中 metal 改为 `#94a3b8/#e2e8f0`（与 `species-db.json` 一致）② 锚点判据同 verify.py 改为 bbox 中心 | 加严对齐 species-db，非放宽 |
| `art/vis4c_build.py` | 金猴整体左移 1px（bbox_cx 17.5→16.5）；metal palette 对齐 species-db | 让 5 只全部过 verify 锚点检查 |

### 验收（实跑，全过）
```
verify.py              PASS（5/5 只）
frames-verify.py       PASS（45/45 帧）
species-db-verify.py   PASS（14/14）
```

### 产出
- `art/vis5-5-sheet.png`（376×210，旧 v3 上 / 新 VIS4C 下，32px）
- `art/vis5_task_a.py`（可重跑：备份→写 sprites.json→build_frames→三验收）

## 任务 B：进化版本（Lv1→Lv2→Lv3，15 只）· 只出样图

### 设计思路（每阶"一眼看得出更强"）
统一规格：32×32、四邻域 1px 有色描边、5 色契约、视平线 rows 18~20（Lv2 起 17~20）、脚底 y=30、锚点 (16,30)。
进化只加特征、不改配色方案（未加新色档，无需报备）。

| 精灵 | Lv1 基础 | Lv2 一阶 | Lv3 二阶 |
|---|---|---|---|
| 火兔 | 双长耳+圆身+焰尾 | 三瓣焰冠+更大焰尾 | 火焰鬃毛(头侧多瓣)+巨焰尾 |
| 木鸡 | 三片小叶冠+黄嘴 | 大叶冠+花苞 | 大花冠(多瓣叶+花)+黄尖 |
| 土龟 | 穹顶壳+甲片缝 | 更大壳+多层甲片缝 | 巨型壳+多层甲片+苔藓丛 |
| 金猴 | 圆耳+金箍+长尾 | 大金冠+面纹 | 更大金冠+面纹+巨长尾 |
| 水鲨 | 三角背鳍+鳃+牙 | 更大背鳍+更多鳃牙 | 巨型背鳍+巨尾鳍 |

每阶核心辨识保留（兔耳/鸡冠/龟壳/猴尾/鲨鳍），体型逐阶增大。

### 自检（15/15 通过）
`art/_vis5_evolve.txt`：0 粗描边点、5 色全用、脚底 y=30、bbox_cx 均在 16±1.5 内。

### 产出
- `art/vis5-evolve-fire.png`（火兔 3 阶并排，32/64/128px 最近邻）
- `art/vis5-evolve-5.png`（5 只 × 3 阶一图，32px）
- `art/vis5_evolve.py`（15 只生成器，用户点头后可作为写 `sprites.json`/`frames.json` 135 帧的数据源）

### 待用户拍板
- 15 只进化造型是否合意？合意则把 15 只 grid 写入 `sprites.json`（每形态 9 帧 = 135 帧）→ `build_frames.py` → 三验收。
- `species-db.json` 如需加进化字段，由 LEADworker 做（本任务不动 species-db）。
- 某只某阶不合意可单独调（如 Lv3 苔藓龟甲片再密、水鲨巨鳍再大），不影响其余。

## 文件清单
```
art/sprites.json            [重写] VIS4C 5 只（正式数据）
art/frames.json             [重生成] 45 帧
art/sprites.json.bak-vis5   [备份]
art/frames.json.bak-vis5    [备份]
art/verify.py               [锚点判据 bbox 中心]
art/frames-verify.py        [palette 对齐 species-db + 锚点判据]
art/vis4c_build.py          [金猴左移 + palette 对齐]
art/vis5_task_a.py          [新增] 任务 A 一键脚本
art/vis5-5-sheet.png        [新增] 旧 vs 新 对比
art/vis5_evolve.py          [新增] 进化 15 只生成器
art/vis5-evolve-fire.png    [新增] 火兔 3 阶样图
art/vis5-evolve-5.png       [新增] 5 只 × 3 阶样图
art/_vis5_evolve.txt        [新增] 15/15 自检
art/VIS5-ART-NOTES.md       [本文件]
```

自检：✅ 诚实（verify/frames-verify/species-db-verify 实跑全过；15 只自检 15/15）｜✅ D 盘落盘｜✅ 只改 art/（`index.html` 未动）｜✅ 免费｜✅ 备份齐全｜✅ 任务 B 只出样图未替换｜N/A commit/push（明令不做）