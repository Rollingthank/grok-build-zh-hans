import json
import os
import re
from collections import Counter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BASE, 'source_snapshot')
wb = open(os.path.join(SRC, 'workbench.desktop.main.js'), encoding='utf-8').read()

# Find where React JSX runtime calls are concentrated (e.g., zp( or _i( or React.createElement or Symbol.for("react.memo_cache_sentinel"))
react_hits = [m.start() for m in re.finditer(r'Symbol\.for\("react\.memo_cache_sentinel"\)', wb)]
print(f'React compiler functions count: {len(react_hits)}')
if react_hits:
    print(f'Range: {react_hits[0]:,} .. {react_hits[-1]:,} (total wb len: {len(wb):,})')

# Extract candidate UI strings from React JSX props across the whole bundle
# Patterns: children:"...", label:"...", title:"...", description:"...", placeholder:"...", subtitle:"...", tooltip:"...", header:"...", text:"...", buttonText:"...", emptyText:"..."
prop_pat = re.compile(
    r'\b(?:children|label|title|description|placeholder|subtitle|tooltip|header|heading|sublabel|caption|ariaLabel|"aria-label"|emptyText|emptyTitle|emptyDescription|buttonLabel|confirmLabel|cancelLabel|ctaLabel|helperText|hint|badge|sectionTitle|groupTitle)\s*:\s*"((?:[^"\\]|\\.)*)"'
)

raw_strings = []
for m in prop_pat.finditer(wb):
    s = m.group(1)
    # decode basic escapes
    try:
        s_dec = json.loads('"' + s + '"')
    except Exception:
        continue
    raw_strings.append((m.start(), s_dec))

def is_ui_english(s: str) -> bool:
    s = s.strip()
    if len(s) < 2 or len(s) > 400:
        return False
    # Must contain at least one ASCII letter
    if not re.search(r'[A-Za-z]', s):
        return False
    # Exclude URLs, paths, css, classnames, camelCase/snake_case/kebab-case identifiers
    if s.startswith(('http://', 'https://', 'mailto:', 'vscode:', 'cursor:', '/', './', '../', '#', 'rgb(', 'rgba(', 'var(', 'calc(', 'M0 ', 'M1 ', 'm0 ', 'data:')):
        return False
    if re.fullmatch(r'[a-z0-9_.\-/:@$]+', s):
        return False
    if re.fullmatch(r'[A-Z0-9_]+', s) and len(s) > 5:
        return False
    # Exclude pure camelCase single tokens like "autoRunMode" or "myComponent"
    if ' ' not in s:
        # Keep capitalized single UI words like "General", "Models", "Voice", "Cancel", "Save", "Delete", "Reset", "Enable", "Disable", "Beta", "Hooks", "Plugins", "Appearance", etc.
        if not re.fullmatch(r'[A-Z][a-z]+(?:s|ed|ing)?|[A-Z]{2,5}', s):
            return False
    # Exclude things looking like code/selectors/svg paths
    if any(tok in s for tok in ['function(', '=>', 'px ', 'rem ', 'flex-', 'grid-', 'text-', 'bg-', 'border-', 'cursor-', 'vscode-']):
        if len(s.split()) <= 4 and '-' in s:
            return False
    return True

ui_strings = {}
for pos, s in raw_strings:
    if is_ui_english(s):
        if s not in ui_strings:
            ui_strings[s] = pos

print(f'Raw prop string matches: {len(raw_strings)}, Filtered unique UI English strings: {len(ui_strings)}')
# Sample 40 strings around settings area (pos > 24_000_000)
settings_ui = [s for s, p in ui_strings.items() if p > 24_000_000]
print(f'Unique UI English strings in pos > 24M (Settings & Glass React UI): {len(settings_ui)}')
for s in settings_ui[:50]:
    print('  |', repr(s))
