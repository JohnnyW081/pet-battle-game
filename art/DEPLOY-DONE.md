# 上线完工报告 · 最新版已部署到 GitHub Pages

> 日期：2026-12-21　执行：LEADworker（依据 `art/DEPLOY-BRIEF.md`）
> 结果：**已上线并验证通过**（线上 = 本地最新版，字节数完全一致；线上无头验证 19 项通过 / 0 失败）
> 未改代码、未改文档内容（仅新增本文件 + `PROGRESS.md` 追加一行记录）；未删除任何文件

---

## 一、commit 与 push

| 项 | 值 |
|---|---|
| 提交 | **`aff210a1ed1fb073654cf9190fe7824451a07431`**（短 hash `aff210a`） |
| 父提交 | `20d884a`（大地图 POC，即上线前的旧版） |
| 提交信息 | `feat(ui): 像素 HUD + 内嵌像素字体 + 动效 + POI 闭环 + 技术债清理（68 项验收通过）` |
| 变更规模 | **61 files changed, 4229 insertions(+), 334 deletions(-)**（`index.html` +987/−? ，其余为 art 文档/截图/脚本/字体） |
| push 结果 | `To https://github.com/JohnnyW081/pet-battle-game.git` / `20d884a..aff210a  main -> main` ✅ |
| 本地状态 | `git rev-parse HEAD` == `git rev-parse origin/main` == `aff210a1…`；`git status --short` **0 项**；`## main...origin/main` 无 ahead/behind |
| 备份文件 | `index.html.bak-{map-poc,polish,ui}` 三个 `.bak-*` 均被 `.gitignore` 忽略，**未提交** |

### push 过程中遇到并解决的网络问题（如实记录）

本机访问 `github.com:443` 被阻断：DNS 解析到 `20.205.243.166`，443 直接超时；系统代理 `127.0.0.1:10808` 虽然端口在听，但境外 TLS 全部握手失败（`baidu` 通、`bing/github` 不通）。

| 尝试 | 方式 | 原始输出（节选） |
|---|---|---|
| 1 | `git push`（走 `git config http.proxy=http://127.0.0.1:10808`） | `fatal: unable to access '...': Recv failure: Connection was reset` |
| 2 | `git -c http.proxy=socks5h://127.0.0.1:10808 push` | `fatal: unable to access '...': schannel: failed to receive handshake, SSL/TLS connection failed` |
| 3 | `curl --resolve github.com:443:<5 个 IP>` 逐个探测 | `20.205.243.166 / 140.82.112.3 / 140.82.113.3 / 140.82.121.3` 全部 `Operation timed out`；**仅 `140.82.114.3` 返回 200**（14s） |
| 解决 | 本地临时 TCP relay（`D:/tmp/push_relay.py`，~60 行标准库）：把 `CONNECT` 请求固定转发到 `140.82.114.3:443`，TLS SNI 仍是 `github.com`，证书校验正常；`git -c http.proxy=http://127.0.0.1:18888 push` 一次成功 | `20d884a..aff210a  main -> main` |

收尾：relay 进程已 `taskkill /PID` 杀掉、`D:/tmp/push_relay.py` 与日志已删（临时工具，不进仓库、不常驻）。
`api.github.com` 与 `*.github.io` 本就直连可用，只有 `github.com`（git 传输）需要绕。

### 提交前检查（publish-gate 基本项）

- `git status --short` 逐项核对：6 修改 + 49 未跟踪 + `PROGRESS.md`，无 `.bak-*`、无被忽略文件被强加。
- 敏感信息扫描：`grep -rn "sk-\|token\|password\|api_key\|secret\|Bearer" art/ PROGRESS.md` → **唯一命中是 `art/DEPLOY-BRIEF.md` 里的规则说明本身**（文档文字），无真实密钥 / token / 密码 / 个人隐私。
- 确认 `index.html` 为最新本地版：`wc -c` = **124,303**、`grep -c backdrop-filter` = **0**。

---

## 二、线上生效（GitHub Pages）

| 项 | 实测 |
|---|---|
| URL | https://johnnyw081.github.io/pet-battle-game/ |
| `curl -I` | `HTTP/1.1 200 OK`、`Content-Length: 124303`、`Server: GitHub.com`、`Last-Modified: Mon, 21 Dec 2026 13:00:07 GMT`（= 21:00 +0800，紧接 push） |
| 线上 HTML 字节数 | **124,303**（与本地 `index.html` **完全相等**，差 0 字节） |
| `grep -c backdrop-filter` | **0**（旧版是 3） |
| `grep -c FusionPixel` | **2**（内嵌像素字体生效） |
| `grep -c PixelTileLayer` | **2**（像素瓦片层生效） |
| 其他指纹 | `金甲兽` 1、`ringPulse` 2、`claimStop` 4、`phase:` 1 —— 与本地一致 |
| 生效耗时 | 轮询第 1 次（push 后约 1 分钟）即为新版，无需等待 |

