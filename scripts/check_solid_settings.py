import os
import re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BASE, 'source_snapshot')
wb = open(os.path.join(SRC, 'workbench.desktop.main.js'), encoding='utf-8').read()

# Find where MWi / bIg (Settings tabs) is rendered
for kw in ['bIg(', 'Auto-Run Network Access', 'Code Intelligence', 'Browser & Network', 'Plan & Usage', 'Remote Control']:
    idx = wb.find(kw)
    print(f'\n=== {kw} (pos={idx}) ===')
    if idx != -1:
        print(wb[max(0, idx-200):idx+500])

# Also check SolidJS template calls: X("<div...") or similar HTML strings containing English text
html_strs = re.findall(r'"(<(?:div|span|button|p|h[1-6]|label|a|li|section|header|footer)[^>]*>[^"<]{2,200}<\/[^>]+>)"', wb)
print(f'\nSolidJS-like HTML template strings: {len(html_strs)}')
for s in html_strs[:25]:
    print(' ', repr(s[:120]))
