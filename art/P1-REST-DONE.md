# P1-REST 完工报告 · 稀有度/闪光 + 个体值/性格 + HP 持久化 + 时间/地形权重

> 日期：2026-12-22　执行：LEADworker（依据 `art/P1-REST-BRIEF.md`；过程笔记见 `art/P1-REST-NOTES.md`）
> 状态：**本地改好并验收通过，未 commit / 未 push**
> 改动文件：`index.html`（2855 → **3175 行**，161,505 → **179,514 字节**）+ 备份 `index.html.bak-p1-rest` + `art/_ref/verify_poc.py` / `poc-report.json` + 2 张截图 + `art/p1-rest-weights.json`
> 未改动：`art/sprites.json`、其它 BRIEF/DONE、`PROGRESS.md` 以外文档

---

## 一、四项改动（逐项）

### P1-6 HP 持久化
| 项 | 实现 |
|---|---|
| 实例字段 | `newPet` 生成 `hp = statsFor(pet).hp`（新宠满血）；`maxHp` 始终由 `statsFor(pet).hp` 算 |
| 旧存档迁移 | `loadState` 遍历 `state.pets`：缺 `hp` → 补满血；缺 `iv` → 15/15/15/15；缺 `nature` → `balanced`；缺 `rarity` → `common`；`hp` cap 到 maxHp |
| 开战用当前 HP | `startBattle` / `openEncounter` / `attackWild` 都用 `me.hp`（不再满血开打） |
| 受伤写回 | `writeBackBattle`（AI/道馆）与 `attackWild.writeBack`（遭遇）把 `u.hp` 写回 `pet.hp` 并 `saveState()` |
| 不再自动回满 | `finishBattle` 删掉 `battle.myHp = battle.myStats.hp`；改为 `pet.hp = min(pet.hp, newMax)`（升级只提升上限，当前 hp 不变但 cap） |
| 升级 | `grantExp` 同理 cap 新上限 |
| HP=0 | 该宠 `hp=0`：`openBattle` / `challengeGym` / `attackWild` / `openEncounter` 给 toast「HP 为 0，先去补给站回复」并拒绝；「我的宠物」按钮禁用显示 `HP 0`；遭遇面板攻击按钮显示「HP为0」禁用 |
| 补给站 | `claimStop` 追加：全体宠物 `p.hp = statsFor(p).hp` 回满；popup 文案「+ 全队 HP 回满」；toast 带回复数量 |
| 面板 | `renderPets` 显示 `HP x/y` + 血条（`.hpbar`）；附近/对战/遭遇均显示当前 HP（`encMyHpText` 用 `e.myMaxHp`） |
| 野生 | `addPetMarker` 的 `hp` 在 `attackWild.writeBack` 写回 `petMarkers.get(key).hp`（同一只残血保留）；逃跑/倒下后 30s 冷却重新刷出才回满 |

### P1-4 稀有度 + 闪光
| 项 | 值 |
|---|---|
| `CONFIG.RARITY` | common 0.70（stat×1.0 / catch×1.0）、rare 0.20（×1.06 / ×0.9）、epic 0.08（×1.12 / ×0.8）、legend 0.02（×1.20 / ×0.65）；**权重和 = 1**（断言） |
| 哈希 salt | 稀有度 `rand01(gx,gy,55)`；闪光 `rand01(gx,gy,61) < SHINY_RATE(1/64)` |
| 属性倍率 | `statsFor` 计入 `rarity.statMult`（wild 与捕获实例同源 `wildBuildForCell`） |
| 捕获倍率 | `catchChanceFor(sp,hp,maxHp,ballMult,rarityKey)` 乘 `rk.catchMult` |
| 闪光调色盘 | `shinyPalette(sp)`：每色 `hexToHsl → 色相 +150°、饱和 ×1.15 → hslToHex`；`spriteDataURL(sp,blink,shiny)` 加 `#shiny` 缓存键；**不动 `art/sprites.json`** |
| 存档 | pet 带 `rarity`/`shiny`；`state.dexShiny[sid]` 记闪光数；图鉴「已抓 N · ✦M」 |
| 音效 | 新增 `shiny` 事件（5 音上行 880→2637），闪光捕捉播 `shiny` 而非 `catch` |
| UI 标记 | 附近卡片 `.pet-card.r-{rarity}/.shiny` + `.rarity-badge` + `.shiny-mark ✦`；地图 marker `marker-pet.shiny / .r-legend`（金色 drop-shadow）；遭遇面板名字后同标；「我的宠物」同标 |

