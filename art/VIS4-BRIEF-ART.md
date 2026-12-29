# VIS4-BRIEF · ARTworker（精灵找更好的参考 / 可借鉴宝可梦但改一改）

> 日期：2026-12-29 ｜ 用户原话：**「精灵还是不合我意 你去网上找一找有没有优秀的 或者直接抄宝可梦的精灵改一改」**
> 规则：`AGENTS.md` + `PI-ROSTER.md` ARTworker；只动 `art/`，不碰 `index.html`；不 commit/push；失败熔断 3 次。
> 当前正式数据：`art/sprites.json` / `art/frames.json` 是 VIS2 版（5 只 v3 比例），用户仍不满意；**先出候选样图，用户挑中后再替换正式数据**。

## 任务：先调研 + 出候选样图（不改 `sprites.json` / `frames.json`）
1. **网上找优秀参考**（免费公开来源；写清来源与许可）：
   - 开源像素怪物/宝可梦风格素材：如 `Tuxemon`（GPLv3 的原创怪像素图）、`Shattered Pixel Dungeon`（已拆过）、OpenGameArt / itch.io 上的 CC0/CC-BY 像素怪物包、`pixel-sprite-generator` 等 GitHub 仓库。
   - 宝可梦官方素材（版权归任天堂/Game Freak，**不能直接搬运**）；用户说「抄宝可梦改一改」——意思是**借鉴宝可梦的造型语言**（大眼圆脸、属性特征夸张、轮廓辨识），不是原样复制。请遵守：不直接复制宝可梦像素图，只学其设计语言，产出原创。
   - 检索用 `web_research.py search` / `webfetch` / GitHub API（本机代理 127.0.0.1:10808），结果要写来源链接。
2. **出候选**：给火系（用户已看过火系多版仍不满）出 **2~3 个不同方向**的候选样图 `art/vis4-fire-cand-1.png`、`-2.png`、`-3.png`（每张：32px / 64px / 128px 最近邻，旧版 vs 新版对比），方向示例：
   - A：宝可梦式「大眼圆身 + 头顶火焰冠」更夸张的萌系；
   - B：参考开源像素怪物（如 Tuxemon / OpenGameArt 风格）的「有角/有尾的亚古兽式」小怪兽；
   - C：保留现有 v3 轮廓但加细节（高光/阴影两档、更干净的轮廓线）。
   - 硬指标仍是：32×32、透明底、四邻域 1px 深色有色描边、5 色契约（1 描边 / 2 主色 / 3 亮部 / 4 眼白 / 5 点缀）、视平线统一、脚底 y=30、锚点 (16,30)。
3. 写 `art/VIS4-RESEARCH.md`：来源清单（URL + 许可）、每张候选的设计思路（≤10 行）、推荐哪个及原因。
4. 完工 `hc send t4k`（写 `art/VIS4-ART-CANDIDATES.md`）。

## 用户拍板后（第二段，等通知再做）
- 按选中的方向画完 5 只（金木水火土）+ 45 帧 + `vis4-5-sheet.png`，跑 `verify.py` / `frames-verify.py` / `species-db-verify.py`，替换 `art/sprites.json` / `art/frames.json`；内联由 UIworker 做。

## 禁止
- 不直接复制宝可梦/有版权素材的像素图入库（只能借鉴设计语言、产出原创）。
- 不动 `index.html`，不 commit/push，不放宽验收。
