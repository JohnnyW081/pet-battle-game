# UI 抛光（第 2 步）· 完工报告

> 日期：2026-12-21　执行：UIworker（依据 `art/UI-BRIEF.md`，接 `art/MAP-POLISH-DONE.md` 之后）
> 状态：**本地改好并验收通过，未 commit / 未 push / 未碰线上**
> 改动文件：`index.html`（1611 → **2032 行**，75,691 → **124,303 字节**）+ 备份 `index.html.bak-ui` + `art/` 下验证产物
> 未改动（可 `git status` 核对）：`ART-RESEARCH.md`、`GAMEPLAY-ANALYSIS.md`、`DESIGN.md`、`ROADMAP.md`、`art/sprites.json`、其它 BRIEF/DONE 文档、上一步的 `art/map-polish*.png`

---

## 一、改了什么

### A. 统一「像素/掌机 HUD」语言（去毛玻璃）

| 项 | 改前 | 改后 |
|---|---|---|
| 毛玻璃 | `.btn` / `.hud-bottom` / `.modal` 三处 `backdrop-filter: blur()` | **全部删除**，modal 只用 `rgba(3,5,10,.86)` 实色 |
| 圆角 | 8–16px + `#locateBtn` 圆形 | **全部 `border-radius:0`** |
| 边框语言 | 1px 半透明描边 | **双层像素描边**：外 2px `#05070f` border + 内 2px 亮色 `inset box-shadow` + 内 2px 底色阶梯；面板/弹窗用 **4–6px `clip-path` 阶梯切角** |
| 按钮 | 渐变蓝 `linear-gradient(180deg,#3b82f6,#1d4ed8)` + `:active scale(.96)` | 实色 `#131b2f` + 金色内框（primary）+ **`:active translate(1px,2px)` 像素按压**（位移 1–2px，无平滑过渡） |
| 配色 | 五行色偶尔整块铺 | 五行色只做**徽章/小标/高光点缀**（`.ctr`、`.type-tag`、`.dot`），底色统一暗夜 `#05070f` |
| 覆盖范围 | — | 顶栏 HUD / 底部抽屉 / 图鉴 / 我的宠物 / 对战弹窗 / toast / banner / Leaflet popup **全部同一套** |

**像素字体**（可离线、可 file://）：

| 项 | 值 |
|---|---|
| 字体 | **Fusion Pixel 12px Monospaced SC**（缝合像素字体，TakWolf） |
| 许可 | **SIL OFL-1.1**（`Copyright (c) 2022, TakWolf`，保留字体名 "Fusion Pixel"） |
| 来源 | `@fontsource/fusion-pixel-12px-monospaced-sc@5.3.1`（npm，含 OFL 全文） |
| 处理 | `pyftsubset` 按页面实际用到的 **699 个字符**子集化 → woff2 **22,952 字节** → base64 **30,604 字符**内嵌进 `index.html`（`<!--PX-FONT-START-->` 之间） |
| 落盘留档 | `art/_ref/fonts/fusion-pixel-12px-monospaced-sc.woff2`（原字体 609KB）、`subset.woff2`、`subset-chars.txt`、`LICENSE-OFL-1.1.txt` |
| 兜底 | `font-family:'FusionPixel','Courier New',ui-monospace,monospace`（字体加载失败自动退等宽） |
| 副作用 | 体积从 75.7KB → 121KB（+45KB，其中 30KB 是字体 base64），无新增外部请求 |

**底部「附近宠物」卡片**：

1. **克制小标**：相对当前出战宠显示 `克`（绿 `#4ade80`）/ `被克`（红 `#f87171`）/ `平`（灰 `#7c8db3`），用 `typeMult(出战属性, 该宠属性)` 计算，与对战伤害表同源。
2. **距离分层**：`<50m` → `近`（最亮）/ `50–120m` → `中` / `>120m` → `远`（最暗），卡上带 `data-dist` 原始米数供验收。
3. **点击**：仍居中到该宠物（`setView` + 至少 z17），并给它的 marker 加 `.hl` → **box-shadow 高亮环**动画 1.2s；卡片同时置 `.sel`。

### B. 动效与反馈（全部代码实现，零新美术素材）

