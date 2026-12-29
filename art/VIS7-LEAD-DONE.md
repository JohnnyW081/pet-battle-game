# VIS7-LEAD DONE · LEADworker（① 断言清理 + 删除隐藏锚点 ② 野生宠 10 秒定时刷新 方案A）

> 依据：`art/VIS7-BRIEF-LEAD.md` ｜ 日期：2026-12-29
> 前置检查：`hc ls --all --table` 确认 **t67 uiworker=done**（t66 artworker / t69 mapworker 也 done，只有本终端在写 `index.html`）后才动手
> 备份：`index.html.bak-vis7-lead`（5476 行 / 617,009 字节）｜ **未 commit / 未 push**

---

## 任务 A：清理写死断言 + 删除隐藏锚点

### A1 删除的锚点（`index.html`）
| 删除内容 | 位置 |
|---|---|
| `<span class="menu-legacy">` 里的 `#btnPets` / `#btnDex` 两个 4×4 不可见锚点 | HUD 下方 |
| `.menu-legacy` / `.menu-legacy .btn` CSS 两条 | 样式区 |
| `getElementById('btnDex').addEventListener(...)` / `btnPets` 两个旧监听器 | init 区 |

删完确认：`grep -c "btnPets\|btnDex" index.html` = **0**；菜单弹层三项 `#menuPets` / `#menuDex` / `#menuRole` 仍能打开 `#petsModal` / `#dexModal` / `#roleModal`；徽章 `#petCount` / `#dexCount` 仍在菜单项里并正常更新（由 verify_poc / verify_econ_shop 回归覆盖）。

### A2 改掉的断言（只改等价，未放宽任何其它检查）
| 文件 | 原断言 | 现断言 |
|---|---|---|
| `art/_ref/verify_econ_shop.py` E29 | `topbar['count'] == 6` | **顶栏 5 个可见按钮** `set(ids) == {btnNation, btnSound, btnMenu, btnShop, btnBattle}` **+ 菜单弹层 3 项** `set(menuItems) == {menuPets, menuDex, menuRole}`，仍断言不重叠 / 不溢出 / 全在视口内 |
| `art/_ref/verify_econ_shop.py` L436 | `page.click('#btnPets')` | `page.click('#btnMenu')` → `page.click('#menuPets')` |
| `art/_ref/verify_poc.py` ×4 | `page.click('#btnPets'/'#btnDex')` | 新增助手 `open_via_menu(page, 'menuPets'/'menuDex')`（`#btnMenu` → 菜单项） |
| `art/_ref/verify_poc.py` ×1 | `document.getElementById('btnPets').click()` | `btnMenu.click(); menuPets.click();` |
| `art/_ref/vis4_roles_shot.py` ×2（附带修） | `p.click('#btnRole')` | `p.click('#btnMenu')` → `p.click('#menuRole')` |
| `art/_ref/verify_live_vis2.py`（附带修） | `hudBtns` 含 `btnDex/btnPets` | 改为 `btnMenu/btnBattle/btnShop/btnSound/btnNation` + 新增 `menuItems` 三项 |

## 任务 B：野生宠 10 秒定时刷新（方案 A：只补齐不足）

### B1 `CONFIG`
```js
SPAWN_REFRESH_MS: 10000,  // VIS7：野生宠定时刷新间隔（方案A 只补齐不足，不整批换血）
```
其余 `SPAWN_*` / `PET_MIN_GAP_M` / `LOD_MAX_ZOOM` **一字未改**。

### B2 定时器（新增 4 个函数 + init 启动）
| 函数 | 作用 |
|---|---|
| `spawnRefreshTick()` | `spawnTicks++` → 后台标签页（`visibilityState==='hidden'`）跳过 → `refreshPets()` |
| `startSpawnTimer()` | **先 `stopSpawnTimer()`** 再 `setInterval(spawnRefreshTick, CONFIG.SPAWN_REFRESH_MS)`（保证只有一个定时器，不泄漏） |
| `stopSpawnTimer()` | `clearInterval` + 置 null |
| `spawnTimerState()` | 验证出口：`{running, ms, ticks, intervalCount}` |

- init 里 `startSpawnTimer()`；`window.addEventListener('pagehide', stopSpawnTimer)` 离开页面清理
- **方案 A 复用现有 `refreshPets()`**（未改补齐算法）：它本身就是「走出 200m 移除 + `size < SPAWN_COUNT_MIN` 才补到 MIN~MAX（6~10）+ 14m 间距 + 随机散点」→ 数量已足时**不替换任何已有 marker**；`z < LOD_MAX_ZOOM(12)` 时直接 return（低缩放不刷）
- `window.__mapPoc` 新增出口：`spawnTimerState / startSpawnTimer / stopSpawnTimer / spawnRefreshTick`

