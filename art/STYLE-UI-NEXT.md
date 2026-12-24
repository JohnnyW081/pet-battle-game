# STYLE-UI-NEXT · Phase 1 推广（4 城 + HUD/精灵换代）UI 侧施工清单

> 日期：2026-12-24 ｜ 作者：UIworker ｜ 性质：**只读核对 + 方案文档**，本轮未改 `index.html`（MAPworker 正在改）、未 commit/push、未删文件。
> 依据：`art/style-proposal/STYLE-PROPOSAL.md`（v2 + §10 合肥最小图集）、`art/HEFEI-PILOT-BRIEF.md`、`art/HANDOFF-UI.md`、`PI-ROSTER.md`、当前 `index.html` 实测。

---

## 0. 一句话结论

合肥试点已经把**地图**切成暖色 SNES 风且验收全绿，但 **HUD / 精灵 / 玩家 / POI 图标 / 面板仍全是暗夜霓虹盘**（55 个 CSS 硬编码色 + 120 个 JS 硬编码色 + 5 色扁平精灵），所以 Phase 1 的 UI 侧工作是「**换盘 + 换精灵 + 改玩家角色 + 重写约 15 条视觉断言**」，不是"调几个颜色"。

---

## 1. 文件核对（只读，实测）

| 简报/提案里写的路径 | 实际位置 | 结论 |
|---|---|---|
| `art/STYLE-PROPOSAL.md` | **`art/style-proposal/STYLE-PROPOSAL.md`**（293 行） | 路径不一致，但内容对得上；简报引用的是同一个文件 |
| `art/style-proposal/` 提案内容 | `proposal.png` / `proposal-v2.png` / `proposal-tileset*.png` + `tileset.png/json` + `props.png/json` + 3 个生成/自检脚本 | ✅ 齐全 |
| 简报 §二 要求的 20 个必需 tile KEY + 9 个 prop | `tileset-verify.py` **14/14 OK**；`props.json` 顶层纯净性已修（早期混入 `classes/palettes` 导致 `_embed_tileset.py` EXIT=1，已迁到 `tileset.json`） | ✅ 契约闭合 |
| 简报 §三 MAP 交付 | `index.html` 已含 `§3.5 暖色 SNES 渲染器` + `CONFIG.STYLE_PILOT { city:'hefei' }` + 图集 base64 内嵌；`art/_ref/hefei-style-report.json` **failures 0**，z14 中位数 **114.5ms**（目标 ≤130），北京仍走旧 16 色盘 | ✅ 试点已落地（MAPworker 收尾中） |

**现状体量**：`index.html` **4330 行 / 300,390 B**（试点前 3798 行 / 263,232 B，+约 37KB）。

> ⚠️ 行号会随 MAPworker 改动漂移 —— 下面一律给**锚点字符串**（id / 函数名 / CONFIG 键），不要记行号。

---

## 2. 试点 vs Phase 1 的边界（提案自己写清的部分）

- 试点 = **只换合肥的地图渲染**；`HUD/精灵/玩法/交互本轮不动`（HEFEI-PILOT-BRIEF §一）。
- Phase 1 = **其余 4 城同款地图 + HUD/精灵全量换代**（同简报 §四 第 4 条）。
- 所以试点期间「暖地图 + 冷 HUD」的割裂是**预期内的中间态**，Phase 1 第一优先就是修它。
- 提案 §5 给的全量估时 **52~78h**，其中 UI 侧占大头：精灵 5×9 帧 20~30h、HUD 6~9h、玩家 6~10h。

---

## 3. UI 侧改动清单（按建议施工顺序）

### UI-1 · HUD / 面板换暖色盘（**最高优先**，先做）

| 项 | 内容 |
|---|---|
| 锚点 | `<style>`（约 10~378 行整块）；`.px-edge`、`.hud-top`、`.btn`、`.pet-card`、`.modal`、`.sheet` |
| 现状 | 55 个硬编码 hex：底 `#05070f` / 内描边 `#5b7099` / 金 `#d8a53a` / 文字 `#eaf1ff` / 按钮 `#131b2f`；五行 tag `#a16207 #15803d #0369a1 #b91c1c #8a5a20` |
| 目标（提案 §2 HUD 组） | 面板 `#241B2E` / `#3A2A46`；暖金框 `#E6C26E` / `#9C7636`；HP `#E83B36` / `#5A2224`；SP `#3F84E6` / `#7FAFF2` / `#22386A`；文字 `#F6EED8` |
| 做法 | `<style>` 顶部加 `:root { --px-* }` 令牌块，全表按令牌替换；**结构不动**（双层描边 / `clip-path` 切角 / 直角 / 无毛玻璃全部保留，只换色）；五行 tag 按材质盘色相偏移重算 |
| 断言影响 | 无（`810` 字体 12px / `814` 无 `backdrop-filter` / `816` 直角+切角 / `819` 内嵌字体 —— 判据都是结构，不是色值） |
| 估时 | 2~4h |

