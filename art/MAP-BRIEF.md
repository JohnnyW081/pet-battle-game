# MAPworker 任务简报 · 大地图像素化 + 游戏化（组合方案 POC）

你是 MAPworker，本项目的地图开发。工作目录：`D:/Agent/pet-battle-game`
目标：按已拍板的「组合方案」改造大地图，**先在本地做好并验证，不 commit / 不 push / 不碰线上**。

## 先读
- `index.html`（全部 879 行，现有地图/刷宠/捕捉/对战逻辑都在里面）
- `ART-RESEARCH.md`（五行定调）、`art/sprites.json`（ARTworker 产出的 5 只 32×32 精灵，只读）、`art/preview.html`（精灵渲染参考）
- 改动前先备份：`cp index.html index.html.bak-map-poc`

## 必须遵守的技术来源（原则：先复用现成方案，不自己发明）

1. **像素化滤镜（抄 sirlisko/leaflet-gameboy，MIT）**
   - 做法：文档里塞一个 `<svg>` 滤镜：`feColorMatrix` 取亮度（0.2126/0.7152/0.0722）→ `feComponentTransfer` 的 `feFuncR/G/B type="discrete"` 用 tableValues 映射到固定调色盘；CSS 给瓦片加 `filter: url(#id)`。
   - 参考源码（GitHub API 可直取，`Accept: application/vnd.github.raw`）：
     `https://api.github.com/repos/sirlisko/leaflet-gameboy/contents/src/palette.ts`
     `https://api.github.com/repos/sirlisko/leaflet-gameboy/contents/src/tile-layer.ts`
2. **真像素块（抄 ycabon/brick-layer + elbym/custom-osm-tiles 的 8-bit 规则）**
   - 高德瓦片**实测带 `Access-Control-Allow-Origin: *`**，可以画到 canvas `getImageData`
   - 做法：每张 256×256 瓦片加载后：离屏 canvas 用 `imageSmoothingEnabled=false` 缩到 **64×64** → 每像素按最近色映射到**统一 16 色「暗夜霓虹」调色盘** → 放大回 256×256（4×4 像素块）→ `image-rendering: pixelated`；按 z/x/y 缓存
   - 若 canvas 方案在 Leaflet 自定义 TileLayer 里做不通，退化为方案 1 的 SVG 滤镜（纯调色，不像素块），但优先做 canvas 版
3. **底图源（已实测可用）**
   - 高德免 key 直链：`https://webrd0{1-4}.is.autonavi.com/appmaptile?lang=zh_cn&size=1&scale=1&style=8&x={x}&y={y}&z={z}`（0.74s，带 CORS）
   - 收进 `CONFIG.TILE`，留 `osm` 备选配置
   - ⚠️ 高德瓦片是 **GCJ-02** 坐标系，GPS 是 WGS-84，必须加 `wgs84togcj02(lat,lng)` 转换（标准公开算法，如 wandergis/coordtransform 的 JS 版）后再放玩家/宠物/灵域/地标标记，否则偏几百米；用 `CONFIG.COORD` 控制，换回 OSM 时不转
4. **Leaflet CDN**：如果 unpkg.com 加载不出来，换 `https://cdn.jsdelivr.net/npm/leaflet@1.9.4/dist/...` 或其他可达 CDN（保持 integrity 或去掉 integrity 前先实测）

## 大地图游戏化要求（全部要做）

1. **暗夜霓虹像素风**：调色盘跟现有深色 UI 一致（暗蓝底 `#0b1020` 系、青灰路网、深蓝水、暗绿绿地、金色主干道、亮色文字档）；16 色以内
2. **五行灵域**：
   - 用粗网格（约 1km 格）+ 确定性哈希决定每格主导属性（金/木/水/火/土 之一），相邻同属性可合并显示
   - 半透明色块覆盖 + **Bayer 抖动边缘**（棋盘/点阵质感），色块别挡路（低透明度）
   - 显示灵域名标签（如「火灵域」），标签用像素风字体/深色底金字
   - 刷宠时按所在灵域加权：主导属性 70%，其余 4 属性各 7.5%（写进 CONFIG）
3. **探索迷雾**：走过/到过的格子（粗网格）记入 `state.visited`（localStorage 持久化）并点亮；没走过的盖暗雾（低透明黑 + 抖动边）；HUD 显示探索度百分比（已点亮格 / 视野内总格）
4. **道馆 / 补给站**：确定性网格生成（补给站约 500m 一个、道馆约 2km 一个，哈希决定），画成像素小建筑图标（canvas 程序化像素画，别用 emoji），点击显示名字+类型 tooltip/popup
5. **宠物精灵接入**：把 `CONFIG.SPECIES` 换成 `art/sprites.json` 的 5 只五行精灵（metal 金甲兽 / wood 木芽灵 / water 水泡鱼 / fire 火兔 / earth 土壳龟），网格 32×32，直接内嵌进 `index.html`（单文件，别运行时 fetch 本地 json）；`spriteDataURL` 改成 32 格、palette 1~5；五行相克表：金克木、木克土、土克水、水克火、火克金（克制 1.5x，被克 0.67x）；图鉴改 5 只、`dex` 计数照旧
6. **捕捉范围修正**：刷宠/图鉴/附近列表改成**以玩家位置为中心**（不再用 map.getCenter），宠物只在玩家 200m 内出现/可点抓；玩家可自由拖动地图看灵域和地标，但点超出 200m 的宠物给提示「太远了，走近点」；修掉拖地图就能抓怪的漏洞；200m 用点阵圈/虚线像素圈画出来
7. **性能**：灵域/迷雾/范围圈用一块 canvas overlay（或少量 vector）绘制，别一宠一个重 DOM；移动端缩放限制 15~18

## 本地验证（必须做，交真实证据）

- 在 `localhost` 或 `file://` 下自动兜底一个演示定位（北京 [39.9042,116.4074]，**仅 localhost/file 生效，线上域名不生效，不暴露任何按钮给玩家**），方便无头浏览器预览
- 用无头浏览器（本机有 `agent-browser` CLI 或 Playwright/Chromium，`agent-browser open http://localhost:PORT` → `agent-browser screenshot art/map-poc.png`）打开页面，截图存 `art/map-poc.png`
- 检查 console 无报错；确认：像素化瓦片加载、灵域色块、迷雾、道馆/补给站图标、5 只宠物、200m 圈都出现
- 若 agent-browser 用不了，用你找得到的本地无头方式（Chrome/Brave/Edge headless 或 python playwright），写明实际用了哪种

## 硬规则
- 只改 `index.html`（+ 在 `art/` 下放验证产物/说明）；**不改** `ART-RESEARCH.md`、`GAMEPLAY-ANALYSIS.md`、`DESIGN.md`、`ROADMAP.md`、`art/sprites.json`、`art/BRIEF.md`、`art/MAP-BRIEF.md`
- **不 git commit / 不 git push**；不装重依赖/不 npm install 大包；脚本先写文件再执行
- 不许自己放宽验收标准；做不了的部分在完工报告里如实列出，不许假称完成
- 完工：写 `art/MAP-POC-DONE.md`（改动摘要 + 自检结果 + 截图路径 + 未完成项），并尝试
  `C:/Users/Johnny/AppData/Local/Programs/herdr-core/hc.exe send t4k "MAP POC DONE: 大地图改造已落盘，见 art/MAP-POC-DONE.md"`（发不出去就跳过，以落盘为准）
