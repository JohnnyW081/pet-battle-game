# 大地图像素化 + 游戏化 · POC 完工报告

> 日期：2026-12-21　执行：MAPworker（组合方案 POC）
> 状态：**本地完成并验收，未 commit / 未 push / 未碰线上**
> 改动文件：只有 `index.html`（+ 备份 `index.html.bak-map-poc`、`art/` 下验证产物与脚本）
> 未改动（mtime 可证）：`ART-RESEARCH.md`、`GAMEPLAY-ANALYSIS.md`、`DESIGN.md`、`ROADMAP.md`、`art/sprites.json`、`art/BRIEF.md`、`art/MAP-BRIEF.md`

---

## 一、改动摘要（index.html 从 884 行 → 1519 行，37.6KB → 71.6KB）

### 1. 真像素块瓦片（canvas 方案，优先于 SVG 滤镜）
- 自定义 `PixelTileLayer extends L.TileLayer`，`createTile` 里自己画 canvas：
  **256×256 原图 → 离屏 canvas `imageSmoothingEnabled=false` 缩到 64×64 → 逐像素最近色映射到 16 色「暗夜霓虹」→ 放大回 256×256（4×4 像素块）→ `image-rendering:pixelated`**，按 `z/x/y` 缓存（上限 240 张 dataURL）。
- 实测证据：抓 3 张瓦片共 196,608 像素，**越界调色盘像素 0**；并逐块校验 **4×4 像素块全部同色**（无抗锯齿）。
- 兜底：`getImageData` 若因 CORS 抛错，自动调用 `enableFilterFallback()`，在文档里塞 `feColorMatrix`(亮度 0.2126/0.7152/0.0722) + `feComponentTransfer` `feFuncR/G/B type="discrete"` 的 SVG 滤镜并给瓦片加 `filter:url(#nightgb)`（做法抄 sirlisko/leaflet-gameboy，MIT，源码已落 `art/_ref/palette.ts`、`art/_ref/tile-layer.ts`）。当前未触发（高德带 CORS）。
- 16 色调色盘：`#05070f / #0b1020 / #131b2f / #1a2542 / #26335a / #6b7fa8 / #8fa9d6 / #dbe7ff / #0a2a44 / #123f63 / #2b7fa8 / #10321f / #1b5c34 / #2a7a45 / #8a6420 / #d8a53a`。
- 量化策略（关键）：城市底图 90% 像素挤在亮度 0.9~1.0，所以**先按色相分流（水/绿/黄）再按窄亮度阈值分灰阶**，并且**低亮度像素反向提亮**做霓虹文字效果。调色盘映射先在 Python 探针里验证过（`art/_ref/quantize_probe.py`，样本瓦片 `art/_ref/tile_*_px.png`）：城区平均亮度 239 → 46，海面 199 → 56，道路保持亮青色。

### 2. 底图源 + 坐标系
- `CONFIG.TILE` = 高德免 key 直链 `webrd0{1-4}.is.autonavi.com/...style=8`（实测 200 + `Access-Control-Allow-Origin: *`，可 getImageData）；`CONFIG.TILE_OSM` 留作备选，换源时把 `CONFIG.COORD.gcj02` 改 `false` 即不转坐标。
- **GCJ-02 纠偏**：`wgs84togcj02()`（wandergis/coordtransform 公开算法）把 GPS 转成高德坐标后再放玩家/宠物/灵域/地标。实测北京天安门：GPS(39.9042,116.4074) → 地图(39.90560,116.41364)，偏移 **555m 且偏东北**，量级与方向都对。

### 3. 五行灵域
- 粗网格 `DOMAIN_GRID_DEG = 0.01`（≈1.1km），确定性哈希 `hash32(gx,gy,91) % 5` 决定金/木/水/火/土。
- 绘制：半透明色块（alpha 0.18，刻意压低不挡路）+ **Bayer 4×4 抖动边**（5px 边带用 4×4 点阵 pattern，alpha 0.75，棋盘/点阵质感）。
- 标签：`木灵域 / 火灵域 …`，像素风等宽字体 + 深色底 + 金色字 + 属性色描边；HUD 左上角也有一个实时灵域 pill（带属性色方块）。
- 刷宠加权写进 CONFIG：`DOMAIN_WEIGHT_MAIN = 0.7`、`DOMAIN_WEIGHT_OTHER = 0.075`（其余 4 属性各 7.5%）。

### 4. 探索迷雾
- 迷雾网格 `FOG_GRID_DEG = 0.003`（≈330m）；走到/到过的格子记入 `state.visited`（localStorage，key 升到 `pixel_pet_state_v3`，上限 8000 格）。
- 未探索格盖暗雾（alpha 0.74）+ 抖动边；HUD `探索 xx%` = 视野内已点亮格 / 视野内总格。

