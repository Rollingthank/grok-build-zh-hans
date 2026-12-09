import os
import re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BASE, 'source_snapshot')
wb = open(os.path.join(SRC, 'workbench.desktop.main.js'), encoding='utf-8').read()

# 1. Inspect around "Tools & MCPs" to see the full Settings tabs & sub-menus
idx = wb.find('Tools & MCPs')
print('=== AROUND Tools & MCPs ===')
print(wb[max(0, idx-1200):idx+1800])

# 2. Check how UI strings appear in settings components (e.g., title:, description:, label:, subtitle:, header:)
# Let's inspect a couple of settings panels by searching for known settings phrases
for kw in ['Cursor Settings', 'Grok Build Settings', 'Show in Menu Bar', 'Auto-Run', 'Privacy Mode', 'Keyboard Shortcuts', 'Codebase Indexing', 'MCP Servers', 'Subagents']:
    m = wb.find(kw)
    print(f'\n--- {kw} (pos={m}) ---')
    if m != -1:
        print(wb[max(0, m-150):m+350])
