# VIS7-UI DONE · UIworker（底部字号跟整体一致 12px —— 核对收尾）

> 依据 `art/VIS7-BRIEF-UI.md`（用户拍板：「跟底部一致」→ 确认 VIS6 的 12px 现状）
> **本轮结论：核对结果：全部已 12px，无需改动。** `index.html` 一个字节都没动
> （`diff index.html index.html.bak-vis7-ui` 为空，md5 同为 `d4a6f7939f88f2e44ef460d06a935c5b`）。
> 未 commit / 未 push；未改 CONFIG / 公式 / 状态机。

## 一、任务 1：`.hud-bottom` 可见中文审计

审计脚本：`art/_ref/vis7_audit_bottom.py`（只读，遍历 `.hud-bottom` 内所有可见文本节点）→ 原始输出 `art/vis7-ui-audit.txt`
场景：390×844，定位北京，刷出 9 只附近宠物（列表满态）。

```
== 中文元素字号分布（.hud-bottom）==
  12px     37 处
== 非 12px 的中文元素 ==
  （无）
```

**结论：底部抽屉内 37 个中文元素全部 12px，没有残留 10px 中文 → 无需改动。**

对应 CSS（`index.html` 行号，全部已是 12px）：
| 行号 | 选择器 | 字号 |
|---|---|---|
| L109 | `.bottom-head h3`（附近宠物） | 12px |
| L110 | `.bottom-head span`（发现 N 只 / 附近暂无） | 12px |
| L121 | `.pet-card .name`（宠物名） | 12px |
| L122 | `.pet-card .dist`（近/中/远） | 12px |
| L123 | `.hud-bottom .pet-card .lv` | 12px |
| L125 | `.hud-bottom .ctr / .type-tag / .rarity-badge / .shiny-mark` | 12px |

## 二、任务 2：数字/英文仍 10px（没混进中文）

```
== 纯数字/英文元素字号分布（.hud-bottom）==
  10px     17 处     ← span.num（距离 117m / 数量 9 / Lv. 后的数字 …）
  12px      8 处     ← span.lv 的 "Lv." 前缀（见下方遗留说明）
```
`.num` 规则（`index.html` L92：`.num, .bottom-head .num, .hud-bottom .num { font-size:10px; font-variant-numeric:tabular-nums; }`）保持 10px，中文没有被混进去。

## 三、任务 3：截图确认（390×844）

| 文件 | 内容 |
|---|---|
| `art/vis7-ui-bottom.png` | 底部抽屉特写（clip y=714..844）：中文 12px、数字 10px、卡片选中才粗框 |
| `art/vis7-ui-full.png` | 整页 390×844 |

实测（`vis7_shots.py`）：`.hud-bottom` top=736 / 高 108px、9 张卡片、**中文 computed font-size 集合 = {12px}**、`docScrollW=390`（无横向溢出）。

## 四、回归

启动：`python -m http.server 8099 --bind 127.0.0.1`（跑完已关）

| 脚本 | 结果 | 日志 |
|---|---|---|
| `art/_ref/verify_poc.py` | **175 PASS / 0 FAIL** | `verify-vis7-poc.log` |
| `art/_ref/vis_ui_shots.py`（390×844，20 条） | **20 PASS / 0 FAIL** | `verify-vis7-shots.log` |

## 五、遗留 / 建议（本轮**未改**，因简报要求「这次不改别的」）

**1 处小不一致**：`.hud-bottom .pet-card .lv` 里的 **"Lv." 前缀是 12px**（数字部分是 `.num` 10px）——共 8 处。
按「数字/英文统一 10px」的规则，"Lv." 属英文，理想应与 `.fighter .flv`（10px）一致。
如需修：把 `index.html` L123 的 `.hud-bottom .pet-card .lv { font-size:12px }` 改成 `10px` 即可（1 行，不影响中文）。
本轮按简报未动，等指示。

---

## 五之补 · VIS7 补一刀（用户拍板：Lv. 前缀改成一致 10px）

**只改 1 行**：`index.html` L121
```css
- .hud-bottom .pet-card .lv { font-size:12px; }
+ .hud-bottom .pet-card .lv { font-size:10px; }
```
`diff index.html.bak-vis7-ui2 index.html` 只有这一行（其余字节完全一致）。备份：`index.html.bak-vis7-ui2`。

### 改后实测
| 项 | 值 |
|---|---|
| `.hud-bottom` 中文 | **12px × 28 处**，非 12px 中文 = **0**（审计 `art/vis7-ui-audit.txt`） |
| `.hud-bottom` 纯数字/英文 | **10px × 19 处**（含 "Lv." 与 `.num` 数字，全部 10px，无 12px 英文残留） |
| 列表高度 | 105px（原 108px，Lv. 行缩小 2px） |
| 溢出 | `docScrollW=390`，9 张卡片，无横向溢出 |

截图已重生成：`art/vis7-ui-bottom.png`（Lv.1 / Lv.2 / Lv.4 与数字同 10px）/ `art/vis7-ui-full.png`。

### 回归（补丁后复跑）
| 脚本 | 结果 | 日志 |
|---|---|---|
| `art/_ref/vis_ui_shots.py` | **20 PASS / 0 FAIL** | `verify-vis7b-shots.log` |
| `art/_ref/verify_poc.py` | **175 PASS / 0 FAIL** | `verify-vis7b-poc.log` |

## 六、当前状态（未 commit / 未 push）

- `index.html` = **M**（仅本轮补丁的 1 行 `.hud-bottom .pet-card .lv` 12px→10px，在 VIS6 未提交改动之上）
- 备份：`index.html.bak-vis7-ui`（本轮开始前）、`index.html.bak-vis7-ui2`（补丁前）
- 新增脚本：`art/_ref/vis7_audit_bottom.py`（审计）、`art/_ref/vis7_shots.py`（截图）
- 8099 服务已关