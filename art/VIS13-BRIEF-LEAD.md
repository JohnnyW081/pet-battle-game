# VIS13-BRIEF · LEADworker（野外打赢后「野生精灵直接消失 + 退出对战框」）

> 日期：2026-12-30 ｜ 用户实测反馈原话：**「我实际测试 野外打赢了野生精灵 对面应该直接消失退出对战框啊」**
> 规则：`AGENTS.md` + `PI-ROSTER.md` LEADworker；备份 `index.html.bak-vis13-lead`；不 commit/push；失败熔断 3 次。
> 可能与其他 PI 串行：动手前先 `hc ls` 确认没有别的 PI 正在改 `index.html`（当前 UIworker 可能在做 VIS13 名字颜色，见下）。

## 现状（实测代码，问题根源）
`attackWild()`（约 L3748）在野外遭遇里把野生宠打到 HP≤0 时的分支（约 L3791-3801）：
```js
if (defender.hp <= 0) {
  if (actorSide === 'my') {
    encLog('野生 ' + w.sp.name + ' 倒下了…趁机投球！');
    e.phase = 'IDLE';
    e.wildFainted = true;
    renderEncounter();
  } else { ... endEncounter('lose'); }
  return;
}
```
即：**现在打赢野生宠＝它「倒下」但还留在遭遇框里，让你继续投球**（P1-3 的设计），不会消失也不会退出对战框。用户实际体验认为「打赢就应该野生精灵直接消失 + 退出对战框」。

用户要的新行为：
1. 野战中**把野生宠 HP 打到 0**（打赢）→ **野生宠从地图消失**（移除它的 marker + `petMarkers.delete(key)`）→ **关闭遭遇框**（`#encModal` 收起，`encounter=null`）→ 回地图。
2. **不能再投球抓它**（它已经没了）——要不要给一点奖励（经验/金币）你判断：
   - 建议沿用「野生战胜利」奖励口径：给经验（`BATTLE_EXP_BASE + 敌等级*BATTLE_EXP_PER_LEVEL`）和金币（`wildCoinReward(level, rarity)`），与「对战」按钮打赢野生基本一致；**或者**用户可能只想要「消失+退框、不给奖励」——你在 DONE 里写清你的选择和理由，如果拿不准就先实现「消失+退框」并**保留**经验/金币奖励（更符合直觉"打赢了"），把「要不要给奖励」作为一个待确认点。
   - **注意**：原来的「打倒→趁机投球」流程如果还有其它入口（比如投球前必须先打残）——**这次按用户话改成打中就以为赢**：如果野生宠 HP≤0 直接消失退框，那「打残再投球」这条捕获路径就变了！请 **先逐条检查 capture 流程**（`throwBall`/`tryCatch`/`encRate`）依赖什么：投球捕获率取决于野生宠当前 HP 比例（满血 0.4 倍→残血 1.3 倍）。如果打死就消失，**玩家就几乎只能靠满血/残血投球**——这会影响玩法。你要判断：
     - 方案 1（严格按用户话）：HP≤0 → 消失退框、不给你投；捕获只能靠未打死时投球（残血投球概率更高，危险在于可能打死）。
     - 方案 2（折中）：HP≤0 先给一个很短的结算（如 1~2 秒「野生 X 倒下了」）然后消失退框；不给投球。
   - **先做用户明确要的：消失 + 退框**；至于「打死 vs 打残再抓」的捕获平衡，在 DONE 里写清现状影响，让用户知道（比如：现在要抓就得在它活着时投球）。
3. 要对齐「对战」按钮（`openBattle`）里的野生战吗？那里打赢本来就只是结算、不涉及地图 marker——保持（那本来就是「打 AI」）；本次只改**野外遭遇面板**（`attackWild` 的打倒分支）。
4. 改完检查：`e.wildFainted` 相关逻辑/UI（按钮禁用等）是否还需保留？`throwBall` 在 `wildFainted` 时有没有特殊提示？一并处理干净。
5. 验收：扩 `verify_poc.py` 里「打倒→趁机投球」相关断言（现在行为变了，必须**等价改到新行为**，不能放宽业务标准），新增断言：野生 HP 打到 0 → marker 被移除（`petMarkers` 不含该 key）、`#encModal` 关闭（无 `open` 类）、`encounter===null`、回地图不报错；给经验/金币（若你选给）。console/pageError 0。
6. 全套回归：`verify_poc.py`、`verify_econ_shop.py`、`verify_battle_exit.py`、`verify_lowzoom.py`、`vis_ui_shots.py`、`verify_vis7_spawn.py`（`python -m http.server 8099 --bind 127.0.0.1`，用完关）。
7. 写 `art/VIS13-WILD-DONE.md`（改了什么、捕获流程影响、奖励取舍、验收证据、待确认点）。

## 禁止
- 不改捕捉率/伤害公式本身（只是触发条件/后续流程变了）；不改 `regionAt()`/刷宠核心；不 commit/push。
