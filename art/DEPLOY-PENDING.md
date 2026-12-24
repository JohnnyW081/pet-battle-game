# DEPLOY-PENDING · 合肥试点待上线状态

> 检查时间：2026-12-24 ｜ 执行：LEAD 只读体检
> 本轮**未改 `index.html`、未 commit、未 push、未删任何文件**
> 依据：`AGENTS.md` / `PI-ROSTER.md`(LEADworker) / `PROGRESS.md` / `art/STYLE-BRIEF.md` / `art/HEFEI-PILOT-BRIEF.md`

---

## 1. Git 网络与 push 可用性（实测）

| 项 | 实测结果 |
|---|---|
| 本地 HEAD | `e41e9a3` docs: 补齐 PROJECT-MAP/PI-ROSTER/HANDOFF，PROGRESS 对齐现状 |
| `origin/main` | `a3953b2` docs: DEPLOY-VEC 完工报告 |
| 相对关系 | **ahead 1 / behind 0**（`rev-list --count` 实测 1 / 0），与任务描述一致 |
| `git fetch origin` 直连 | ❌ 失败：`fatal: unable to access ... Recv failure: Connection was reset`（60s 超时，schannel 老问题） |
| `git fetch origin` 走代理 `HTTPS_PROXY=http://127.0.0.1:10808` | ✅ **成功**（静默返回，无新对象；`origin/main` 仍是 `a3953b2`，远端无新提交） |

**结论：网络已恢复，但必须走 10808 代理。`e41e9a3` 可以直接 push。**
`e41e9a3` 是纯文档提交（PROGRESS / PROJECT-MAP / PI-ROSTER / HANDOFF），不含 `index.html`，push 后 Pages 线上内容不变（仍为 263,232 B 版本）。

---

## 2. 合肥试点当前状态（全部未提交）

### 工作区规模
- `git status`：**29 个 modified + 9 个 untracked 条目（展开 80 个文件，共 2,532,671 B）**
- `index.html`：**263,232 B → 300,390 B（+37,158 B，占简报 ≤60KB 预算的 62%）**
- 备份 `index.html.bak-hefei-style` 已存在（改动前备份规则已遵守）

### `index.html` 改动范围（4 处，全部 gated，共 +539 行）
| 位置 | 内容 |
|---|---|
| `CONFIG.STYLE_PILOT`（约 580 行） | `{ city:'hefei', name:'合肥', renderer:'snes' }`，注释写明 `renderer:''` 即可一键回退 |
| `createTile`（约 1280~1310 行） | 命中试点时 `renderSnesTile`，否则 `renderVecTile` 原路径；缓存 key 加 `snes:`/`vec:` 前缀防串味；降级底 `paintSnesDegraded` |
| 灵域黑缝（约 2544 行） | 试点用深褐 `#3a2a18`，其它城市仍纯黑 `#000000` |
| `__test` 导出（约 4258 行） | 暴露 `SNES` / `SNES_PAL` / `renderSnesTile` 等给验收脚本 |
| 主体（1321~1843 行，+523 行） | 图集 base64 内嵌 + SNES 渲染器（地表映射 / 水面 2 帧 / 道路 / 伪崖壁 / props 确定性摆放 ≤80 / 暖色降级底） |

### 验收证据（已有实测，非转述）
| 验收 | 结果 | 来源 |
|---|---|---|
| `art/_ref/verify_poc.py`（北京定位） | **175 / 175 通过，0 失败**，console 仅 2 条 `willReadFrequently` 警告 | `art/_ref/poc-report.json`（checks 175，无 False）；`art/style-proposal/_selftest/verify175.log` |
| `art/_ref/verify_hefei_style.py`（合肥 31.8206,117.2272 / 390×844） | **16 / 16 通过，0 失败** | `art/_ref/hefei-style-report.json`（failures `[]`）；`_selftest/hefei-verify.log` |
| 关键断言 | 合肥瓦片全走 SNES、暖色盘 ≥40 色、盘外色 0、z12 props=0、z14 props≤80、z16 有 props、**北京仍旧 16 色矢量盘 / 越界 0**、console error 0、pageError 0 | 同上 |
| 性能（合肥 z14 单瓦片纯绘制） | 中位 **114.5ms**（80.2 / 85.8 / 109.9 / 114.5 / 116 / 116.8 / 158），**达标 ≤130ms** | `hefei-style-report.json.perf` |
| 图集自检 | 14 / 14 OK（20 tile + 9 prop，KEY 无缺） | `art/HANDOFF-ART.md` 合肥试点节 |

### 缺件（交付前必须补，属 LEAD 收尾）
1. ❌ `art/HEFEI-PILOT-DONE.md` **不存在**（简报 §3.5 要求的完工报告：改了什么/行号/验收/性能/已知问题）
2. ❌ `PROGRESS.md` 第 6 节记录表**没有合肥试点行**
3. ❌ `PROGRESS.md` 顶部快照仍是旧值（写着「3,798 行 / HEAD a3953b2 / 工作区干净」），实测已是 300,390 B / HEAD `e41e9a3` / 工作区脏

---

## 3. 被验收改动的 26 张截图如何处理（本次重点）

### 事实：不是风格回归
对 4 张代表图做逐像素比对（HEAD 版 vs 现工作区）：

| 图 | 尺寸 | 差异像素（阈值 8） |
|---|---|---|
| `art/ui-desktop.png` | 1280×800 | 0.85% |
| `art/ui-frames-map.png` | 430×900 | 1.15% |
| `art/mobile-fix-map.png` | 390×844 | 0.60% |
| `art/p1-encounter.png` | 430×900 | 0.49% |