### 5. 道馆 / 补给站
- 确定性网格生成：补给站 `STOP_GRID_DEG=0.005`（≈500m，命中率 0.30）、道馆 `GYM_GRID_DEG=0.02`（≈2.2km，命中率 0.45），位置由哈希决定。
- 图标是**canvas 程序化像素画**（16×16 字符网格 → `pixelIcon()`，无 emoji）：补给站青色小塔（22×26）、道馆紫色尖顶（30×34）；点击弹 popup「古槐补给站 / 补给站 · 可领取补给道具」。
- popup 面板 z-index 提到 1200，避免贴屏幕上沿时被 HUD 盖住。

### 6. 五只五行精灵接入
- `CONFIG.SPECIES` 换成 `art/sprites.json` 的 5 只，**JSON 在构建时内嵌进 index.html（运行时不 fetch）**；`spriteDataURL()` 改成 32 格字符网格 + palette 1~5 → 64×64 canvas。
- 属性：`metal 金甲兽 / wood 木芽灵 / water 水泡鱼 / fire 火兔 / earth 土壳龟`；捕捉率 0.55 / 0.68 / 0.70 / 0.60 / 0.80；HP 48/46/44/42/54。
- 五行相克表：`STRONG = {metal:['wood'], wood:['earth'], earth:['water'], water:['fire'], fire:['metal']}`，克制 1.5×、被克 0.67×（沿用原 `typeMult`）。
- 图鉴 5 只、角标 `x/5`；等级/经验/对战逻辑保留，进化字段留空（初代不做进化）。
- 顺手修掉一个老 bug：攻击按钮原本同时挂了 `addEventListener` 和 `onclick`，导致"打赢那一次点击"会顺带开下一场；现在只走 `onclick` 单通道。

### 7. 捕捉范围修正（堵漏洞）
- 刷宠中心从 `map.getCenter()` 改成 `meLatLng`（玩家坐标）；`SPAWN_RADIUS_M = CATCH_RADIUS_M = 200`，宠物只在玩家 200m 内出现。
- 点宠物时二次校验距离，超出给提示「太远了，走近点（还差 xxm）」。
- 拖动地图不再刷怪：宠物标记仍按玩家坐标生成/清理，拖到 1.4km 外宠物数为 0（实测）。
- 200m 圈用 canvas 点阵虚线（`setLineDash([6,4])`）画在玩家位置。
- 兜底：某区域哈希碰巧一只都没刷出时，按哈希序保底刷 1 只（避免"走半天空场"）。

### 8. 性能 / 交互
- 灵域 + 迷雾 + 200m 圈**共用一个 `canvas.fx-overlay`**（挂在 `overlayPane`，带 240px 余量，`requestAnimationFrame` 节流重绘），宠物才用 DOM 标记；缩放限制 **15~18**。
- `localhost / file://` 下 1.2s 内拿不到真实定位就自动兜底北京演示坐标（线上域名不生效、无任何 UI 按钮），且演示定位多点亮 700m 便于截图。

---

## 二、自检结果（真实执行，31 项全过）

验证方式：**Playwright + 系统 Chrome headless**（`channel='chrome'`，`--no-proxy-server`）。

> 环境坑：本机系统代理指向 `127.0.0.1:10808`（v2rayN 在跑但 curl/Chrome 走它都不通），所以 `agent-browser open` 直接超时、页面 `window.L` 为 undefined。改用 Playwright 拉起系统 Chrome 并加 `--no-proxy-server` 走直连后一切正常（直连 unpkg / jsdelivr / 高德都通）。
> 另外本机 Playwright 期望的 `chromium_headless_shell-1255` 没装（只有 1223/1248），所以脚本用 `channel='chrome'` 复用系统 Chrome。

```
$ python -m http.server 8099 --bind 127.0.0.1      # 在项目根目录起本地服务
$ python art/_ref/verify_poc.py
== 结果：31 项通过 / 0 项失败 ==
```

| # | 检查项 | 实测结果 |
|---|---|---|
| 1 | leaflet 已加载 | `object` |
| 2 | 瓦片全部落在 16 色调色盘内 | 0 / 196608 越界 |
| 3 | 瓦片是 4×4 像素块（无抗锯齿） | true |
| 4 | 调色盘正好 16 色 | 16 |
| 5 | 像素瓦片数量 > 0 | 8 张 |
| 6 | 覆盖层 canvas 有内容 | 910×1380，不透明像素 1,255,800 |
| 7 | 图鉴为 5 只（金木水火土） | `0/5` |
| 8 | 精灵表就是 5 只五行 | 金甲兽/木芽灵/水泡鱼/火兔/土壳龟 |
| 9 | 灵域 HUD 已显示 | `木灵域` |
| 10 | 探索度已点亮 | `探索 8%`（visited=2） |
| 11 | 宠物按灵域加权刷出 | 1 只（火兔，142m） |
| 12 | 宠物全在玩家 200m 内 | max 142m |
| 13 | 道馆/补给站已生成 | 视野内 2~3 个 |
| 14 | 缩放限制 15~18 | `[15, 18]` |
| 15 | 五行相克表正确 | 金→木→土→水→火→金 |
| 16 | WGS-84 → GCJ-02 纠偏生效 | 偏移 555m，偏东北 |
| 17 | 灵域半透明色块按属性着色 | wood 402,514px / water 80,080 / fire 60,513 |
| 18 | 灵域色块有 Bayer 抖动边 | wood 3,569px / water 2,702 / fire 940 |
| 19 | z15 / z18 极限缩放都有像素化瓦片 | 15:15 张、18:12 张，均 0 越界 |
| 20 | 点宠物能捕捉成功并入库 | pets 0→1 |
| 21 | 捕捉后角标更新 | `1/5`、宠物 `1` |
| 22 | 对战面板可开、双方精灵就位 | 火兔 vs 木芽灵 |
| 23 | 攻击 → 回合结算写进日志 | 3 行，含「造成 N 伤害」 |
| 24 | 战斗可正常结束 | 出现「再来一次」/「再战一场」 |
| 25 | 图鉴 5 只、1 只已解锁 | count 5 / unlocked 1 |
| 26 | 拖动地图后宠物仍在 200m 内（修掉拖图抓怪） | n=1, max=142 |
| 27 | 超出捕捉范围给"太远了"提示 | 「太远了，走近点（还差 142m）」 |
| 28 | 道馆/补给站可点出名称+类型 | 「古槐补给站 / 补给站 · 可领取补给道具」 |
| 29 | `file://` 直开也能像素化（CORS 未污染） | 8 张瓦片，tainted=false |
| 30 | console 无 error | 0 条 |
| 31 | 无未捕获页面异常 | 0 条 |

