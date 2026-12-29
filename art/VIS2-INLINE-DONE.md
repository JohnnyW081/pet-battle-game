# VIS2-INLINE DONE · UIworker（新版精灵/帧内联进 index.html）

> 依据 `hc` 派单：ARTworker 的 VIS2 新精灵已通过，把 `art/sprites.json` / `art/frames.json`（02:22 更新）重新内联进 `index.html` 的 `SPRITE_DATA` / `FRAMES_DATA`。
> **不 commit / 不 push**（按派单要求；当前 `index.html` 与 HEAD `6aba8cd` 的差异 = 仅精灵/帧数据，待用户决定是否随下一批一起上线）。
> 备份：`index.html.bak-vis2-inline`（内联前，605,265 字节）。

## 一、改了什么

| 项 | 内容 |
|---|---|
| 脚本 | 复用 `art/_ref/inline_sprites_visui.py`（VIS 阶段写的，结构未变直接可用） |
| `SPRITE_DATA` | 从旧版（02:10 内联）→ 新版 `art/sprites.json`（02:22），单行 6,348 字符 |
| `FRAMES_DATA` | 从旧版（02:10 内联）→ 新版 `art/frames.json`（02:22），单行 50,764 字符 |
| 其它字节 | **零改动**：`diff index.html.bak-vis2-inline index.html` 只有这 2 行变化（4 行 diff 记录），其余 605,265 字节逐字节相同 |

## 二、结构一致性核对（渲染器无需改动）

| 检查项 | 结果 |
|---|---|
| 精灵 id 集合 | `['metal','wood','water','fire','earth']` 新旧一致 |
| 精灵 `anchor` | 5 只全部 `[16,30]` 新旧一致 |
| 精灵 `palette` 键 | 5 只全部 `['1','2','3','4','5']` 新旧一致（渲染器 `palette[k]` 取色不受影响） |
| 帧键集合 | `['metal','wood','water','fire','earth']` 新旧一致 |
| 帧 `anchor` | 与精灵一致，新旧一致 |
| `PET_DISPLAY` | `CONFIG.SPRITE_DISPLAY` 未变 |
| `PET_ANCHOR` | `[PET_DISPLAY/2, PET_DISPLAY*30/32]` = `[32,60]` 未变（marker `iconAnchor: PET_ANCHOR` 同步，未动） |
| 玩家定位点 | `iconSize [48,48] / iconAnchor [24,24]` 未动 |
| 结论 | **只有像素数据换了，渲染器、锚点、取色方式全部无需改动** |

## 三、回归验收（全部实跑，日志在 `art/_ref/verify-vis2-inline-*.log`）

启动：`python -m http.server 8099 --bind 127.0.0.1`（跑完已关服务）

| 验收脚本 | 结果 | 日志 |
|---|---|---|
| `art/_ref/verify_poc.py` | **174 PASS / 0 FAIL** | `verify-vis2-inline-poc.log` |
| `art/_ref/vis_ui_shots.py`（390×844，20 条断言） | **20 PASS / 0 FAIL** | `verify-vis2-inline-shots.log` |
| `art/_ref/verify_econ_shop.py` | **36 PASS / 0 FAIL** | `verify-vis2-inline-econ.log` |
| `art/_ref/verify_battle_exit.py` | **12 PASS / 0 FAIL** | `verify-vis2-inline-battleexit.log` |
| `art/_ref/verify_lowzoom.py`（可选，本次网络已恢复） | **38 PASS / 0 FAIL** | `verify-vis2-inline-lowzoom.log` |

截图（`vis_ui_shots.py` 用新精灵重新生成）：`art/vis-ui-encounter.png` / `vis-ui-hit.png` / `vis-ui-ball.png` / `vis-ui-battle.png` / `vis-ui-lowhp.png` / `vis-ui-win.png`
- 精灵显示尺寸仍整数倍 64（对战/我的宠物/图鉴）、marker 32px
- 遭遇面板：野生 HP / 捕获率 / 攻击副标题「火 · 威力 40」/ 3 格计数
- 对战面板：招式四要素齐、残血红边 + `hpPulse` 脉冲、胜利横幅 `bannerIn` 0.3s
- 摇球 `ballShake` 0.48s + 计数；console error 0 / pageError 0

> 备注：`verify_lowzoom.py` 在 12-28 那轮因 `tiles.openfreemap.org` 变慢出现 5 条 `loadMs=-1` 超时（改造前基线同样失败，环境性）。本次复跑网络已恢复，**38/38 全过**。

## 四、当前状态（未 commit / 未 push）

- `git status --short index.html` = **M**（已修改，未暂存）
- 与 HEAD `6aba8cd` 的差异 = **仅 `SPRITE_DATA` / `FRAMES_DATA` 两行**（新精灵像素数据）
- 其它产物（`art/vis-ui-*.png`、`art/_ref/verify-vis2-inline-*.log`、`art/VIS2-INLINE-DONE.md`）为本轮新增，同样未提交
- 备份 `index.html.bak-vis2-inline` 保留（`.gitignore` 覆盖 `index.html.bak-*`，不会被误提交）