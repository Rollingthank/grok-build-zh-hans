import json
import os
import re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BASE, 'source_snapshot')
WORK = os.path.join(BASE, 'work')
os.makedirs(WORK, exist_ok=True)

# 1. Extract all missing NLS entries
keys = json.load(open(os.path.join(SRC, 'nls.keys.json'), encoding='utf-8'))
msgs = json.load(open(os.path.join(SRC, 'nls.messages.json'), encoding='utf-8'))
existing_lp = json.load(open(os.path.join(SRC, 'existing_zh_main.i18n.json'), encoding='utf-8'))['contents']

# Build a fallback lookup by exact English message from existing_lp? No, existing_lp only has mod->key->zh.
# We record (mod, key_name, eng_msg) for all missing entries.
missing_nls = []
unique_missing_msgs = {}
idx = 0
for mod, ks in keys:
    mod_map = existing_lp.get(mod, {})
    for k in ks:
        key_name = k['key'] if isinstance(k, dict) else k
        eng = msgs[idx]
        if key_name not in mod_map:
            missing_nls.append({'idx': idx, 'mod': mod, 'key': key_name, 'en': eng})
            if eng not in unique_missing_msgs:
                unique_missing_msgs[eng] = []
            unique_missing_msgs[eng].append((mod, key_name))
        idx += 1

