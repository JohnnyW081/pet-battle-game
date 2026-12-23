# HANDOFF · ARTworker（像素美术）

职责：按 `art/pixel-art-skill.md`（v1.1.0）维护精灵/多帧/参考拆解；只动 `art/`，不改 `index.html`、不 commit/push。
产出1 锚点：`art/sprites.json` 5 只已对齐锚点 `(16,30)`（build_sprites.py 内 `align_anchor()` 整数平移，像素数/调色盘未变），`verify.py` 含锚点检查，39 项全 OK。
产出2 多帧：`art/build_frames.py` → `art/frames.json`（5×9=45 帧：idle4/attack4/hit1）+ `art/preview-frames.html`(+png)；`art/frames-verify.py` 24 项全 OK（含可复现比对）。hit 帧=全像素白化剪影。
产出3 参考：`art/ref-spd/` 拆解 Shattered Pixel Dungeon（GPL-3.0，**只观察不搬运**）：SPD-ANALYSIS.md + 5 张截图 + index.html + build_spd_preview.py；源码在 `D:/tmp/spd-src/`。
⚠️ 遗留1：`index.html:706` 内嵌 `SPRITE_DATA` 与 sprites.json **不同步**（5 只整体平移 dx/dy：metal +0/+1、wood −2/+1、water −1/+3、fire −2/+1、earth +1/+4），需 UIworker/LEADworker 重内联。
⚠️ 遗留2：frames.json 未接入代码播放（建议 fps idle4/attack7/hit12）；非整数倍显示（marker 44px、玩家 26px）仍待改。
⚠️ 遗留3：SPD 实测结论建议改规范：alpha 分档（角色 0/255、特效允许半透明）、瓦片/UI 允许纯黑描边、每类资产独立小调色板——未落规范文件。
注意：改动前先备份（`sprites.json.bak-frames` 已存）；校验跑 `python art/verify.py` + `python art/frames-verify.py`；PowerShell/GBK 输出会乱码，用 `PYTHONIOENCODING=utf-8`。
下一步优先级：1) 同步 index.html SPRITE_DATA → 2) 接入多帧动画 → 3) 按 SPD 结论修订 pixel-art-skill.md 第 1/2 节。