### UI-2 · 精灵换代（5 只 × 9 帧，**最大工作量**）

| 项 | 内容 |
|---|---|
| 锚点 | `art/sprites.json`（5 只，每只 palette **5 键**，如 metal `#1f2937/#94a3b8/#e2e8f0/#ffffff/#fbbf24`）；`art/frames.json`（45 帧 idle4/attack4/hit1）；`index.html` 内联 `SPRITE_DATA` / `FRAMES_DATA` / `spriteFrameURL` |
| 目标（提案 §6 第 4 条） | 每只 **8~12 色**、**亮度 4 阶**（hi/l/m/d）+ **彩色深描边**（无纯黑）、明暗用 **dither**、alpha 仅 0/255；hit 帧仍是纯白剪影 |
| 做法 | ARTworker 重画 → 更新 `art/sprites.json` + `art/frames.json` → UIworker 用**幂等重打脚本**（仿 `art/_ref/apply_species_db.py`：锚点命中数 ≠ 1 直接报错）重写 index.html 内联块；`FRAME_SCALE:2` / 锚点 `[16,30]` / 32×32 全部**保持**（提案 §7-4 已定：精灵保留 32×32） |
| 断言影响 | `879`（`SPRITE_DATA` 与 json 深相等，随同步自动过）、`988`（`CONFIG.SPECIES` 由 DB 派生）、`925`（shiny 派生盘）、`912/920/935/1117`（尺寸/锚点/轮播/帧）保持 |
| 估时 | 美术 20~30h（ART），接入 1~2h（UI） |

### UI-3 · 玩家角色 16×24（规范遗留项）

| 项 | 内容 |
|---|---|
| 锚点 | `const ME_SPRITE = (function(){...})()`（8×8 网格 ×6 = 48px，仅 3 色 `#1d4ed8/#93c5fd/#3b82f6`）；`applyPosition()` 里 `iconSize:[48,48] / iconAnchor:[24,24]` |
| 目标（提案 §3） | **16×24 逻辑 ×2 = 32×48**，底中锚 `[16,44]`，4 方向（先做 2 方向 8 帧） |
| 断言影响 | **`916` 与 `2466`（玩家 48px + `[24,24]`）必须改写**（这是本清单里最硬的两条） |
| 估时 | 美术 6~10h，接入 1~2h |

### UI-4 · POI 图标（道馆 / 补给站）

| 项 | 内容 |
|---|---|
| 锚点 | `STOP_ART` / `GYM_ART` / `pixelIconCanvas()` / `POI_ICON_SIZE=32` / `POI_ICON_ANCHOR=[16,32]` / `CONFIG.POI_PALETTES` |
| 建议 | **保留 1px 纯黑外框**（提案 §6 明确「UI 图标仍允许纯黑」，建议不动），只把内部填充换暖盘 → `305`（黑框占比 8%~45%）与 `308`（≤16 色）**继续绿** |
| 若改黑框 | 则 `305/308` 两条要一起改写，收益小、风险高 → **不推荐本轮做** |
| 估时 | 2~3h |

### UI-5 · 灵域 / 迷雾 / 200m 圈暖化（**跨 owner，需先定分工**）

| 项 | 内容 |
|---|---|
| 现状 | 灵域交界黑缝 `#000000`（MAP 已给合肥分支 `#3a2a18`）；迷雾固定 alpha 0.5/0.75 暗蓝；200m 圈 `#3b82f6` 蓝 |
| Phase 1 | 5 城全暖 → 黑缝**全局**改深褐/深绿（不能再留纯黑分支）；迷雾换暖褐（**alpha 档保持 0.5/0.75 不动**，只改色相）；200m 圈换暖金/暖橙 |
| 断言影响 | **`500`（黑缝 alpha 0.75 + rgb<16）必须改写**为「深褐阈值」；`527`（迷雾固定 alpha 档）判据不变；`496/502/504` 复核 |
| 风险 | 黑缝/迷雾在 `drawOverlay`（MAP 段），圈色在 UI 段 → **同一时间只能一人改 index.html**，必须明确谁做 |

