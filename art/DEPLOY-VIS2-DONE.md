# 上线完工报告 · 视觉翻修收尾 + VIS2 + 卖宠

> 日期：2026-12-29　执行：UIworker（依据用户「弄完 直接上线」拍板）
> 结果：**已上线并验证通过**（线上 = 本地最新版，字节一致；线上无头验证 **9 项通过 / 0 失败**，console error 0、pageError 0）
> 未改代码内容（除 `PROGRESS.md` 追加一行记录）；未删除任何文件

---

## 一、commit 与 push

| 项 | 值 |
|---|---|
| 提交 | **`6aba8cd`**（短 hash） |
| 父提交 | `a5371bf`（上一版：经济闭环 + 视觉翻修初版，已在线上） |
| 提交信息 | `feat: 视觉翻修收尾 + VIS2 文字/边框统一 + 卖宠玩法（174+36+12+20 项验收通过）` |
| 变更规模 | **87 files changed**（`index.html` +2,916/−2,759，其余为 art 文档/截图/脚本/报告/精灵数据） |
| push 结果 | `a5371bf..6aba8cd  main -> main` ✅（**本次直连成功，无需 relay**） |
| 本地状态 | `HEAD` == `origin/main` == `6aba8cd…`；`git status --short` **0 项** |
| 备份文件 | `index.html.bak-{vis-uiworker,vis2-ui}` 与 `art/*.bak-vis2` 共 8 个 `.bak-*` 均被 `.gitignore` 忽略，**未提交** |

### 提交前检查
- `git status --short` 逐项核对后 `git add -A`；**中途发现 6 个 `art/*.bak-vis2` 被误加**（`.gitignore` 只 cover `index.html.bak-*`，不 cover `art/*.bak-*`），已 `git reset` 卸掉，最终 87 项无备份文件。
- 敏感信息扫描：`grep -rn "sk-\|token\|password\|api_key\|secret\|Bearer" index.html art/*.md` → 命中全是 JS 变量名 `battleTokenSeq` / `battle.token` / `closeToken`（战斗回合计数器，非密钥）与文档规则说明文字本身，**无真实密钥 / token / 密码 / 个人隐私**。
- `index.html` 指纹：`wc -c` = **605,265**；`grep -c backdrop-filter` = **0**。

---

## 二、线上生效（GitHub Pages）

| 项 | 实测 |
|---|---|
| URL | https://johnnyw081.github.io/pet-battle-game/ |
| `curl -I` | `HTTP/1.1 200 OK`、`Server: GitHub.com` |
| 轮询 | 第 1 次（push 后 ~20s）仍是旧版 `600,349`；第 2 次（~40s）变 `605,265` → **PAGES LIVE** |
| 字节一致性 | 线上 `605,265` == 本地 `605,265`（零差异） |
| 指纹字符串 | `FusionPixel` ✓、`battle-head` ✓、`fstage` ✓、`encBallPips` ✓、`btnEncAttack.dataset.sub` ✓、`SELL_BASE` ✓、`SPRITE_DATA` 5 只、`FRAMES_DATA` 5 键、marker 32px |

---

## 三、线上三级验证

脚本：`art/_ref/verify_live_vis2.py`（只读，写 `art/_ref/live-vis2-report.json`，不进仓库）
视口 390×844，`geolocation = 北京 39.9042,116.4074` + `permissions=['geolocation']`

```
== 结果：9 项通过 / 0 项失败 ==     console error 0、pageError 0
```

| # | 断言 | 实测 |
|---|---|---|
| 1 | 线上首页 HTTP 200 + 版本指纹（battle-head / fstage / encBallPips / data-sub / 卖宠公式 / FusionPixel / 5 精灵 + 5 帧键 / marker 32px） | 全 true；`bytes` 612,545（outerHTML，含运行时注入） |
| 2 | 线上精灵数据与本地同源（5 只 + 45 帧结构） | `['metal','wood','water','fire','earth']` |
| 3 | 线上定位生效 + 5 城白名单命中（北京）+ 球库存 | `me=true`、`region='北京'`、`balls {normal:5, great:1}` |
| 4 | 线上瓦片像素化（16 色盘 0 越界） | 15 张瓦片、983,040 px、**越界 0** |
| 5 | 线上遭遇面板可打开（野生 HP / 捕获率 / 攻击副标题 / 3 格计数） | `open=true`、`wildHp 49/49`、`rate 28%`、`atkSub 火 · 威力 40`、`pips 3` |
| 6 | 线上对战面板可开 + 招式四要素齐（名称/属性/PP/威力） | `open=true`、3 招 `火花/火焰喷射/蓄火`、`PP 20/20 · 15/15 · 10/10`、`威力 40 · 55 · 变化`、hint「选择招式」 |
| 7 | 线上「我的宠物」带卖宠按钮（含售价 + 二次确认） | `hasBtn=true`、`卖出 +25`、`uid PET-004-D2U6CT` |
| 8 | console error 0 | 0（仅 1 条 Canvas2D warning，测试自身 getImageData 提示） |
| 9 | pageError 0 | 0 |

### 未测项（如实记录）
- 真机 GPS / 触屏手势 / 音效 / 长时运行 / iOS Safari·微信内置 / 道馆（与历次 `DEPLOY-*-DONE.md` 同）。
- 非白名单城市（上海/广州/深圳/合肥）线上验证——脚本只跑了北京。
- `verify_lowzoom.py`（全国缩放 LOD）未在本轮跑；其 5 条 FAIL 是 `tiles.openfreemap.org` 网络变慢导致的 `loadMs=-1` 超时（用改动前备份文件对照同样失败），与本次改动无关。

---

## 四、本轮包含的三批工作

| 执行者 | 内容 | 证据 |
|---|---|---|
| ARTworker | 5 只精灵重画（32×32 / 5 色 / 1px 四邻域描边 / 眼视平线 y=15 / 脚底 y=30）+ `frames.json` 45 帧重生成 + `SPRITE_DATA`/`FRAMES_DATA` 重内联 | `art/VIS-ART-DONE.md`、`art/sprites.json`、`art/frames.json` |
| UIworker | 战斗面板显示层（`.battle-head` 顶栏 / `.fstage` 脚底条 / 12px 血条双层描边+残血脉冲 / 招式四要素+属性色条 / 4 色飘字 / 出手冲刺+受击闪红 / 摇球 0.48s 节奏+3 格计数 / 捕获率进度条）+ **VIS2 文字统一 12px**（70 处 + 5 个飘字特效例外）+ **边框统一**（3 条 1px→2px `#05070f`） | `art/VIS-UI-DONE.md`、`art/VIS2-UI-DONE.md` |
| LEADworker | 卖宠玩法（`SELL_BASE 10` + `SELL_LEVEL_COEF 3` × 稀有度 {1/1.5/2.5/4} × 闪光 1.5，二次确认 4s 防误卖，永久移除、图鉴已抓 -1） | `art/VIS2-SELL-DONE.md` |

核心公式 / 状态机 / 定位 / 刷宠零改动（卖宠为新增玩法，未动捕捉/伤害/克制/先手/PP）。