| 动效 | 实现 | 性能/礼仪 |
|---|---|---|
| **待机呼吸** | `@keyframes idleBob`：1px 上下（`steps(1)` 跳帧，不做平滑），2.2–2.8s 周期；挂在 marker / 附近卡片 / 我的宠物 / 图鉴 / 对战精灵 | 纯 CSS transform；`prefers-reduced-motion` 下 `animation:none` |
| **待机眨眼** | 从现有 32×32 网格派生第二帧：把白色眼睛像素 `4` 临时替换成描边色 `1`（`spriteDataURL(sp, true)`，**未改 `art/sprites.json`**）；每 3.6s 眨 130ms，只改 `img.src`（dataURL 已缓存），页面不可见时跳过 | 一个 `setInterval`，不重建 DOM、不碰 overlay |
| **受击** | 受伤方容器 `.hit`：精灵 `hitFlash`（`brightness(2.2) saturate(0)` 120ms）+ 容器 `hitShake`（translateX ±3px，steps 跳帧 260ms） | CSS 动画，无 JS 逐帧 |
| **伤害飘字** | `.dmg-float`：普通白 / 克制金（`strong`，16px）/ 被抵抗灰（`weak`），从精灵上方上浮 26px 渐隐 800ms（`steps(8)` 像素跳帧） | 一次性 DOM，900ms 后自动移除 |
| **胜利/升级** | 对战面板内 `#battleBanner` 金框横幅（`胜利！+40 EXP · 升级！`）+ 己方精灵 `victoryJump` 跳 8px ×3；道馆胜利横幅文案 `徽章到手！` | `prefers-reduced-motion` 下静止 |
| 200m 脉冲 | 沿用上一步的独立 `.pulse-ring` CSS 层 | 未变 |

**未做**：overlay 内逐帧重绘（明确禁止）、精灵多帧动画序列（成本高，非必需）。

### C. 玩法闭环（轻量）

新增数值全部进 `CONFIG`，不引入背包/商店：

```js
STOP_COOLDOWN_MS: 5*60*1000   // 补给站冷却 5 分钟
STOP_CATCH_BONUS: 0.15        // 下一次捕捉成功率 +15%（多层不叠加）
GYM_LEVEL_OFFSET: 1           // 馆主等级 = 出战宠 +1
GYM_EXP_MULT: 1.5             // 道馆胜利额外经验倍率
```

1. **补给站**：popup 里加「领取补给」按钮 → 领取后 `state.stops[key]=now`、`state.catchBonus=true`（布尔，不叠加）；popup 立刻变成 `冷却中 4:58`、按钮消失；冷却期内再点（含直接调 `claimStop`）只提示 `冷却中，还需 4:58`。
   - 加成在下一次 `tryCatch` 生效：`chance = min(0.98, 物种成功率 + 0.15)`，**用一次就清**。
   - HUD 顶栏 `#bonusPill`：有加成显示金色 `补给 +15%`，用掉后显示 `冷却 4:58`（每秒刷新），都无则隐藏。
   - 存档：`state.stops` / `state.catchBonus` 进 localStorage（`STORAGE_KEY` 仍是 v3，旧存档缺字段时按默认值补齐）。
2. **道馆**：popup 加「挑战馆主」→ 复用对战弹窗打馆主（等级 = 出战宠 +1，属性由道馆格哈希决定，popup 里显示属性与等级）。
   - 胜利：写 `state.gyms[key] = {name,type,wins,firstClear}`（首次攻克记 `firstClear`，并提示「首次攻克 … 获得徽章！」），经验 ×1.5；HUD 顶栏 `#gymPill` 显示 `徽章 N`（有徽章时转金色）。
   - 失败：`再来一次` 重打同一馆主（`startBattle` 复用同 key/属性）。
3. 附近列表克制小标（见 A）。
4. popup 里的按钮走 `document` 捕获阶段事件委派（marker 随视野重建也不丢），点击不会连带触发 Leaflet 的关弹窗。

### D. 技术债

| # | 项 | 处理 |
|---|---|---|
| D1 | `overlay.ctx` 的 `willReadFrequently: true` | **去掉**（overlay 只画不读）；`pixelateTile` 的小画布仍保留该选项（它真的读像素） |
| D2 | 瓦片缓存存 `toDataURL()` 字符串 | 改为**存离屏 canvas 引用**，命中直接 `drawImage`（省掉 base64 编解码）；LRU 触达即置尾，上限仍 240 |
| D3 | 定位节流 | `applyPosition` 里 `refreshPets()/refreshPoi()/scheduleDraw()` 仅在**位移 >15m 或距上次 >3s**时执行（首次立即）；`markVisited` 仍每次更新；节流计数导出到 `__mapPoc.throttleStats()` |
| D4 | 死代码 | 删 `grantExp` 的进化分支 + `CONFIG.EVOLVE_LEVEL` |
| D5 | 战斗 | `setTimeout` 链 + `atkBtn.onclick` 改写 → **`phase:'IDLE'|'ACTING'|'ENDED'` 状态机**：按钮文案/disabled 只由 `syncBattleButtons()` 改，结算中重复点击直接忽略，`ENDED` 后同一击不会顺带开下一场 |

---

## 二、验收结果（真实执行）

