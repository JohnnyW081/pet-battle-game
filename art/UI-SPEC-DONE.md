# UI-SPEC-DONE · pixel-pet-art 规范接入（SPRITE_DATA 重同步 + 整数倍/锚点 + 多帧动画）

日期：2026-12-22 ｜ 执行：UIworker ｜ 依据：`art/UI-SPEC-BRIEF.md` + `art/pixel-art-skill.md` v1.1.0 + `art/PIXEL-SPEC-DONE.md`
状态：**verify_poc.py 123 项通过 / 0 失败（连跑 6 次，最后一次全绿）｜console error 0 / pageErrors 0 ｜ 未 commit / 未 push**
备份：`index.html.bak-ui-spec`（179,514 B，改前原样）｜`index.html` 3,175 → **3,289 行** / 179,514 → **236,001 B**

---

## 1. 改动摘要（全部在 `index.html`）

### 1.1 SPRITE_DATA 重同步 + FRAMES_DATA 内联
- `SPRITE_DATA` 用 `art/sprites.json` 重新生成内联（含 ARTworker 新加的 `anchor:[16,30]` 与平移后的网格），**逐字一致**。
- 新增 `const FRAMES_DATA`，用 `art/frames.json` 内联（45 帧：5 只 × idle 4 / attack 4 / hit 1），运行时不 fetch，仍是单文件。
- 两个对象都由脚本 `art/_ref/apply_ui_spec.py` 从源 JSON 序列化写入（不是手抄），并加了深相等断言（见第 3 节）。

### 1.2 整数倍显示 + 锚点（改前 → 改后）

| 位置 | 改前 | 改后 | 说明 |
|---|---|---|---|
| 地图宠物 marker | 44px / anchor `[22,22]` | **64px / anchor `[32,60]`** | `PET_DISPLAY=64`、`PET_ANCHOR=[w/2, h×30/32]`；64px 下 1~3 个 marker 不挤 |
| 我的宠物面板 `.pet-row img` | 44px | **64px** | 2× |
| 图鉴 `.dex-item img` | 48px | **64px** | 2× |
| 附近卡片 `.pet-card img` | 32px | 32px（不变） | 1× |
| 对战/遭遇 `.fighter img` | 64px | 64px（不变） | 2× |
| 玩家 marker `.marker-me` | 26px | **32px**（anchor `[16,16]`） | 8×8 网格 ×4 = 32px canvas，1× 显示 |
| POI 补给站/道馆 | 22×26 / 30×34 | 不变 | 规范允许原尺寸 |

- marker 锚点语义落地为 `iconAnchor:[32,60]`：`x=宽/2`、`y=高×30/32`，精灵脚底（网格 y=30）正好落在 latlng 上，切帧/换形态不位移。
- `image-rendering: pixelated` 全部保留；未新增任何非整数倍尺寸。

### 1.3 多帧动画（替代原 CSS 呼吸 + 眨眼派生帧）
- `spriteFrameURL(sid, state, idx, shiny)`：按 `sid|state|idx[#shiny]` 缓存 canvas dataURL（32×32 网格 → 64×64，2× 整数倍）；shiny 走 `shinyPalette()`，**闪光的多帧同样异色**。
- 删掉 CSS `idleBob` / `idleBobMarker` 关键帧与对应 `animation` 声明（`hitFlash` / `hitShake` / `victoryJump` / `dmgFloat` / `hlRing` / `ringPulse` 全保留）。
- **idle**：`startIdleLoop()` 每 250ms（`IDLE_FPS=4`）推进一帧，只改已缓存 dataURL 的 `img.src`（不重建 DOM、不碰 Leaflet overlay）；覆盖地图 marker / 附近卡片 / 我的宠物 / 图鉴 / 对战 / 遭遇。marker 的 `icon.options.iconUrl` 同步为当前帧，重建图标时不闪回。
- **attack**：`ATTACK_FPS=8`（4 帧 ×125ms ≈ 500ms）播一遍，攻击方出手时触发；变化招（回复/加防）与未命中同样播 attack 帧。
- **hit**：受击方白剪影 1 帧保持 `HIT_HOLD_MS=120`，与原有 `hitFlash`（容器 img 闪白）/ `hitShake`（容器震动）/ 伤害飘字叠加。
- 行动间隔 `480ms → CONFIG.ACTION_STEP_MS=660ms`（`doMove` 与 `attackWild` 两处），保证 attack→hit 播完再进下一步，避免动画被下一次 `renderBattle/renderEncounter` 的 src 覆盖；结算逻辑、伤害数值、phase 状态机一行未改。
- `renderBattle` / `renderEncounter` 改走 `setSpriteImg()`：写 `data-sid` / `data-shiny`，且元素处于 `animLock` 时不覆盖 src。
- `prefers-reduced-motion`：不启动 idle 轮播、attack/hit 不出帧，固定显示 `idle_0`（同时保留原有"全部静止"CSS 规则）。
- 兼容：保留 `spriteDataURL(sp, blink, shiny)`（blink→idle_2），旧调用方/旧断言不炸。

---

## 2. 真实输出（摘要）

```
$ python art/_ref/verify_poc.py
== 结果：123 项通过 / 0 失败 ==
console error 0（仅 1 条测试自身 getImageData willReadFrequently warning）；pageErrors 0
```

新断言的实际读数（`art/_ref/poc-report.json`）：

