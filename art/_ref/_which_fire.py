import re, io, json
files = ['index.html.bak-visual-upgrade', 'index.html.bak-vis-uiworker', 'index.html.bak-vis-uiworker2',
         'index.html.bak-no-textshadow', 'index.html.bak-ui-unify', 'index.html.bak-vis2-inline',
         'index.html.bak-vis3-map', 'index.html']
for f in files:
    try:
        s = io.open(r'D:\Agent\pet-battle-game\\' + f, encoding='utf-8').read()
        m = re.search(r'const SPRITE_DATA = (\[.*?\]);', s)
        if not m:
            print(f, 'no SPRITE_DATA'); continue
        d = json.loads(m.group(1))
        fire = [x for x in d if x.get('id') == 'fire']
        if fire:
            g = fire[0]['grid']
            # signature: first non-empty row
            sig = next(r for r in g if r.strip('.'))
            print(f, 'fire name=', fire[0].get('name'), 'row0=', sig)
        else:
            print(f, 'no fire')
    except Exception as e:
        print(f, 'ERR', e)