```
cd D:/Agent/pet-battle-game
python -m http.server 8099 --bind 127.0.0.1      # 跑完已关
python art/_ref/verify_poc.py

== 结果：68 项通过 / 0 项失败 ==
```

- **原有 37 项：全过，标准未放宽**（像素瓦片 16 色/4×4、灵域弱填充与细线、迷雾整幕镂空、200m 脉冲、量化降噪、z15/z18、捕捉、对战、图鉴、拖图、太远提示、POI popup、file://、console 0 error 等）。
- **新增 31 项**（逐条见下）。连跑两遍结果一致。
- 报告落盘：`art/_ref/poc-report.json`（68 条明细 + console + pageErrors）。

### 新增断言（31 条）

| # | 断言 |
|---|---|
| 1 | 像素 HUD：HUD/按钮/弹窗已无 `backdrop-filter` 毛玻璃（6 处 computed 全 `none`） |
| 2 | 像素 HUD：全部直角（6 处 `0px`）+ `clip-path` 切角 + 双层 `inset` 描边 |
| 3 | 像素字体内嵌并已加载（`document.fonts.check('12px FusionPixel')` + body 字体族） |
| 4 | 动效关键帧齐备（idleBob / hitFlash / hitShake / dmgFloat / victoryJump / hlRing / ringPulse） |
| 5 | 附近卡片克制小标与五行相克表逐卡一致 |
| 6 | 附近卡片距离分层与 `data-dist` 阈值一致 |
| 7 | 点卡片居中该宠物并给 marker 高亮环（`hl` 类 + `hlRing` 动画） |
| 8 | 待机眨眼帧由网格派生（眨眼帧 URL ≠ 原帧，`#blink` 缓存键存在） |
| 9 | 地图 marker 待机呼吸动画生效 |
| 10 | marker 待机动画不影响定位（与 `latLngToContainerPoint` 误差 ≤3px） |
| 11 | 受击同时触发飘字 + 容器震动 + 精灵闪白 |
| 12 | 飘字按克制着色（`''/strong/weak` 三档类名） |
| 13 | 胜利小演出：横幅 + 精灵跳（victoryJump） |
| 14 | 战斗按钮由状态机统一管理（ENDED 才给重开文案、非 disabled） |
| 15 | 道馆 popup 有「挑战馆主」入口 |
| 16 | 点入口进道馆战且馆主等级 = 出战宠 +1 |
| 17 | 道馆胜利记入 `state.gyms`（持久化）并更新 HUD 徽章 |
| 18 | 补给站领取 → 捕捉 +15% 小标 + 写 localStorage |
| 19 | 领取后 popup 变冷却剩余、按钮消失 |
| 20 | 冷却期内重复领取被拒并提示剩余时间 |
| 21 | 加成提升实际成功率：随机数落在 `chance+0.10` 仍捕捉成功，且用一次即清 |
| 22 | 加成用掉后 HUD 转冷却剩余 |
| 23 | 无加成时同一随机数确实失败（A/B 反证 +15% 生效） |
| 24 | 瓦片缓存存离屏 canvas（非 base64），LRU 上限 240 |
| 25 | 定位节流：位移 <15m 且距上次 <3s 跳过刷宠/POI/重绘 |
| 26 | 定位节流：位移 >15m 立即重算 |
| 27 | overlay 不再带 `willReadFrequently` |
| 28 | 瓦片缓存不再 `toDataURL`，`EVOLVE_LEVEL` / `sp.evolveTo` 已删 |
| 29 | 战斗用 phase 状态机（源码级：无 `defaultAttack`、无 `btnAttack.onclick` 改写） |
| 30 | 瓦片缓存命中后仍可见（`leaflet-tile-loaded` 齐全、`visibility` 非 hidden） |
| 31 | `prefers-reduced-motion` 下待机/脉冲动画被关闭（独立 reduced-motion 上下文） |

### 断言/产物变更（逐条说明原因）

1. **截图文件名改了**：脚本原来写 `art/map-polish-*.png`，会覆盖上一步的验收截图。改为 `art/ui-polish.png` / `ui-battle.png` / `ui-poi.png` / `ui-dex.png` / `ui-desktop.png` / `ui-domains.png`（另加 `ui-battle-win.png`）。上一步截图原样保留。
2. **无任何旧断言被删除或放宽**。唯一“改写”的是两处我自己新加的断言在调试中收紧/改写（`display == 'inline-flex'` → 接受 `flex`；`animationName == 'idleBob'` → 包含匹配），原因见下节「flex 容器 blockify」「marker 动画名」。
3. 新增 `__mapPoc` 导出（只为验收，无 UI 入口）：`tileCache`、`TILE_CACHE_MAX`、`applyPosition`、`throttleStats`、`spriteDataURL`、`spriteCache`、`startBattle`、`battle`、`claimStop`、`stopCooldownLeft`、`popupHtml`、`challengeGym`、`poiData`、`rand01`、`hash32`。