## 验收

### 新增 `art/_ref/verify_vis7_spawn.py` —— **15/15 PASS**
日志 `art/_ref/vis7-spawn.log` ｜ 报告 `art/_ref/vis7-spawn-report.json`

| # | 检查项 | 结果 |
|---|---|---|
| W1 | `CONFIG.SPAWN_REFRESH_MS = 10000` | ✅ |
| W2 | 补齐参数未改（6/10/14m/200m/LOD 12） | ✅ |
| W3 | 定时器已启动且间隔 = 10000（`running:true, intervalCount:1`） | ✅ |
| W4 | **真实等 11s**：ticks 0 → 1（定时器确实在跑） | ✅ |
| W5 | 数量 <6（1 只）→ 一次刷新补齐到 9 只（6~10） | ✅ |
| W6 | 补齐后全部在 200m 内（最远 187.7m）且间距 ≥14m | ✅ |
| W7 | 数量已足（9 只）再刷新：**原有 key 与坐标全部保留、无新增**（不整批换血） | ✅ |
| W8 | 注入 445m 外的野生宠 → 一次刷新后被移除 | ✅ |
| W9 | **z<12（z=8）刷新被跳过**：数量 9 → 9 不变 | ✅ |
| W10 | 回到 z≥12（z=16）刷新恢复，补齐 6~10 | ✅ |
| W11 | `stopSpawnTimer()` 后 running=false 且 11s 内 ticks 不增长 | ✅ |
| W12 | 重复 `startSpawnTimer()` ×3 仍为单一定时器（`intervalCount:1`） | ✅ |
| W13 | `pagehide` 事件自动清理定时器 | ✅ |
| W14 | 全程 console error = 0 | ✅ |
| W15 | 全程 pageError = 0 | ✅ |

### 全套回归（LEAD 独立重跑，日志 `art/_ref/vis-vis7-*.log`）
| 脚本 | 结果 | 说明 |
|---|---|---|
| `art/_ref/verify_poc.py` | **175 通过 / 0 失败** | 项数 174→175 来自 VIS4/VIS5 角色断言（非本次新增）；**定时刷新未造成 flaky** |
| `art/_ref/verify_econ_shop.py` | **36/36** | E29 已按新结构改写 |
| `art/_ref/verify_battle_exit.py` | **12/12** | — |
| `art/_ref/verify_lowzoom.py` | **38/38** | 本轮无瓦片超时 |
| `art/_ref/vis_ui_shots.py` | **20 checks / 0 fails** | — |

### 数值核对（`art/_ref/vis_logic_diff.py` → `vis-vis7-logic.txt`）
- `CONFIG`：109 → 110 键，**仅新增 `SPAWN_REFRESH_MS`，原有 109 键数值零改动**
- 核心函数：`haversine / typeMult / calcDamage / moveDamage / catchChanceFor / curCatchChance / tryCatch / statsFor / petHp / spawnWildPet` **全部 SAME**
- `phase` 赋值分布 18→18；`refreshPets` 补齐算法未改

## 现状实测

| 项 | 值 |
|---|---|
| `index.html` | **5,491 行 / 617,597 字节**，sha256 `987993522929470dae6d431ed52026bd4f37c3e8215a48d774ec851386b5ff63` |
| 本轮改动量（vs `index.html.bak-vis7-lead`） | **+30 −15 行** |
| 端口 8099 | 验收后已关（无 LISTENING） |

## 需要你确认 / 遗留

1. **HUD 刷新倒计时没做**（简报说用户没提先不做）：要不要在底栏显示「下次刷新 8s」？要的话我加。
2. **后台标签页跳过刷新**（`visibilityState==='hidden'` 时 `spawnRefreshTick` 只计 tick 不刷新）：省电；回到前台下一个 10s 周期继续。若希望后台也刷，去掉那一行判断即可。
3. 定时刷新会让地图宠物在 10s 周期内自然补齐/移除，`verify_poc` 未因此 flaky（175/175 已实测）。
4. `PROGRESS.md` 快照（行数/字节/验收数）本轮**未改**，等统一收尾时更新。

## 本轮新增/修改文件

- 改：`index.html`（删锚点 + 定时刷新）、`art/_ref/verify_econ_shop.py`、`art/_ref/verify_poc.py`、`art/_ref/vis4_roles_shot.py`、`art/_ref/verify_live_vis2.py`
- 新增：`art/_ref/verify_vis7_spawn.py`、`art/_ref/vis7-spawn-report.json`、`art/_ref/vis7-spawn.log`、`art/VIS7-LEAD-DONE.md`
- 备份：`index.html.bak-vis7-lead`
