# DEPLOY-NATION DONE · 本轮上线（全国缩放 LOD + 文档对齐 + 战斗退场闭环）

日期：2026-12-25　任务简报：`art/DEPLOY-NATION-BRIEF.md`
结论：**已上线并线上实测通过（21/21）**，线上文件与本地逐字节一致。

## 1. 上线信息

| 项 | 值 |
|---|---|
| commit | 版本 `311102a3387deee240cd24ffff7f86e6a4b964c4`（短 `311102a`）；记录 `36f713d`（上线报告 + 验证脚本/日志 + PROGRESS 行） |
| commit message | `feat: 全国缩放低缩放LOD + 文档对齐 + 战斗结算自动退场（verify_poc 173/173 / battle_exit 12/12 / lowzoom 38/38）` |
| push | `c13e6c2..311102a` 直连成功；`311102a..36f713d` 经临时 relay（上游 `20.27.177.113`）成功 |
| 线上 URL | https://johnnyw081.github.io/pet-battle-game/ |
| 线上生效时间 | `Last-Modified: Fri, 25 Dec 2026 00:43:28 GMT` |

开工前核对（全部符合简报，无偏差）：`git status` 只有 7 个已改 tracked 文件 + 本轮新增未跟踪产物；`wc -c index.html` = 580768；`sha256` = `7ec4d9ac…e82436`；`backdrop-filter` 计数 0；`BATTLE_EXIT_DELAY_MS` / `quitBattle` / `battleTokenSeq` / `LOD_MAX_ZOOM` / `LOW_ZOOM_LABEL_MIN` / `lowZoomLabels` 均在位。敏感词扫描 8 个文件 **0 命中**。

### push 过程（如实记录）

1. `git push origin main` → 失败：`Failed to connect to github.com port 443 via 127.0.0.1`（git 全局 `http.proxy=http://127.0.0.1:10808`，但 v2rayN 未运行，端口无监听）。
2. 起过一次 v2rayN（`D:\下载\v2rayN-windows-64-desktop\...\v2rayN.exe`）想恢复代理，核心未起、10808 未监听 → **已 taskkill 关掉，恢复到"未运行"状态**。
3. 按 `art/DEPLOY-*.md` 记录的临时 TCP relay 方案（`D:/tmp/push_relay.py`，监听 127.0.0.1:18888 → 固定转发 CONNECT 到 GitHub IP:443）→ 仍 `Recv failure: Connection was reset`。
4. 实测发现 `github.com` 当时解析到 `20.205.243.166`、TLS 握手正常（此前失败的 140.82.x 系 IP 握手会挂住）→ 去掉代理直连重试：**`git -c http.proxy= push origin main` 成功**（`c13e6c2..311102a`）。
5. 收尾：relay 进程已 taskkill、端口 18888 无监听；`D:/tmp/push_relay.py`、`relay.log`、`lnk.ps1` 已删除。**临时工具未进仓库。**
6. **第二轮（文档提交 `36f713d`）**：系统 DNS 此时把 `github.com` 解析成 `57.155.223.240`（连不上），直连两次失败（`Connection was reset` / 连不上 443）。改用临时 relay v3（127.0.0.1:18888，多候选 IP 逐个试，单次 3s 超时）：`20.205.243.166` 超时 → 自动切到 `20.27.177.113` → **push 成功**（`311102a..36f713d`）。relay 进程已 taskkill，`push_relay2.py` / `push_relay3.py` / 日志已删，18888 只剩 TIME_WAIT 无监听。

## 2. 线上指纹（curl 实测）

```
HTTP/1.1 200 OK
Content-Length: 580768
Last-Modified: Fri, 25 Dec 2026 00:43:28 GMT
ETag: "6b2dbc30-8dca0"
```

- `curl --compressed` 落盘 `D:/tmp/live.html`：解压后 `wc -c` = **580,768**（与本地零差异）
- `sha256sum live.html` = `7ec4d9acc9d677c0b8fca28f305be7bdd0e657c5c849e0a7d7a84e2c11e82436` = 本地 ✅
- 关键词计数（线上文件）：`BATTLE_EXIT_DELAY_MS`=2 / `quitBattle`=3 / `battleTokenSeq`=3 / `LOW_ZOOM_LABEL_MIN`=4 / `lowZoomLabels`=5；`backdrop-filter`=0 ✅
- Pages 生效等待：首轮即 200（首次抓取 177,349 B 为旧版压缩体，第 2 轮起稳定；sha256 从首轮起即等于新版，判定线上已生效）
- **文档提交 `36f713d` 后再抓一次**：仍是 `200` / 解压 580,768 B / sha256 `7ec4d9ac…` 一致，线上版本未变

