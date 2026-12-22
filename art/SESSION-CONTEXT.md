# 会话上下文快照 · pet-battle-game（供压缩 / 中断后接续）

> 更新：2026-12-22 ｜ 用途：opencode 会话被压缩或中断后，新会话只需读本文件 + `PROGRESS.md` 即可无损接续。

## 1. 项目 & 线上
- 项目目录：`D:\Agent\pet-battle-game`（单文件 `index.html` 主程序，当前 **3175 行 / 179,514 字节**）
- 线上：https://johnnyw081.github.io/pet-battle-game/ ｜ 仓库：https://github.com/JohnnyW081/pet-battle-game
- 线上版本 = 最新 commit **`ac21a67`**（`feat(p1): 捕捉流程改版+音效+招式系统+稀有度闪光+个体值性格+HP持久化+时间地形权重（117 项验收通过）`），与本地一致
- 工作区未提交小尾巴：`M PROGRESS.md`、`?? art/DEPLOY-P1-DONE.md`（下次提交捎上）
- 备份（.gitignore 忽略）：`index.html.bak-map-poc` / `.bak-polish` / `.bak-ui` / `.bak-p1-catch` / `.bak-p1-moves` / `.bak-p1-rest`

## 2. 已完成时间线
1. 初始 MVP（Leaflet+OSM）→ 6 属性 12 种 → **重新定调：初代只做五行 5 只（金木水火土），不做进化，其他精灵以后加**
2. ARTworker：5 只 32×32 精灵 `art/sprites.json`（金甲兽/木芽灵/水泡鱼/火兔/土壳龟）
3. MAPworker：高德瓦片 + canvas 像素化（256→64×64→16 色暗夜霓虹盘→4×4 像素块）、GCJ-02 纠偏、五行灵域、探索迷雾、道馆/补给站、200m 捕捉范围（修掉拖图抓怪）
4. MAPworker 降噪（google建议 第1-2节）：灵域填充 0.08+交界细线、迷雾整幕+destination-out 镂空、200m CSS 脉冲、量化 5 档
5. UIworker：像素 HUD（去 blur/圆角、双层描边+切角、内嵌 Fusion Pixel 字体 OFL）、待机/眨眼/受击/飘字/胜利动效、补给站+15% 冷却、道馆挑战徽章、技术债（去 willReadFrequently、瓦片缓存 canvas、定位节流、phase 状态机等）
6. LEADworker P1-1+P1-2：野生宠 Lv/HP + 遭遇面板、精灵球/高级球库存、捕获率随 HP/球/加成、摇球 1~3 下、失败可再投、补给站+2 球；WebAudio 7 音效 + 静音开关
7. LEADworker P1-3：招式系统（5 只×3 招、2×2 招式网格、速度先手、命中、暴击 1/16×1.5、PP、灼烧/麻痹、攻防等级、回复）
8. LEADworker P1-4~7：稀有度(70/20/8/2)+闪光 1/64、个体值 IV 0~31 + 5 性格、HP 持久化（战后不回满，补给站回满全队）、时间(昼夜)+伪地形权重
9. 验收脚本 `art/_ref/verify_poc.py` **117 项全过**；已上线两次（`aff210a` UI 抛光，`ac21a67` P1 全量）

## 3. 关键文件
- `index.html` 主程序；`PROGRESS.md` 进度总览（P0~P3 待办 + 风险 + 记录表）；`AGENTS.md` 协作规则 + 上下文压缩约定
- 任务简报/报告：`art/*-BRIEF.md`、`art/*-DONE.md`（`MAP-POC-DONE` / `MAP-POLISH-DONE` / `UI-POLISH-DONE` / `P1-CATCH-DONE` / `P1-MOVES-DONE` / `P1-REST-DONE` / `DEPLOY-DONE` / `DEPLOY-P1-DONE`）
- 验收：`art/_ref/verify_poc.py`（Playwright + 系统 Chrome `--no-proxy-server`，报告 `art/_ref/poc-report.json`）
- 截图：`art/ui-*.png`、`art/map-polish*.png`、`art/p1-*.png`；权重采样 `art/p1-rest-weights.json`；字体 `art/_ref/fonts/`；用户给的 AI 建议 `art/google建议.txt`
- **过时未改的文档**：`DESIGN.md`、`ROADMAP.md`、`GAMEPLAY-ANALYSIS.md`（P0-3 待对齐：还写着 6 属性 12 种 / OSM / 879 行 / 进化）

