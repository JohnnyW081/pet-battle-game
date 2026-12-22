# UIworker 任务简报 · 接入 pixel-pet-art 规范（SPRITE_DATA 重同步 + 整数倍显示 + 多帧动画）

工作目录：`D:/Agent/pet-battle-game`；本地改好并验证，**不 commit / 不 push**。
先守 `AGENTS.md`（上下文效率：只读必要片段、输出落文件看摘要、回复精简）。
必读：`art/PIXEL-SPEC-DONE.md`（ARTworker 刚完成：5 只基础精灵做了整数平移对齐锚点、新增 45 帧 `art/frames.json`）、`art/pixel-art-skill.md`、`art/build_frames.py`、`art/sprites.json`（新）；`index.html` 用 grep/定向读。
备份：`cp index.html index.html.bak-ui-spec`

## 背景
- ARTworker 把 `art/sprites.json` 5 只精灵做了整数平移对齐锚点 `(16,30)` → **`index.html` 内嵌的 `SPRITE_DATA` 已过期**，必须从 `art/sprites.json` 重新内联（逐字一致）
- ARTworker 新增 `art/frames.json`：5 只 × (idle 4 / attack 4 / hit 1) = 45 帧，每帧 32×32 字符网格 + `anchor:[16,30]`，调色盘同 sprites.json
- 规范要求：宠物显示尺寸只能是整数倍 **32 / 64 / 96**（不能 44、26 这类）

## 要做的事（全部在 `index.html` 内）

### 1. 重同步 SPRITE_DATA + 内嵌 FRAMES_DATA
- 用 `art/sprites.json` 重新内联到 `index.html`（与源文件逐字一致；调色盘/名称不变）
- 把 `art/frames.json` 同样内联进 `index.html`（运行时不 fetch，保持单文件）；校验内联后的对象与源 json 深相等

### 2. 整数倍显示 + 锚点
- 所有宠物精灵显示尺寸改整数倍（列出现有并改）：地图 pet marker（现 44px → **32px 或 64px**，建议 64，注意别互相挤）、附近列表卡（32 保持）、我的宠物面板（现 44 → 64 或 32）、对战/遭遇（64 保持）、图鉴（现在 48? → 64 或 32，检查后统一）、toast/其他
- 地图宠物 marker 的 `iconAnchor` 用锚点语义：`x = 宽/2`、`y = 高 × 30/32`（底部居中基线），扫一眼现有 `iconAnchor:[22,22]` 等改掉
- 玩家 marker（现 26px）→ **32px**（其 8×8 网格→32×32 可 1× 整数）；POI 补给站 22×26 / 道馆 30×34 是规范允许的原尺寸，不动
- 图片 `image-rendering: pixelated` 保持

### 3. 多帧动画接入（用 frames.json，替代/升级现有 CSS 待机+眨眼派生帧）
- 帧缓存：`spriteFrameURL(sid, state, idx, shiny)` → 32×32 网格+palette 画 canvas（参考现有 `spriteDataURL`），按 key 缓存；**shiny 时同样走 `shinyPalette`**（闪光的多帧也要异色）
- **待机 idle**（4 帧，fps≈4）：地图宠物 marker、附近卡片、我的宠物、图鉴、对战/遭遇面板循环播放（可见元素才播；marker 只有 1~3 个，用 `setInterval` 统一 tick 换 src/icon 即可；别每帧重建 DOM）
- **攻击 attack**（4 帧，fps≈7）：对战/遭遇中攻击方出手时播放一次（约 0.6s），然后受击方 **hit**（白色剪影 1 帧，保持 ~120ms）配合现有 `hitFlash/hitShake` + 伤害飘字；行动顺序与现有 `phase` 状态机/延迟兼容（不改变结算结果；若原来延迟 420/480ms 不够可适当加，保持 `verify_poc.py` 的等待不超时）
- **命中/未命中** 复用现有逻辑；变化招（回复/加防）也播 attack 帧
- `prefers-reduced-motion`：停帧循环，显示基础帧（idle_0）
- 现有 `#blink` 眨眼派生可保留或由 idle 帧取代（如删，记得同步改旧断言并说明）

### 4. 验收（必须真实执行）
- 起本地服务 `python -m http.server 8099 --bind 127.0.0.1`（用完关闭），重跑 `python art/_ref/verify_poc.py`
- 原有 117 项：因设计变更失效的（如依赖旧 blink 帧键、旧 marker iconSize 44、idleBob 类名等）改成新设计等价/更强断言，逐条说明；其它不许放宽
- 新增断言至少覆盖：
  1) `SPRITE_DATA` 与 `art/sprites.json` 深相等（重同步成功）
  2) `FRAMES_DATA` 与 `art/frames.json` 深相等
  3) 所有宠物显示尺寸 ∈ {32,64,96}（遍历 marker/卡片/宠物面板/对战/图鉴）
  4) marker iconAnchor 符合底部居中锚点语义（底边对齐）
  5) idle 帧轮播生效（隔 ~300ms 读 src/icon 变化）
  6) 攻击出手时攻击方精灵 src 变为 attack 帧、受击方出现 hit 帧（可钩子或读 DOM/属性）
  7) shiny 帧与普通帧 URL 不同（同外观异色）
  8) reduced-motion 下不轮播
  9) console 0 error、pageErrors 0
- 新截图：`art/ui-frames-idle.png`、`art/ui-frames-attack.png`、`art/ui-frames-hit.png`、`art/ui-frames-map.png`（地图 64px 宠物 marker）
- 脚本/报告同步更新到 `art/_ref/`，不加外部依赖

## 硬规则
- 只改 `index.html`（+备份、`art/` 下验证产物/截图/报告）；不改 `art/sprites.json`、`art/frames.json`、其它 BRIEF/DONE、`PROGRESS.md` 以外文档
- 不 commit / 不 push；不删文件；同错最多试 3 次
- 完工：写 `art/UI-SPEC-DONE.md`（改动摘要 + verify 结果 + 断言变更逐条 + 未完成项），`PROGRESS.md` 记录表追加一行，并尝试
  `C:/Users/Johnny/AppData/Local/Programs/herdr-core/hc.exe send t4k "UI SPEC DONE: 规范接入已完成，见 art/UI-SPEC-DONE.md"`（发不出去跳过，以落盘为准）
