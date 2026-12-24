# 合肥试点简报 · HEFEI-PILOT（暖色 SNES 风地图垂直切片）

> 日期：2026-12-24 ｜ 发起：用户（「做合肥试点」）｜ 依据：`art/STYLE-PROPOSAL.md` v2 + `art/style-proposal/MAP-FEASIBILITY.md`
> 性质：**垂直切片试点**——只把**合肥**的地图渲染切到暖色 SNES 风；北上广深保持现有暗色风（现有 175 项验收用北京定位，必须继续全绿）。
> 铁律：同一时间只有 **MAPworker** 改 `index.html`；ART 只写 `art/`；本轮不 commit / 不 push；改前备份 `index.html.bak-hefei-style`。

---

## 一、试点目标（最小可上线验证）

在合肥（`CONFIG.REGIONS` 合肥中心 31.8206,117.2272，半径 35km）进入游戏时，地图显示为参考图的**暖色 SNES 顶视像素风**：
- 草地（黄绿 + 纹理 + 草簇/野花）、青蓝水面（2 帧波纹）、暖沙土路/石板路/铺装、暖灰褐**伪崖壁**（地块边界，表 2~3 行岩层 + 投影）
- 树（绿/秋/混叶）、灌木、石、花等 **props**（z≥14 才放，确定性哈希摆放，≤80 个/瓦片）
- 其它四城（北京/上海/广州/深圳）**保持现有暗夜霓虹渲染不动**
- HUD/精灵/玩法/交互本轮不动（保持现有，后续 Phase 1 再换）
- 性能可接受（合肥 z14 单瓦片纯绘制目标 ≤ 130ms，实测记录在 DONE）

## 二、ARTworker 交付（第一步，最小 tileset；只写 `art/style-proposal/`）

### 文件
| 文件 | 说明 |
|---|---|
| `art/style-proposal/tileset.png` | 16×16 px/tile 的 PNG 图集（1x 像素，透明底除 prop 外不透明），列布局由 `tileset.json` 描述；只含本轮最小集 |
| `art/style-proposal/tileset.json` | `{ "tileSize":16, "tiles": { "<KEY>": {"x":col,"y":row} ... }, "anims": { "WATER": ["WATER_A","WATER_B"] } }` |
| `art/style-proposal/props.png` | props 图集（透明底，尺寸可变：树约 32×40、灌木 16~20、石 12~16、花 8~12） |
| `art/style-proposal/props.json` | `{ "<KEY>": {"x":..,"y":..,"w":..,"h":..,"anchor":[ax,ay]} }`（anchor 为底部中心） |
| `art/style-proposal/gen_tileset.py` | 生成上面 4 个文件（可复现、幂等） |
| `art/style-proposal/tileset-verify.py` | 检查：每 tile 16×16、色数 ≤16/类、alpha 仅 0/255（除明确光晕）、关键 key 齐全 |
| 更新 `STYLE-PROPOSAL.md` | 加一节「合肥试点最小图集」：key 列表 + 逻辑尺寸 + 色盘 |

### 必需 KEY（MAP 直接按名引用，**不能改名**；可多给但不许缺）
- 地表：`GRASS_A` `GRASS_B` `GRASS_C` `GRASS_D` `WOOD_FLOOR` `FARM` `PAVE` `BARE`
- 水：`WATER_A` `WATER_B` `SHORE_DEEP` `SHORE_SAND`
- 路：`ROAD_DIRT` `ROAD_STONE` `ROAD_SMALL` `PATH_DIRT`
- 崖壁（横向 16×16、水平可平铺，MAP 按行叠成 2~3 行立面）：`WALL_TOP`（亮顶面）`WALL_ROW_A`（上层岩纹）`WALL_ROW_B`（下层岩纹）`WALL_EDGE`（深缝/底边）
- props：`TREE_GREEN` `TREE_AUTUMN` `TREE_MIX` `BUSH` `ROCK` `FLOWER`
- 可选加分：`HOUSE_S` `HOUSE_L` `TREE_SMALL`（有就接，没就不阻塞）

