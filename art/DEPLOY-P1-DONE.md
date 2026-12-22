# 上线 P1 · 完工报告（commit + push + 线上验证）

> 日期：2026-12-22　执行：LEADworker（依据 `art/DEPLOY-P1-BRIEF.md`）
> 结果：**已上线并验证通过**（线上 = 本地最新版，字节零差异；线上无头验证 **17 项通过 / 0 失败**，console error 0、warning 0、pageErrors 0）
> 未改代码内容；仅新增本文件 + `PROGRESS.md` 追加一行记录；未删除任何文件

---

## 一、commit 与 push

| 项 | 值 |
|---|---|
| 提交 | **`ac21a67cd4c40b8d05c93486d905e7069614c3a7`**（短 `ac21a67`） |
| 父提交 | `aff210a`（上一版 UI 抛光） |
| 提交信息 | `feat(p1): 捕捉流程改版+音效+招式系统+稀有度闪光+个体值性格+HP持久化+时间地形权重（117 项验收通过）` |
| 变更规模 | **31 files changed, 4011 insertions(+), 185 deletions(-)**（`index.html` +1339 行主体，其余为 art 文档/截图/脚本/报告） |
| push 结果 | 一次成功（**本次直连可用，无需 relay**）：`To https://github.com/JohnnyW081/pet-battle-game.git` / `aff210a..ac21a67  main -> main` |
| 本地状态 | `HEAD` == `origin/main` == `ac21a67…`；`git status --short` **0 项** |
| 备份文件 | `index.html.bak-{p1-catch,p1-moves,p1-rest}` 均被 `.gitignore` 忽略、未提交 |

### 提交前检查（publish-gate 基本项）
- `git status --short` 31 项逐项核对（`index.html`、`PROGRESS.md`、`AGENTS.md`、`art/` 下 P1 三批的 BRIEF/DONE/NOTES/截图/报告 + `art/_ref/` 更新），无 `.bak-*`、无被忽略文件被强加。
- 敏感信息扫描：`grep -rn "sk-\|token\|password\|api_key\|secret\|Bearer" art/ PROGRESS.md AGENTS.md` → 只命中 3 处**规则说明文字本身**（`DEPLOY-BRIEF.md` / `DEPLOY-DONE.md` / `DEPLOY-P1-BRIEF.md` 里的扫描命令文本），无真实密钥。
- `index.html` 指纹：`wc -c` = **179,514**、`grep -c backdrop-filter` = **0**。

---

## 二、线上生效（GitHub Pages）

| 项 | 实测 |
|---|---|
| URL | https://johnnyw081.github.io/pet-battle-game/ |
| `curl -I` | `HTTP/1.1 200 OK`、`Content-Length: 179514`、`Server: GitHub.com`、`Last-Modified: Mon, 21 Dec 2026 23:13:21 GMT`（= 22日 07:13 +0800，紧接 push） |
| 轮询 | 第 1 次（push 后 ~20s）仍是旧版 `124303`；第 2 次（~40s）变 `179514` → **PAGES LIVE** |
| `grep -c backdrop-filter` | **0** |
| 指纹字符串 | `FusionPixel` 2、`PixelTileLayer` 2、`encModal` 5、`wildBuildForCell` 4、`shinyPalette` 4、`MOVES` 5、`RARITY` 20、`speciesForCellAt` 4 |

---

## 三、线上三级验证

脚本：`D:/tmp/deploy_p1_verify.py`（只读验证，写 `D:/tmp/deploy-p1-report.json` + `D:/tmp/live-p1-shot.png`，不进仓库）
视口 430×900，`geolocation = 北京 39.9042,116.4074` + `permissions=['geolocation']`；**连跑两遍一致**。

```
== 结果：17 项通过 / 0 项失败 ==     console error 0、warning 0、pageErrors 0
```

