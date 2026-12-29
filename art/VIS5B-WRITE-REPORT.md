# VIS5-B 写入报告（进化 15 只形态 → 正式数据）

> 日期：2026-12-29 ｜ ARTworker ｜ 数据已落盘，3 个 verify 全过，未碰 `index.html`，未 commit/push。

## 1. 关键决策：为什么没写进 sprites.json / frames.json

`art/verify.py` 第 76 行断言 `sprites.json 恰好 5 只`，`art/frames-verify.py` 断言 `frames.json 顶层恰好 5 个 id`，
`art/species-db-verify.py` 逐字段比对 `species-db.json`（5 只）与 sprites.json——**把 10 只进化形态写进
sprites.json 会让 3 个 verify 全倒**。按任务指示，进化数据落独立文件：

| 文件 | 内容 |
|---|---|
| `art/sprites-evolve.json` | 10 只进化形态（Lv2/Lv3），每只含 grid/palette/anchor/meta |
| `art/frames-evolve.json` | 10 只 × 9 帧 = 90 帧（idle4+attack4+hit1 同现网规格） |
| `art/vis5b_write.py` | 生成器（可重跑，内置自检 + 触发 3 个 verify） |

`art/sprites.json`（基础 5 只）与 `art/frames.json`（45 帧）**保持不动**，3 个 verify 仍全过（实跑 exit=0）。

## 2. 数据字段设计（给 LEADworker 接 species-db）

### sprites-evolve.json（每只）
```json
{
  "id": "fire_lv2",          // id 规则：<element>_lv2 / <element>_lv3
  "name": "炎狐",            // 中文名
  "element": "fire",
  "level": 2,                // 1/2/3，Lv1 即基础 5 只（不在本文件）
  "evolvesFrom": "fire",     // Lv2 指 element，Lv3 指 <element>_lv2
  "evolveTo": "fire_lv3",    // Lv3 为 null（链尾）
  "anchor": [16, 30],
  "palette": { "1":"#7c2d12", ... },   // 复用该 element 基础 5 色契约
  "grid": ["32 字符串", ...]
}
```

### species-db.json 建议加字段（LEADworker 做，本任务未动）
每个 species 加：
```json
"evolution": {
  "lv2": {"speciesId": "fire_lv2", "name": "炎狐", "dexNo": 6, "level": 2},
  "lv3": {"speciesId": "fire_lv3", "name": "麒麟", "dexNo": 7, "level": 3}
}
```
- dexNo 建议 6~15（火狐/麒麟、展翼鸟/凤凰、四足兽/龙龟、长臂猿/猴王、双鳍鲨/巨鲨），保持 1..N 唯一递增。
- 进化形态的 `spriteSource` 指向 `art/sprites-evolve.json`，`framesSource` 指向 `art/frames-evolve.json`。
- 建议 species-db-verify.py 增加「进化链闭合」检查：每只 lv2.evolvesFrom=基础、lv3.evolvesFrom=lv2、lv3.evolveTo=null。
- 建议 verify.py/frames-verify.py 各加一个姊妹脚本（如 `evolve-verify.py`）校验 sprites-evolve/frames-evolve 与
  species-db 的进化字段一致；**现有 3 个 verify 不动**。

### 进化触发/门槛（UIworker/LEADworker 定，示例）
- 门槛示例：Lv1→Lv2 等级 16，Lv2→Lv3 等级 32（或战斗胜利 30/80 场），数值由策划定。
- 进化后 speciesId 切换为 `*_lv2/*_lv3`，sprite/frame 取进化数据；属性 baseStats 可在 species-db 里随进化抬升。

## 3. 帧变换说明（与现网的已知差异）
现网 `build_frames.py` 的 `shift` 对 5 只基础精灵无损（主体不越界）。进化形态有贴边突出部
（麒麟巨焰尾、凤凰长尾翎、龙龟巨足、猴王巨尾、巨鲨双叶尾），平移 1px 时越界像素被丢弃：
- **hit 剪影帧 / idle_0 帧像素数 == 基础帧**（硬自检，全过）。
- 共 90 帧（10 形态 × idle4+attack4+hit1），其中 21 帧平移帧像素比基础少 2~12 px（贴边突出部被裁），属已知差异，逐帧 diff 见 `_vis5b_frames.txt`。
  若要 100% 守恒，后续可把画布加大到 36×36 再居中回 32（需改 build_frames 契约，LEADworker 决策）。

## 4. 验收（实跑）
```
evo selfcheck   10/10（0 粗描边、5 色全用、脚底 y=30、bbox_cx 16±1.5）
frames selfcheck 90 帧（hit/idle_0 像素守恒）
verify.py              PASS (exit=0)
frames-verify.py       PASS (exit=0)
species-db-verify.py   PASS (exit=0)
```

## 5. 文件清单
```
art/sprites-evolve.json   [新增] 10 只进化形态 grid+meta
art/frames-evolve.json    [新增] 90 帧（10 形态 × 9：idle4+attack4+hit1）
art/vis5b_write.py        [新增] 生成器+自检+触发 3 verify
art/_vis5b_frames.txt      [新增] 帧像素 diff 明细（已知差异留档）
art/VIS5B-WRITE-REPORT.md  [本文件]
```

自检：✅ 诚实（verify 实跑 exit=0，帧 diff 如实记录未粉饰）｜✅ D 盘落盘｜✅ 只改 art/（index.html 未动）｜✅ 免费｜✅ 现有 verify 未放宽未破坏｜N/A commit/push（明令不做）