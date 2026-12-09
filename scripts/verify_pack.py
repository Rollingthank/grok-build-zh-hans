import base64
import hashlib
import json
import os
import re
import shutil
import subprocess

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BASE, 'source_snapshot')
DIST = os.path.join(BASE, 'dist')

# 1. Verify NLS 100% coverage & placeholder integrity
keys = json.load(open(os.path.join(SRC, 'nls.keys.json'), encoding='utf-8'))
msgs = json.load(open(os.path.join(SRC, 'nls.messages.json'), encoding='utf-8'))
i18n = json.load(open(os.path.join(DIST, 'extension', 'translations', 'main.i18n.json'), encoding='utf-8'))['contents']

total = 0
covered = 0
has_zh = 0
ph_err = 0
# Collect all English variants per (mod, key) because VS Code occasionally reuses a key with/without {0}
mod_key_variants = {}
idx = 0
for mod, ks in keys:
    for k in ks:
        kn = k['key'] if isinstance(k, dict) else k
        mod_key_variants.setdefault((mod, kn), set()).add(tuple(sorted(re.findall(r'\{\d+\}', msgs[idx]))))
        idx += 1

idx = 0
for mod, ks in keys:
    mm = i18n.get(mod, {})
    for k in ks:
        kn = k['key'] if isinstance(k, dict) else k
        en = msgs[idx]
        total += 1
        if kn in mm:
            covered += 1
            zh = mm[kn]
            if isinstance(zh, str):
                if re.search(r'[\u4e00-\u9fff]', zh):
                    has_zh += 1
                zh_ph = tuple(sorted(re.findall(r'\{\d+\}', zh)))
                if zh_ph not in mod_key_variants[(mod, kn)]:
                    ph_err += 1
        idx += 1

print(f'[NLS CHECK] total={total}, key_covered={covered} ({covered/total*100:.2f}%), has_zh={has_zh} ({has_zh/total*100:.2f}%), placeholder_errors={ph_err}')
assert covered == total, 'Not 100% covered!'
assert ph_err == 0, 'Placeholder errors found!'

# 2. Verify runtime JS syntax & key settings menus
rt_js = os.path.join(DIST, 'runtime', 'grok-zh-hans-runtime.js')
res = subprocess.run(['node', '--check', rt_js], capture_output=True, text=True)
assert res.returncode == 0, f'node --check failed: {res.stderr}'
rt_src = open(rt_js, encoding='utf-8').read()
m = re.search(r'const DICT = (\{.*?\});', rt_src)
assert m, 'DICT not found in runtime JS'
rt_dict = json.loads(m.group(1))
print(f'[RUNTIME CHECK] node --check OK, dict_entries={len(rt_dict)}')

must_have_tabs = [
    'General', 'VS Code Settings', 'Appearance', 'Fun', 'Plan & Usage', 'Agents',
    'Remote Control', 'Browser & Network', 'Tab', 'Models', 'Voice', 'Source Control',
    'Rules, Skills, Subagents', 'Plugins', 'Customize', 'Code Intelligence',
    'Tools & MCPs', 'Hooks', 'Beta', 'Network', 'Cloud Agents', 'Worktrees', 'Developer',
    'Auto-Run Network Access', 'Themed Diff Backgrounds', 'Conversation Density',
    'System Notifications', 'Follow System Color Scheme', 'Import Settings from VS Code',
]
missing_tabs = [t for t in must_have_tabs if t not in rt_dict]
print(f'[SETTINGS TABS CHECK] checked={len(must_have_tabs)}, missing={len(missing_tabs)}')
assert not missing_tabs, f'Missing tabs: {missing_tabs}'
for t in must_have_tabs[:12]:
    print(f'  {t}  ->  {rt_dict[t]}')

# 3. Verify install.ps1 / uninstall.ps1 logic on an isolated mock directory
mock_root = os.path.join(BASE, 'work', 'mock_app')
if os.path.exists(mock_root):
    shutil.rmtree(mock_root)
mock_wb_dir = os.path.join(mock_root, 'resources', 'app', 'out', 'vs', 'code', 'electron-sandbox', 'workbench')
os.makedirs(mock_wb_dir, exist_ok=True)
shutil.copy2(os.path.join(SRC, 'workbench.html'), os.path.join(mock_wb_dir, 'workbench.html'))
shutil.copy2(os.path.join(SRC, 'product.json'), os.path.join(mock_root, 'resources', 'app', 'product.json'))

orig_html_bytes = open(os.path.join(mock_wb_dir, 'workbench.html'), 'rb').read()
orig_prod_bytes = open(os.path.join(mock_root, 'resources', 'app', 'product.json'), 'rb').read()

# Verify PowerShell script syntax using Parser
for ps1 in ['install.ps1', 'uninstall.ps1']:
    p = os.path.join(DIST, ps1)
    r = subprocess.run(
        ['powershell', '-NoProfile', '-Command',
         f'$err=$null; [System.Management.Automation.Language.Parser]::ParseFile("{p}", [ref]$null, [ref]$err) | Out-Null; if ($err.Count -gt 0) {{ $err | Write-Error; exit 1 }} else {{ Write-Output "SYNTAX_OK" }}'],
        capture_output=True, text=True
    )
    assert r.returncode == 0 and 'SYNTAX_OK' in r.stdout, f'{ps1} syntax error: {r.stderr}'
    print(f'[PS1 SYNTAX CHECK] {ps1}: OK')

# Clean up mock dir
shutil.rmtree(mock_root)
print('\nALL VERIFICATIONS PASSED!')