### 规范
- 尺寸：tile 16×16；每类独立小盘 ≤16 色；彩色深描边（无纯黑）；alpha 主体仅 0/255；确定性生成（无随机）
- 像素比例保持：16×16 tile → 4× 放大到 64px 画在 256px 瓦片上（每个 art 像素=4px），沿用现有 `PIXEL_BLOCK:4` 手感

### 回报
`hc send t4k "HEFEI PILOT ART 完成: tileset-verify X/X, key数 N"`

## 三、MAPworker 交付（第二步，等 ART 图集落地后；只有它能改 `index.html`）

1. **备份**：`Copy-Item index.html index.html.bak-hefei-style`
2. **试点开关**：`CONFIG.STYLE_PILOT = { city: '合肥', renderer: 'snes' }`；`regionAt()` 命中合肥时 `createTile` 走新渲染器，其它城市原路径不变（旧逻辑不动）。
3. **新渲染器**（按 `MAP-FEASIBILITY.md` §3~§5 实现最小闭环）：
   - tileset/props 图集 base64 内嵌进 `index.html`（由构建脚本生成；总增量 ≤ 60KB）
   - 64×64 tile-id 网格填充 → 查表 drawImage（不再逐像素最近邻限色）
   - 地表映射：水→WATER+岸线、landcover grass→GRASS_*、wood→WOOD_FLOOR、farmland→FARM、landuse 铺装→PAVE、道路→ROAD_DIRT/STONE/SMALL/PATH_DIRT、兜底 MEADOW=GRASS_A（**不要深蓝底**）
   - 修复 MAP 评估发现的两个映射 bug（合肥范围内）：`park` 层不画；`farmland` 归 FARM
   - 伪崖壁：landcover 闭合多边形（≥8×8 逻辑、朝下外边）画 `WALL_TOP/WALL_ROW_A/WALL_ROW_B/WALL_EDGE` + 2px 投影（~80 行）
   - props：4×4 候选位 + 占用位图 + 确定性哈希（禁用 `random`），z12~13 不放、z14~15 只放 TREE/HOUSE、z16~18 全放；每瓦片 ≤80；按 y 排序绘制
   - 灵域黑缝：**试点内改深褐/深绿**（不画纯黑）；其它城市不变
   - 降级底 `paintDegradedTile` 在合肥用暖色铺底
4. **验收**：
   - 现有 `verify_poc.py` 175 项必须仍 **全过**（北京定位；跑前起 8099 服务）
   - 新增 `art/_ref/verify_hefei_style.py`（Playwright，定位合肥 31.8206,117.2272，移动视口 390×844）：暖色盘就位（≥40 色）、合肥瓦片为暖色（平均明度高/非深蓝）、props 存在且 z12=0 / z14≤80、同瓦片两次渲染逐像素一致、崖壁像素存在、其他城市（北京）仍走旧渲染（16 色盘/`backdrop-filter` 不变）、console error 0；截图 `art/style-proposal/hefei-mobile.png` / `hefei-z14.png` / `hefei-z17.png`
   - 性能记录：合肥 z14 单瓦片纯绘制中位数（目标 ≤130ms；若 >130ms 先在 DONE 报告并给优化建议，不阻塞试点）
5. **文档**：写 `art/HEFEI-PILOT-DONE.md`（改了什么/行号/验收/性能/已知问题），`PROGRESS.md` 记录表加一行；不 commit / 不 push
6. 回报：`hc send t4k "HEFEI PILOT MAP 完成: 175/175 + hefei N/N, z14 Xms"`

## 四、顺序与依赖
1. ART（本轮先发）→ 出图集 + 自检
2. 我核对图集 → 发 MAP 开工
3. MAP 完成后我独立重跑 175 + 新验收 + 看截图 → 给用户看结果
4. 用户满意 → 再决定是否推广到其余 4 城 + 换 HUD/精灵（Phase 1 全量）
