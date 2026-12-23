# MAPworker 交接（大地图方向）

- 职责：`index.html` 大地图/底图/灵域覆盖层/POI 图标；验收 `art/_ref/verify_poc.py`；不 commit/push、不删文件、动手前先 `cp index.html index.html.bak-<名字>`。
- 现状（本地未提交，线上仍是旧栅格版）：底图=**OpenFreeMap 矢量瓦片自绘**（内嵌 MVT 解码器，零运行时依赖；64×64 逻辑格→限色→4×；16 色 `VEC_PAL`；数据 maxzoom 14，z15~18 overzoom；解码 LRU 48 / 渲染 LRU 300；失败重试 1 次+降级底）。
- 坐标系：**WGS-84 直出**，`CONFIG.COORD.gcj02=false`，GCJ-02 函数已删；区域白名单仍用 WGS-84 原始定位（北京/上海/广州/深圳/合肥）。
- 灵域：轻量表达（交界 2px 黑缝 0.75 档 + 1px 阶梯边 0.25 档 + 像素标签 + HUD pill），**不再整块变色**，5 套主题盘已退役。
- 验收基线：**166 项通过 / 0 失败**（连跑两遍一致），console error 0、pageErrors 0；`__mapPoc` 暴露 `VEC/VEC_PAL/PAL(VEC_RGB)/decodeVecTile/renderVecTile/loadVecTile/regionAt/REFRESH...`。
- 文档：`art/MAP-VEC-DONE.md`（方案选型+调色板+断言变更）、`art/MAP-REDO-DONE.md`、`art/REGION-DONE.md`；备份 `index.html.bak-map-vec`。
- 注意事项：① z14 数据稀疏处 z17 会显空（非 bug）② z14 `building` 是整片合并街区，只画 ≤26 逻辑像素小楼 ③ 低 zoom POI 过密（预存行为，改需用户拍板）④ Leaflet 仍走 unpkg CDN ⑤ 改断言必须逐条写进 DONE 报告、不许放宽。
- 待办（未做）：commit+push 上线、真机验证、POI 按 zoom 过滤、解码上 Web Worker、`art/pixel-art-skill.md` §2.3 需标注「主题盘已退役」。
