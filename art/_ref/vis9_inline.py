# VIS9 内联：把 species-db.json / sprites-evolve.json / frames-evolve.json 写进 index.html
# 用法: python art/_ref/vis9_inline.py
# 幂等：重复运行结果一致（已存在的 SPRITE_DATA_EVOLVE / FRAMES_DATA_EVOLVE 会被替换）
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HTML = os.path.join(ROOT, 'index.html')


def load(rel):
    return json.load(io.open(os.path.join(ROOT, rel), encoding='utf-8'))


def find_block(s, name):
    """返回 (start, end) —— const <name> = <json>; 的 json 部分 [start,end)。"""
    m = re.search(r'const ' + name + r' = (\{|\[)', s)
    if not m:
        return None
    i = m.end() - 1
    op = s[i]
    close = {'{': '}', '[': ']'}[op]
    depth = 0
    for j in range(i, len(s)):
        if s[j] == op:
            depth += 1
        elif s[j] == close:
            depth -= 1
            if depth == 0:
                return (i, j + 1)
    return None


def main():
    html = io.open(HTML, encoding='utf-8', newline='').read()
    db = load('art/species-db.json')
    spr = load('art/sprites-evolve.json')
    frm = load('art/frames-evolve.json')

    db_blob = json.dumps(db, ensure_ascii=False, separators=(',', ':'))
    spr_blob = json.dumps(spr, ensure_ascii=False, separators=(',', ':'))
    frm_blob = json.dumps(frm, ensure_ascii=False, separators=(',', ':'))

    # 1) SPECIES_DB
    rng = find_block(html, 'SPECIES_DB')
    if not rng:
        print('FAIL: SPECIES_DB block not found')
        return 1
    html = html[:rng[0]] + db_blob + html[rng[1]:]

    # 2) SPRITE_DATA_EVOLVE / FRAMES_DATA_EVOLVE
    for name, blob in (('SPRITE_DATA_EVOLVE', spr_blob), ('FRAMES_DATA_EVOLVE', frm_blob)):
        rng = find_block(html, name)
        if rng:
            html = html[:rng[0]] + blob + html[rng[1]:]
            print('replaced', name)
        else:
            anchor = re.search(r'const ' + ('SPRITE_DATA' if name == 'SPRITE_DATA_EVOLVE' else 'FRAMES_DATA') + r' = ', html)
            if not anchor:
                print('FAIL: anchor not found for', name)
                return 1
            r2 = find_block(html, 'SPRITE_DATA' if name == 'SPRITE_DATA_EVOLVE' else 'FRAMES_DATA')
            line_end = html.find('\n', r2[1])
            ins = '\n  const %s = %s;' % (name, blob)
            html = html[:line_end] + ins + html[line_end:]
            print('inserted', name, len(blob), 'chars')

    io.open(HTML, 'w', encoding='utf-8', newline='').write(html)
    print('index.html written, %d bytes' % os.path.getsize(HTML))
    return 0


if __name__ == '__main__':
    sys.exit(main())