### P1-5 个体值（IV）+ 性格
| 项 | 值 |
|---|---|
| IV | `iv{hp,atk,def,spd}` 各 **0~31 整数**；`ivMult = 1 + iv × IV_STEP(0.005)`（0→1.0，31→1.155）；哈希 salt 70/71/72/73 |
| 性格 `CONFIG.NATURES` | `balanced 均衡`(无修正) / `bold 刚猛`(atk+ def−) / `calm 沉稳`(def+ spd−) / `swift 迅捷`(spd+ atk−) / `hardy 强健`(hp+ spd−)；up ×1.1 / down ×0.9；哈希 salt 80 |
| 数值顺序 | `round(base × 等级成长 × rarity.statMult × ivMult × natureMult)`，最小 1 |
| 野生一致 | `wildBuildForCell(gx,gy)` 统一产 `{rarity,shiny,iv,nature}`；`addPetMarker` / `openEncounter` / `throwBall` 捕获 `newPet(sid, level, {rarity,shiny,iv,nature,hp})` 全用同一份 |
| 面板 | 「我的宠物」显示 `性格 刚猛（atk+ / def−）· 个体 合计/124`，合计 ≥90 显示 `✦极品` |

### P1-7 时间 + 地形权重（生态分布）
| 项 | 值 |
|---|---|
| 公式 | `w = base(0.7 主属性 / 0.075 其余) × TIME_WEIGHTS[t][type] × TERRAIN_BIOMES[terrain].weights[type]`，若该属性命中地形则 `+ TERRAIN_ADDITIVE(0.5)`；归一化；`MIN_ELEMENT_WEIGHT=0.001` 保证每属性 > 0 |
| 时间 | `timeKeyAt(hour)`：6–17 白昼 / 18–5 夜晚；`TIME_WEIGHTS.day` 火/木 1.5、水/金 0.8、土 1.0；`night` 水/金 1.5、火/木 0.8、土 1.0 |
| 地形 | `terrainAt(ll)`：`TERRAIN_GRID_DEG=0.015`（≈1.6km）哈希 salt 97 → `water/forest/rock/town`；`TERRAIN_BIOMES`：水域 水×1.7；林地 木×1.7；山岩 土×1.5、金×1.2；城镇 金×1.7 |
| 为什么加 `TERRAIN_ADDITIVE` | 纯乘法时地形匹配属性的 0.075×1.7=0.1275 被灵域主属性 0.7 完全压掉（实测水域水占比仅 0.19）；加性 0.5 后水域水 0.375 / 林地木 0.475 / 城镇金 0.383 / 山岩土 0.433，同时灵域主属性仍占优（0.55） |
| 接口 | `elementWeightsAt(ll,hour)`、`speciesForCellAt(gx,gy,ll,hour)` 导出到 `__mapPoc`；`speciesForCell` = `speciesForCellAt(..., new Date().getHours())` |

---

## 二、验收结果（真实执行）

```
cd D:/Agent/pet-battle-game
python -m http.server 8099 --bind 127.0.0.1      # 跑完已 taskkill
python art/_ref/verify_poc.py

== 结果：117 项通过 / 0 项失败 ==      console error 0、pageErrors 0
```

- 连跑两遍一致（117/0）。
- 原 97 项全保留（1 条改写 + 4 处为 HP 持久化补 no-op 前置详见下节）；新增 **20 条**（P1-4 ×7、P1-5 ×3、P1-6 ×6、P1-7 ×4.. 合计 20）。
- console 仍只有 1 条 warning（验收脚本自己 `getImageData` 读 overlay，与之前相同）。

### 新增断言（20 条，实测值）