| # | 断言 | 实测 |
|---|---|---|
| 1 | 线上首页 HTTP 200 | `200` |
| 2 | leaflet 已加载 | `object` |
| 3 | 线上瓦片像素化（16 色盘 0 越界 + 4×4 块同色） | 8 张瓦片、196,608 像素、**越界 0**、`uniformBlocks=true` |
| 4 | HUD 齐备（图鉴/宠物/对战/音效按钮） | 4 按钮全 true；`balls {normal:8, great:2}` |
| 5 | 像素字体 FusionPixel 已加载 | `document.fonts.check('12px FusionPixel')=true` |
| 6 | 线上定位生效 + 未触发 localhost 演示兜底 | `me=true`、console 无「演示定位」 |
| 7 | 灵域 HUD 显示 | `木灵域` |
| 8 | 宠物按玩家 200m 内刷出（含稀有度/闪光/IV 字段） | 1 只、141.8m、`{rarity:common, shiny:false, lv:3, hasIv:true, nat:hardy}` |
| 9 | 道馆/补给站已生成 | 2 |
| 10 | 点宠物进入遭遇面板（野生 Lv/HP/捕获率/4 按钮/招式名） | `Lv.3 · 强壮`、`88/88`、捕获率 `32%`、4 按钮全 true |
| 11 | 投球捕捉成功（摇 3 下）→ 入库带等级/IV/性格/稀有度、dex 1/5 | success、shakes 3、pets 0→1、`petLv=3`、`hasIv=true`、`nat=hardy`、dex `1/5`、面板关闭 |
| 12 | 遭遇战攻击：扣野生 HP + 捕获率上升（招式/速度/命中流程） | hp `88→82`、rate `0.32→0.369`（面板 `37%`）、日志 3 行 |
| 13 | 投球：球数 -1 并持久化（失败可再投，phase 回 IDLE） | `7→6`、saved 6、`success=false`、shakes 2、phase `IDLE`、按钮 `精灵球 (x6)` |
| 14 | 逃跑关闭遭遇面板 | `enc=false`、`modalOpen=false` |
| 15 | 图鉴面板可开且 5 只五行 | `1/5`、5 格 |
| 16 | console 无 error | `[]`（warning 也是 0） |
| 17 | 无未捕获页面异常 | `[]` |

> 说明：线上新玩家 `localStorage` 为空（0 宠），所以关键路径顺序是「先投球抓 1 只（必成功）→ 再点第二只 → 攻击 → 投球失败 → 逃跑 → 图鉴」。第一轮脚本先攻击被正确拦截（`attackName = 无出战宠`、HP 不变），说明「无出战宠不可攻击」规则线上生效；脚本已按此调整流程。

---

## 四、未测项（如实列出）

1. **真机**：iPhone/Android 实际 GPS、触控 maneuver、移动端帧率与耗电 —— 仍是桌面无头 Chrome（430×900 + 模拟定位）。
2. **完整 117 项未指向线上**：线上域名不注入 localhost 演示定位，只跑了上面 17 项关键路径；本地 117 项（含 P1 全部 49 条）仍只在 `127.0.0.1:8099` 验过。
3. **招式系统 / 稀有度闪光 / 个体值 / 时间地形权重** 在线上只做了**间接验证**（宠物字段 `hasIv/nat/rarity` 存在、遭遇面板捕获率随 HP 变化、捕捉带 IV/性格入库）；没有在线上逐条断言 2×2 招式网格、暴击/命中、legend 闪光、昼夜地形采样。
4. **补给站领取 / 道馆挑战** 线上未点（同源代码，本地 117 项覆盖）。
5. 高德瓦片商用授权合规仍未核实（公开站点风险，待确认）。
6. 手机端 `100vh`/安全区未真机确认。

---

## 五、复跑方式

```bash
# 线上指纹
curl -sS --ssl-no-revoke --noproxy '*' -I https://johnnyw081.github.io/pet-battle-game/ | head -5
curl -sS --ssl-no-revoke --noproxy '*' https://johnnyw081.github.io/pet-battle-game/ -o /tmp/live.html
wc -c /tmp/live.html; grep -c backdrop-filter /tmp/live.html

# 线上关键路径（只读）
python D:/tmp/deploy_p1_verify.py        # 17 项；报告 D:/tmp/deploy-p1-report.json

# 本地全量回归
python -m http.server 8099 --bind 127.0.0.1 &
python art/_ref/verify_poc.py             # 117 项
```

> `D:/tmp/deploy_p1_verify.py` 是本次一次性验证脚本，位于仓库外、不属于交付物；`art/_ref/` 未新增任何文件。
