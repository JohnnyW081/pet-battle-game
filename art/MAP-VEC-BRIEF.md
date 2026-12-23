# MAPworker 任务简报 · 大地图重做 ②：真实矢量自绘像素地图（OpenFreeMap 矢量瓦片）

工作目录：`D:/Agent/pet-battle-game`；本地改好并验证，**不 commit / 不 push**。
先守 `AGENTS.md`（上下文压缩：只读必要片段、输出落文件看摘要、回复精简）。
先读：`art/pixel-art-skill.md`（v1.2.0）、`art/MAP-REDO-DONE.md` 摘要、`art/REF?`（无）、`art/ref-spd/SPD-ANALYSIS.md` 的地形瓦片思路（只借鉴，不搬素材）、`index.html` 相关段（`PixelTileLayer/pixelateTile/quantize/TILE/CONFIG`、`toMapLatLng/wgs84togcj02`、`refreshPets/refreshPoi/drawOverlay` 等，用 grep/定向读）。
备份：`cp index.html index.html.bak-map-vec`（**动手前先备份**，上次漏了）

## 用户拍板
用户对「真实地图像素化」不满意（D），选定 **路线 ②：真实矢量自绘像素地图** —— 不再像素化栅格截图，改用**真实地理矢量数据**自己画 16px 级像素瓦片，做出像 8-Bit Cities / 独立像素游戏那样的干净游戏地图。要求：**水、绿地、道路（分级）、建筑街区**用统一像素风格重绘，任意缩放清晰不糊。

## 数据源（已实测可用，免 key）
- **OpenFreeMap** 矢量瓦片（OSM / OpenMapTiles schema）：TileJSON `https://tiles.openfreemap.org/planet` → 瓦片模板
  `https://tiles.openfreemap.org/planet/20261220_080001_pt/{z}/{x}/{y}.pbf`
  - 实测：北京 z14 瓦片（/14/13490/6208.pbf）HTTP 200、109 KB、2.7s、`access-control-allow-origin: *`、`Content-Type: application/vnd.mapbox-vector-tile`；全球覆盖 minzoom 0 / **maxzoom 14**（z15~18 用 z14 瓦片 overzoom 放大绘制）
  - 归属必带：`© OpenFreeMap © OpenMapTiles © OpenStreetMap contributors`（Leaflet attribution）
  - 坐标系是 **WGS-84（EPSG:3857 投影）**：与浏览器 GPS 同系 → **不再需要 GCJ-02 转换**：`toMapLatLng` 直接返回原坐标、`CONFIG.COORD` 相应调整（改后旧「GCJ-02 纠偏 555m」断言改为「WGS-84 直出无偏移」并说明）
- 层名（OpenMapTiles schema，实测 TileJSON 字段）：`water` `waterway` `landcover` `landuse` `park` `transportation` `transportation_name` `building` `housenumber` `place` `poi` `boundary` `aeroway` 等
- 失败兜底：网络失败/超时要有重试与降级（纯色底 + 灵域/迷雾照常，或有界 fallback 高德栅格，控制台不报错、不卡死）；**别在运行时依赖外网 CDN**（解码库/代码内嵌进单文件）