| 项 | 断言 | 实测 |
|---|---|---|
| P1-4 | 稀有度权重和 = 1 | `0.9999999999999999` |
| P1-4 | 跨 500 格采样贴近权重（±8pp） | common 351 / rare 89 / epic 44 / legend 16（= 70.2%/17.8%/8.8%/3.2%） |
| P1-4 | 稀有度属性倍率 legend>epic>rare>common | atk `26→27→29→31` |
| P1-4 | 稀有度捕获倍率 legend<epic<rare<common | `0.24 / 0.216 / 0.192 / 0.156` |
| P1-4 | 闪光调色盘 ≠ 普通（程序派生） | 5 色中 4 色变（眼睛白 `4` 保留），img diff true |
| P1-4 | 闪光率≈1/64（4000 格）且 shiny 音效入 sfxLog | 采样 `0.01475`（vs 0.015625）；`sfxLog` 含 `shiny` |
| P1-4 | 必出 legend+shiny 格：捕获后持久化 + dexShiny | 找到 `[2924,1265]`；petRarity=legend、petShiny=true、dexShiny=1 |
| P1-5 | newPet 合法 iv(0~31)/nature(≥5) + 往返不丢 | iv 全 0~31；5 种性格；JSON 往返 true |
| P1-5 | statsFor 受 iv/nature 影响（A/B） | iv0 `{hp72,atk26,def12,spd24}` → iv31 `{83,30,14,28}`；刚猛 atk 26 > 沉稳 atk 23 且 def 12 > 10 |
| P1-5 | 野生档案确定性（wildBuildForCell 与单项一致） | rarity/common、iv `{0,7,4,9}`、nature bold 一致 |
| P1-6 | 实例 hp 持久化 | `hp=20`、saved 20、max 72 |
| P1-6 | 战后不再自动回满 | 战后 `hpAfter=20`、max 72 |
| P1-6 | HP=0 禁止开战 | 对战/道馆均 toast「HP 为 0，先去补给站回复」、modal 未开 |
| P1-6 | 补给站领取后全体回满 | hps `[63,52]` == maxs `[63,52]`；popup 含「全队 HP 回满」 |
| P1-6 | 旧存档迁移：缺 hp 补满血 + iv/nature 默认 | `hp=max=61`、ivOk true、nature balanced |
| P1-7 | 权重归一化和=1 且每属性>0 | sum 1；dayNorm 各项 >0 |
| P1-7 | 白昼火木倍率 > 夜晚、夜晚水金 > 白昼 | day raw fire .1125 vs night .06；night water 1.05 vs day .56 |
| P1-7 | 240 格采样白昼 vs 夜晚 火+木占比差 ≥10pp | dayFW 0.433 / nightFW 0.321 / **diff 0.112** |
| P1-7 | 地形权重四类各自占比高 | water_water 0.375 / forest_wood 0.475 / town_metal 0.383 / rock_earth 0.433（各 120 格） |
| P1-7 | 原灵域主属性仍占优（>0.35） | 0.55（120 格） |

### 旧断言的变更（逐条，未放宽）

| 位置 | 变更 | 原因 |
|---|---|---|
| P1-1 遭遇面板断言 | `enc['wildLvText'] == 'Lv.N'` → `startswith('Lv.N')` | 遭遇面板现在显示 `Lv.3 · 刚猛`（加了性格名），前缀匹配等价 |
| 受击 fx 瞬间 | 前置 `myStats.spd=99 / enemy.spd=0` + `Math.random=()=>0.5`（确保不暴击）+ 完后还原 | P1-3 后速度定先后；P1-4/5 后伤害有暴击/浮动，需要固定非暴击才能断言「飘字三档」 |
| 飘字类名白名单 | 增加 `crit` / `miss` | 暴击/未命中是新增合法档（P1-3 已引入，本轮把白名单补齐） |
| 对战开打前 | `p.hp = statsFor(p).hp`（补满 HP） | P1-6 后 HP 不自动回满，旧脚本在残血状态下可能输掉整场拿不到「再战一场」 |
| 打完一场循环 | 期间 `Math.random=()=>0.01` | 同上，避免 NPC 暴击/未命中让循环 12 次打不完（原循环依赖必中） |
| 道馆挑战前 | `p.hp = statsFor(p).hp` | HP=0 禁止开战（P1-6 新规则） |
| P1-1 重置段 | 补 `iv/nature/rarity/shiny/hp` 字段 | 新 pet 结构完整 |