print(f'Missing NLS entries: {len(missing_nls)}, Unique English strings: {len(unique_missing_msgs)}')
json.dump(missing_nls, open(os.path.join(WORK, 'missing_nls.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)

# 2. Extract hardcoded UI strings from workbench.desktop.main.js
wb = open(os.path.join(SRC, 'workbench.desktop.main.js'), encoding='utf-8').read()

def is_clean_ui_string(s: str) -> bool:
    st = s.strip()
    if len(st) < 2 or len(st) > 350:
        return False
    if not re.search(r'[A-Za-z]', st):
        return False
    # Exclude obvious technical / non-UI strings
    bad_prefixes = (
        'http://', 'https://', 'mailto:', 'vscode:', 'cursor:', 'file://', 'data:',
        '/', './', '../', '#', 'rgb(', 'rgba(', 'hsl(', 'var(', 'calc(',
        'M0', 'M1', 'm0', 'm1', 'cursor.', 'workbench.', 'anysphere.', 'vs/',
        'editor.', 'terminal.', 'git.', 'files.', 'search.', 'debug.', 'window.',
        'telemetry.', 'extensions.', 'npm ', 'pnpm ', 'yarn ', 'git ', 'ssh ',
        'SELECT ', 'INSERT ', 'UPDATE ', 'DELETE ', 'CREATE TABLE',
        'Error ', 'Failed to parse', 'Invalid ', 'Unexpected ', 'Cannot ',
        'IMPLEMENTATION ERROR', 'VERY SERIOUS ERROR', 'STREAM CONTEXT', 'RERANKING',
    )
    if st.startswith(bad_prefixes):
        return False
    if any(tok in st for tok in ('function(', '=>', '${', '&&', '||', '===', '!==', '::', '__', '```', 'px;', 'rem;', 'rgba(')):
        return False
    if re.search(r'[{}<>|\\^~`]', st):
        return False
    # Exclude pure ALL_CAPS_CONSTANTS
    if re.fullmatch(r'[A-Z0-9_.\-:]+', st) and ('_' in st or len(st) > 6):
        return False
    # Exclude single words unless TitleCase UI labels or short acronyms
    if ' ' not in st:
        if not re.fullmatch(r'[A-Z][a-z]{1,22}(?:s|ed|ing|er|or|ly|al|ic|ty|ion)?|[A-Z]{2,5}|[A-Z][a-z]+-[A-Z][a-z]+', st):
            return False
        # Exclude common code/type/class single words
        if st in {'Object', 'Array', 'String', 'Number', 'Boolean', 'Function', 'Promise', 'Symbol', 'RegExp', 'Uint8Array', 'Buffer', 'Stream', 'Event', 'Error', 'TypeError', 'RangeError', 'SyntaxError', 'ReferenceError', 'AbortError', 'DOMException', 'HTMLElement', 'HTMLDivElement', 'MouseEvent', 'KeyboardEvent', 'FocusEvent', 'InputEvent', 'PointerEvent', 'WheelEvent', 'ClipboardEvent', 'DragEvent', 'AnimationEvent', 'TransitionEvent', 'MessageEvent', 'CustomEvent', 'MutationObserver', 'ResizeObserver', 'IntersectionObserver', 'AbortController', 'AbortSignal', 'URLSearchParams', 'FormData', 'Headers', 'Request', 'Response', 'WebSocket', 'Worker', 'SharedWorker', 'ServiceWorker', 'IndexedDB', 'LocalStorage', 'SessionStorage', 'JSON', 'YAML', 'TOML', 'HTML', 'CSS', 'DOM', 'UTF', 'ASCII', 'UUID', 'GUID', 'MIME', 'HTTP', 'HTTPS', 'CORS', 'CSRF', 'OAuth', 'JWT', 'TLS', 'SSL', 'TCP', 'UDP', 'DNS', 'IPC', 'RPC', 'SDK', 'CLI', 'API', 'URL', 'URI', 'SQL', 'AST', 'LSP', 'DAP', 'MCP', 'SSH', 'WSL', 'EOF', 'EOL', 'CRLF', 'LF', 'NaN', 'Infinity'}:
            return False
    else:
        words = st.split()
        # Reject CSS class lists
        css_like = sum(1 for w in words if re.search(r'^[a-z0-9]+-[a-z0-9\[\]\(\)/:.-]+$', w))
        if css_like >= max(2, len(words) // 2):
            return False
        # Must start with uppercase letter, digit, or quote
        if not re.match(r'^[A-Z0-9"\'(]', st):
            return False
        # Reject obvious internal log/assert strings
        if 'uuid' in st.lower() or 'proto' in st.lower() or 'disposed' in st.lower() or 'callback' in st.lower() or 'serialize' in st.lower():
            return False
    return True

# Source A: All strings in Settings block (29,080,000 .. 30,360,000)
seg_settings = wb[29080000:30360000]
hardcoded = {}

for m in re.finditer(r'"((?:[^"\\]|\\.){2,350})"', seg_settings):
    try:
        dec = json.loads('"' + m.group(1) + '"')
    except Exception:
        continue
    if is_clean_ui_string(dec):
        hardcoded[dec] = 'settings_block'

# Source B: React JSX prop strings across the entire workbench bundle
prop_pat = re.compile(
    r'\b(?:children|label|title|description|placeholder|subtitle|tooltip|header|heading|sublabel|caption|ariaLabel|"aria-label"|emptyText|emptyTitle|emptyDescription|buttonLabel|confirmLabel|cancelLabel|ctaLabel|helperText|hint|badge|sectionTitle|groupTitle)\s*:\s*"((?:[^"\\]|\\.)*)"'
)
for m in prop_pat.finditer(wb):
    try:
        dec = json.loads('"' + m.group(1) + '"')
    except Exception:
        continue
    if is_clean_ui_string(dec) and dec not in hardcoded:
        hardcoded[dec] = 'react_prop'

# Source C: Settings tab titles object MWi and footer _Ig
for k, v in [
    ('General', 'settings_tab'), ('VS Code Settings', 'settings_tab'), ('Appearance', 'settings_tab'),
    ('Fun', 'settings_tab'), ('Plan & Usage', 'settings_tab'), ('Agents', 'settings_tab'),
    ('Remote Control', 'settings_tab'), ('Browser & Network', 'settings_tab'), ('Tab', 'settings_tab'),
    ('Models', 'settings_tab'), ('Voice', 'settings_tab'), ('Source Control', 'settings_tab'),
    ('Rules, Skills, Subagents', 'settings_tab'), ('Plugins', 'settings_tab'), ('Customize', 'settings_tab'),
    ('Code Intelligence', 'settings_tab'), ('Tools & MCPs', 'settings_tab'), ('Hooks', 'settings_tab'),
    ('Beta', 'settings_tab'), ('Network', 'settings_tab'), ('Cloud Agents', 'settings_tab'),
    ('Worktrees', 'settings_tab'), ('Developer', 'settings_tab'), ('Docs', 'settings_tab'),
    ('Contact', 'settings_tab'), ('Cursor Settings', 'settings_tab'), ('Grok Build Settings', 'settings_tab'),
]:
    hardcoded[k] = v

print(f'Total unique hardcoded UI strings extracted: {len(hardcoded)}')
print('  from settings_block:', sum(1 for v in hardcoded.values() if v == 'settings_block'))
print('  from react_prop:', sum(1 for v in hardcoded.values() if v == 'react_prop'))
print('  from settings_tab:', sum(1 for v in hardcoded.values() if v == 'settings_tab'))

json.dump(
    [{'en': k, 'src': v} for k, v in hardcoded.items()],
    open(os.path.join(WORK, 'hardcoded_ui.json'), 'w', encoding='utf-8'),
    ensure_ascii=False,
    indent=2,
)
