# VIS10-BRIEF · UIworker（顶部方框变细 + 全局点击音效 + 文案「宠物→精灵」+ 金币/徽章改符号+数值）

> 日期：2026-12-29 ｜ 用户原话（5 条）：
> ①「顶部的文本方框太粗了 要跟底部一样粗细」
> ②「点击任何东西都需要有音效」
> ③「把文案宠物改为精灵字样」
> ④「金币直接是一个符号+数值放在徽章后面即可」
> ⑤「徽章也是一个符号即可」
> 规则：`AGENTS.md` + `PI-ROSTER.md` UIworker；备份 `index.html.bak-vis10-ui`；只动显示层/文案/音效绑定（+必要时小改 `updateCoinHud`/`updateGymBadge` 这类显示函数，不改玩法数值/公式/状态机）；不 commit/push；失败熔断 3 次。

## ① 顶部文本方框变细，和底部一致
- 现状：`.hud-pill`（区域/灵域/探索/徽章/金币 那几个方框）是 `border:2px solid #05070f; box-shadow:inset 0 0 0 1px #4a5b80;`（粗）；`.hud-top` 下边和 `.hud-bottom` 上边 VIS6 已统一 1px `#1a2542`。
- 要求：顶部这些文本方框（`.hud-pill`、`.hud-title` 若有框）的边框粗细/内高光改成和底部一致的那套细度（1px）；先量底部卡片/底部框的 border 粗细与颜色再对齐，做到顶/底视觉同等粗细。改完 computedStyle 实测记录（改前/改后）。
- 注意移动端样式（media 里 `.hud-pill` 也有 padding/font-size 覆盖）一起改。

## ② 点击任何东西都要有音效
- 现状：已有 WebAudio 程序化 `sfx(name)` + `SFX_NOTES`（throw/shake/catch/fail/hit/win/badge/shiny），`state.sound` 控制开/关（默认 true，`#btnSound` 可切）。只有少数地方调了 `sfx()`（9 处）。
- 要求：**点击页面上任何可点元素都播放音效**（按钮 `.btn`、卡片 `.pet-card`、菜单项、弹窗关闭、标签、四格招式按钮 `.move-btn`、图鉴格 `.dex-item`、角色选择 `.role-card`、宠物列表按钮、地点 marker 等）。
- 实现建议：**事件委托**——`document.addEventListener('pointerdown'/'click', e => { const t = e.target.closest('button, .btn, .pet-card, .role-card, .dex-item, .move-btn, .menu-item, .leaflet-marker-icon, [role=button]'); if (t) sfx('tap'); }, true)`（或复用已有 `click`/短促 `tap` 音）。
- `SFX_NOTES` 可加一个 `tap`（很短的点击音，如 `[[880,0,0.03]]`）；**别改已有音的语义**；不要和已有的 `throw/hit/win` 等重复叠音——如果某个按钮已有专属音效，点击时就不再叠 `tap`（用标记/判断处理，或在 DONE 里说明如何处理）。
- 受 `state.sound` 与静音按钮控制；开启音效后才响（首次交互用户手势后 AudioContext 才能 resume，要处理）。
- 验收断言：可点元素点击后 `sfxLog` 有记录（或 `tap` 计数增加）；静音时 `sfx()` 返回 false 不响；已有专用音效的地方不重复叠 tap。

## ③ 文案「宠物」→「精灵」
- `index.html` 里所有面向用户的「宠物」字样改「精灵」（实测 41 处 `宠物`；含页面标题「像素宠物」→「像素精灵」、`宠物` 按钮/弹窗标题「我的宠物」→「我的精灵」、兜底空态文案等）。
- **保留**非文案的：代码注释、id/class（`#petsModal`、`pet-card` 等不改）、验收脚本里的断言字符串别动（若脚本断言了文案，先查清是否影响，必要时**只改文案断言**并在 DONE 写明）。
- 改完 grep `宠物` 统计剩余（应只剩注释/代码/验收脚本里的）。
- 注意 `species-db.json` 里的名字（金甲兽/木芽灵/水泡鱼/火兔/土壳龟）不含「宠物」，不动。

## ④ 金币：一个符号 + 数值，放在徽章后面
- 现状：`.hud-pill#coinPill` 内容是「金币 <span id=coinCount>0</span>」；`#gymPill` 是「徽章 0」；`#explorePill`「探索 0%」。
- 用户：「金币直接是一个符号+数值放在徽章后面即可」→ 顶栏改成：**徽章（一个符号）** + **金币（一个符号 + 数值）**，金币排在徽章后面。
  - 徽章：只用一个符号（如 `🏅`? 不行——项目禁 emoji 替代图标吗？像素风：用符号字符如 `★`/`◆`/`⬟` 或文字符号；图标要像素风，别用 emoji）。选一个符号，`title` 保留「徽章」提示（hover 可读）。
  - 金币：一个符号（如 `◈` 或 `$` 或 `●` 或金币圆点）+ 数值，排在徽章后面；`title` 保留「金币」。
  - `#coinCount` 的数值仍是 `.num` 10px 样式、id 保留（`updateCoinHud()` 找它）；#gymPill 的 `updateGymBadge()` 更新逻辑保留。
  - 保留 `#explorePill`「探索 0%」原样？用户没提，先不动（或 DONE 里说明）。
- 具体符号你选（要一眼懂、像素风、不 emoji）；改完截图 + 实测 `updateCoinHud`/`updateGymBadge` 仍工作。

## ⑤ 回归
- `verify_poc.py` / `vis_ui_shots.py` / `verify_econ_shop.py` / `verify_battle_exit.py` / `verify_vis7_spawn.py`（`python -m http.server 8099 --bind 127.0.0.1`，用完关；日志只取汇总行）。若断言 문자열受影响（如「宠物」文案、coins pill 结构），**只允许等价改断言**，别放宽其它检查，并在 DONE 列出改了哪条。
- 写 `art/VIS10-UI-DONE.md` + 截图 `art/vis10-ui-*.png`（顶栏、点击音效、金币/徽章符号），完工 `hc send t4k`。

## 禁止
- 不改 CONFIG 玩法数值、公式、状态机；不 commit/push。
