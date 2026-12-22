# LEADworker 完工报告 · 上线手机试玩反馈修复版

工作目录：`D:/Agent/pet-battle-game`
任务简报：`art/DEPLOY-MOBILE-BRIEF.md`
结论：**手机反馈修复版已提交并推送到 GitHub Pages，线上内容与本地字节完全一致，线上移动视口无头验证 28 项全部通过（0 失败）。**

---

## 一、提交前检查

| 检查项 | 结果 |
|---|---|
| `index.html` 字节数 | **237,774**（= 简报目标值）✅ |
| `index.html` 行数 | 3,316 |
| `backdrop-filter` 出现次数 | **0** ✅ |
| 含 `syncViewport` | 5 处 ✅ |
| 含 `MIN_SPAWN_COUNT` | 4 处 ✅ |
| 含 `FRAMES_DATA` | 7 处 ✅ |
| 含 `100dvh` | 2 处 ✅ |
| `.bak-*` / `__pycache__/` | `.gitignore` 已含 `index.html.bak-*` 与 `__pycache__/`，`index.html.bak-mobile-fix` 与 `art/_ref/__pycache__/` 均**未进入暂存区** ✅ |
| 敏感信息扫描 | `grep -rn "sk-\|token\|password\|api_key\|secret\|Bearer" art/ PROGRESS.md AGENTS.md` → 剔除规则说明文字后**无命中**，无真实密钥 ✅ |
| 删除文件 | 未删除任何文件 ✅ |
| 文档改动 | 仅 `PROGRESS.md` 追加 1 行记录（MOBILE-FIX worker 已写好的那行），未改其它文档内容 ✅ |

---

## 二、commit 与 push

| 项目 | 结果 |
|---|---|
| commit | `1ffcf3457688595abbdee5b9077fbe04d36c54b9` |
| message | `fix(mobile): 竖屏顶满/雾区竖版/缩放12-18/定位点1.5x/刷宠保底（134 项验收通过）` |
| 变更规模 | 36 文件 / +1804 −148（含 `art/MOBILE-FIX-DONE.md`、`art/_ref/apply_mobile_fix.py`、`art/_ref/verify-mobile1..5.log`、3 张新截图） |
| push 结果 | `7229653..1ffcf34  main -> main` ✅ |

### push 网络问题（如实记录，共 6 次尝试）

| # | 方式 | 结果 |
|---|---|---|
| 1 | `git push origin main`（直连） | `schannel: failed to receive handshake, SSL/TLS connection failed` |
| 2 | 直连重试 | 同上 |
| 3 | 临时 TCP relay v1（固定 `140.82.114.3:443`） | `schannel: server closed abruptly (missing close_notify)` |
| 4 | relay v1 + `http.version=HTTP/1.1` | 同上 |
| — | 探测各 IP 的 TCP+TLS 可达性 | `140.82.114.3` / `140.82.121.3` **超时**；`140.82.112.3` / `140.82.113.3` / `140.82.116.3` / `20.205.243.166` / `20.27.177.113` 可连通 → **本机对 GitHub 各 IP 的可达性在分钟级抖动**（上次能用的 114.3 这次不通） |
| 5 | relay v1 改指 `140.82.113.3` | `missing close_notify`；随后 `curl -x` 经 relay 报 `Proxy CONNECT aborted`，relay 日志 `handle error: timed out`（该 IP 又变得不通） |
| 6 | **relay v2**：每次 `CONNECT` 自动从候选 IP 列表挑当前可连通的，并去掉 relay 里的 `shutdown()`（避免截断 TLS 收尾） | 上游自动选中 `140.82.112.3`，`git -c http.proxy=http://127.0.0.1:18888 push` **成功** `7229653..1ffcf34` |

收尾：relay 进程 `taskkill /PID 15332 /F` 杀掉，`D:/tmp/push_relay.py`、`D:/tmp/push_relay.log`、`D:/tmp/probe_github.py` 全部删除，端口 18888 无 LISTENING。**临时工具未进仓库、未常驻。**

---

## 三、Pages 生效

- 轮询：`curl -sS --ssl-no-revoke --noproxy '*' --compressed https://johnnyw081.github.io/pet-battle-game/ -o D:/tmp/live.html`，25s 间隔
- 第 1 次：236,001 字节（旧版）→ 第 2 次：**237,774 字节 / `backdrop-filter`=0**，约 30 秒生效

---

## 四、线上三级验证

### 1) HTTP 层

```
HTTP/1.1 200 OK
Content-Length: 237774
Server: GitHub.com
Content-Type: text/html; charset=utf-8
Last-Modified: Tue, 22 Dec 2026 06:59:08 GMT
```

### 2) 版本指纹（线上 vs 本地）

| 项目 | 本地 | 线上 | 一致 |
|---|---|---|---|
| 解码后字节数（`--compressed` 落盘 `wc -c`） | 237,774 | 237,774 | ✅ |
| sha256 | `278020cc8db49003d753b0c733b68bd422677edc5dfa5e42503ba5a34d4637ce` | 同值 | ✅ 零差异（无行尾差异） |
| `backdrop-filter` | 0 | 0 | ✅ |
| `syncViewport` | 5 | 5 | ✅ |
| `MIN_SPAWN_COUNT` | 4 | 4 | ✅ |
| `FRAMES_DATA` | 7 | 7 | ✅ |
| `100dvh` | 2 | 2 | ✅ |