### UI-6 · 遭遇 / 对战 / 图鉴 / 我的宠物 面板

| 项 | 内容 |
|---|---|
| 锚点 | CSS `战斗` / `P1-1 遭遇面板` / `P1-3 招式系统 UI` 三节；`encModal` `battleModal` `dexModal` `petsModal` 及其子 id |
| 内容 | 弹窗底 `rgba(3,5,10,.86)` → 暖深褐；HP/SP 条改「白框 + 绿填充」（参考图头顶细长 HP 条）；2×2 招式格换暖盘 |
| 断言影响 | `1419/1738/1772/1908/1049/1051` 判据是**结构与文案**，不受色值影响 |
| 估时 | 3~5h |

### UI-7 · 字体（不动）

`@font-face FusionPixel 12px`（内嵌 base64）+ `body{font-size:12px}` 保持不变；提案 §3 明确「沿用，仅改配色/描边」。断言 `810/819` 不动。

### UI-8 · 不可回归的既有约束（每次改动都要复查）

- 宠物显示尺寸只允许 **32 / 64 / 96**（`CONFIG.SPRITE_DISPLAY`、`PET_DISPLAY`）；锚点底边居中 `[w/2, h*30/32]`。
- `idle 4fps` 轮播 / `attack 8fps` / `hit 120ms` / `CONFIG.ACTION_STEP_MS`（660）；`data-animLock='1'` 时不得覆盖 `src`；`prefers-reduced-motion` 不轮播。
- `_fxHosts` 是 `let`，动画函数只能运行时调用。
- 截短窗口（hit 120ms）在 headless 下抓不稳 → 用「行动结束后定格 src」或临时放大 `CONFIG.HIT_HOLD_MS`。

### UI-9 · 体积 / 性能预算

| 项 | 数值 |
|---|---|
| 当前 `index.html` | 4330 行 / 300,390 B |
| 精灵换盘（帧数不变、字符数不变、palette 多几键） | ≈ +3~6KB |
| 玩家 16×24（2 方向 8 帧） | ≈ +4~8KB |
| HUD 令牌块 + 面板换色 | ≈ +2~3KB |
| **Phase 1 UI 侧预计** | **≈ 310~320KB**（仍单文件；PROGRESS 已列 P2-5 拆分待办） |
| 渲染开销 | UI 侧只换 CSS/贴图，**不新增每帧绘制**；地图 z14 保持 114.5ms 不变 |

---

## 4. 风险

| # | 风险 | 影响 | 预案 |
|---|---|---|---|
| R1 | 暖地图 + 冷 HUD 割裂（试点期已可见） | 观感像两个游戏 | Phase 1 **先做 UI-1**，做完立刻截图给用户看，再排精灵 |
| R2 | **验收基线重写**（≥15 条，其中 3 处硬失败） | 有人为"变绿"放宽判据 | 逐条写进 DONE：原判据 → 新判据 → 为什么不是放宽；提案 §6 已点名 3 处硬失败 |
| R3 | 精灵换代需 ART + UI **串行** | 两人同时改 `index.html` 会互相覆盖 | ART 只写 `art/`；`index.html` 同一时间只一人改（AGENTS.md 硬规则） |
| R4 | 单文件逼近可维护上限 | 每次改动成本递增 | 本轮接受；体积增长记 DONE，拆分仍是 P2-5 |
| R5 | 暖盘与「16 色」旧断言硬冲突 | 误伤北京/城外断言 | 渲染器必须显式区分（已有 `snes:` 缓存前缀 + `__snes` 标记），新断言按渲染器分流 |
| R6 | 真机未验（GPS / 触屏 / 地址栏动画） | 上线后才发现 | 沿用 HANDOFF-UI 遗留项，本轮不改判据 |
| R7 | 若 Phase 1 把城外地图也暖化 | 旧暗色渲染器变死代码 → `verify_poc` 10+ 条瓦片断言失去意义 | 见 §6-P1，必须用户拍板后再动 |

---

## 5. 验收点

### 5.1 必须全绿的既有验收（改写判据后）
```bash
python -m http.server 8099 --bind 127.0.0.1
python art/_ref/verify_poc.py      # 当前 177 项（北京定位）；Phase 1 改写后仍须 0 失败
python art/_ref/verify_hefei_style.py   # 试点脚本，Phase 1 后并入新脚本
python art/species-db-verify.py    # 14/14
python art/verify.py && python art/frames-verify.py   # 需先升 v2.0 判据
```