## 4. PI 团队（2026-12-22 全部清空上下文重启，模型 sensenova-6.9-flash，cwd D:/Agent/pet-battle-game，均待命）
| 角色 | 终端 | 职责 |
|---|---|---|
| ARTworker | `t5b` | 精灵美术（`art/sprites.json` 等素材） |
| MAPworker | `t5c` | 大地图（瓦片/灵域/迷雾/POI） |
| UIworker | `t5f` | 界面 / 动效 / 交互 |
| LEADworker | `t5d` | 编程专家 / 进度 / 上线 / 复杂玩法 |

派活套路：写简报 `art/XXXX-BRIEF.md` → `hc send t5d "读 D:/Agent/pet-battle-game/art/XXXX-BRIEF.md 严格按简报执行…"` → 等它回报 `hc send t4k` → 自己独立重跑验收/核对 → 写 DONE → 视需要上线。
注意：`hc run --name` 只能小写 ascii；首条消息单行；新实例要 `herdr-app do terminal.keep` + `tab.select` + `tab.rename`；改 cwd 才重启时用 `--fork`。

## 5. 常用命令
- 本地验收：`python -m http.server 8099 --bind 127.0.0.1`（后台）→ `python art/_ref/verify_poc.py` → `Stop-Process -Id <pid> -Force`
- 线上指纹：`curl.exe -s --ssl-no-revoke --noproxy "*" -o live.html -w "%{http_code} %{size_download}" https://johnnyw081.github.io/pet-battle-game/`（应 200 / 179514；`backdrop-filter` 计数 0）
- 上线：按 `art/DEPLOY-P1-BRIEF.md` 模板（提交前扫密钥、`git add` 不含 `.bak-*`、push、轮询 Pages、无头浏览器 15~20 项线上验证、写 `art/DEPLOY-*-DONE.md`、PROGRESS 记录表追加）
  - 已知坑：`github.com:443` 直连/代理可能超时 → 临时 TCP relay 固定转发到可用 IP（上次成功用过 `140.82.114.3:443`，SNI 仍 github.com），用完杀进程删临时文件
- 模型探活：`python C:\Users\Johnny\.config\opencode\skills\pi-setup\scripts\probe_pi_models.py sensenova amd agnes`（启动前连测 3 次）；`amd/DeepSeek-V4.1-Flash` 近日常 429

## 6. 未完成清单（详情见 `PROGRESS.md` 第 3 节）
- **P0 收尾**：P0-3 文档对齐；P0-4 手机真机实测（HTTPS 定位/走动/捕捉/对战/POI）；P0-5 备份/冗余产物处置（先问用户）
- **P2 留存**：新手引导 / 每日任务 / 步数奖励；金币+商店+道具；404 页 + og 分享卡；数值调优；架构拆分；精灵多帧
- **P3 远期**：联机 + 服务端权威防作弊；小程序/App 迁移；账号/排行/交易/AR
- **已知限制**：真机触控/帧率/耗电未测；音效未人耳试听；AI 出招只用第 1 招；每宠 3 招（第 4 格空位）；状态槽单一无回合计数；地形是哈希伪地形；高德瓦片商用授权未核实；`art/_ref/` 与三代截图冗余待清

## 7. 用户偏好 / 关键决策
- 初代只做五行 5 只；要真实街道 + 像素风地图；像宝可梦（招式/捕捉手感/稀有度/养成）
- 中文直给；所有产物落 `D:\Agent`；技能双轨哈希一致；免费方案优先；工具先找现成开源（GitHub）
- 改代码的 PI 做完**本地验证即可，不自行 commit/push**；用户说「上线」才走部署
- 独立核验 PI 自报（重跑验收脚本、curl 线上指纹、查 mtime/git status）后才能转述
- 所有 PI 必须守 `AGENTS.md` 的上下文压缩约定
