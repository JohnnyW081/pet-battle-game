# VIS2-SELL-NOTES · LEADworker 卖宠（按稀有度+等级综合卖金币）

> 状态：设计定稿，**等 `art/VIS2-UI-DONE.md` 出现后才改 `index.html`**（串行约定，同一时间只有一个人写 index.html）。
> 日期：2026-12-29 ｜ 依据：`art/VIS2-BRIEF-LEAD.md`

## 1. 价目公式（写入 `CONFIG`，单点可调）

```
price = Math.round((SELL_BASE + SELL_LEVEL_COEF * level) * SELL_RARITY_MULT[rarity] * (shiny ? SELL_SHINY_MULT : 1))
```

| 常量 | 值 | 理由 |
|---|---|---|
| `SELL_BASE` | 10 | 普通 Lv.1 保底价，卖宠有最低回报 |
| `SELL_LEVEL_COEF` | 3 | 每级 +3 基础值，等级越高越值钱（1→5 级基础值 13→25，约 ×1.9） |
| `SELL_RARITY_MULT` | 普通 1 / 稀有 1.5 / 史诗 2.5 / 传说 4 | 与现有 `RARITY` 权重 70/20/8/2 成反比：越稀有越值钱，传说 4× 与捕捉难度相称 |
| `SELL_SHINY_MULT` | 1.5 | 闪光（1/64）额外 ×1.5，比稀有度倍率低（闪光可与稀有度叠加，传说闪光 6× 封顶） |

**平衡自检**（不改任何原有数值，仅对照）：
- 一只普通球成本 15 金币；卖 Lv.1 普通宠 = 13 金币 < 15 → **抓了再卖不能套利**（避免刷球套现）。
- 野生战金币（现有公式）Lv.5 普通 = 18 / 传说 = 54；卖价 Lv.5 普通 = 25 / 传说 = 100 → 卖宠是"变现已有资产"，略高于单场战斗收益，符合"退出出口"定位。
- 全卖空也不影响后续：卖空后 `state.active = null`，抓新宠可继续。

## 2. 用户确认用价目示例表（Lv1~5 × 4 稀有度 × 是否闪光）

**非闪光**

| 等级 | 普通 | 稀有 | 史诗 | 传说 |
|---|---|---|---|---|
| Lv.1 | 13 | 20 | 33 | 52 |
| Lv.2 | 16 | 24 | 40 | 64 |
| Lv.3 | 19 | 29 | 48 | 76 |
| Lv.4 | 22 | 33 | 55 | 88 |
| Lv.5 | 25 | 38 | 63 | 100 |

**闪光（×1.5）**

| 等级 | 普通✦ | 稀有✦ | 史诗✦ | 传说✦ |
|---|---|---|---|---|
| Lv.1 | 20 | 29 | 49 | 78 |
| Lv.2 | 24 | 36 | 60 | 96 |
| Lv.3 | 29 | 43 | 71 | 114 |
| Lv.4 | 33 | 50 | 83 | 132 |
| Lv.5 | 38 | 56 | 94 | 150 |

（生成脚本：`art/_ref/_gen_sell_table.py`，原始输出 `art/_ref/_sell-table.txt`；四舍五入用 JS `Math.round` 语义 = floor(x+0.5)）

## 3. 待确认点（给用户拍板）

1. **价目是否采用上表**（`SELL_BASE=10 / SELL_LEVEL_COEF=3 / 稀有度 1·1.5·2.5·4 / 闪光 ×1.5`）。
2. **图鉴 `owned` 计数**：卖宠后**不删**（图鉴记的是"抓到过"），已抓计数与闪光计数保留 —— 我的建议是不删（图鉴是收集记录，不是持有记录）；若用户要求"卖掉也算没抓到"再改。
3. **出战中不可卖**：按钮禁用 + title 提示"出战中不能卖，先换宠"。
4. **永久移除**：卖掉的个体 `uid` 从 `state.pets` 删除，不留 `sold` 标记、不占 ID、不可恢复（按用户 2026-12-29 明示）。

## 4. 实现清单（等 UI 完工后执行）

- [ ] 备份 `index.html` → `index.html.bak-vis2-sell`
- [ ] `CONFIG` 新增 `SELL_BASE / SELL_LEVEL_COEF / SELL_RARITY_MULT / SELL_SHINY_MULT`
- [ ] 新增 `sellPrice(pet)` 纯函数；`sellPet(uid)` 执行卖出（移除 / 加币 / 存档 / 刷新 / toast）
- [ ] `renderPets()` 每行 `.pact` 加「卖出 +N 金币」次要按钮（12px、外框 2px `#05070f`，遵循 UI2 统一规范）；出战中禁用
- [ ] 二次确认（`confirm` 或面板内二次点击）避免误点
- [ ] 卖空后 `state.active = null`；`activePet()` 已容错（返回 null）；补 `startBattle`/道馆入口的 `ap` 判空（`statsFor(ap)` 处 2 处会崩）
- [ ] 暴露验证出口：`sellPrice` / `sellPet`
- [ ] 新验收脚本 `art/_ref/verify_vis2_sell.py`；回归 `verify_poc.py` / `verify_econ_shop.py` / `verify_battle_exit.py`
- [ ] 截图 `art/vis2-sell-*.png`
- [ ] `art/VIS2-SELL-DONE.md` + `hc send t4k`
