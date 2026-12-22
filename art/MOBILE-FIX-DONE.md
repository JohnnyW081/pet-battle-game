# MOBILE-FIX-DONE · 手机真机试玩反馈修复（5 项）

日期：2026-12-22 ｜ 执行：UIworker ｜ 依据：`art/MOBILE-FIX-BRIEF.md`
状态：**verify_poc.py 134 项通过 / 0 失败（连跑两次全绿）｜console error 0 / pageErrors 0 ｜ 未 commit / 未 push**
备份：`index.html.bak-mobile-fix`（179,514 B）｜`index.html` 3,289 → **3,316 行** / 236,001 → **237,774 B**

---

## 1. 界面上下自适应手机、顶满屏幕 ✅

| 改动 | 位置 |
|---|---|
| `html, body { height:100%; height:100vh; height:100dvh; overflow:hidden; overscroll-behavior:none }` | CSS 顶部 |
| `#map { position:fixed; inset:0 }`（原 `position:absolute`） | CSS |
| 新增 `syncViewport()`：`window.resize` + `orientationchange`(+120ms) + `visualViewport.resize/scroll` → `map.invalidateSize(false)` + `scheduleDraw()` | init 内 `map.on('resize')` 后 |

- 顶栏 `padding-top:calc(8px + env(safe-area-inset-top))`、底栏 `padding-bottom:calc(8px + env(safe-area-inset-bottom))` 原有保留并核对生效（headless 下 inset=0，实测 top=0 / bottom=innerHeight）。

实测（390×844，`is_mobile`+`has_touch`）：

```
scrollH=844 / innerH=844   scrollW=390 / innerW=390   bodyH=844
map.clientHeight=844 = innerHeight   map.getSize()=[390,844]   #map computed height=844px
hud-top.top=0   hud-bottom.bottom=844   hud 高 106px
overlay 画布 870×1324（视口 390×844 + PAD 余量），left/top 已同步
顶栏按钮全部在视口内（无横向溢出）
```

## 2. 竖屏优先 + 雾区竖版 ✅

- 雾层本来就是按 `map.getSize()` 实时算的（`w=size.x+PAD*2`），没有写死横版尺寸；真正的问题是**地图容器没铺满视口**导致雾幕比屏幕小 —— 第 1 项修好后竖版雾自然铺满。
- 实测：overlay 870×1324 ≥ 视口；暗幕行覆盖比例 **top=1.0 / mid=1.0 / bottom=1.0**（整屏竖版迷雾，镂空只在已探索区）。
- 竖屏布局：顶栏在 390px 宽下自动换行成两行（高 106px，不溢出），底部抽屉 106px，地图视野约 632px；`prefers-reduced-motion` 等既有行为未动。
- 截图 `art/mobile-fix-map.png`（390×844 主界面）、`art/mobile-fix-pokemon.png`（可见竖版整屏迷雾 + 中心镂空圆）。

## 3. 大地图可以缩小看范围 ✅

- `CONFIG.ZOOM_MIN: 15 → 12`（`ZOOM_MAX` 仍 18）；Leaflet 双指缩放未改。
- z12 实测：像素瓦片 12 块、`badPx=0`（仍全在 16 色盘内）、灵域/迷雾/POI 正常绘制、console 0 error。
- 刷宠仍只按玩家 200m（z12 截图中宠物只集中在中心 200m 内）。
- 截图 `art/mobile-fix-zoomout.png`。

## 4. 玩家定位点放大 1.5 倍 ✅

- `ME_SPRITE`：`SCALE 4 → 6`（8 格 × 6px = **48px 画布**，1× 显示，像素块整齐）。
- `.marker-me { width/height: 32px → 48px }`；`iconSize [48,48]`、`iconAnchor [24,24]`。
- 精度圈：新增 `ACC_CIRCLE_MULT = 1.5` + `accCircleRadius(acc)`（`max(acc||20, 10) × 1.5`，最小 15m），创建与更新两处都用它；圈描边 `weight 1→2`、`opacity .55→.7` 更醒目。
- 实测：`size=48 / cssW=48px / iconSize=[48,48] / iconAnchor=[24,24]`；`accCircleRadius(10)=15`、`(60)=90`、`meAccCircle.getRadius()=15`（accuracy=10）。

## 5. 精灵多刷几个 ✅

| 参数 | 改前 | 改后 |
|---|---|---|
| `GRID_DEG` | 0.002（≈220m） | **0.0011（≈122m）** |
| `SPAWN_CHANCE` | 0.5 | **0.85** |
| `MIN_SPAWN_COUNT` | 无 | **5（新增）** |

- `refreshPets()` 原来的「一只都没有时补 1 只」改成「不足 `MIN_SPAWN_COUNT` 时按哈希序补足」，补的格子仍来自 `cands`（已过滤 `d ≤ 200m`），且跳过冷却中的格子。
- 实测 6 组坐标（demo + 5 组偏移）200m 内只数：**10 / 10 / 8 / 9 / 10 / 10**，最远 198m、最近 25m（全部 ≤200m）。附近列表横向滚动正常（10 张卡）。
- 性能：≤10 个 64px marker + 10 张卡片，无卡顿、console 0 error。

