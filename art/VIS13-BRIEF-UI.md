# VIS13-BRIEF · UIworker（品质/闪光改为「精灵名字颜色」区分，去掉稀有度徽章）

> 日期：2026-12-30 ｜ 用户原话：**「目前区分 稀有之类的 应该直接用精灵名字颜色即可 比如稀有紫色 闪光金色」**
> 规则：`AGENTS.md` + `PI-ROSTER.md` UIworker；备份 `index.html.bak-vis13-ui`；只动显示层 CSS/DOM 渲染；不改 CONFIG 玩法数值/公式/状态机；不 commit/push；失败熔断 3 次。
> **串行：t68 LEADworker 可能正在做 VIS13-WILD（野外打赢消失退框，改 index.html）——动手前先 `hc ls` 看 t68 状态；若它在 working，等它 done（或先只做只读准备）；也可以与 t68 协调先后，避免同时写 index.html。写 `art/VIS13-UI-NOTES.md` 先做只读调研。**

## 现状（实测，决定改哪些）
- 品质用「徽章」显示：`.rarity-badge`（L380-383：r-rare `#cbd5e1`/r-epic `#c084fc`/r-legend `#fbbf24`），渲染处：`renderNearbyList`（约 L4035）、`renderEncounter`/对战（约 L3653）、`renderPets`（约 L4359）等用 `rk.name !== '普通' ? '<span class="rarity-badge ...">' : ''`。
- 闪光用 `✦` 小标：`.shiny-mark`（L384 `#fde047`），渲染处同上；地图 marker `.marker-pet.r-legend`、`.marker-pet.shiny` 还有 filter 光晕（L500 附近）。
- 其它品质相关颜色：`.pet-card.r-legend/.r-epic/.r-rare { border-color }`（L387-389，VIS5 已改细框）、图鉴里可能也有稀有度。

## 用户要的
**用「精灵名字的颜色」来区分品质/闪光**，不再用徽章：
- 稀有（rare）→ 名字颜色 **紫色**（用户举例「稀有紫色」）
- 闪光（shiny）→ 名字颜色 **金色**（用户举例「闪光金色」）
- 其余档（普通/史诗/传说）颜色你按这个语义合理定：普通默认白 `#eaf1ff`；史诗/传说也要有各自可区分的颜色（如 史诗偏橙/紫红、传说偏金/红之类——你定，写清并让用户可调）。**注：用户只举了稀有=紫、闪光=金**；史诗/传说沿用现有色或自定。
- **保留 `.rarity-badge` 的 DOM 结构/id 吗？** 为了不破坏验收脚本断言（可能有查 `.rarity-badge` 的），建议：**把徽章隐藏/去掉视觉**（`display:none` 或不再渲染 `rarity-badge` span），把颜色加到名字元素上（`.name` / `.fname` / `.pname` 加 class 如 `name-rare`/`name-epic`/`name-legend`/`name-shiny`）。若验收脚本断言了 `.rarity-badge` 的存在/文字，**只允许等价调整断言**，写进 DONE。
- 优先级：**闪光金色覆盖品质色**（闪光优先，因为金最抢眼）。
- 覆盖位置（用户说「精灵名字」）：
  1. 底部「附近精灵」卡片的名字（`renderNearbyList`）
  2. 遭遇/对战里双方名字（`renderEncounter`/`renderBattle` 的 `.fname`——注意这边只有敌方的品质有意义；我方也标？我方也在 pets 列表有品质/闪光，可以同步）
  3. 「我的精灵」列表每只的名字（`renderPets`）
  4. 图鉴（如显示名字的话）
  5. 地图 marker：可保留现有 filter 光晕（不算名字颜色，保留也行）或弱化——你判断并说明。
- 颜色要在深色底 `#0b1020`/`#05070f` 上清晰可读；像素风不做渐变/发光（shiny 金色可保留轻微 text-shadow）。
- 验收：断言名字元素 class/颜色：稀有名字为紫色、史诗/传说各自色、闪光名字金色；`.rarity-badge` 不再显示（或 DONE 说明保留与否）；截图 `art/vis13-ui-*.png`（附近列表/我的精灵/遭遇面板）。
- 回归：`verify_poc.py` / `vis_ui_shots.py` / `verify_econ_shop.py` / `verify_battle_exit.py` / `verify_vis7_spawn.py`。

## 禁止
- 不改 CONFIG 玩法数值、公式、状态机；不 commit/push。
