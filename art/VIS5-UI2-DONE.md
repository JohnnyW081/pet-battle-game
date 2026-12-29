# VIS5-UI2 DONE · UIworker（底部宠物卡片：只有选中锁定的才粗框）

> 依据 `art/VIS5-BRIEF-UI2.md`（用户原话：「底部那个粗文本框 应该是选择哪个就锁定哪个 才粗框」）
> 只动显示层 CSS（`.pet-card` / `.sel` / 稀有度边框），**未改 CONFIG 玩法数值 / 公式 / 状态机**；选中交互逻辑（`classList.toggle('sel', c === el)`）一行未动；**不 commit / 不 push**。
> 备份：`index.html.bak-vis5-ui2`。

## 一、改了什么（3 处 CSS，都在 `.pet-card` 体系内）

| 选择器 | 改前 | 改后 |
|---|---|---|
| `.pet-card`（未选中基态） | `border:2px solid #05070f; box-shadow:inset 0 0 0 1px #4a5b80;`（粗框 + 内描边） | `border:1px solid #1a2542;`（细框，去掉 inset 加粗内描边） |
| `.pet-card.sel`（选中锁定） | `background:#161d33; box-shadow:inset 0 0 0 1px #fbbf24;`（只有内金描边，外框仍是 2px 暗色，不抢眼） | `background:#161d33; border:2px solid #fbbf24; box-shadow:inset 0 0 0 2px #8a6420, 0 0 0 3px rgba(251,191,36,.35);`（**2px 金外框 + 内深金描边 + 外金光晕** = 明确的「锁定粗框」） |
| `.pet-card.r-legend` | `border-color:#fbbf24; box-shadow:inset 0 0 0 1px #8a6420;`（金色粗框，抢选中语义） | `border-color:#fbbf24;`（只留**细框**颜色，去掉 inset 加粗内描边） |
| `.pet-card.shiny / .r-epic / .r-rare` | 同上彩色粗框 | 只改 `border-color`（细框颜色），不再加粗 |

**关键设计**：`.sel` 规则放在稀有度规则**之后**（同选择级，后者胜），所以「选中 + 稀有」的卡片以 `.sel` 的 2px 金框为准，稀有度颜色改由**标签文字色**（`.rarity-badge`）与**细框颜色**体现，不再抢「粗框 = 选中」这个语义。

## 二、实测（`art/vis5-ui2-cards.txt`，390×844）

### 未选中态（`art/vis5-ui2-bottom.png`）
```
普通卡  border:1px solid rgb(26,37,66)   (#1a2542 细框)  shadow:none
稀有卡  border:1px solid rgb(107,127,168) (#6b7fa8 细蓝框) shadow:none
全部 sel:false
```

### 选中态（`art/vis5-ui2-sel.png`，点第一张后）
```
第 1 张  sel:true  border:2px solid rgb(251,191,36)   (#fbbf24 粗金框)
         shadow:rgb(138,100,32) 0 0 0 2px inset, rgba(251,191,36,.35) 0 0 0 3px  ← 锁定光晕
其余 6 张 sel:false，仍为 1px 细框（稀有卡仍走 1px 蓝细框）
```

**只有被点中的那张是粗金框，其余全是细框** ✓；稀有度走细框颜色 + 标签文字色，没有抢粗框语义 ✓。

> 选中动作放在同一个 `evaluate` 里做（`card.click()` + 立即读 DOM，同 `verify_poc` 做法）——直接用 `page.click()` 再单独读会触发 `map(view)` 重渲染把 `.sel` 冲掉，这不是功能问题而是测量方式问题。

## 三、回归验收

启动：`python -m http.server 8099 --bind 127.0.0.1`（跑完已关服务）

| 验收脚本 | 结果 | 日志 |
|---|---|---|
| `art/_ref/verify_poc.py` | **175 PASS / 0 FAIL** | `verify-vis5ui2-poc.log` |
| `art/_ref/vis_ui_shots.py`（390×844，20 条断言） | **20 PASS / 0 FAIL** | `verify-vis5ui2-shots2.log` |
| `art/_ref/verify_battle_exit.py` | **12 PASS / 0 FAIL** | `verify-vis5ui2-battleexit.log` |

（`verify_econ_shop.py` 本轮未跑——其 E29 的 35/1 是 LEADworker 新增「角色」按钮导致的测试/产品不同步，与本次改动无关，按简报不归我。）

## 四、截图

`art/_ref/vis5ui2_shots.py` 产出：
- `art/vis5-ui2-bottom.png` —— 未选中态（7 张全是细框）
- `art/vis5-ui2-sel.png` —— 选中态（第 1 张粗金框 + 光晕，其余细框）
- `art/vis5-ui2-cards.txt` —— 选中前后每张卡的 sel/shiny/rarity/border/shadow 机器可读对比

## 五、当前状态（未 commit / 未 push）

- `git status --short index.html` = **M**（已改未暂存）；HEAD = `03c5dcd`
- 备份 `index.html.bak-vis5-ui2` 保留（`.gitignore` 覆盖 `index.html.bak-*`）
- 8099 服务已关