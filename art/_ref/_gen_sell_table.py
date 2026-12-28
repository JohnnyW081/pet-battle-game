# 生成「卖宠价目示例表」（Lv1~5 × 4 稀有度 × 是否闪光）
# 公式（与 index.html 实现完全一致，用 JS 的 Math.round 语义 = floor(x+0.5)）
import math

SELL_BASE = 10
SELL_LEVEL_COEF = 3
RARITY_MULT = [('普通', 1), ('稀有', 1.5), ('史诗', 2.5), ('传说', 4)]
SHINY_MULT = 1.5


def js_round(x):
    return math.floor(x + 0.5)


def price(level, mult, shiny):
    base = SELL_BASE + SELL_LEVEL_COEF * level
    return js_round(base * mult * (SHINY_MULT if shiny else 1))


rows = []
for lv in range(1, 6):
    for name, mult in RARITY_MULT:
        rows.append((lv, name, price(lv, mult, False), price(lv, mult, True)))

# markdown 表
print('| 等级 | 普通 | 稀有 | 史诗 | 传说 |')
print('|---|---|---|---|---|')
for lv in range(1, 6):
    cells = []
    for name, mult in RARITY_MULT:
        cells.append('%d' % price(lv, mult, False))
    print('| Lv.%d | %s |' % (lv, ' | '.join(cells)))

print()
print('| 等级 | 普通✦ | 稀有✦ | 史诗✦ | 传说✦ |')
print('|---|---|---|---|---|')
for lv in range(1, 6):
    cells = []
    for name, mult in RARITY_MULT:
        cells.append('%d' % price(lv, mult, True))
    print('| Lv.%d | %s |' % (lv, ' | '.join(cells)))

print()
# 参考对照：捕捉成本 & 野生战金币
print('对照（不改，仅参考）：')
for lv in (1, 3, 5):
    for name, mult in RARITY_MULT:
        w = js_round((8 + lv * 2) * {'普通': 1, '稀有': 1.5, '史诗': 2, '传说': 3}[name])
        print('  Lv.%d %s: 野生战金币=%d  卖价=%d' % (lv, name, w, price(lv, mult, False)))
