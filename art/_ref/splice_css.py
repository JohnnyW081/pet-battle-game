# 把 art/_ref/ui-polish.css 替换进 index.html 的 <style> 块（保留 <style> 标签）
import io
import sys

HTML = 'D:/Agent/pet-battle-game/index.html'
CSS = 'D:/Agent/pet-battle-game/art/_ref/ui-polish.css'

html = io.open(HTML, encoding='utf-8').read()
css = io.open(CSS, encoding='utf-8').read()

start = html.index('<style>')
end = html.index('</style>', start)
old = html[start:end + len('</style>')]
new = '<style>\n' + css + '</style>'
html2 = html[:start] + new + html[end + len('</style>'):]
assert html2 != html, 'no change'
io.open(HTML, 'w', encoding='utf-8', newline='\n').write(html2)
print('css spliced: old %d chars -> new %d chars' % (len(old), len(new)))
