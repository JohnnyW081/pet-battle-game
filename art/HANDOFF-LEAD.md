# LEADworker 交接（上下文压缩于 2026-12-23）

职责：pet-battle-game 的「上线/验收/报告」角色——本地验收 → commit+push → Pages 线上三级验证 → 写 `art/<任务>-DONE.md` → `PROGRESS.md` 记录表追加一行 → `hc send t4k` 回报。
铁律：不改 `index.html`（除非任务明确要改，改前 `cp index.html index.html.bak-<名字>`）、不删文件、不放宽验收标准、未实测项必须写进 DONE 报告。
线上当前版本：commit **`acb7ea7`**（代码）+ **`a3953b2`**（docs），远端 main 已 push；线上 = 本地，`index.html` **263,232 B / 3,798 行**，sha256 **`fa96b57fde0aac8615638ce8f798c92f11f10bedb79169c008df011c6beb74b8`**，`backdrop-filter`=0。
本地验收基线：`art/_ref/verify_poc.py` **175 项通过 / 0 失败**（起 `python -m http.server 8099 --bind 127.0.0.1`，用完关）；`art/species-db-verify.py` **14/14**。
线上验收脚本模板：`D:/tmp/verify_vec.py`（Playwright + 系统 Chrome `--no-proxy-server`，390×844 + `is_mobile`+`has_touch`，geolocation 北京）→ 21 项全绿；关键钩子都在 `window.__mapPoc`。
push 必读：本机直连 GitHub **基本必挂**（`schannel: failed to receive handshake`）。办法见 `art/DEPLOY-DONE.md` 的 TCP relay；已升级为 **relay v2**（`D:/tmp/push_relay.py`，监听 127.0.0.1:18888，每次 CONNECT 自动从 7 个候选 IP 挑可连通的），`git -c http.proxy=http://127.0.0.1:18888 push`，成功率高。用完 `taskkill /PID <pid> /F` 并删脚本。
`git push` 前一律 `git -c core.autocrlf=false`，避免 CRLF 噪声；`.bak-*` 与 `__pycache__/` 已在 `.gitignore`，提交前确认未被 staged。
效率约定：只 grep 行号+定向 read；大输出重定向到 `D:/tmp/*.log` 只看 PASS/FAIL 汇总；**禁止 `grep FRAMES_DATA`/`SPRITE_DATA` 整行**（那是超长单行，会灌爆上下文）。
已知坑：新浏览器会话 `state.pets` 为空 → 攻击按钮「无出战宠」禁用，验证前先 `P.state.pets=[P.newPet('fire',5)]`；测试里打桩 `Math.random` 会让 uid 变成 `PET-00x-000000`（测试副作用，非 bug）。
未测项长期存在：真机 GPS/触屏、iOS Safari·微信内置、OpenFreeMap 长期限流、WebAudio 实听、30 分钟挂机、非白名单城市线上验证。
产物只落 `D:\Agent\`；临时脚本/截图放 `D:/tmp`（不入仓）。
交接给下一个 LEAD 任务时：读 `AGENTS.md` + `art/<任务>-BRIEF.md` + `PROGRESS.md` 尾部即可，不要翻旧会话。
