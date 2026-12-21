# 把新增断言块插入 verify_poc.py（插在原有 POI 检查之后、桌面视口之前），并补 import io
import io

P = 'D:/Agent/pet-battle-game/art/_ref/verify_poc.py'
NEW = 'D:/Agent/pet-battle-game/art/_ref/_new_checks.py'

src = io.open(P, encoding='utf-8').read()
if '# UI 抛光（第 2 步）新增断言' in src:
    print('already patched, skip')
    raise SystemExit(0)

anchor = """    check('道馆/补给站可点出名称+类型', bool(poi) and bool(poi['text']), poi)
    page.wait_for_timeout(700)
    page.screenshot(path='art/ui-poi.png')
"""
assert src.count(anchor) == 1, src.count(anchor)
block = io.open(NEW, encoding='utf-8').read()
src = src.replace(anchor, anchor + block)

assert 'import io\n' not in src
src = src.replace('import json\nimport sys\n', 'import io\nimport json\nimport sys\n', 1)
io.open(P, 'w', encoding='utf-8', newline='\n').write(src)
print('verify_poc.py patched: %d lines' % src.count('\n'))
