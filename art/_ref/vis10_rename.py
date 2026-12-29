# -*- coding: utf-8 -*-
"""VIS10 任务③：面向用户的文案「宠物」→「精灵」（只改显示字符串，不动注释/代码/断言）
每条替换断言出现次数，任何一条不符就整体不写盘。
"""
import io

SRC = 'D:/Agent/pet-battle-game/index.html'

REPL = [
    ('<title>像素宠物 · LBS</title>', '<title>像素精灵 · LBS</title>', 1),
    ('<div class="hud-title">像素宠物<small>LBS</small></div>',
     '<div class="hud-title">像素精灵<small>LBS</small></div>', 1),
    ('<h3>附近宠物</h3>', '<h3>附近精灵</h3>', 1),
    ('<h2>我的宠物 <button', '<h2>我的精灵 <button', 1),
    ('id="menuPets">宠物 <span class="badge" id="petCount">0</span>',
     'id="menuPets">精灵 <span class="badge" id="petCount">0</span>', 1),
    ('<span id="encTitle">遭遇 · 野生宠物</span>', '<span id="encTitle">遭遇 · 野生精灵</span>', 1),
    ("toast('先定位再抓宠物', 'warn')", "toast('先定位再抓精灵', 'warn')", 1),
    ("encLog('你还没有宠物，无法派出出战宠（可直接投球或逃跑）。')",
     "encLog('你还没有精灵，无法派出出战宠（可直接投球或逃跑）。')", 1),
    ("toast('战斗失败，野生宠物逃走了', 'fail')", "toast('战斗失败，野生精灵逃走了', 'fail')", 1),
    ("'200m 内没有宠物，走两步或稍等…'", "'200m 内没有精灵，走两步或稍等…'", 1),
    ("还没有宠物，先去地图上抓一只吧。", "还没有精灵，先去地图上抓一只吧。", 1),
    ('title="卖出这只宠物（永久移除、图鉴已抓 -1，不可恢复）"',
     'title="卖出这只精灵（永久移除、图鉴已抓 -1，不可恢复）"', 1),
    ("toast('已设为出战宠物', 'ok')", "toast('已设为出战精灵', 'ok')", 1),
    ("return '宠物不存在'", "return '精灵不存在'", 2),
    ("toast('先去抓一只宠物再对战', 'warn')", "toast('先去抓一只精灵再对战', 'warn')", 2),
    ("toast('先去抓一只宠物再来挑战道馆', 'warn')", "toast('先去抓一只精灵再来挑战道馆', 'warn')", 2),
]


def main():
    s = io.open(SRC, encoding='utf-8').read()
    bad = []
    out = s
    for old, new, n in REPL:
        c = out.count(old)
        if c != n:
            bad.append((old[:60], n, c))
        out = out.replace(old, new)
    if bad:
        print('ABORT: 计数不符')
        for b in bad:
            print('  need=%d got=%d :: %s' % (b[1], b[2], b[0]))
        return 1
    io.open(SRC, 'w', encoding='utf-8', newline='\n').write(out)
    print('OK: %d 条文案替换完成' % len(REPL))
    print('剩余「宠物」次数:', out.count('宠物'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())