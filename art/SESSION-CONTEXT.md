# 会话上下文快照 · pet-battle-game（供压缩 / 中断后接续）

> 更新：2026-12-22 ｜ 用途：opencode 会话被压缩或中断后，新会话只需读本文件 + `PROGRESS.md` 即可无损接续。

## 1. 项目 & 线上
- 项目目录：`D:\Agent\pet-battle-game`（单文件 `index.html` 主程序，当前 **3,316 行 / 237,774 字节**）
- 线上：https://johnnyw081.github.io/pet-battle-game/ ｜ 仓库：https://github.com/JohnnyW081/pet-battle-game
- 线上版本 = 最新 commit **`1ffcf34`**（`fix(mobile): 竖屏顶满/雾区竖版/缩放12-18/定位点1.5x/刷宠保底（134 项验收通过）`）+ `29a04f8 docs:`；本地与线上 **逐字节一致**（sha256 `278020cc8db49003…`）；工作区干净
- 备份（.gitignore 忽略）：`index.html.bak-map-poc` / `.bak-polish` / `.bak-ui` / `.bak-p1-catch` / `.bak-p1-moves` / `.bak-p1-rest` / `.bak-ui-spec` / `.bak-mobile-fix`

## 2. 已完成时间线
1. 初始 MVP（Leaflet+OSM）→ 6 属性 12 种 → **重新定调：初代只做五行 5 只（金木水火土），不做进化，其他精灵以后加**
2. ARTworker：5 只 32×32 精灵 `art/sprites.json`（金甲兽/木芽灵/水泡鱼/火兔/土壳龟）
3. MAPworker：高德瓦片 + canvas 像素化（256→64×64→16 色暗夜霓虹盘→4×4 像素块）、GCJ-02 纠偏、五行灵域、探索迷雾、道馆/补给站、200m 捕捉（修拖图抓怪）
4. MAPworker 降噪：灵域填充 0.08+交界细线、迷雾整幕+`destination-out` 镂空、200m CSS 脉冲、量化 5 档
5. UIworker：像素 HUD（去 blur/圆角、双层描边+切角、内嵌 Fusion Pixel 字体 OFL）、动效、补给站+15% 冷却、道馆徽章、技术债
6. LEADworker P1-1+P1-2：野生宠 Lv/HP+遭遇面板、精灵球/高级球库存、捕获率随 HP/球/加成、摇球 1~3 下、失败可再投、补给站+2 球；WebAudio 7 音效 + 静音
7. LEADworker P1-3：招式系统（5 只×3 招、2×2 招式网格、速度先手、命中、暴击 1/16×1.5、PP、灼烧/麻痹、攻防等级、回复）
8. LEADworker P1-4~7：稀有度(70/20/8/2)+闪光 1/64、个体值 IV 0~31 + 5 性格、HP 持久化（战后不回满，补给站回满全队）、时间(昼夜)+伪地形权重
9. **pixel-pet-art 技能**：`D:\Agent\skills\pixel-pet-art\SKILL.md` 主存 + opencode/pi 副本 + `art/pixel-art-skill.md`（四份 MD5 一致，版本 1.1.0）
10. ARTworker 规范落地：5 只精灵锚点对齐 `(16,30)`（`anchor:[16,30]`）、`art/frames.json` 45 帧（idle4/attack4/hit1）+ `preview-frames.html` + `frames-verify.py`
11. UIworker 规范接入：`SPRITE_DATA` 重同步、`FRAMES_DATA` 内联、整数倍显示（marker 64/面板 64/图鉴 64/卡片 32/战斗 64/玩家 32）、idle/attack/hit 多帧动画、shiny 异色帧、reduced-motion 静止 → 123 项验收
12. UIworker 手机试玩反馈修复：`100dvh`+`#map fixed` 顶满、`syncViewport` 重铺、竖屏雾区铺满、`ZOOM_MIN` 15→**12**、玩家定位点 48px+精度圈 ×1.5、刷宠 `GRID_DEG` 0.0011/`SPAWN_CHANCE` 0.85/`MIN_SPAWN_COUNT=5`（实测 8~10 只）→ **134 项验收** → 上线 `1ffcf34`