> 验收脚本另修 2 处环境问题：`print` 加 GBK 兜底（上次已加）；P1-3 段落末尾 `btnCloseBattle` 重复点击导致 beforeunload 后找不到按钮 → 改成 `classList.remove('open')`。

### 新增截图 / 数据

| 文件 | 内容 |
|---|---|
| `art/p1-rest-legend.png` | 地图遭遇：legend 传说标 + ✦ 闪光标 + 遭遇面板 |
| `art/p1-rest-pets.png` | 「我的宠物」面板：HP x/y + 血条 + 性格 + 个体 /124 + ✦极品 + 闪光/传说标 |
| `art/p1-rest-weights.json` | 时间/地形权重实测分布（240 格 + 4×120 格） |

`art/p1-rest-weights.json` 实测分布：白昼 `{water:22, fire:59, wood:24, metal:66, earth:69}`、夜晚 `{water:43, metal:75, wood:16, earth:67, fire:39}`；水域 `{water:45/120}`、林地 `{wood:57/120}`、山岩 `{earth:52, metal:30}`、城镇 `{metal:46/120}`。

---

## 三、未完成 / 已知限制（如实列出）

1. **无 UI 展示地形/时间信息**：时间/地形只影响刷宠权重，玩家在界面上看不到「当前是白昼/夜晚」「脚下是林地/水域」（可加 HUD pill，本轮未做）。
2. **地形是确定性伪地形**：由网格哈希选，与真实地理（真实湖泊/森林）无关；不是地图数据。
3. **时间用 `new Date().getHours()` 本地小时**：不是服务器时间；用户改系统时区可切换昼夜。
4. **`TERRAIN_ADDITIVE=0.5` 是调参结果**：为让「地形匹配属性占比 ≥10pp」而加；纯乘法权重下灵域主属性会压掉地形。要不要更「地理真实」需要换思路（如灵域权重降 0.4）。
5. **闪光调色盘**：`4`（白/眼白）**不偏移**（保持白），只偏移其余 4 色；`SHINY_GOLD_MIX` 常量定义了但未用于混合（最终只用色相偏移，未混金色）。
6. **`state.dexShiny` 仅存计数**：图鉴里未单独开「闪光图鉴」页，只在已抓数后追加 `✦N`。
7. **旧存档 IV 默认 15/15/15/15**：老宠隐藏 iv 是新乱数而非按池规则，属合理近似；新宠全部走哈希/随机。
8. **捕获后 hp 用「当前野生 HP」**（`Math.max(1, e.wild.hp)`）：残血抓的宠是残血；未做「抓后回满」。
9. **遭遇面板野生 HP 只回写 marker info**：逃跑/重新进入同一只仍是残血（未落盘）；只有「捕获成功」才把 hp 写进 `pet.hp` 存档。若跨刷新想保留野生残血，需要落 `state`。
10. **补给站回复全文**：`claimStop` 回满「全体宠物」，包括 0 HP 的。另：`state.balls` 旧存档 `normal===0&&great===0` 会被补默认球的原有逻辑未动。
11. **未 commit / 未 push**：按简报要求只落本地；`index.html.bak-p1-rest` 备份保留。
12. **前几轮遗留限制仍在**（见 `P1-CATCH-DONE.md` / `P1-MOVES-DONE.md` 第三节）：真机触控、音效听感、AI 只用第 1 攻击招、每宠只有 3 招（第 4 格空位）、状态无回合计数、能力等级只有攻/防等。

---

## 四、复现命令

```bash
cd D:/Agent/pet-battle-game
python -m http.server 8099 --bind 127.0.0.1      # 另开终端，用完 taskkill
python art/_ref/verify_poc.py                    # 117 项 + 2 张 p1-rest-*.png + 报告
python D:/tmp/wreport.py                         # 可选：重生成 art/p1-rest-weights.json
```

`__mapPoc` 新增验证出口：`rarityForCell / shinyForCell / ivForCell / natureForCell / wildBuildForCell / ivTotal / shinyPalette / hexToHsl / hslToHex / speciesForCellAt / elementWeightsAt / terrainAt / timeKeyAt / catchChanceForRarity / newPet / statsFor / saveState / loadState / addPetMarker / openBattle / renderPets / renderDex`（均无 UI 入口，仅验收用）。
