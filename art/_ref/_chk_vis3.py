import re, io, hashlib
from collections import Counter
s = io.open(r'D:\Agent\pet-battle-game\index.html', encoding='utf-8').read()
b = open(r'D:\Agent\pet-battle-game\index.html', 'rb').read()
print('lines', s.count('\n'), 'bytes', len(b), 'sha', hashlib.sha256(b).hexdigest()[:8])
print(Counter(re.findall(r'font-size:\s*([0-9.]+px)', s)).most_common())
print('num class count', s.count('class="num"'), '10px', s.count('font-size:10px'))