## 3. 关键文件
- `index.html` 主程序；`PROGRESS.md` 进度总览（P0~P3 待办 + 风险 + 记录表）；`AGENTS.md` 协作规则 + 上下文压缩约定
- 任务简报/报告：`art/*-BRIEF.md`、`art/*-DONE.md`（MAP-POC / MAP-POLISH / UI-POLISH / P1-CATCH / P1-MOVES / P1-REST / DEPLOY / DEPLOY-P1 / PIXEL-SPEC / UI-SPEC / DEPLOY-SPEC / MOBILE-FIX / DEPLOY-MOBILE）
- 验收：`art/_ref/verify_poc.py`（**134 项**，Playwright + 系统 Chrome `--no-proxy-server`，报告 `art/_ref/poc-report.json`）
- 精灵：`art/sprites.json`、`art/frames.json`、`art/build_sprites.py`、`art/build_frames.py`、`art/verify.py`、`art/frames-verify.py`、`art/preview.html`、`art/preview-frames.html`
- 截图：`art/ui-*.png`、`art/p1-*.png`、`art/ui-frames-*.png`、`art/mobile-fix-*.png`、`art/map-polish*.png`；字体 `art/_ref/fonts/`；`art/google建议.txt`
- **过时未改的文档**：`DESIGN.md`、`ROADMAP.md`、`GAMEPLAY-ANALYSIS.md`（P0-3 待对齐：还写着 6 属性 12 种 / OSM / 879 行 / 进化）

## 4. PI 团队（2026-12-22 清空上下文重启，模型 sensenova-6.9-flash，cwd D:/Agent/pet-battle-game）
| 角色 | 终端 | 职责 | 近况 |
|---|---|---|---|
| ARTworker | `t5b` | 精灵美术（sprites/frames/素材） | 已交付锚点+45帧，待命 |
| MAPworker | `t5c` | 大地图（瓦片/灵域/迷雾/POI） | 待命 |
| UIworker | `t5f` | 界面 / 动效 / 交互 | 已交付规范接入+手机修复，待命 |
| LEADworker | `t5d` | 编程专家 / 进度 / 上线 / 复杂玩法 | 已交付 P1 与历次上线，待命 |

派活套路：写简报 `art/XXXX-BRIEF.md` → `hc send t5d "读 D:/Agent/pet-battle-game/art/XXXX-BRIEF.md 严格按简报执行…"` → 等回报 `hc send t4k` → 亲自重跑验收/核对 → 写 DONE → 视需要上线。
注意：`hc run --name` 只收小写 ascii；首条消息单行；新实例要 `terminal.keep` + `tab.select` + `tab.rename`；启动前模型探活连测 3 次；`hc send` 遇 `started:false` 等 10~30s 重发。

## 5. 常用命令
- 本地验收：`python -m http.server 8099 --bind 127.0.0.1`（后台）→ `python art/_ref/verify_poc.py`（约 3~5 分钟，输出看 `== 结果: N 项通过 / 0 项失败 ==`）→ `Stop-Process -Id <pid> -Force`
- 线上指纹（**必须带 `--compressed`，否则大文件 25s 易截断**）：
  `curl.exe -s --ssl-no-revoke --noproxy "*" --compressed -o live.html -w "%{http_code} %{size_download}\n" https://johnnyw081.github.io/pet-battle-game/`
  再比对 `index.html` 与落盘文件字节数/sha256（当前应 237,774）
- 上线模板：按 `art/DEPLOY-MOBILE-BRIEF.md`（提交前扫密钥、不提交 `.bak-*`/`__pycache__`、commit+push、轮询 Pages、移动视口 390×844 无头验证、写 `art/DEPLOY-*-DONE.md`、PROGRESS 记录表追加）
  - 已知坑：`github.com:443` 直连/代理偶发超时 → 临时 TCP relay 到可用 IP（如 `140.82.114.3:443`，SNI 仍 github.com），用完清理

## 6. 未完成清单（详情见 `PROGRESS.md` 第 3 节）
- **P0 收尾**：P0-3 文档对齐；P0-4 手机真机实测（HTTPS 定位/走动/捕捉/对战/POI/地址栏收起动画）；P0-5 备份/冗余产物处置（先问用户）
- **P2 留存**：新手引导 / 每日任务 / 步数奖励；金币+商店+道具；404 页 + og 分享卡；数值调优；架构拆分；玩家精灵 16×16 升级
- **P3 远期**：联机 + 服务端权威防作弊；小程序/App 迁移；账号/排行/交易/AR
- **已知限制**：真机地址栏动画未验；z12 POI 偏密未抽稀；200m 内 8~10 只略高于目标 6~10 上沿；音效未人耳试听；AI 只用第 1 招；每宠 3 招（第 4 格空位）；状态槽单一；地形为哈希伪地形；高德瓦片商用授权未核实

## 7. 用户偏好 / 关键决策
- 初代只做五行 5 只；真实街道 + 像素风地图；像宝可梦（招式/捕捉手感/稀有度/养成）；**手机竖屏优先、界面顶满、可缩小看范围、定位点大、多刷宠**
- 中文直给；所有产物落 `D:\Agent`；技能双轨哈希一致；免费方案优先；先找现成开源方案
- 改代码的 PI 做完只本地验证，**不自行 commit/push**；用户说「上线」才部署
- 独立核验 PI 自报（重跑验收 / curl 指纹 / mtime / git status）后才转述
- 所有 PI 必须守 `AGENTS.md` 的上下文压缩约定