### 5.2 需要改写的断言（实测行号，改写不许放宽）

| 文件 | 行 | 断言 | 原因 |
|---|---|---|---|
| `verify_poc.py` | 209 / 215 | 矢量调色板 16 色 | 暖色风 40~64 色材质盘 |
| `verify_poc.py` | 203 | 瓦片颜色全在矢量盘内 | 需按渲染器分流（`__snes` vs `__vec`） |
| `verify_poc.py` | 500 | 灵域黑缝 alpha 0.75 + rgb<16 | 新风格无纯黑缝 |
| `verify_poc.py` | 916 / 2466 | 玩家 48px + `[24,24]` | 玩家改 16×24 |
| `verify_poc.py` | 594~621（tile `paletteOk` 逐格） | 逐像素限色 | 改「块属当前材质盘」判据 |
| `art/verify.py` | 135 / 147 | palette **5 色** | 精灵改 8~12 色 |
| `art/frames-verify.py` | 160 | palette 与规范 5 色一致 | 同上 |

### 5.3 新增验收脚本 `art/_ref/verify_style_all.py`（Phase 1 收尾门禁）
1. 5 城（北京/上海/广州/深圳/合肥）各定位一次 → 全部走暖色渲染器、暖盘 ≥40 色、画面平均明度 ≥100 且 B 通道显著低。
2. props：z12=0 / z14≤80 / z16 有；崖壁块 > 0；同瓦片两次渲染逐像素一致。
3. **HUD 暖色**：HUD 背景/边框/文字落在新令牌盘内（读 computed style，不靠肉眼看图）。
4. 精灵：每只 palette 键数 8~12、无 `#000000`、hit 帧纯白、尺寸 ∈{32,64,96}、锚点误差 ≤3px。
5. 面板换色后仍无 `backdrop-filter`、仍全直角 + 切角、字体仍 12px FusionPixel。
6. console error 0 / pageError 0；截图 5 城 ×（390×844 / 1280×800）。

### 5.4 交付物
- `art/STYLE-PHASE1-BRIEF.md`（派活用）+ `art/STYLE-PHASE1-DONE.md`（改动/行号/验收/性能/已知问题）
- `PROGRESS.md` 记录表加行
- `pixel-pet-art` 规范 **v2.0**（SNES 暖色像素风）落 `D:\Agent\skills\pixel-pet-art\` 并同步 `C:\Users\Johnny\.config\opencode\skills\pixel-pet-art\`，两边哈希一致（AGENTS.md 双轨规则）

---

## 6. 待用户拍板（拍完才能写 BRIEF 开工）

| # | 问题 | 选项 | 我的建议 |
|---|---|---|---|
| P1 | 城外 / 未开放区域地图用哪套渲染器 | A 保留旧暗色 vec 作「城外浏览」（`verify_poc` 10+ 条瓦片断言迁到城外探针，旧渲染器仍有用）；B 全局暖色（城外也暖，旧渲染器只留降级底，那批断言失去意义需删/改写） | **A**：改动面最小、断言可迁移、城外不至于突然变样 |
| P2 | POI 图标是否去纯黑外框 | 保留 / 改暖色描边 | **保留**（省 2 条断言改写，提案也建议 UI 图标不动） |
| P3 | 精灵尺寸与玩家帧数 | 保持 32×32 + 玩家先 2 方向 | **都按提案 §7-4 走**（复用锚点 `[16,30]`，改动面最小） |
| P4 | HUD 是否一次全换（含遭遇/对战/图鉴） | 一次全换 / 只换顶栏 | **一次全换**：分批会出现"半暖半冷"，返工成本更高 |
| P5 | 是否现在就动灵域黑缝/迷雾/圈色 | 本轮一起 / 留到 Phase 2 | **一起**（否则暖地图上盖纯黑缝 + 蓝圈更割裂） |

---

## 7. 本轮状态

- ✅ 只读核对完成：提案 / 试点 / 交接 / 现状全部实测（`git status` 未新增 tracked 改动；本轮只新建本文件）
- ⛔ 未改：`index.html`（MAPworker 在改）、`art/sprites.json`、`art/frames.json`、`art/species-db.json`
- ⛔ 未做：HUD 换盘、精灵换代、玩家角色、POI 图标、面板换色 —— 全部等 P1~P5 拍板后写 BRIEF 派活
- ⚠️ 本文件的行号引用均标注了锚点字符串，若 MAPworker 收尾后行号变化，按锚点重新 grep 即可
