# VIS3-MAP · MAPworker 完工报告

日期：2026-12-29 ｜ 依据 `art/VIS3-BRIEF-MAP.md`
串行约定：`art/VIS3-TEXT-DONE.md` 出现后才动 `index.html`；等待期只读诊断 + 方案稿（`art/VIS3-MAP-NOTES.md`）。
备份：`index.html.bak-vis3-map`（改动前，605,958 字节）。不 commit / 不 push。

## 一、改了什么（全部只在 index.html 地图显示层）

### ① 道路名称对齐真实地图（`drawMapLabels()`）
- **锚点**：由「瓦片内最长环的中点」改为**视口内可见路段**的弧长中点（先按视口裁剪，可见长度 < 70px 不标）。
- **同名去重**：同一条路只保留可见最长的一段（旧版按 90×70px 网格签名，同一路名会在多个瓦片各画一次）。
- **文字沿道路方向旋转**（中点 ±14px 窗口首尾点差取方向，归一到 [-90°,90°]，不会倒着念），居中压在路线上；重叠检测改用旋转后的 AABB。
- **可读性修正**：旧版先画浅色字、再在同一位置盖深色字 → 实际是深色字压深色底（几乎看不清）；改为深色描边 `strokeText` + 浅色 `fillText`，并去掉 0.62 半透明底板（底板会盖住道路线）。
- 地名（place）保留金点 + 文字，同样修正描边顺序。
- 未动：瓦片/道路几何、数据源、attribution、CONFIG。

### ② 网格线变细
- 实测确认“网格线”= **灵域交界缝**（`DOMAIN_GRID_DEG` 0.01° 网格：z14 竖线间距 116.5px = 0.01° 经度、z15 = 233px，与 OSM 叠加无关，纯显示层）→ `SEAM: 2 → 1`（另 1px 属性色阶梯边保留，验收断言的 0.75/0.25 档像素仍在）。
- 另一层网格：已探索区内的**迷雾格边** 2px → 1px（`t: 2 → 1`，alpha 档不变）。
- 标注图：`art/vis3-map-grid-before.png`（z15，红线标出 seams）；z15 同一位置 4× 放大对比：2px → 1px。

### ③ 定位中心点改「人物角色形象」——样图已出，**等用户点头后再替换**
- 样图：`art/vis3-me-sample.png`（旧圆靶 vs 新 16×16 正面小英雄；48px / 96px 最近邻；`#0B1020` + 地图草地 + 真实地图截图三种背景）。
- 新形象：16×16 字符网格、5 色（`#05070f` 描边/眼/鞋、`#f2c48a` 皮肤、`#6b4a2a` 头发、`#c9452e` 上衣、`#2f6fd0` 裤子）、透明底、自动 1px 深色描边，仍 48px / anchor [24,24]。
- **未替换 `ME_SPRITE`**（按要求等用户点头）。点头后替换 + 在 `art/_ref/verify_poc.py` 只加严一条断言（16×16 网格 / ≤5 色 / 透明底 / 48px）。

## 二、验收证据（实测）

| 项 | 证据 |
|---|---|
| 路名对齐 | 与 OSM 标准瓦片同框：`art/vis3-osm-before.png` / `art/vis3-osm-after.png`（`art/_ref/vis3_osm_compare.py`，z17 同一地理范围 1280×800，24 张 OSM 瓦片拼接）；blend 叠加确认我们渲染的路网与 OSM 几何重合（台基厂头条/二条、台基厂大街、大华路、东长安街、王府井） |
| 前后对比 | `art/vis3-map-labels-before-after.png`（同区域 z17：before 深字压深底+水平 → after 浅字描边+沿路旋转） |
| 网格线 | `art/vis3-map-grid-before.png`；z15 实测线宽 2px → 1px；格线位置未变（233/466/699/932/1165px） |
| 截图 | `art/vis3-diag-before-z17/z15/z14.png`、`art/vis3-diag-after-z17/z15/z14.png` |

回归（`python -m http.server 8099 --bind 127.0.0.1`，用完已关）：

| 脚本 | 结果 |
|---|---|
| `verify_poc.py` | 174 通过 / 0 失败 |
| `verify_lowzoom.py` | 38 通过 / 0 失败 |
| `verify_hefei_style.py` | 15 通过 / 0 失败 |
| `verify_allstyle.py` | 14 通过 / 0 失败 |

pageError 0（截图脚本采集）。

## 三、真实地图比对来源说明
- 底图数据源：OpenFreeMap（OpenMapTiles schema，OSM 数据）。
- 比对基准：**OpenStreetMap 标准瓦片** `tile.openstreetmap.org/17/{x}/{y}.png`（经本机代理 127.0.0.1:10808 拉取，24 张，缓存于 `art/_osm_tiles/`），与我们的 z17 截图同一经纬度范围、同一像素比例并排；并用 50% 混合叠加确认道路几何重合。
- 高德瓦片需 key 且为 GCJ-02 偏移坐标系，未用；OSM 与本项目底图同为 WGS-84/Mercator，可直接逐像素比对。

## 四、风险 / 遗留
- 路名旋转后使用抗锯齿文字（非像素硬边），这是真实地图的常规做法；如需纯像素风可改成 15° 步进，未做。
- 标签重叠检测只避让标签，不避让宠物/玩家 marker（`台基厂头条` 在默认视角下可能贴着玩家点）。
- ③ 未替换，等用户看 `art/vis3-me-sample.png` 点头；替换后会重跑四套回归。
