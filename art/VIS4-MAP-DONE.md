# VIS4-MAP · MAPworker 完工报告（定位点：5 个可选角色）

日期：2026-12-29 ｜ 依据 `art/VIS4-BRIEF-MAP.md`
备份：`index.html.bak-vis4-map`（改动前）。不 commit / 不 push。

## 一、改了什么（index.html，共 7 处）

1. **`ME_SPRITE` → 5 个可选角色**（约 L2541 区块）
   - `ME_ROLES[5]`：16×16 字符网格 + 各自色盘（透明底 / 1px `#05070f` 深色描边 / 每套 ≤5 色）。
   - `ME_SPRITES[5]`：5 张 48px dataURL 预生成（`pixelIconCanvas(art, pal, 3)` → 16 格 × 3px）。
   - `meRoleIdx()`（读 `state.meRole`，非法值回 0）+ `meSpriteURL()`。
   - 角色 0 就是 `art/vis3-me-sample.png` 里用户认可的 16×16 小人（红衣男孩，比例未改）。
2. **`state.meRole` 持久化**
   - 初始 state 增 `meRole: 0`；`loadState()` 读档校验（数字且在 0~4，否则回 0）；`saveState()` 自动随存档写盘。
3. **玩家 marker 取当前角色**
   - 创建时 `iconUrl: meSpriteURL()`；仍 `iconSize [48,48]`、`iconAnchor [24,24]`、`className 'marker-me'`、`image-rendering:pixelated`。
4. **角色选择入口（HUD）**
   - 顶栏新增 `#btnRole`「角色」按钮（在「商店」右侧）；`#roleModal` 弹窗 + `.role-grid` / `.role-card` CSS（96px 预览 + 名字，选中态金色内框 `.sel`）。
   - `renderRolePicker()` / `setMeRole(i)` / `openRole()`：点选即换 → `state.meRole = i` → `saveState()` → `meMarker.setIcon(...)` → 重渲染选中态。
5. **`__mapPoc` 导出**：`meRoles / meSprites / meRoleIdx / setMeRole / openRole`（验收用）。
6. **窄屏 HUD 修复**：多了一个按钮后 390px 宽度下按钮文字会竖排换行 → `@media (max-width:440px)` 里 `.hud-actions` 不换行 + 横向可滚动、按钮 `white-space:nowrap`。
7. **`art/_ref/verify_poc.py` 加严**（只加严，不放宽其它项）：新增 1 条断言 —— 5 个角色 / 16×16 网格 / 每套 ≤5 色 / 透明底 / 48px / 锚点 [24,24] / 切换后图标变化 + `localStorage.meRole` 写入成功（测完恢复 0）。断言数 174 → 175。

**没动**：CONFIG 玩法数值、`regionAt()`、定位/刷宠/战斗状态机、瓦片/迷雾/灵域渲染、其它验收项。

## 二、5 个角色（`art/vis4-me-roles.png`）

| # | 名字 | 配色（≤5 色） |
|---|---|---|
| 0 | 红衣男孩（默认） | `#05070f` 描边 / `#6b4a2a` 发 / `#f2c48a` 肤 / `#c9452e` 衣 / `#2f6fd0` 裤 |
| 1 | 蓝裙女孩 | 描边 / `#e8b13a` 发 / 肤 / `#2f6fd0` 裙（4 色） |
| 2 | 绿帽探险者 | 描边 / `#2f7a3f` 帽 / `#6b4a2a` 发裤 / 肤 / `#d9a441` 衣 |
| 3 | 黄衣小孩 | 描边 / `#4a3020` 发 / 肤 / `#e8c53a` 衣 / `#2f6fd0` 裤 |
| 4 | 紫发少年 | 描边 / `#8b5cf6` 发 / 肤 / `#3a2a5a` 衣 / `#2a2f4a` 裤 |

实测（`art/vis4-me-roles.json`）：5 套均 48×48、网格 16×16、颜色数 4~5、透明像素占比 37%~45%、pageError 0；
切换角色后 marker `iconUrl` 变化 ✓；`localStorage.meRole` 写入 2 ✓；刷新页面后仍是角色 2 ✓（已复位为 0）。

## 三、截图
- `art/vis4-me-roles.png` — 5 角色并排 48px + 96px，标名字，两套背景（#0B1020 / 地图草地）
- `art/vis4-role-picker.png` / `-sel.png` — 桌面选择弹窗（含选中金框）
- `art/vis4-role-picker-mobile.png` — 390×844 弹窗
- `art/vis4-map-mobile-role1.png` — 手机上角色 1 的定位点效果

## 四、回归（`python -m http.server 8099 --bind 127.0.0.1`，用完已关）

| 脚本 | 结果 |
|---|---|
| `verify_poc.py` | 175 通过 / 0 失败（含新增 VIS4 断言） |
| `verify_lowzoom.py` | 38 通过 / 0 失败 |
| `verify_hefei_style.py` | 15 通过 / 0 失败 |
| `verify_allstyle.py` | 14 通过 / 0 失败 |

## 五、风险 / 遗留
- 角色只在「定位点」生效，不影响精灵/宠物形象。
- 窄屏 HUD 现为横向可滚动（8 个按钮 + 徽章在 390px 下正好放下，再窄需滑动）。
- 角色切换只换 marker 图标，不重置定位/探索/存档其它字段。
