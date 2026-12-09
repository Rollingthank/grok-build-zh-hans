import json
import os
import re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BASE, 'source_snapshot')
wb = open(os.path.join(SRC, 'workbench.desktop.main.js'), encoding='utf-8').read()

# 1. Inspect the settings search index right after vlf (pos ~29095559)
idx = wb.find('function vlf(e,t)')
print('=== SETTINGS SEARCH INDEX SAMPLE ===')
print(wb[idx:idx+2500])

# 2. Extract ALL double-quoted strings in React components across the Settings block (29,050,000 .. 30,400,000)
# and also check where React Settings components start and end
seg = wb[29050000:30400000]
all_strs = re.findall(r'"((?:[^"\\]|\\.){2,300})"', seg)
print(f'\nTotal raw strings in 29.05M..30.40M: {len(all_strs)}')

def is_natural_ui_text(s: str) -> bool:
    try:
        s = json.loads('"' + s + '"')
    except Exception:
        return False
    s_strip = s.strip()
    if len(s_strip) < 2 or len(s_strip) > 350:
        return False
    if not re.search(r'[A-Za-z]', s_strip):
        return False
    # Filter out URLs, paths, css classes, ids, camelCase, snake_case, kebab-case, technical tokens
    if s_strip.startswith(('http://', 'https://', 'mailto:', 'vscode:', 'cursor:', '/', './', '../', '#', 'rgb', 'var(', 'calc(', 'data:', 'M0', 'M1', 'm0', 'm1', 'cursor.', 'workbench.', 'anysphere.', 'vs/')):
        return False
    if re.search(r'[{}<>]|function\(|=>|\$\{', s_strip):
        return False
    if ' ' not in s_strip:
        # Single word: keep TitleCase words (e.g. General, Appearance, Models, Save, Cancel, Beta, Hooks, Plugins, Voice, Tab)
        # Exclude camelCase like autoRun or snake_case or kebab-case or all-lowercase
        if not re.fullmatch(r'[A-Z][a-z]{1,20}(?:s|ed|ing)?|[A-Z]{2,6}', s_strip):
            return False
    else:
        # Multi-word: reject CSS class lists (mostly lowercase words with hyphens/slashes/brackets)
        words = s_strip.split()
        css_like = sum(1 for w in words if re.search(r'^[a-z0-9]+-[a-z0-9\[\]\(\)/:.-]+$', w) or ':' in w and not w.endswith(':'))
        if css_like >= max(2, len(words) // 2):
            return False
        # Must start with uppercase letter, digit, quote, or paren (typical UI label/sentence)
        if not re.match(r'^[A-Z0-9"\'(]', s_strip):
            return False
    return True

ui_set = []
seen = set()
for raw in all_strs:
    if is_natural_ui_text(raw):
        dec = json.loads('"' + raw + '"')
        if dec not in seen:
            seen.add(dec)
            ui_set.append(dec)

print(f'Filtered unique natural UI strings in Settings block: {len(ui_set)}')
for s in ui_set[:80]:
    print('  *', repr(s))
