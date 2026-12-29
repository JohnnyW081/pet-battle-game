# VIS4-BRIEF · MAPworker（定位点：5 个可选角色）

> 日期：2026-12-29 ｜ 用户：**「人物没有问题，增加到 5 个角色可供选择」**（`art/vis3-me-sample.png` 那个 16×16 小人样式已认可）。
> 规则：`AGENTS.md` + `PI-ROSTER.md` MAPworker；备份 `index.html.bak-vis4-map` 后改；只动地图显示层 + 角色选择 UI；不改 CONFIG 玩法数值、定位/刷宠/状态机；不 commit/push；失败熔断 3 次。

## 现状
- `ME_SPRITE`（约 L2541）是 8×8 圆形定位靶，48px，锚点居中 `[24,24]`；`marker-me` 类。
- t69 的 `art/vis3-me-sample.png` 里有 16×16 新小人（红上衣/蓝裤/棕发/肤色/#05070f 描边，5 色、透明底、48px），用户已认可。
- 存档 `state`；HUD 顶栏有若干按钮（`#btnNation`/`#btnPets`/`#btnDex`/`#btnShop`/`#btnBattle` 等）。

## 任务
1. **把 `ME_SPRITE` 换成 16×16 小人**（按 `art/vis3-me-sample.png` 那版，别改比例）；仍 48px、锚点居中、`image-rendering:pixelated`；`verify_poc.py` 里对定位点的断言可加严（16×16 网格 / 5 色 / 透明底 / 48px），不得放宽其它项。
2. **做 5 个可选角色**：同一 16×16 模板，只换发型/配色/服饰（比如 5 套：红上衣男孩、蓝裙女孩、绿帽探险者、黄衣小孩、紫发等，5 套色盘各自 ≤5 色、描边统一、透明底、48px）。
   - 在「我的」或 HUD 加一个**角色选择入口**：点开 5 个角色并排小卡片（48px 或 96px 预览 + 名字），点选即换；选中高亮（金色边框类似其它选中态）。
   - 选择结果存 `state.meRole`（0~4 索引），`saveState()` 持久化，刷新后保持；默认 0（红上衣男孩，即用户已认可那版）。
   - `ME_SPRITE` 改成按 `state.meRole` 取对应角色的 dataURL 缓存（5 张预生成）。
3. 产出样图 `art/vis4-me-roles.png`（5 个角色并排 48px + 96px，标名字），先给用户看一眼再替换也行；但用户已说「人物没问题」，可以直接落地。

## 回归（改完必须）
- `verify_poc.py` / `verify_lowzoom.py` / `verify_hefei_style.py` / `verify_allstyle.py`（`python -m http.server 8099 --bind 127.0.0.1`，用完关；日志重定向取汇总行）。
- 写 `art/VIS4-MAP-DONE.md` + 截图 `art/vis4-*.png`，完工 `hc send t4k`。

## 禁止
- 不改 `CONFIG` 玩法数值、`regionAt()`、定位/刷宠/战斗状态机；不 commit/push。