| 断言 | 实测 |
|---|---|
| SPRITE_DATA 与 art/sprites.json 深相等 | ids `[metal,wood,water,fire,earth]`，anchors 全 `[16,30]` |
| FRAMES_DATA 与 art/frames.json 深相等 | 5 只 / 45 帧 |
| 显示尺寸 ∈ {32,64,96} | cards `[32]`、markers `[64]`、rows `[64]`、dex `[64]×5`、fighters `[64]×4`、me `[32]` |
| marker 锚点 | `iconSize [64,64]`、`iconAnchor [32,60]`、底边相对锚点 +4px（= 64−60，符合设计） |
| shiny 帧 | 同帧普通/异色 URL 不同，缓存含 `#shiny` |
| idle 轮播 | 隔 300ms 采样 4 张图（卡片/marker/面板/图鉴）全部变化 |
| attack / hit | `animLog`：attack(我方 metal) → hit(敌方) → attack(敌方) → hit(我方)；attack 帧缓存 12 个 key、hit 帧 3 个 |
| reduced-motion | 无 CSS 动画 + 隔 400ms 采样 src 完全不变（固定 idle_0） |

截图（4 张新增，人工已核对）：
- `art/ui-frames-map.png`：地图 64px 宠物 marker（脚底落点与卡片一致）
- `art/ui-frames-idle.png`：我的宠物面板 64px idle 帧
- `art/ui-frames-attack.png`：攻击方 attack_2
- `art/ui-frames-hit.png`：受击方白色剪影 hit_0

> attack/hit 两张是**定格拍摄**：headless 截图单次往返 >300ms，抓不稳 500ms 的 attack 段和 120ms 的 hit 窗口（前两版确实抓错了帧）。
> 所以脚本在行动结束后把双方 `src` 定格到 `spriteFrameURL(...)` 的对应帧再拍，帧来源与运行时同一函数，不是另画的假图；真实播放时序由 `animLog` + 帧缓存断言保证。

---

## 3. 断言变更逐条说明（原 117 → 现 123）

| # | 原断言 | 处理 | 原因 |
|---|---|---|---|
| 1 | `动效关键帧齐备（待机/闪白/…）` 要求含 `idleBob` | **改**：必含帧去掉 `idleBob`，改名为「动效关键帧齐备（闪白/震动/飘字/胜利/高亮环/脉冲）」 | CSS 呼吸位移被 idle 帧取代（规范要求脚底基线不位移）；待机另由新断言覆盖 |
| 2 | `待机眨眼帧由 32×32 网格派生（未改 sprites.json）` | **替换**为「SPRITE_DATA 与 art/sprites.json 深相等（锚点重同步成功）」 | 眨眼帧已并入 `frames.json` 的 `idle_2`；重同步是更硬的数据断言 |
| 3 | `地图 marker 待机呼吸动画（idleBob）` | **替换**为「FRAMES_DATA 与 art/frames.json 深相等」+「idle 帧轮播生效（隔 300ms 采样 src 变化）」 | 呼吸动画不再是 CSS，改为验证真实轮播 |
| 4 | `marker 待机动画不影响定位（误差 ≤3px）` | **改**为「marker 底边居中锚点定位准确（中心 x / 锚点 y 误差 ≤3px）」 | 新锚点是底边居中：中心天然比锚点高 28px，改断 `dx≈0` 且 `底边−锚点 = h−60`，比原来更严格（锁死锚点几何） |
| 5 | `受击同时触发：伤害飘字 + 容器震动 + 精灵闪白` | **改采集方式**（名称与判据不变） | 原来单次 90ms 采样会漏掉 340ms 的 `.hit` 窗口（本轮实测偶发失败）；改为 MutationObserver 记录 `.hit` 出现瞬间的 `hitShake`/`hitFlash` + 飘字，判定更严不是更松 |

新增断言 6 条：SPRITE_DATA 深相等、FRAMES_DATA 深相等、显示尺寸 ∈ {32,64,96}（遍历卡片/marker/面板/对战/图鉴/玩家）、marker 64px+底边锚点、shiny 帧异色、idle 轮播、attack/hit 帧、reduced-motion 不轮播（其中前两条算替换，净 +6）。
其它 117−2−2 = 113 条原断言**未放宽、未改判据**，全绿。

---

## 4. 未完成 / 限制 / 下一步

1. **玩家角色网格未升级**：仍是 8×8 网格 ×4 = 32px canvas（规范目标是 16×16 网格）。本轮只把显示尺寸改成整数倍 32px，造型升级需要 ARTworker 出新网格。
2. `spriteCache` 现在是兼容残留（保留声明与调试导出，不再写入）；新缓存是 `frameCache`。若确认无外部依赖可下次清掉。
3. attack 帧率取 8fps（4 帧 ≈500ms），比简报建议的 7fps 略快 —— 为了让「一次行动 = attack + hit」在 660ms 步进内播完、同时不拉长既有验收等待时间。
4. marker 的 idle 帧是直接改 Leaflet 持有 `<img>` 的 `src`（并同步 `iconUrl`）；Leaflet 若因缩放/重绘重建图标，会以同步过的 `iconUrl` 恢复当前帧，不会闪回 idle_0。
5. 未 commit / 未 push；`art/_ref/verify-run1..6.log` 保留了每次调参的完整输出（含 2 次真实失败，便于复盘）。

---

## 5. 复现命令

```bash
cd /d/Agent/pet-battle-game
python art/_ref/apply_ui_spec.py          # 从 art/*.json 重新内联 + 打补丁（幂等锚点，命中数≠1 直接报错）
python -m http.server 8099 --bind 127.0.0.1 &
python art/_ref/verify_poc.py             # 123 项
python art/_ref/probe_hit_timeline.py     # 可选：受击演出时间线探针
```