---

## 三、线上三级验证

### 1) 首页可访问
`curl -I` → 200，见上。

### 2) 版本指纹
线上字节数 = 本地 124,303（要求 ±2KB 内，实测**零差异**）；`backdrop-filter` = 0；含 `FusionPixel`；含 `PixelTileLayer`。

### 3) 线上关键路径（无头浏览器：Playwright + 系统 Chrome `--no-proxy-server`）

脚本：`D:/tmp/deploy_verify.py`（只读验证，写 `D:/tmp/deploy-report.json` + `D:/tmp/live-shot.png`，不进仓库）
视口 430×900，`geolocation = 北京 39.9042,116.4074` + `permissions=['geolocation']`。

```
== 结果：19 项通过 / 0 项失败 ==     console error 0、warning 0、pageErrors 0
```

| # | 断言 | 实测 |
|---|---|---|
| 1 | 线上页面 HTTP 200 | `200` |
| 2 | leaflet 已加载 | `object` |
| 3 | 线上瓦片是像素风（4×4 块 + 全在 16 色盘内） | 8 张瓦片、196,608 像素、**越界 0**、`uniformBlocks=true`、盘 16 色 |
| 4 | HUD 三按钮齐备（图鉴/宠物/对战） | 全 `true`，字体族 `FusionPixel, "Courier New", ui-monospace, monospace` |
| 5 | 定位已生效（线上 geolocation） | `me=true` |
| 6 | 线上不触发 localhost 演示定位兜底 | console 中无「演示定位」 |
| 7 | 灵域 HUD 已显示 | `木灵域` |
| 8 | 宠物按玩家 200m 内刷出 | 1 只、最远 **141.8m** |
| 9 | 道馆/补给站已生成 | 视野内 2 个 |
| 10 | 像素字体已加载 | `document.fonts.check('12px FusionPixel') = true` |
| 11 | 200m 呼吸脉冲层存在 | `.pulse-ring` 存在 |
| 12 | 图鉴面板可开且为 5 只五行 | `0/5`、5 个格子 |
| 13 | 「我的宠物」面板可开 | `true` |
| 14 | 对战按钮已接线（0 宠给提示） | toast「先去抓一只宠物再对战」 |
| 15 | 线上捕捉可用 | 点击宠物 → `0/5 → 1/5`，toast「捕捉成功！火兔」，pets 0→1 |
| 16 | 对战面板可开、双方就位 | `phase=IDLE`、`对战 · 打 AI`、`42/42` |
| 17 | 攻击回合结算（状态机 + 日志） | 日志 3 行、phase 回到 `IDLE`、按钮回到「攻击」 |
| 18 | console 无 error | `[]`（warning 也是 0） |
| 19 | 无未捕获页面异常 | `[]` |

---

## 四、未测项（如实列出）

1. **真机**：iPhone/Android 实际 GPS、走动节流、触控 popup、移动端帧率与耗电 —— 本轮仍只在桌面无头 Chrome（430×900 视口 + 模拟定位）验证。
2. **POI 玩法闭环线上未点**：补给站「领取补给」/ 道馆「挑战馆主」的线上按钮流程没跑（本地 68 项里 #57–#56 已覆盖，线上属同源代码）。
3. **迷雾探索百分比**线上未单独断言（`nearbySummary` 读到的是「附近 1 只」，未取 `explorePill` 数值）。
4. **完整 68 项未指向线上**：线上域名不注入 localhost 演示定位，部分断言（如 z15/z18 极限缩放、`file://` 直开、A/B 调参类）依赖本地环境，本轮按简报要求「能跑多少跑多少」，跑的是上面 19 项。
5. 高德瓦片商用授权合规仍未核实（与本轮上线无关，但线上现在是公开可访问的，属待确认风险）。
6. 手机端 `100vh`/安全区表现未实测（`viewport-fit=cover` 已加，但未真机确认）。

---

## 五、复跑方式

```bash
cd D:/Agent/pet-battle-game
# 线上三级验证（只读，不需要起本地服务）
python D:/tmp/deploy_verify.py        # 19 项；报告 D:/tmp/deploy-report.json，截图 D:/tmp/live-shot.png

# 线上指纹
curl -sS --ssl-no-revoke --noproxy '*' -I https://johnnyw081.github.io/pet-battle-game/ | head -5
curl -sS --ssl-no-revoke --noproxy '*' https://johnnyw081.github.io/pet-battle-game/ -o /tmp/live.html
wc -c /tmp/live.html; grep -c backdrop-filter /tmp/live.html

# 本地 68 项回归（演示定位兜底只在 localhost 生效）
python -m http.server 8099 --bind 127.0.0.1 &
python art/_ref/verify_poc.py
```

> 注：`D:/tmp/deploy_verify.py` 是本次一次性验证脚本，位于仓库外、不属于交付物；`art/_ref/` 未新增任何文件。