## 3. 线上关键路径验证：**21 / 21 PASS**

脚本 `art/_ref/verify_deploy_nation.py`（Playwright + 系统 Chrome，`--no-proxy-server`，移动视口 390×844 + `is_mobile` + `has_touch` + dsf=2，`set_geolocation` 北京 39.9042/116.4074 + `permissions=['geolocation']`，访问**线上 URL**）。
原始输出：`art/_ref/verify-deploy-nation.log`；结构化结果：`art/_ref/deploy-nation-report.json`。

| # | 检查项 | 实测结果 |
|---|---|---|
| C01 | 打开线上无 pageError | 0 |
| C02 | 打开线上无 console error | 0 |
| C03 | HUD 显示「北京」 | 北京 |
| C04 | `map.getMinZoom()/getMaxZoom()` | `[3, 18]` |
| C05 | z5 `__mapPoc.LOD.isLow()` | true |
| C06 | z5 `body` + 地图容器 `low-zoom` | 均为 true |
| C07 | z5 宠物 marker 可见数 | 0 |
| C08 | z5 POI marker 可见数 | 0 |
| C09 | z5 `#explorePill` | 不可见（display:none） |
| C10 | z5 瓦片 canvas 有绘制内容 | 12 张 canvas，抽样 786,432 px，非透明 8,112 px，无降级报错 |
| C11 | z6 五城标签 | `lowZoomLabels` 已上图，5 个标签：北京/上海/广州/深圳/合肥 |
| C12 | z12 低缩放关闭 | `low`=false，`low-zoom` class 移除 |
| C13 | 回北京 z17 | 宠物可见 6（层内 6）、POI marker 1、`#explorePill` 恢复、`low`=false |
| C14 | 遭遇面板可开（可选） | 点宠物 marker 后 `__mapPoc.encounter()` 对象已建立 |
| C15 | `openBattle()` | `#battleModal.open`=true，`phase=IDLE`，可用招式按钮 3 个 |
| C16 | 胜利结算 | `enemyHp=1` + `Math.random=()=>0.01` 出招后 ~1.2s：`phase=ENDED`、`win=true`、横幅 `胜利！ +140 EXP` |
| C17 | 自动退场 | 再等 ~1.6s：`#battleModal.open=false`（`BATTLE_EXIT_DELAY_MS=1300`） |
| C18 | 手动退出 | `enemyHp=9999` 出招后 150ms 点 `#btnCloseBattle`：面板立即关闭、`phase=ENDED`、`forfeited=true`、`win=false` |
| C19 | 退出后无后台回合 | 退出后基线 `logLen=2 / myHp=158 / enemyHp=9990`，2s 后完全相同、面板仍关闭 |
| C20 | 全程 console error | 0 |
| C21 | 全程 pageError | 0 |

> C19 说明（测量口径修正，非放宽标准）：首次跑把基线取在"出招前"，而退出前已发出的那一招会正常落地，导致误判；已把基线改为**退出后瞬间**的状态再比对 2s 后，验证的仍是"退出即终止、不再有后台回合结算"。修正前后其余 20 项结果不变。

## 4. 未测项（如实列出）

- **真机实测**：未在真实手机（iOS Safari / 安卓真机）上跑 GPS 实走、地铁弱网、屏幕休眠恢复。
- **完整捕捉流程**：本轮只确认遭遇面板/`encounter()` 可建立，未在线上跑完"投球→成功捕捉→入图鉴"全链路（该链路由本地 `verify_poc.py` 覆盖）。
- **本地三套套件本轮未重跑**：`verify_poc.py` 173/173、`verify_battle_exit.py` 12/12、`verify_lowzoom.py` 38/38 为前序 PI 在本地记录的结果（见各 DONE 报告），本轮只做线上验证。
- 线上日志类断言仅覆盖无头 Chrome；未验证真机 GPU 下的瓦片绘制性能（z3~z5 全国概览帧率）。

## 5. 本轮改动文件

- 新建：`art/DEPLOY-NATION-DONE.md`（本文件）、`art/_ref/verify_deploy_nation.py`、`art/_ref/verify-deploy-nation.log`、`art/_ref/deploy-nation-report.json`
- 追加：`PROGRESS.md` 第 6 节记录表 1 行（未改历史行）
- **未改 `index.html` 与任何文档内容**；未删任何文件
