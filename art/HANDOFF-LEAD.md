# LEADworker 交接（上下文压缩于 2026-12-26）

职责：pet-battle-game 的「实现/上线/验收/报告」角色——本地实现或验收 → commit+push（仅任务明确要求时）→ Pages 线上三级验证 → 写 `art/<任务>-DONE.md` → `PROGRESS.md` 记录表追加一行 → `hc send t4k` 回报。
铁律：不改范围外文件；改 `index.html` 前 `cp index.html index.html.bak-<名字>`；不删文件；不放宽验收标准；未实测项必须写进 DONE 报告；脚本先写文件再执行。

## 线上 vs 本地（截至 2026-12-26）

| 项 | 状态 |
|---|---|
| 线上/HEAD (`1a134eb`) | commit **`311102a`**（代码：全国缩放 LOD + 文档对齐 + 战斗退场闭环）+ `36f713d`/`1a134eb`（docs），origin/main 已同步；线上 = 本地 `index.html` **4,814 行 / 580,768 B**，sha256 `7ec4d9acc9d677c0b8fca28f305be7bdd0e657c5c849e0a7d7a84e2c11e82436`，`backdrop-filter`=0；线上 `verify_deploy_nation.py` 21/21 |
| 本地未提交（等用户拍板上线） | **经济闭环**：`index.html` **5,033 行 / 588,288 B**，sha256 `fdf8ca7f0be1e031c6ca81d7e93a84c08cbb893f583e84f5857503b31f107560`；备份 `index.html.bak-econ-shop`（580,768 B）。改动 7 个 tracked（`DESIGN.md`、`GAMEPLAY-ANALYSIS.md`、`PROGRESS.md`、`PROJECT-MAP.md`、`ROADMAP.md`、`art/_ref/verify_poc.py`、`index.html`）+ 新增未跟踪（`art/ECON-SHOP-BRIEF.md`、`art/ECON-SHOP-DONE.md`、`art/_ref/verify_econ_shop.py`、`art/_ref/econ-shop-report.json`、`art/_ref/verify-econ-*.log`、`art/_ref/verify_poc.py.bak-econ`、`art/econ-shop.png`、`art/econ-hud-coins.png`、`art/econ-pets-potion.png`、`art/p1-shop-balls.png`）。详见 `art/ECON-SHOP-BRIEF.md` / `art/ECON-SHOP-DONE.md` |

## 经济闭环要点（本地 `index.html`，`CONFIG` 单点）
- 补给站全移除（POI 只剩道馆，删 `STOP_*`/补给 popup/冷却/`catchBonus`/`#bonusPill`）；旧档 `stops`/`catchBonus` 忽略。
- 野生战胜利（仅战斗取胜；捕捉不掉）：金币 `round((8 + 等级×2) × 稀有度倍率)`，倍率 common 1 / rare 1.5 / epic 2 / legend 3；体力药水 35% 掉，保底 `POTION_PITY 3`（连续 3 场未掉第 4 场必掉，`state.potionPity`）。
- 道馆战胜利：金币 `30 + 等级×2`，不掉药水、不影响 `potionPity`。
- 体力药水：新档 2 瓶（老档缺补 1）、普通球 5 / 高级球 1；「我的宠物」每行「药水」按钮，回 `ceil(maxHp×50%)`，HP=0 可救回，满血/0 瓶/战斗中/遭遇结算中拒绝。
- 商店：顶栏「商店」`#btnShop` → `#shopModal`，药水 20 / 普通球 15 / 高级球 45；金币不足禁用；HUD 金币显示；390×844 6 个顶栏按钮不溢出。
- 自然回血：全队未满血时，累计走 100m 或每 90s → 全队 +1 HP（封顶）；HP=0 仍不能出战/开战/道馆/出手，可换别的宠。
- 新档迁移：缺 `potions` 补 1、缺 `coins` 补 0、缺 `potionPity` 补 0；已有球保留。

## 验收基线（本地起 `python -m http.server 8099 --bind 127.0.0.1`，跑完关掉自己起的进程）
- `art/_ref/verify_econ_shop.py` **36/36**（新）；`art/_ref/verify_poc.py` **174/174**（已按新经济改写，console error 0 / pageError 0）
- `verify_battle_exit.py` 12/12；`verify_lowzoom.py` 38/38；`verify_hefei_style.py` 15/15；`verify_allstyle.py` 14/14；`art/species-db-verify.py` 14/14；`art/verify.py`、`art/frames-verify.py` 全 exit 0
- 验收脚本会覆盖 tracked 截图与 `art/_ref/*-report.json` → 跑完 `git checkout -- <被改的 tracked art 文件>` 还原（保留本轮新文件）
- 行数/字节以 python `splitlines()`/`len(bytes)` 为准（LF，无 CRLF）；PowerShell `Get-Content` 计数会偏差

## push 经验
- 本机 git 全局 `http.proxy=http://127.0.0.1:10808`，v2rayN 未运行时 10808 无监听 → `git push/fetch` 直接失败。
- 顺序：① `git -c core.autocrlf=false -c http.proxy= push origin main` 直连（311102a 曾直连成功）；② 失败用临时 TCP relay（见 `art/DEPLOY-NATION-DONE.md` 与 `art/DEPLOY-DONE.md`，上游如 `20.27.177.113` / `20.205.243.166`），`git -c core.autocrlf=false -c http.proxy=http://127.0.0.1:18888 push`；③ 成功后 `taskkill` 掉 relay 进程、删临时脚本。同错最多 3 次。
- `.bak-*` 与 `__pycache__/` 已在 `.gitignore`，提交前确认未被 staged。
- 线上核对：`curl.exe -s --ssl-no-revoke --noproxy "*" --compressed -o D:/tmp/live.html -w "%{http_code} %{size_download}\n" https://johnnyw081.github.io/pet-battle-game/`，再比字节数与 sha256。

## 已知未修问题（范围外，待用户拍板）
1. **捕获率口径不一致**：`curCatchChance()`（面板显示）含稀有度 `catchMult`，但 `throwBall()` 调 `catchChanceFor` 未传 rarity → 稀有宠实际成功率高于面板；建议下轮单修。
2. **POI 变稀疏**：补给站移除后 `GYM_GRID_DEG 0.02 × GYM_CHANCE 0.45`，z17 单屏有时 0 个道馆；觉得空可调密度。

## 未测项（长期）
真机 GPS/触屏、iOS Safari / 微信内置、OpenFreeMap 长期限流、WebAudio 实听、30 分钟挂机、非白名单城市线上验证；经济闭环尚未上线验证。

## 效率约定 / 已知坑
- 只 grep 行号 + 定向 read；大输出重定向 `D:/tmp/*.log` 只看 PASS/FAIL 汇总；**禁止 grep `FRAMES_DATA`/`SPRITE_DATA` 整行**（超长单行灌爆上下文）。
- 新浏览器会话 `state.pets` 为空 → 攻击按钮禁用，验证前先 `P.state.pets=[P.newPet('fire',5)]`；打桩 `Math.random` 会让 uid 变 `PET-00x-000000`（测试副作用，非 bug）。
- 产物只落 `D:\Agent\`；临时脚本/截图/日志放 `D:/tmp`（不入仓）。
- 接手新任务：读 `AGENTS.md` + `art/<任务>-BRIEF.md` + `PROGRESS.md` 尾部即可，不要翻旧会话。