---

## 6. 验收（真实执行）

```
$ python art/_ref/verify_poc.py
== 结果：134 项通过 / 0 失败 ==     （连跑两次一致：verify-mobile4/5.log）
console error 0；pageErrors 0（2 条 warning 均为测试自身 getImageData 提示）
```
服务用 `python -m http.server 8099 --bind 127.0.0.1` 起、验完已关闭。

新增/变更断言逐条：

| # | 断言 | 处理 | 实测 |
|---|---|---|---|
| 1 | `缩放限制 15~18` | **改判据** →「缩放限制 12~18（可缩到 z12 看范围）」 | `[12,18]` |
| 2 | `z15 / z18 极限缩放都有像素化瓦片` | **加强** → 加 z12 一档 | z12/15/18 全 `tileCount>0, badPx=0` |
| 3 | `所有宠物精灵显示尺寸 ∈ {32,64,96}` | **改范围**：把玩家点 `.marker-me` 从「宠物尺寸集合」里拿出（按反馈放大到 48），宠物判据 32/64/96 不变 | cards 32 / markers 64 / rows 64 / dex 64 / fighters 64 |
| 4 | （新增）`玩家定位点 48px（1.5× 放大，iconSize/iconAnchor 同步）` | 新增 | 48 / [48,48] / [24,24] |
| 5 | `P1-7 地形权重…` | **改采样方式，判据不变** | 见下 |
| 6 | （新增）竖屏 390×844 无滚动 / body 未挤出 | 新增 | scrollH 844、scrollW 390、bodyH 844 |
| 7 | （新增）地图铺满视口（clientHeight=innerHeight，fixed 全屏） | 新增 | 844=844、mapSize [390,844] |
| 8 | （新增）顶栏贴顶 / 底栏贴底 | 新增 | top 0、bottom 844 |
| 9 | （新增）顶栏按钮不溢出 | 新增 | 全部 left≥0、right≤390 |
| 10 | （新增）overlay 覆盖整屏（含 PAD） | 新增 | 870×1324 ≥ 390×844 |
| 11 | （新增）雾层竖版铺满（顶/底整行覆盖 ≥0.95） | 新增 | top 1.0 / bottom 1.0 |
| 12 | （新增）200m 内宠数 6 组坐标均 ≥5 只且 ≤200m | 新增 | counts [10,10,8,9,10,10] |
| 13 | （新增）玩家点 48px（390 视口内实测） | 新增 | size 48 |
| 14 | （新增）精度圈 ×1.5（10→15m、60→90m） | 新增 | 15 / 90 / mult 1.5 |
| 15 | （新增）桌面 1280×800 不回归 + resize 后自动重铺 | 新增 | scrollW 1280 / scrollH 800 / mapH 800 / hudBottom 800 / overlay 1760×1280 |

**第 5 条为什么改**：该断言原来用 `CONFIG.GRID_DEG` 当采样步长（`gx = 60000 + i%100`），刷宠网格从 0.002 变 0.0011 后采样地理窗口缩到原来的 55%，地形桶不再有代表性 → `town_metal` 掉到 0.25（<0.35）**失败**。
改为**固定 0.002° 地理步长采样**（坐标与刷宠网格密度解耦，窗口覆盖范围与改前一致），四个判据（水 0.35 / 木 0.35 / 金 0.35 / 土 0.30）**一个没动**，改后全绿。

其余 123 项断言**未放宽、未改判据**，全绿。

---

## 7. 未完成 / 限制 / 下一步

1. **地址栏收起/展开只能真机验证**：本轮用 `set_viewport_size` 改视口 + `visualViewport` 监听链路断言（桌面 1280×800 那条同时覆盖了 resize 重铺），真机上的地址栏动画仍建议装一次实测。
2. **z12 下 POI 图标偏密**（补给站网格 0.005°），未做低缩放聚合/抽稀；观感若太杂，下一步可按 `z < 13` 隐藏补给站或抽稀。
3. 200m 内只数实测 8~10（目标区间 6~10 的上沿）。若要严格 ≤10，把 `SPAWN_CHANCE` 降到 0.8 即可（当前哈希下个别点位会满格全刷）。
4. 顶栏在 390px 宽下换行成两行（106px 高），未做单行压缩；不溢出、不遮挡，暂不改。
5. 未 commit / 未 push；`art/_ref/verify-mobile1..5.log` 保留了每次调参的完整输出（含 1 次真实失败，便于复盘）。

---

## 8. 复现命令

```bash
cd /d/Agent/pet-battle-game
python art/_ref/apply_mobile_fix.py      # 打补丁（锚点命中数≠1 直接报错）
python -m http.server 8099 --bind 127.0.0.1 &
python art/_ref/verify_poc.py            # 134 项
```
