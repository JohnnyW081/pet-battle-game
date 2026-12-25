# LEADworker 任务简报 · 上线本轮版本（全国缩放 LOD + 文档对齐 + 战斗退场闭环）

工作目录：`D:/Agent/pet-battle-game`
目标：把本地最新版本（`index.html` **4,814 行 / 580,768 字节**，sha256 `7ec4d9acc9d677c0b8fca28f305be7bdd0e657c5c849e0a7d7a84e2c11e82436`）commit 并 push 到 GitHub，确认 GitHub Pages 生效并线上实测。
状态：用户已拍板上线；**只做上线，不改代码、不放宽验收标准**；遵守 `AGENTS.md` 效率约定（只读必要片段、输出落文件看摘要、阶段成果写盘、回复精简）。
背景详见 `art/NATION-ZOOM-DONE.md`、`art/DOCS-ALIGN-DONE.md`、`art/BATTLE-EXIT-DONE.md`。

## 0. 开工前核对（发现不一致立即停下回报，不要盲目提交）
- `git status --short`：应只有 7 个已改 tracked 文件（`index.html`、`DESIGN.md`、`ROADMAP.md`、`GAMEPLAY-ANALYSIS.md`、`PROGRESS.md`、`PROJECT-MAP.md`、`art/_ref/verify_poc.py`）+ 本轮新增未跟踪文件（3 份 `art/*-DONE.md`、`art/_ref/verify_lowzoom.py`、`art/_ref/verify_battle_exit.py`、`art/_ref/lowzoom-report.json`、`art/_ref/battle-exit-report.json`、`art/_ref/probe_*`、`art/_ref/verify-*.log`、`art/_ref/battle-exit.diff`）；`.bak-*` 已被 `.gitignore` 忽略、不提交
- `index.html` 指纹：`wc -c` = **580768**；`sha256sum index.html` = `7ec4d9acc9d677c0b8fca28f305be7bdd0e657c5c849e0a7d7a84e2c11e82436`；`grep -c 'backdrop-filter' index.html` = 0；含 `BATTLE_EXIT_DELAY_MS`、`quitBattle`、`battleTokenSeq`、`LOD_MAX_ZOOM`、`LOW_ZOOM_LABEL_MIN`、`lowZoomLabels`
- 敏感扫描：`grep -rn "sk-\|api_key\|password\|secret\|Bearer" art/_ref/verify_lowzoom.py art/_ref/verify_battle_exit.py art/NATION-ZOOM-DONE.md art/DOCS-ALIGN-DONE.md art/BATTLE-EXIT-DONE.md DESIGN.md ROADMAP.md GAMEPLAY-ANALYSIS.md`（只命中说明文字可放过）

## 1. commit + push
- `git add -A` → `git commit -m "feat: 全国缩放低缩放LOD + 文档对齐 + 战斗结算自动退场（verify_poc 173/173 / battle_exit 12/12 / lowzoom 38/38）"`
- `git push origin main`（直连优先；失败按 `art/DEPLOY-*.md` 临时 TCP relay 办法；同错最多 3 次，仍失败停下回报）
- 记下 commit hash

## 2. 等 Pages 生效
- 轮询最多 5 分钟（20~30s 间隔）：
  `curl.exe -s --ssl-no-revoke --noproxy "*" --compressed -o D:/tmp/live.html -w "%{http_code} %{size_download}\n" https://johnnyw081.github.io/pet-battle-game/`
- 直到 200 且 `live.html` 字节数 = **580,768**、sha256 与本地一致

## 3. 线上三级验证
1. `curl.I` / HEAD → HTTP 200，`Content-Length` = 580768（`--compressed` 取明文）或解压后一致
2. **指纹**：`live.html` sha256 = 本地 `7ec4d9ac…`；含 `BATTLE_EXIT_DELAY_MS` / `quitBattle` / `battleTokenSeq` / `LOW_ZOOM_LABEL_MIN` / `lowZoomLabels`；`backdrop-filter` = 0
3. **线上关键路径**（Playwright + 系统 Chrome `--no-proxy-server`，**移动视口 390×844 + is_mobile + has_touch**，`set_geolocation` 北京 39.9042,116.4074 + `permissions=['geolocation']`，脚本写文件落盘再跑；逐项结果写 DONE 报告，目标 15 项左右）：
   - 打开线上：无 console error / pageError 0；HUD 区域显示「北京」
   - `map.getMinZoom()/getMaxZoom()` = `[3, 18]`
   - 全国低缩放：`setView([35, 105], 5, {animate:false})` 等待瓦片加载后：`body`/地图容器有 `low-zoom` class；宠物 marker 为 0、POI marker 为 0、`#explorePill` 不可见；瓦片 canvas 有绘制内容（非空/非降级）；`__mapPoc.LOD.isLow()` 为 true
   - z6：`setView([35, 105], 6)` 后 5 城标签/高亮存在（`lowZoomLabels` 或 `.lowzoom-region-label` 可见）；z12+ 恢复（`low-zoom` 移除）
   - 回到北京 z17：刷新后宠物 ≥5 只、POI 有 marker、迷雾/圈/explorePill 恢复；再点开 1 只宠或无需完整捕捉（可选：确认遭遇面板可开）
   - **战斗退场闭环**：调 `__mapPoc.openBattle()` → `#battleModal.open` 且 `phase=IDLE`；`b.enemyHp=1`、`Math.random=()=>0.01` 后点可用招式按钮，约 1s 检查 `phase=ENDED` 且横幅含「胜利」/「EXP」；再等约 1.6s 检查 `#battleModal` 已自动关闭（`open=false`）
   - **手动退出**：再 `openBattle()`、设 `b.enemyHp=9999`/`enemy.maxHp=9999`、`Math.random=()=>0.01`，点招式后 ~150ms 点 `#btnCloseBattle`；检查面板立即关闭、`phase=ENDED`、`forfeited=true`；等 2s 后日志/HP/回合数未变
   - 全部跑完 console error 仍为 0
   - 验完在 DONE 报告里写清实测数据与未测项

## 4. 交付
- 写 `art/DEPLOY-NATION-DONE.md`：commit hash、push 结果（是否走 relay）、线上 URL、curl 指纹（状态码/字节/sha256）、线上逐项验证结果、未测项（真机等）
- `PROGRESS.md` 第 6 节记录表**追加一行**（日期 2026-12-25，上线本轮改动，commit hash + 线上字节 580,768 + sha256 前缀 + 线上验证项数），不要改历史行
- 简短回复总结；并尝试：
  `C:/Users/Johnny/AppData/Local/Programs/herdr-core/hc.exe send t4k "DEPLOY NATION DONE: 本轮已上线，commit <hash>，线上 580768B 验证 N 项通过，见 art/DEPLOY-NATION-DONE.md"`

## 硬规则
- 不改 `index.html` 与文档内容（仅允许 `PROGRESS.md` 追加记录行 + 新建 DONE 报告）；不删文件；不装依赖；脚本先写文件再执行
- 验收失败/线上不一致如实记录原始输出，不假称成功；同一问题最多试 3 次，不行停下回报（写清试了什么、卡在哪）
- 跑本地或线上验证用临时 http.server 的话，结束必须关掉自己起的进程
