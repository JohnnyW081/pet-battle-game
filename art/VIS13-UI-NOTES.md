# VIS13-UI NOTES · 品质/闪光改为「精灵名字颜色」只读调研

> 日期：2026-12-30 ｜ 只读调研（尚未改 `index.html`）｜ 等 t68 LEADworker（VIS13-WILD）done 后再动手写
> 依据 `art/VIS13-BRIEF-UI.md`

## 一、现状实测（`index.html` 行号）

### 品质徽章（要撤掉的视觉）
| 行 | 内容 |
|---|---|
| L380 | `.rarity-badge { font-size:12px; padding:0 3px; margin-left:3px; border:1px solid; }` |
| L381 | `.rarity-badge.r-rare { color:#cbd5e1; border-color:#6b7fa8; }` |
| L382 | `.rarity-badge.r-epic { color:#c084fc; border-color:#6b21a8; }` |
| L383 | `.rarity-badge.r-legend { color:#fbbf24; border-color:#8a6420; }` |
| L135 | `.hud-bottom .ctr, .type-tag, .rarity-badge, .shiny-mark { font-size:12px; }` |

### 闪光小标
| 行 | 内容 |
|---|---|
| L384 | `.shiny-mark { color:#fde047; font-size:12px; margin-left:3px; text-shadow:0 0 3px #f59e0b; }` |
| L399 | `#myStatus .shiny-mark { font-size:12px; }` |

### 渲染处（4 处，全部要改成「名字带颜色 class」）
| 行 | 位置 | 元素 | 现有品质/闪光字段 |
|---|---|---|---|
| L4045 | `renderNearbyList`（底部「附近精灵」卡片） | `.pet-card .name` | `it.rarity` / `it.shiny` |
| L3651-3654 | `renderEncounter`（遭遇面板·敌方） | `#encWildName`（`.fname`） | `w.rarity` / `w.shiny` |
| L3662-3663 | `renderEncounter`（遭遇面板·我方） | `#encMyName`（`.fname`） | `e.my.rarity` / `e.my.shiny` |
| L4369 | `renderPets`（我的精灵列表） | `.pet-row .pname` | `p.rarity` / `p.shiny` |
| L4963 / L4967 | `renderBattle`（对战弹窗双方） | `#myName` / `#enemyName`（`.fname`） | `battle.my.*` / `battle.enemy.*` |
| L4338 | `renderDex`（图鉴） | `.dex-item .dn` | **按物种，无个体品质** → 不改（图鉴本来就是物种级） |

### 其它品质色（保留）
| 行 | 内容 | 决定 |
|---|---|---|
| L387-389 | `.pet-card.r-legend/.r-epic/.r-rare { border-color: … }` | **保留**（VIS5 已改 1px 细框，很轻，不抢名字色） |
| L499 | `.marker-pet.shiny { filter: drop-shadow(… #fbbf24) }` | **保留**（地图光晕，不是名字色） |
| L500 | `.marker-pet.r-legend { filter: drop-shadow(… #f59e0b … #fbbf24) }` | **保留** |

### 数据字段确认
- `CONFIG.RARITY = { common{cls:'r-common'}, rare{r-rare}, epic{r-epic}, legend{r-legend} }`（L919-924）
- 精灵个体对象带 `rarity` / `shiny`（`newPet` 写入；`encounter.my = me`、`battle.my = me`、`battle.enemy.rarity` 均在）
- 闪光与品质独立（`SHINY_RATE = 1/10000`，L925）

## 二、计划改动（等 t68 结束后执行）

### 1) CSS（新增，放在 L384 之后）
```css
  /* VIS13：品质/闪光改用「精灵名字颜色」区分；闪光金优先于品质色 */
  .name-common { color:#eaf1ff; }
  .name-rare   { color:#c084fc; }   /* 稀有 = 紫（用户指定） */
  .name-epic   { color:#fb923c; }   /* 史诗 = 橙 */
  .name-legend { color:#f87171; }   /* 传说 = 红 */
  .name-shiny  { color:#fbbf24; text-shadow:0 0 3px #f59e0b; }  /* 闪光 = 金（用户指定，优先） */
  .rarity-badge { display:none; }   /* 徽章不再显示（DOM 可保留，验收脚本查得到） */
```

### 2) JS 工具函数（放在 `CONFIG.RARITY` 附近或 render 之前）
```js
  function nameClsOf(rarity, shiny) {
    if (shiny) return 'name-shiny';
    return rarity === 'rare' ? 'name-rare'
         : rarity === 'epic' ? 'name-epic'
         : rarity === 'legend' ? 'name-legend' : 'name-common';
  }
```

### 3) 4 处渲染改成给名字元素加 class（徽章不再输出）
- `renderNearbyList`：`<span class="name ${nameClsOf(it.rarity, it.shiny)}">`，去掉 `rarity-badge`
- `renderEncounter`：`encWildName.className = 'fname ' + nameClsOf(w.rarity, w.shiny)`；`encMyName.className = 'fname ' + nameClsOf(e.my.rarity, e.my.shiny)`，去掉徽章
- `renderPets`：`<div class="pname ${nameClsOf(p.rarity, p.shiny)}">`，去掉徽章
- `renderBattle`：`myName.className = 'fname ' + nameClsOf(battle.my.rarity, battle.my.shiny)`；`enemyName.className = 'fname ' + nameClsOf(battle.enemy.rarity, battle.enemy.shiny)`

### 4) 验收脚本影响预判（只允许等价改断言）
- `verify_poc.py` / `vis_ui_shots.py` / `verify_econ_shop.py` / `verify_battle_exit.py` / `verify_vis7_spawn.py` 里若断言 `.rarity-badge` 的可见性/文本 → 需查（下步 grep）。
- `verify_poc.py` 有「P1-4 必出 legend+shiny」类断言（读 `state`/`data-rarity`，不读徽章），预计不受影响。

## 三、待确认 / 风险
- `renderEncounter` 里 `e.my.rarity` 是否一定存在（旧存档可能缺）→ 用 `|| 'common'` 兜底。
- 图鉴（`renderDex`）是物种级、无个体品质 → 名字保持默认色，不改。
- 地图 marker 光晕保留（用户只说名字颜色）。