### 截图（全部本轮新生成）

| 文件 | 内容 |
|---|---|
| `art/ui-polish.png` | 手机主界面：像素 HUD + 底部卡片（克制小标/距离分层）+ 地图宠物 |
| `art/ui-battle.png` | **受击瞬间**：飘字 `-11` + 敌方闪白 + 攻击键进入 `…`（ACTING） |
| `art/ui-battle-win.png` | 胜利横幅 `胜利！+40 EXP · 升级！` + 精灵跳 |
| `art/ui-poi.png` | 补给站 popup「领取后 5 分钟不可再领 / 冷却中 5:00」+ HUD `徽章 1` `补给 +15%` |
| `art/ui-dex.png` | 图鉴（像素面板，1/5 解锁） |
| `art/ui-desktop.png` | 桌面 1280×800 主界面 |
| `art/ui-domains.png` | 关雾状态下的灵域弱填充/细线（原有检查用） |

---

## 三、过程中发现并修掉的 3 个真实 bug / 坑

1. **瓦片缓存改 canvas 后，回缩放的瓦片会整片消失**（本轮最严重）
   `createTile` 命中缓存时**同步**调 `done()`。Leaflet 是在 `createTile` 返回后才把 tile 注册进 `this._tiles`，同步回调会命中 `_tileReady` 的 `!tile` 分支直接 return → 该瓦片永远拿不到 `.leaflet-tile-loaded`，而 leaflet.css 里 `.leaflet-tile { visibility:hidden }`，于是 **画布里有正确像素但完全不可见**（截图全黑，而“瓦片在 16 色调色盘内”这类读画布像素的断言照旧通过）。修法：缓存命中时 `setTimeout(…, 0)` 再 `paint`。并新增断言 #30 守住它。
2. **marker 的 `className` 是加在 `<img>` 上，不是包裹 div**
   原 CSS `.marker-pet img {...}` 其实从未命中；把 `idleBob`（动画 `transform`）加到 marker 元素上会**覆盖 Leaflet 用来定位的内联 `transform`**，所有宠物会被吸到 (0,0)。修法：marker 用独立的 `translate` 属性做呼吸（`@keyframes idleBobMarker`），高亮环改用 `box-shadow` 动画（`<img>` 不能有 `::after`）。新增断言 #10 守住定位。
3. **flex 容器里的 `inline-flex` 会被 blockify 成 `flex`**
   `#bonusPill` 是 `.hud-top`（flex）的子项，`getComputedStyle().display` 读到的是 `flex`。断言因此接受 `inline-flex|flex` 两种取值——这是测试写法问题，不是实现问题。

---

## 四、未完成 / 限制（如实列出）

1. **console 有 1 条 warning**：`Canvas2D: Multiple readback operations using getImageData are faster with willReadFrequently`。来源是**验收脚本自己对 overlay 反复 `getImageData`**（读像素做 alpha 统计）；业务代码的 overlay 已按 D1 去掉该选项（这正是本条技术债的取舍）。`console 无 error` 仍通过。
2. **克制小标本轮只覆盖到一种关系**：demo 位置常只刷出 1 只宠物，实测到 `平`。断言是「逐卡按相克表校验」，不是固定文本，但**红/绿两档样式未在本轮截图中出现**（代码路径已实现并随相克表驱动）。
3. **距离三层本轮实测到 `远`**：`<50m` 需要走位才能触发，断言按阈值逐卡校验（不是要求三层同时存在）。
4. 动效全为 CSS + DOM，**没有做精灵多帧动画序列**（待机只有 1px 呼吸 + 眨眼两帧）。
5. 音效、多招式/换宠、背包/商店：brief 明确不引入新系统，未做。
6. `art/_ref/` 下留了本次诊断脚本 `probe_dim.py`（瓦片可见性回归探针）、`probe_tiles.py`、`probe_fog.py`、`smoke_ui.py`、`shot.py`、`splice_*.py`、`embed_font.py`、`ui-polish.css`（CSS 真身，便于以后重放样式）。`git status` 里 `art/_ref/quantize_probe.py`、`tile_*_px.png` 的 modified **不是本次改动**（mtime 18:13，早于本步骤开始时间），是上一步留下的未提交改动。

---

## 五、复现命令

```bash
cd D:/Agent/pet-battle-game
python -m http.server 8099 --bind 127.0.0.1 &
python art/_ref/verify_poc.py          # 68 项
python art/_ref/probe_dim.py           # 瓦片可见性回归探针（可选）
# 重新生成像素字体子集（改过中文文案后需要重跑，否则新字会退等宽）
python art/_ref/embed_font.py
```
