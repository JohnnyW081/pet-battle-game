# P1-REST 阶段笔记（P1-6 → P1-4 → P1-5 → P1-7）

> 边做边追加，防上下文压缩丢线索。最终报告见 `art/P1-REST-DONE.md`。

## 0. 备份与起点
- 备份：`index.html.bak-p1-rest`（2855 行 / 161,505 字节 / 97 项验收通过）

## 1. 实现完成（4 项一起改了，逐步验）

### P1-6 HP 持久化
- `newPet` 生成 `hp = statsFor(pet).hp`（新宠满血）；`loadState` 旧宠迁移：缺 `hp` → 补满血，cap 到 maxHp
- `startBattle`/`openBattle`/`challengeGym`/`attackWild`：开战用当前 `pet.hp`；`hp<=0` toast「HP 为 0，先去补给站回复」并拒绝开战
- `writeBackBattle` / `attackWild.writeBack`：受伤写回 `pet.hp` 并 `saveState()`
- `finishBattle`：删掉 `battle.myHp = battle.myStats.hp` 自动回满；改为 `pet.hp = min(pet.hp, newMax)`（升级只提升上限，当前 hp 不变）
- `grantExp`：升级后同样 cap 到新上限
- `claimStop`：全体宠物 `p.hp = statsFor(p).hp` 回满，popup 文案加「+ 全队 HP 回满」
- 面板：`renderPets` 显示 `HP x/y` + 血条 + `HP 0` 按钮禁用；遭遇战攻击按钮 HP=0 时禁用并显示「HP为0」

### P1-4 稀有度 + 闪光
- CONFIG.RARITY：common 0.70 / rare 0.20 / epic 0.08 / legend 0.02（和=1）；statMult 1.0/1.06/1.12/1.20；catchMult 1.0/0.9/0.8/0.65
- 哈希 salt：稀有度 55、闪光 61（`SHINY_RATE=1/64`）
- `statsFor` 计入 rarity statMult；`catchChanceFor(sp,hp,maxHp,ballMult,rarityKey)` 乘 catchMult
- 闪光调色盘：`shinyPalette(sp)` = 每色相偏移 `SHINY_HUE_SHIFT=150°`、饱和×1.15（`hexToHsl`/`hslToHex`），**不改 sprites.json**；`spriteDataURL(sp, blink, shiny)` 加 `#shiny` 缓存键
- 存档：pet 带 `rarity`/`shiny`；`state.dexShiny[id]` 记闪光数；图鉴「已抓 N · ✦M」
- 音效：新增 `shiny` 事件（五音上行 880→2637），捕捉闪光优先播 `shiny` 不播 `catch`
- UI：附近卡片 `.pet-card.r-xxx/.shiny` + `<span class="rarity-badge">` / `<span class="shiny-mark">✦</span>`；地图 marker `marker-pet.shiny/r-legend` 金色 drop-shadow；遭遇面板同标；「我的宠物」同标

### P1-5 个体值 + 性格
- `newPet(sid, level, opts)`：`iv{hp,atk,def,spd}` 各 0~31，`nature` 从 `CONFIG.NATURES`（balanced 均衡/刚猛 atk+ def−/沉稳 def+ spd−/迅捷 spd+ atk−/强健 hp+ spd−）
- 哈希 salt：iv 70/71/72/73、nature 80；`wildBuildForCell(gx,gy)` 统一产 {rarity,shiny,iv,nature}
- `statsFor`：`round(base × 等级成长 × rarity.statMult × (1+iv*0.005) × natureMult)`，nature up×1.1/down×0.9，最小 1
- 「我的宠物」面板：性格名 + 个体 `合计/124` + `合计≥90 → ✦极品`
- 野生与捕获实例共享同一 `wildBuildForCell` → 一致

### P1-7 时间 + 地形权重
- `elementWeightsAt(ll, hour)`：`base(0.7/0.075) × TIME_WEIGHTS[time] × TERRAIN_BIOMES[terrain].weights`，归一化；`MIN_ELEMENT_WEIGHT=0.001` 保证 >0
- `timeKeyAt(hour)`：6–17 白昼 / 18–5 夜晚；`terrainAt(ll)`：`TERRAIN_GRID_DEG=0.015` 哈希 salt 97 → water/forest/rock/town
- `speciesForCellAt(gx,gy,ll,hour)` 纯函数；`speciesForCell(gx,gy,ll)` = `speciesForCellAt(..., new Date().getHours())`

### 验收起点
- 改完 4 项后原 97 项回归：**97/0**（仅 1 处旧断言改写：`wildLvText` 现在带 ` · 性格名`，改为 `startswith('Lv.N')`）

## 2. 验收结果（收尾）
- verify 连跑两遍：**117 项通过 / 0 失败**（console error 0、pageErrors 0，1 条测试自身 warning）
- 新增 20 条断言：P1-4 ×7、P1-5 ×3、P1-6 ×6、P1-7 ×4
- 旧断言改写 7 处（均为新规则适配，未放宽）：wildLvText 前缀匹配 / 受击 fx 注入固定速度与非暴击 / 飘字白名单加 crit+miss / 对战前补满 HP / 打完整场注入 0.01 / 道馆挑战前补满 HP / P1-1 重置段补新字段
- 调参记录：TERRAIN_ADDITIVE 0.35→**0.5**（水域水 0.19→0.375）、TIME_WEIGHTS 1.4/0.85→**1.5/0.8**（昼夜差 0.096→0.112）
- 产物：`art/p1-rest-legend.png`、`art/p1-rest-pets.png`、`art/p1-rest-weights.json`；报告 `art/P1-REST-DONE.md`
- 本地服务已 taskkill；未 commit / 未 push