## 渲染方案（先评估现成开源方案，不行再内嵌解码器）
- 先看现成方案能否直接用：`protomaps-leaflet`（Leaflet 矢量瓦片 canvas 渲染）、`Leaflet.VectorGrid`（MVT 插件）、`@mapbox/vector-tile` + `pbf`（BSD/ISC，可从 GitHub API / jsdelivr 取源码内嵌）；若 schema/像素风不合用，就内嵌一个最小 MVT 解码器（protobuf varint + MVT 几何命令，参考规范，~200 行，自己实现或移植开源代码并保留许可注释）
- 在 `index.html` 里用自定义 Leaflet 层（或改造现有 PixelTileLayer）：
  - 显示 zoom z（12~18）：数据 zoom `dz = min(z, 14)`，直接用 {dz}/{dx}/{dy}.pbf（z≤14 取同 z；z>14 取 z14 父瓦片，坐标按 2^(z-14) 缩放后画进显示瓦片）→ 缓存解码结果 LRU
  - 逻辑像素：**64×64 逻辑格 → 4× 放大到 256**（和现在 4×4 像素块手感一致；矢量每条边 drawn 到整数逻辑像素，最近邻）
  - 风格「干净像素游戏地图」（参考 8-Bit Cities / SPD tile）：
    - 底：深色夜底（可用 #0b1020 系）
    - 水：蓝系 2~3 档 + 横波纹 pattern；水道（waterway）细青线
    - 绿地/公园（park/landcover/landuse 类别）：深绿 + 草点 pattern；其他 landuse 可给很轻的暗色块
    - 道路（transportation.class）：分主/次/支/小路人行 → 粗细与亮度区分（motorway/trunk/primary 粗亮、secondary/tertiary 中、minor/service 细、path 暗细/虚线感）；桥/隧道不必特别处理
    - 建筑（building，z≥15 附近显示）：暗色街区块（略亮于底）+ 1px 纯黑缝隙，低 zoom 可忽略
    - 行政区边界（boundary，可选淡线，别抢）
    - 文字：宁少勿多——只画 `place` 的区名/城名（用已内嵌 FusionPixel 字体，低密度）或直接不画，保持画面干净（自定并说明）
    - 遵守 v1.2.0：瓦片/地形/UI 图标允许纯黑缝隙；覆盖层 alpha 只用 0/0.25/0.5/0.75/1 档；主题盘可弃用 5 套整盘换色（底图**统一一套清爽矢量配色**就好，别做成「五块补丁」），**五行灵域**改为轻量表达（如 只保留交界 1px 亮色/黑缝 + 淡标签 + HUD pill，不再整块变色）
  - 性能：解码/绘制异步不卡主线程（~几十 ms/tile 可接受），LRU 缓存；z12 一圈瓦片数量少、z17 视口 ~6~12 张瓦片；去抖动/错误处理

## 不回归（156 项现有验收）
- 竖屏顶满 + `syncViewport`、zoom 12~18、200m 圈、刷宠≥5 只、精灵 64px + anchor + 多帧动画、shiny、稀有度/IV/HP、招式/捕捉/音效、道馆/补给站闭环、5 城区域白名单（北京/上海/广州/深圳/合肥，**注意白名单判定用 WGS-84 不变**，现在地图也用 WGS-84 了反而更一致）
- 旧断言按新设计改写的（逐条写进报告）：GCJ 纠偏 → WGS84 直出；瓦片主题盘/纹理/量化相关 → 矢量渲染断言（如水/绿/路/建筑像素存在、颜色 ∈ 矢量调色盘、z12/15/17 都有内容、overzoom 正确）；其余不许放宽

## 验收（必须真实执行）
- 起本地服务 `python -m http.server 8099 --bind 127.0.0.1`（用完关闭），重跑 `python art/_ref/verify_poc.py`（当前 156 项）
- 新增断言至少覆盖：
  1) 矢量瓦片数据源 fetch 成功（或 mock/缓存命中）且瓦片 canvas 有内容（非全空）
  2) 画面实锤出现：水体色像素、绿地/公园像素、道路像素（主干比支路亮/粗）、建筑块像素（z≥15）
  3) 显示 zoom 12 / 15 / 17 都能正常渲染（z<14 与 z>14 overzoom 两条路径）；z>14 用 z14 数据放大不报错
  4) 颜色全部落在定义调色板内；4×4 逻辑像素块（或整数像素）无抗锯齿模糊
  5) WGS-84 直出：GPS 坐标到地图无偏移（原 GCJ 断言改写）
  6) 网络失败兜底：模拟 fetch reject 时页面不崩、有降级底图、console 无未捕获错误
  7) 5 城白名单/灵域/迷雾/POI/宠物/竖屏等原有链路的抽样断言仍过；console 0 error、pageErrors 0
- 新截图（存 `art/`）：`map-vec-mobile.png`（390×844 竖屏主界面）、`map-vec-z12.png`、`map-vec-z17.png`（看清建筑/路网/水/绿）、`map-vec-desktop.png`、`map-vec-attribution.png`（含归属文字，可合并）
- 脚本/报告更新到 `art/_ref/`，不加外部依赖

## 硬规则
- 只改 `index.html`（+备份、`art/` 下验收产物/截图/报告）；不改 `art/sprites.json`、`art/frames.json`、`art/pixel-art-skill.md`、其它 BRIEF/DONE、`PROGRESS.md` 以外文档
- 不 commit / 不 push；不删文件；同错最多试 3 次
- 完工：写 `art/MAP-VEC-DONE.md`（方案选型 + 数据源/缓存 + 调色板 + verify 结果 + 断言变更逐条 + 未完成项），`PROGRESS.md` 记录表追加一行，并尝试
  `C:/Users/Johnny/AppData/Local/Programs/herdr-core/hc.exe send t4k "MAP VEC DONE: 矢量自绘像素地图已落盘，见 art/MAP-VEC-DONE.md"`（发不出去跳过，以落盘为准）
