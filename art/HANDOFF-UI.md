# HANDOFF-UI · UIworker 交接（2026-12-22 退出）

- 职责：只改 `index.html`（UI/渲染/交互/验收脚本），不碰 `art/sprites.json`、`frames.json`、他人 BRIEF/DONE；不 commit/push；不删文件。
- 关键产出：像素多帧动画（`spriteFrameURL`/`FRAMES_DATA`，idle 4fps、attack 8fps、hit 120ms，整数倍 32/64/96 + 底边锚点 `[32,60]`）；手机 5 项修复（`100dvh`+`#map fixed`+`syncViewport`、竖屏雾铺满、`ZOOM_MIN 12`、玩家点 48px+精度圈×1.5、刷宠 `GRID_DEG 0.0011`/`SPAWN_CHANCE 0.85`/`MIN_SPAWN_COUNT 5`）。
- 现状：`verify_poc.py` **134 项通过 / 0 失败**（连跑两次），console error 0；最新备份 `index.html.bak-mobile-fix`（旧：`.bak-ui-spec`）。
- 报告：`art/UI-SPEC-DONE.md`、`art/MOBILE-FIX-DONE.md`；补丁脚本 `art/_ref/apply_ui_spec.py`、`art/_ref/apply_mobile_fix.py`（锚点命中数≠1 直接报错，可复现重打）。
- 验收流程：`python -m http.server 8099 --bind 127.0.0.1` → `python art/_ref/verify_poc.py` → 用完关服务；Playwright + 系统 Chrome，无外部依赖。
- 注意：`_fxHosts` 是 `let`（在 sprite 段之后声明），动画函数只能在运行时调用，勿在 init 前调用；`spriteDataURL(sp,blink,shiny)` 仅兼容壳（blink→idle_2）。
- 注意：`renderBattle`/`renderEncounter` 走 `setSpriteImg()`，`data-animLock='1'` 时不得覆盖 `src`；行动间隔靠 `CONFIG.ACTION_STEP_MS`（现 660）保证 attack→hit 播完。
- 注意：改刷宠网格会污染按 `CONFIG.GRID_DEG` 采样的统计类断言（P1-7 地形权重已改为固定 0.002° 地理步长），新增断言别再用网格步长。
- 注意：截图抓帧在 headless 下往返 >300ms，短窗口（120ms hit）抓不稳 —— 用「行动结束后定格 src 再拍」或临时放大 `CONFIG.HIT_HOLD_MS`。
- 注意：`.hud-top` 在 390px 下换行成两行（106px）；z12 下 POI 图标偏密未聚合；宠数实测 8~10（上沿），要严格 ≤10 调 `SPAWN_CHANCE=0.8`。
- 遗留：地址栏收起/展开仅用 `set_viewport_size` 模拟过，真机未验；玩家角色仍是 8×8 网格（规范目标 16×16）。
- 接手第一步：读 `PROGRESS.md` 末尾两行 + 上表 DONE 报告，再动 `index.html`（先备份 `index.html.bak-<任务>`）。