### 3) 线上关键路径（Playwright + 系统 Chrome `--no-proxy-server`，**390×844 + `is_mobile=True` + `has_touch=True`**，geolocation 北京 39.9042/116.4074 + `permissions=['geolocation']`）

**28 项通过 / 0 失败**（console error 0、pageError 0，含全流程结束后复检）：

| # | 断言 | 结果 |
|---|---|---|
| 1 | HTTP 状态 200 | ✅ 200 |
| 2 | Leaflet 已加载 | ✅ v1.9.4 |
| 3 | 页面无 pageError | ✅ 0 |
| 4 | console error = 0 | ✅ 0 |
| 5 | 竖屏无纵向滚动 | ✅ bodyScrollH 844 == innerH 844（visualViewport 844×390） |
| 6 | 地图高度 = 视口（顶满） | ✅ 390×844，top=0 |
| 7 | 顶栏贴顶 | ✅ top=0 / h=78 |
| 8 | 底栏贴底 | ✅ bottom=844 / h=106 |
| 9 | overlay 覆盖整屏 | ✅ canvas 870×1324 = 容器 390×844 + 每侧 240px 边距（宽高均 ≥ 视口，边距对称） |
| 10 | 无横向溢出 | ✅ bodyScrollW 390 / docScrollW 390 == innerW 390 |
| 11 | 视口变化后顶满仍成立（resize → `syncViewport`） | ✅ 360×700 下 mapH 700 / mapTop 0 / 无滚动 / 底栏 700 |
| 12 | overlay 随容器重算 | ✅ resize 后 840×1180，边距仍 240 |
| 13 | 像素瓦片 16 色盘（越界 0） | ✅ 8 张 / 196,608 px / badPx 0 / palSize 16 |
| 14 | 瓦片 4×4 块量化 | ✅ uniformBlocks=true |
| 15 | 像素字体 FusionPixel 生效 | ✅ fontLoaded=true |
| 16 | 灵域 HUD 显示属性名 | ✅ 木灵域 |
| 17 | 200m 内宠物数 ≥5（保底） | ✅ **10 只**，最远 198m，MIN_SPAWN_COUNT=5 |
| 18 | 道馆 / 补给站 POI 存在 | ✅ 2 个 POI（补给站 2、道馆 0——本坐标 200m 内无道馆） |
| 19 | 玩家 marker 48px | ✅ CSS 48×48、iconSize [48,48]、anchor [24,24] |
| 20 | 精度圈半径 = max(acc,10)×1.5 | ✅ mult 1.5、实际半径 30m（acc=20）、acc=10→15m、acc=50→75m |
| 21 | `map.setZoom(12)` 可用 | ✅ zoom 12 / min 12 / max 18 |
| 22 | z12 瓦片渲染正常 | ✅ 12 张 / 262,144 px / badPx 0 / 4×4 块 |
| 23 | idle 帧轮播仍变化 | ✅ 20 个元素全部变化（300ms 采样） |
| 24 | 点宠进遭遇面板 | ✅ open、野生 Lv.5 82/82、捕获率 27%、4 按钮齐、攻击按钮可用 |
| 25 | 攻击流程正常 | ✅ `["attack","hit","attack","hit"]`，攻击 4 帧 |
| 26 | 投球流程正常 | ✅ 摇球 3 次、面板关闭、宠物 1→2 入库（捕获率 88%） |
| 27 | 全流程后仍无 pageError | ✅ 0 |
| 28 | 全流程后 console error 仍为 0 | ✅ 0 |

证据文件（临时，未入仓库）：`D:/tmp/live.html`、`D:/tmp/live-mobile-map.png`、`D:/tmp/live-mobile-encounter.png`、`D:/tmp/live-mobile.log`、`D:/tmp/live-mobile-report.json`；验证脚本 `D:/tmp/verify_mobile.py`。

---

## 五、未测项 / 遗留

1. **真机 GPS**：仍为浏览器 geolocation 模拟（北京固定坐标），未在真机室外移动中验证定位漂移与 200m 边界抖动。
2. **真机触屏手势**：`has_touch=True` 只保证环境支持触摸，未实测双指缩放 / 拖拽惯性 / 长按。
3. **横竖屏切换（orientationchange）**：只验证了 `resize`（390×844 → 360×700）；`orientationchange` 的 120ms 延迟重算未实测。
4. **WebAudio 音效**：headless 无音频输出，未实听。
5. **跨浏览器**：只测桌面 Chrome（Playwright 通道）；iOS Safari 动态地址栏（100dvh 行为）、微信内置浏览器、Android WebView 未测。
6. **长时间运行**：未做 30 分钟以上挂机，瓦片缓存上限与内存增长未测。
7. **道馆挑战 / 徽章闭环**：本次坐标 200m 内无道馆（gym=0），线上未覆盖（本地 `verify_poc.py` 134 项已覆盖）。
8. **本报告与 `PROGRESS.md` 这行记录**：作为独立文档提交（`docs: DEPLOY-MOBILE 完工报告`），代码本身未再改动。