差异面积极小 + `verify_hefei_style.py` 的「北京仍是旧 16 色矢量盘 / 越界 0 / 12 张 tile 中 snes=0」PASS → **北京（非试点城市）渲染路径没被改坏**，26 张图变化来自动态元素（随机刷宠、idle 动画帧、POI 抖动、渲染时序），属**验收截图非确定性**。

### 处理建议
| 方案 | 做法 | 评价 |
|---|---|---|
| **A（推荐）** | `git restore art/*.png`（恢复 HEAD 版本），只提交代码 + 证据 json + 新增 art 文件 | commit 干净可审；缺点是下次跑 `verify_poc.py` 会再脏一次（已知副作用） |
| B | 接受新基线，单独一个 commit：`chore: 刷新 verify_poc 截图基线（暖色试点接入后）` | 承认截图本来就是可再生资产；缺点是 26 张二进制进 commit，审不动 |
| C | 把 26 张图 `.gitignore` 掉 / 改成产物不入库 | 根治漂移，但要动仓库约定 + 需删已有 tracked 文件（**需用户拍板，不能擅自删**） |
| ❌ | 把 26 张图和 `index.html` 混进同一个 commit | 真实改动被淹没，不可审 |

**硬规则**：无论选哪个，都**不许为了让验收变绿去放宽 `verify_poc.py`**。

---

## 4. 提交范围（LEAD 收尾清单）

### commit 1 · 已就绪，可直接 push
```
e41e9a3 docs: 补齐 PROJECT-MAP/PI-ROSTER/HANDOFF，PROGRESS 对齐现状
```
纯文档，不影响 Pages 线上内容。

### commit 2 · 合肥试点（建议一个 commit 装完，避免两次 Pages 部署）
**必提**
- `index.html`

**建议提（产物 + 证据 + 文档）**
- `art/HEFEI-PILOT-BRIEF.md`、`art/STYLE-BRIEF.md`
- `art/HEFEI-PILOT-DONE.md`（**待写**）
- `art/style-proposal/` 下的交付集：`tileset.png/.json`、`props.png/.json`、`gen_tileset.py`、`tileset-verify.py`、`_embed_tileset.py`、`STYLE-PROPOSAL.md`、`MAP-FEASIBILITY.md`、`MAP-CODE-MAP.md`、`hefei-mobile.png`、`hefei-z14.png`、`hefei-z17.png`
- `art/_ref/verify_hefei_style.py`、`art/_ref/hefei-style-report.json`
- `art/_ref/poc-report.json`（175/175 证据，会随每次验收刷新，属可接受漂移）
- `art/HANDOFF-ART.md`（+25 行，合肥试点交付说明）
- `PROGRESS.md`（补记录表行 + 刷新顶部快照）

**可选**
- `art/ref-style/ref-snes-topdown.jpg`（232KB，用户参考图，留证用；嫌大可只写来源说明）
- `art/REFERENCE-GAMES-BRIEF.md` / `-ASSESS.md` / `art/REFERENCE-ART-NOTES.md`（调研产物）
- `art/style-proposal/proposal.png`、`proposal-v2.png`（Phase 0 样张，保留 1~2 张即可）

**不建议提（临时/中间产物，需加 `.gitignore` 或留本地；不删文件）**
- `art/style-proposal/_selftest/`（10 个文件：日志 + 中间 png + 探针脚本）
- `art/style-proposal/_apply.log`、`_embed_report.txt`、`_embed_out.js`、`_snes_section.js`、`_apply_hefei.py`、`_probe_tile.py`、`_probe_render.py`、`_probe_render.json`

---

## 5. 上线步骤（把合肥试点交给用户前）

1. **LEAD 独立重跑验收**（不信子代理自报）：起 `python -m http.server 8099 --bind 127.0.0.1` → `python art/_ref/verify_poc.py`（175）+ `python art/_ref/verify_hefei_style.py`（16）→ 只取结果行，用完关服务
2. **看截图**：`art/style-proposal/hefei-mobile.png` / `hefei-z14.png` / `hefei-z17.png`（暖色盘/崖壁/props 是否真像参考图）
3. **补文档**：写 `art/HEFEI-PILOT-DONE.md`；`PROGRESS.md` 加记录表行 + 刷新顶部快照（行数/字节/sha256/HEAD）
4. **处理 26 张图**：按 §3 选定方案（推荐 A：`git restore art/*.png`）
5. **commit**（一条 feat，见 §4 commit 2）
6. **push**：`HTTPS_PROXY=http://127.0.0.1:10808 git push origin main`（直连会 Reset；两次 commit 一起推）
7. **Pages 生效轮询 + 线上验证**：`curl -I` 200 → `Content-Length` 与本地一致 → sha256 比对 → 线上**移动视口**无头验证（复用 `art/DEPLOY-VEC-DONE.md` 的方法，北京旧风 + 合肥新风各跑一遍）
8. **回报**：`hc send t4k "HEFEI PILOT DEPLOY 完成: 175/175 + hefei 16/16，线上 sha256 一致"`
9. 把 3 张截图 + 一行结论给用户看；**是否推广到其余 4 城 + 换 HUD/精灵（Phase 1）等用户拍板**

---

## 6. 待用户拍板 / 未决

- [ ] 26 张验收截图处置：A 恢复 / B 单独基线 commit / C 加 ignore（C 需删 tracked 文件，必须用户同意）
- [ ] 是否提交 232KB 参考图 `art/ref-style/ref-snes-topdown.jpg`
- [ ] `_selftest/` 等中间产物是否加 `.gitignore`（本轮不动 `.gitignore`）
- [ ] 合肥试点只做「垂直切片」，是否需要先给用户看截图再决定上线（简报 §四.4 的流程）