console 唯一的 warning 是「getImageData 建议加 willReadFrequently」——已给离屏小画布和覆盖层都加上，复跑后为 0 条。

原始数据：`art/_ref/poc-report.json`

### 截图证据
| 文件 | 内容 |
|---|---|
| `art/map-poc.png` | 主截图（430×900 手机视口）：像素化暗夜底图 + 迷雾走廊 + 200m 点阵圈 + 火兔 + 木灵域标签 + HUD |
| `art/map-poc-desktop.png` | 1280×800 桌面视口，金色主干道/绿地/水系更完整 |
| `art/map-poc-domains.png` | 关雾调试视角（`__mapPoc.noFog=true`），看五行色块与抖动边 |
| `art/map-poc-battle.png` | 对战面板：火兔 vs 金甲兽，克制/被抵抗提示 + 胜利结算 |
| `art/map-poc-dex.png` | 图鉴：5 只，1 只已解锁 |
| `art/map-poc-poi.png` | 补给站 popup「古槐补给站」+ 迷雾对比 |
| `art/_ref/tile_*_px.png` | 调色盘探针：原瓦片 → 像素化后对比（urban/park/water/ring/suburb/sea） |

---

## 三、未完成 / 已知限制（如实列出）

1. **灵域"相邻同属性合并"没做显式合并**：相邻同属性格子填的是同一种颜色+同种抖动纹理，视觉上连成一块，但没有做凸包/合并描边，也没做"同一灵域只画一个标签"的去重（当前按格画标签，同属性相邻会各画一个，仅在格子够大时画，最多 24 个）。
2. **初始探索度偏低**（8%）：迷雾格 330m、点亮半径 260m，初始只点亮 1~2 格；数值真实但观感偏"什么都没探索"，可以后续调迷雾格大小或点亮半径。
3. **灵域色块 alpha 只有 0.18**，在深色底图上偏淡（这是按"别挡路"刻意压低的）；要更醒目可调 `ctx.globalAlpha`。
4. **SVG 滤镜兜底路径未在真实 CORS 失败场景下验证**（高德带 CORS，`getImageData` 不会抛），只有代码实现 + 离散表按亮度排序的近似映射。
5. **`CONFIG.TILE_OSM` 备选源未实测**（只实测了高德；OSM 的 CORS 与瓦片可用性没验证）。
6. **距离计算用 GCJ-02 坐标直接 haversine**：本地尺度误差可忽略（<0.1%），但严格讲应该用同一坐标系的椭球投影。
7. **缩放动画中覆盖层要等 zoomend 重绘**：拖动/缩放动画过程中灵域与迷雾会短暂跟不上（POC 可接受，不影响数据正确性）。
8. **演示定位只对 `localhost`/`127.0.0.1`/`file://` 生效**，线上域名不注入，也没有任何按钮暴露给玩家；但 `file://` 下跨域瓦片依赖浏览器允许匿名 CORS（本机 Chrome 实测通过）。
9. 按要求**没有 git commit / push**，也没有部署；`index.html.bak-map-poc` 是改动前备份，确认后可自行删除。

---

## 四、复跑方式

```bash
cd D:/Agent/pet-battle-game
python -m http.server 8099 --bind 127.0.0.1     # 另开一个终端
python art/_ref/verify_poc.py                   # 31 项自检 + 生成全部截图
python art/_ref/quantize_probe.py               # 调色盘映射探针（离线，用 art/_ref/tile_*.png）
```

> `art/_ref/` 是 POC 验证资料目录（参考源码 `palette.ts`/`tile-layer.ts`、探针脚本、验收脚本、报告 JSON、瓦片样本），不属于游戏运行时依赖，可随时整目录删除。
