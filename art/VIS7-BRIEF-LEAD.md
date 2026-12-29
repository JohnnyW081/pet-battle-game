# VIS7-BRIEF · LEADworker（① 改掉验收断言里写死的按钮数 6 / 删除隐藏锚点 ② 野生宠 10 秒定时刷新 方案A）

> 日期：2026-12-29 ｜ 用户拍板两条：
> 「② 改掉删除」= 把 `verify_econ_shop.py` E29 等写死顶栏按钮数的断言改掉，并**删除 UIworker 为兼容旧断言加的 `#btnPets` / `#btnDex` 两个 4×4 隐藏锚点**。
> 「A」= 地图野生宠每 10 秒刷新一次，采用**方案 A：只补齐不足（不整批换血）**。
> 规则：`AGENTS.md` + `PI-ROSTER.md` LEADworker；备份 `index.html.bak-vis7-lead` 后再动 `index.html`；不 commit/push；失败熔断 3 次。
> **串行：t66 ARTworker 正在把进化 15 只样图重写（只动 art/，不碰 index.html）；UIworker 的 VIS7（无改动或极小）随时可能写 index.html —— 动手前先 `hc ls` 确认 uiworker=done，并确认没有别人在写 index.html。**

## 任务 A：清理断言与隐藏锚点
1. 找到 `art/_ref/` 里所有硬编码顶栏按钮数量/按钮 id 的断言（已知：`verify_econ_shop.py` E29 `topbar['count'] == 6`；`verify_poc.py` 里可能还有 `btnPets`/`btnDex`/`btnRole` 等直接按 id 取点）。改成**按新 UI 结构**写：顶栏 5 个可见按钮（`btnNation`/`btnSound`/`btnMenu`/`btnShop`/`btnBattle`），宠物/图鉴/角色走「菜单」弹层里的三项。**只允许改成与新结构等价的断言，不许放宽其它检查。**
2. 删除 `index.html` 里 `#btnPets` / `#btnDex` 两个 4×4 透明不可见锚点（UIworker 为兼容旧断言临时加的），删完确认菜单弹层里的三项仍能正常打开 `#petsModal` / `#dexModal` / `#roleModal`，徽章 `#petCount`/`#dexCount` 仍更新。
3. 跑全套：`verify_poc.py`、`verify_econ_shop.py`、`vis_ui_shots.py`、`verify_battle_exit.py`、`verify_lowzoom.py`（`python -m http.server 8099 --bind 127.0.0.1`，用完关；日志只取汇总行）。**必须 verify_econ_shop 36/36（或新的全过）**。

## 任务 B：野生宠 10 秒定时刷新（方案 A）
现状（实测）：`refreshPets()` 只在 GPS 更新 / moveend / init 调（无定时器）；200m 内保持 6~10 只（`SPAWN_COUNT_MIN=6`/`MAX=10`），`PET_MIN_GAP_M=14`，走出 200m 消失，逃跑/战败 30s 冷却；低缩放 z<12 隐藏不刷。
用户要：地图上的宠物 **10 秒刷新一次**，方案 A = 只补齐不足，不整批换血。
1. `CONFIG` 新增 `SPAWN_REFRESH_MS: 10000`（单点可调）。
2. 加一个定时器（`setInterval` 或基于 `requestAnimationFrame/timeout`）：每 `SPAWN_REFRESH_MS` 调一次 `refreshPets()`（仅 z≥12 且开放区域内生效；低缩放跳过）。**定时器要能清（页面 unload 或测试 Stop 时）**，别泄漏多个。
3. 方案 A = 现有 `refreshPets()` 逻辑本身就是补齐（走出 200m 移除 + 不足 6 只补到 6~10 随机、14m 间距、不走重复 key）—— 确认复用即可，**不改**补齐算法与数值（除非发现 bug）。
4. HUD 可选：是否显示「刷新倒计时」——用户没提，先不做，DONE 里问一句。
5. 新增验收断言（如 `art/_ref/verify_vis7_spawn.py`）：定时器存在且间隔=10000；等一个周期后：① 走出 200m 的已移除；② 数量 <6 时会补到 6~10；③ 数量已足时不整批替换（原有 marker key 保留）；④ z<12 不刷。写进 DONE。
6. 注意 `verify_poc.py` 里可能有对 `refreshPets` 调用次数或宠物数量的稳定性断言——定时器可能让这些断言变 flaky（宠物随机换），跑完确认是否要同步调整（同样只许等价/加严，记录在 DONE）。

## 禁止
- 不改捕捉率/伤害/克制/稀有度/闪光等玩法数值（只加定时刷新）；不改状态机核心；不 commit/push。
