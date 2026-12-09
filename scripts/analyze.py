import json
import os
import re
from collections import Counter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BASE, 'source_snapshot')
wb = open(os.path.join(SRC, 'workbench.desktop.main.js'), encoding='utf-8').read()

# Find module markers like P({"someFile.js"(){
mods = [(m.start(), m.group(1)) for m in re.finditer(r'P\(\{"([^"]+)"\(\)\{', wb)]
print(f'Total bundle modules: {len(mods)}')

# Find settings-related modules and their sizes
settings_mods = []
for i, (pos, name) in enumerate(mods):
    end = mods[i + 1][0] if i + 1 < len(mods) else len(wb)
    low = name.lower()
    if any(k in low for k in ['setting', 'preference', 'glass', 'onboarding', 'welcome', 'menubar', 'titlebar']):
        settings_mods.append((name, pos, end - pos))

print(f'Settings/Glass/Menu modules: {len(settings_mods)}, total bytes: {sum(x[2] for x in settings_mods):,}')
for name, pos, size in sorted(settings_mods, key=lambda x: -x[2])[:50]:
    print(f'  {size:8d}  {name}')
