# VIS6-BRIEF · UIworker（顶部按钮合并成菜单 + 顶部线条变细与底部一致 + 中文字体统一大小）

> 日期：2026-12-29 ｜ 用户原话：「上方 UI 的宠物图鉴角色可以合并成一个菜单；顶部 UI 线条可以细一些和底部一致粗细；中文字体统一大小」
> 规则：`AGENTS.md` + `PI-ROSTER.md` UIworker；备份 `index.html.bak-vis6-ui` 后改；只动显示层；不改 CONFIG 玩法数值/公式/状态机；不 commit/push；失败熔断 3 次。

## 任务 A：顶部「宠物 / 图鉴 / 角色」三个按钮合并成一个菜单
- 现状：`.hud-actions` 里有 7 个按钮：`#btnNation 全国`、`#btnSound 音效`、`#btnPets 宠物 0`、`#btnDex 图鉴 0/5`、`#btnShop 商店`、`#btnRole 角色`、`#btnBattle 对战`。
- 要求：把 **宠物 / 图鉴 / 角色** 合并成**一个菜单按钮**（如 `#btnMenu 菜单` 或带 ▾ 的按钮），点开弹出一个小面板/下拉（像素风，与现有弹窗风格一致，2px `#05070f` 外框 + 内高光），里面三项：**宠物（带数量徽章）· 图鉴（带 0/5 徽章）· 角色**。
  - 三项点击后分别打开原来的 `#petsModal` / `#dexModal` / `#roleModal`（复用现有 open 逻辑）。
  - 徽章数字沿用原来的 `#petCount` / `#dexCount` 更新逻辑（合并后位置变了，但 id 保留或同步更新 `updateBadges()`）。
  - 顶栏按钮数从 7 → 5（全国 / 音效 / 菜单 / 商店 / 对战）。
  - 窄屏 390×844 不溢出；菜单弹层不挡关键操作、点外面能关。
- 注意：`verify_poc.py` / `verify_econ_shop.py` 里有按按钮个数（6/7）的断言，可能需由 LEADworker 同步改（你**不改**验收脚本，只改产品，在 DONE 里写明哪条断言受影响）。

## 任务 B：顶部 UI 线条变细，与底部一致
- 现状：`.hud-top` 下边 `border-bottom:2px solid #1a2542`（顶部）；`.hud-bottom` 上边 `border-top:2px solid #1a2542`（底部）——都是 2px。
- 用户说「顶部线条可以细一些和底部一致粗细」：先实测确认顶部/底部现在各自实际线宽（含 box-shadow inset 的 2px）。若底部是 2px 而顶部也是 2px，则用户可能觉得顶部那条加上按钮/元素边框看起来更重 → 统一成**同一条细线**（例如两边都用 `border-*-width: 1px` + 去掉多余 inset 高光），**顶部和底部一致**。在 DONE 里写清改前/改后两边各是多少 px。
- 顺带：`.hud-top` 的 `box-shadow: inset 0 -2px 0 #0b1020` 这类加粗内高光如与细线冲突可去掉。

## 任务 C：中文字体统一大小
- 现状字号：中文字 12px 为主，但有几处不同（`.hud-title` 12、`.hud-pill` 12、`.btn` 12（移动端 10）、`.bottom-head h3` 10、`.pet-card .name` 10 等——底部抽屉 VIS5 已缩到 10px）。
- 用户「中文字体统一大小」：**全页中文字统一成一个字号（12px）**？但底部抽屉 VIS5 刚按用户要求缩成 10px——两者冲突时以最新指示为准：请先量清楚当前所有中文文本的 font-size，列一张表，统一到一个字号（建议 12px，若用户底部 10px 是有意保留，请在 DONE 里列出「保留 10px 的只有底部抽屉」并说明），**不要留 11/13 半档**；数字/英文仍按 `.num` 规则 10px（比中文小）。
- 如与 VIS5「底部文字小一号」冲突：DONE 里写明，给出你选哪个及理由，让用户拍板。

## 回归
- `verify_poc.py` / `vis_ui_shots.py` / `verify_battle_exit.py`（`python -m http.server 8099 --bind 127.0.0.1`，用完关）。
- 写 `art/VIS6-UI-DONE.md` + 截图 `art/vis6-ui-*.png`，完工 `hc send t4k`。

## 禁止
- 不改 CONFIG 玩法数值、公式、状态机；不 commit/push。
