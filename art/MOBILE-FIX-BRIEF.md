# UIworker 任务简报 · 手机真机试玩反馈修复（5 项）

工作目录：`D:/Agent/pet-battle-game`；本地改好并验证，**不 commit / 不 push**。
先守 `AGENTS.md` 效率约定（只读必要片段、输出落文件看摘要、回复精简）。
备份：`cp index.html index.html.bak-mobile-fix`
背景：用户手机试玩线上版（778dc1c）后的 5 条反馈，全部要修；重点在**竖屏手机**（390×844 / 360×800 / 430×932）验，桌面 1280×800 不回归。

## 1. 界面上下自适应手机、顶满屏幕
- 现状：`html,body{height:100%}` + `#map{position:absolute;inset:0}`，手机上被浏览器地址栏/工具栏/安全区挤得填不满
- 目标：真机竖屏下**上下顶满**、无黑边/白边/滚动条、不被刘海/底部手势条遮挡
  - 用 `height: 100dvh`（保留 100vh/100% 回退），或 `position:fixed; inset:0` 的应用容器；`#map` 铺满容器
  - 顶部 HUD 贴顶用 `env(safe-area-inset-top)`，底部抽屉贴底用 `env(safe-area-inset-bottom)`（现有已部分有，核对生效）
  - 监听 `resize` / `orientationchange` / `visualViewport.resize` → `map.invalidateSize()` + `scheduleDraw()`，保证地址栏收起/展开后地图与 overlay 自动铺满
- 验收：390×844 与 360×800 下 `body.scrollHeight <= innerHeight`、map 高度 = 视口高、HUD top≈0 / bottom≈视口底、overlay canvas 覆盖全屏；无横向滚动

## 2. 竖屏优先 + 雾区竖版
- 手机是竖屏：确保整个界面在竖屏下是竖版布局（顶栏按钮不溢出/不挤爆——可缩小或换行；底部抽屉高度适中，留足地图视野）
- **迷雾层按竖屏视口实时铺满**：整张暗幕 + 镂空必须覆盖竖版视野（检查 overlay/fog 离屏画布尺寸是否写死横版或比例不对 → 改为跟随容器实时宽高，PAD 余量保留）；竖屏截图里雾区应为「竖版整屏迷雾 + 竖版镂空」
- 保留 `prefers-reduced-motion` 等已有行为
- 验收：竖屏截图 `art/mobile-fix-map.png` 可见整屏竖版迷雾 + 界面顶满

## 3. 大地图可以缩小看范围
- `CONFIG.ZOOM_MIN` 从 15 放宽到 **12**（`ZOOM_MAX` 保持 18）；Leaflet 触摸双指缩放保持可用
- 检查 z12~14 时：灵域/迷雾/道馆/补给站绘制正常且不卡（注意灵域/迷雾格数上限逻辑与性能）、瓦片加载（高德 z12 可用）、刷宠仍只按玩家 200m（不刷远处）
- 验收：`map.setZoom(12)` 成功、画面有内容、console 0 error；截图 `art/mobile-fix-zoomout.png`

## 4. 玩家定位点覆盖放大 1.5 倍
- 玩家 marker：32px → **48px**（`ME_SPRITE` 的 canvas 建议按 8 格 × 6px 画成 48×48，显示 48px 保持像素块整齐；iconSize/iconAnchor 同步 [48,48]/[24,24] 或底部居中）
- 定位精度覆盖圈视觉也放大 1.5 倍（`meAccCircle` 半径 `×1.5`，最小半径 15m；样式可微调更醒目）
- 验收：marker 显示尺寸 48、精度圈半径 = max(accuracy,10)*1.5 之类（写清规则并断言）

## 5. 精灵多刷几个（现在 200m 内常常只有 1 只）
- 目标：**玩家 200m 内常驻 6~10 只，最少 5 只**
- 改 `CONFIG`：如 `GRID_DEG` 0.002 → **0.0011**（≈122m）或降低格子里子位置；`SPAWN_CHANCE` 0.5 → 0.8~0.9；新增 `MIN_SPAWN_COUNT: 5` 保底（不足时按哈希序补足到 5 只，位置仍落在 200m 内）；每格可刷 1 只即可
- 验证：demo 坐标 + 随机多组坐标采样，200m 内数量均 ≥5（记录分布）；旧断言里写死“1 只 / max 142m”的按新数量更新；附近列表多张卡片可横向滚动正常
- 性能：≤10 个 64px marker，可接受
- 截图：`art/mobile-fix-pokemon.png`（竖屏多只宠物 + 附近列表多卡）

## 验收（必须真实执行）
- 起本地服务 `python -m http.server 8099 --bind 127.0.0.1`（用完关闭），重跑 `python art/_ref/verify_poc.py`
- 原有 123 项：因本轮设计变更失效的（如 ZOOM 15~18 断言、marker 尺寸、数量 1 只等）改成新设计等价/更强断言，逐条写进报告；其它不许放宽
- 新增断言至少覆盖：竖屏 390×844 顶满（body 无滚动/map 高=视口/hud 贴边/overlay 覆盖全屏）、z12 可缩且有内容、玩家 marker 48 + 精度圈 ×1.5、200m 内宠数 ≥5（多点采样）、雾层竖版铺满
- 新截图：`art/mobile-fix-map.png`（390×844 竖屏主界面）、`art/mobile-fix-zoomout.png`、`art/mobile-fix-pokemon.png`
- console 0 error、pageErrors 0；`file://` 直开仍正常

## 硬规则
- 只改 `index.html`（+备份、`art/` 下验证产物/截图/报告）；不改 `art/sprites.json`、`art/frames.json`、其它 BRIEF/DONE、`PROGRESS.md` 以外文档
- 不 commit / 不 push；不删文件；同错最多试 3 次
- 完工：写 `art/MOBILE-FIX-DONE.md`（5 项逐项改动 + verify 结果 + 断言变更 + 未完成项），`PROGRESS.md` 记录表追加一行，并尝试
  `C:/Users/Johnny/AppData/Local/Programs/herdr-core/hc.exe send t4k "MOBILE FIX DONE: 手机反馈 5 项已修，见 art/MOBILE-FIX-DONE.md"`（发不出去跳过，以落盘为准）
