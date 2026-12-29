import io, re
s = io.open(r'D:\Agent\pet-battle-game\index.html', encoding='utf-8').read()
for name in ['SPAWN_RADIUS_M', 'SPAWN_COUNT_MIN', 'SPAWN_COUNT_MAX', 'PET_MIN_GAP_M', 'CELL_COOLDOWN_MS',
             'WILD_LEVEL_MIN', 'WILD_LEVEL_MAX', 'SHINY_RATE', 'LOD_MAX_ZOOM']:
    m = re.search(name + r'\s*:\s*([^,\n]+)', s)
    print(name, '=', m.group(1).strip() if m else None)
# rarity block
m = re.search(r'RARITY:\s*\{.*?\}', s, re.S)
print(m.group(0)[:400] if m else 'no RARITY')
# speciesForPoint
i = s.find('function speciesForPoint')
print(s[i:i+900])
