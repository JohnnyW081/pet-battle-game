# VIS-DEPLOY-PENDING · 上线准备摘要（等用户明确说「上线」再执行）

> 日期：2026-12-28 ｜ 状态：**未 commit / 未 push**（等用户拍板）
> 依据：`art/VIS-BRIEF-LEAD.md` 第 4 条 ｜ 验收汇总：`art/VIS-VERIFY-DONE.md`
> 当前 HEAD `1a134eb` == `origin/main`；工作区 159 项未提交改动（经济闭环 + 视觉翻修 + 文档 + 验收产物）

## 1. 建议提交范围（两轮改动，建议拆成 2~3 个 commit）

### commit 1 — 经济闭环（上一轮已完成验收，未上线）
| 文件 | 说明 |
|---|---|
| `index.html` | 补给站移除 / 击败掉金币+药水 / 补给商店 / 自然回血 |
| `art/_ref/verify_poc.py` | 补给站断言改写（174 项） |
| `art/_ref/verify_econ_shop.py` + `art/_ref/econ-shop-report.json` | 新增 36 项验收 |
| `art/ECON-SHOP-BRIEF.md` / `art/ECON-SHOP-DONE.md` | 简报 + 完工报告 |
| `art/econ-hud-coins.png` / `art/econ-pets-potion.png` / `art/econ-shop.png` | 验收截图 |

建议信息：`feat(econ): 移除补给站，新增金币/体力药水/补给商店/自然回血（verify_poc 174 + econ 36/36）`

### commit 2 — 视觉翻修（本轮）
| 文件 | 说明 |
|---|---|
| `index.html` | 精灵重内联（`SPRITE_DATA`/`FRAMES_DATA`）+ 战斗面板显示层 + 地图显示层（+262 −100 行） |
| `art/sprites.json` / `art/frames.json` | 5 只精灵 + 45 帧重画 |
| `art/build_sprites.py` / `art/build_frames.py` | 生成脚本（四邻域描边 / 眼视平线统一 / 点缀色保护） |
| `art/verify.py` | 加严 4 项（未放宽） |
| `art/preview.html` / `art/preview.png` / `art/preview-frames.html` | 预览重生成 |
| `art/vis-5-sheet.png` / `vis-fire-sample.png` / `vis-frames-sheet.png` | 精灵验收图 |
| `art/vis-ui-*.png` + `art/vis-ui-report.json` | 战斗面板截图 + 20 项断言 |
| `art/vis-map-before-*.png` / `art/vis-map-after-*.png` | 地图改造前后对照 |
| `art/VIS-BRIEF-*.md`（4 份）/ `art/VIS-ART-DONE.md` / `art/VIS-UI-DONE.md` / `art/VIS-MAP-DONE.md` / `art/VIS-MAP-NOTES.md` / `art/VIS-VERIFY-DONE.md` | 简报与完工报告 |
| `art/_ref/run_vis_verify.py` / `vis_logic_diff.py` / `vis_inline_check.py` | 新增验收工具 |

建议信息：`feat(visual): 五行精灵重画 + 战斗面板显示层 + 地图层次/迷雾/标记（核心数值零改动）`

### commit 3 — 文档快照
| 文件 | 说明 |
|---|---|
| `PROGRESS.md` / `DESIGN.md` / `PROJECT-MAP.md` / `ROADMAP.md` / `GAMEPLAY-ANALYSIS.md` | 现状快照（行数/字节/验收数，玩法描述未改） |

建议信息：`docs: 同步现状快照（index.html 5,195 行 / 600,510 字节；验收 174+36+12+…）`

### 不建议入库（本地保留）
- `index.html.bak-*`（已在 `.gitignore`）
- `art/_ref/*.log`、`art/_ref/vis-*`、`art/_ref/_vis_baseline/`、`art/_ref/verify-*.log`（约 67 个验收日志/产物）→ 建议把 `art/_ref/*.log` 加进 `.gitignore` 或只挑最终报告入库
- 验收脚本自动重写的旧截图（`art/*.png` 中 40 个 "M" 项）：是验收刷新，可一并提交或 `git restore`（由用户决定）

## 2. 上线前必须确认（用户拍板项）

1. **主观视觉确认**：过一眼 `art/vis-5-sheet.png`（精灵）、`art/vis-ui-encounter.png`（战斗面板）、`art/vis-map-after-mobile-z17.png`（地图）。
2. **迷雾浓度**：`CONFIG.FOG_VEIL_ALPHA` 已 0.5 → 0.75（未探索更暗）。若不满意，回退一行改回 0.5 即可，验收同样通过。
3. **两轮改动是否一起上**：经济闭环 + 视觉翻修同在工作区；若想分开上，先只提交 commit 1。

## 3. 部署步骤（用户说「上线」后执行）

```bash
cd /d/Agent/pet-battle-game
git add -A            # 或按上面清单分批 add
git commit -m "..." 
git push origin main
```
- 上线后按 `art/DEPLOY-*-BRIEF.md` 模板做线上验证（curl 200 / `Content-Length` / sha256 与本地一致 / 页面关键断言）。
- **GitHub Pages 缓存**：push 后等 1~2 分钟，`curl -s https://johnnyw081.github.io/pet-battle-game/ | sha256sum` 与本地比对。

## 4. 线上待验证项（push 后逐条跑）

| # | 验证项 | 通过标准 |
|---|---|---|
| 1 | 线上 sha256 == 本地 `62a69db6…` | 完全一致 |
| 2 | 线上 `Content-Length` == 600,510 | 完全一致 |
| 3 | 线上页面含 `battle-head` / `fstage` / `ringPulse` / `ME_SPRITE` | grep 命中 |
| 4 | 线上 `backdrop-filter` 出现次数 = 0 | 0 |
| 5 | 线上内联 `SPRITE_DATA`/`FRAMES_DATA` 与 `art/*.json` 深相等 | 相等（本地已验，线上复核） |
| 6 | 线上 `verify_poc.py` 指向线上 URL 跑一遍 | 174/174 |
| 7 | 手机真机（HTTPS）：定位→遇宠→战斗/捕捉→回图鉴 | 各 1 次成功记录（P0-3 遗留） |

## 5. 风险提示

- `verify_lowzoom` 2~3 项瓦片加载超时（环境性，改造前基线同样失败），**不是本次改动引入**；上线后如仍偶发，属 OpenFreeMap 直连延迟。
- 未做真机点测；390×844 用视口截图代替。
- 精灵主观观感需用户确认。
