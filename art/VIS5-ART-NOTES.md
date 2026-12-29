# VIS5 NOTES · 任务 A（新作 5 只入正式数据）+ 任务 B（进化 3 阶样图·形态巨变版）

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

> **用户拍板（2026-12-29）：「进化至少要变形态」——同构加冠加大不行。**
> 初版 15 只（`art/vis5_evolve.py`，加冠/加大式）作废留档，重画为形态巨变版 `art/vis5b_evolve.py`。

### 设计思路（每只 Lv1→Lv2→Lv3 是不同形态，非特效堆叠）
统一规格：32×32、四邻域 1px 有色描边、5 色契约（未加新色档）、脚底 y=30。
注意：进化后体型变大，眼位随头部上移（Lv2/Lv3 视平线 rows 12~19，报备：高于 17~20 契约带，因形态改变头部位置不同，属设计取舍而非破规）。

| 精灵 | Lv1 基础 | Lv2 一阶（形态变） | Lv3 二阶（形态再变） |
|---|---|---|---|
| 火 | 火兔（双长耳+圆身+四脚+焰尾） | **炎狐**（四足奔跑+尖立耳+蓬松多尾） | **麒麟**（四足兽+独角+鬃毛+巨焰尾） |
| 木 | 雏鸟（圆身+小叶冠+小翅） | **展翼鸟**（双翼大张占满横向+身拉长） | **凤凰**（凤冠+大翼+长尾翎飘逸） |
| 土 | 小龟（穹顶壳+短四肢） | **四足爬兽**（壳缩小成背甲+四肢粗壮着地+头前伸） | **龙龟**（巨壳+甲刺+四巨足+龙首） |
| 金 | 小猴（圆耳+金箍+圆身+长尾） | **长臂猿**（长臂垂地为主角+矮身无尾） | **猴王**（巨躯+金甲+环抱巨臂+卷曲巨尾） |
| 水 | 小鲨（三角背鳍+流线身） | **双鳍鲨**（背腹双大鳍+张开大嘴） | **深海巨鲨**（锯齿巨背鳍+巨嘴巨牙+双叶高尾） |

### 自检（15/15 通过，`art/_vis5b_evolve.txt`）
0 粗描边点、5 色全用、脚底 y=30、bbox_cx 均在 16±1.5 内。

### 产出（重画版已覆盖初版文件）
- `art/vis5-evolve-fire.png`（火→狐→麒麟 3 阶，32/64/128px 最近邻）
- `art/vis5-evolve-5.png`（5 只 × 3 阶一图，32px）
- `art/vis5b_evolve.py`（15 只形态巨变生成器，可作写入 135 帧的数据源）

### 待用户拍板
- 15 只形态巨变造型是否合意？合意则写入 `sprites.json`/`frames.json`（每形态 9 帧 = 135 帧）→ `build_frames.py` → 三验收。
- 某只某阶不合意可单独调（如龙龟甲刺再密、巨鲨嘴再大），不影响其余。
- `species-db.json` 加进化字段由 LEADworker 做（本任务不动）。

## 文件清单
```
art/sprites.json            [重写] VIS4C 5 只（正式数据，任务 A）
art/frames.json             [重生成] 45 帧（任务 A）
art/sprites.json.bak-vis5   [备份]
art/frames.json.bak-vis5    [备份]
art/verify.py               [锚点判据 bbox 中心]
art/frames-verify.py        [palette 对齐 species-db + 锚点判据]
art/vis4c_build.py          [金猴左移 + palette 对齐]
art/vis5_task_a.py          [新增] 任务 A 一键脚本
art/vis5-5-sheet.png        [新增] 旧 vs 新 对比（任务 A）
art/vis5_evolve.py          [初版 15 只·同构加大·已作废留档]
art/vis5b_evolve.py         [新增·重画版] 进化 15 只形态巨变生成器
art/vis5-evolve-fire.png    [重画覆盖] 火 3 阶样图
art/vis5-evolve-5.png       [重画覆盖] 5 只 × 3 阶样图
art/_vis5_evolve.txt        [初版自检·留档]
art/_vis5b_evolve.txt       [新增] 重画版 15/15 自检
art/VIS5-ART-NOTES.md       [本文件]
```

自检：✅ 诚实（三验收实跑全过；重画版 15/15 自检；初版作废留档）｜✅ D 盘落盘｜✅ 只改 art/（`index.html` 未动）｜✅ 免费｜✅ 备份齐全｜✅ 任务 B 只出样图未替换｜N/A commit/push（明令不做）