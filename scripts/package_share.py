import os
import subprocess
import zipfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(BASE, 'dist')
ZIP_PATH = os.path.join(BASE, 'Grok-Build-zh-Hans-v3.33.23.zip')

# 1. Verify PS1 syntax
for ps1 in ['install.ps1', 'uninstall.ps1']:
    p = os.path.join(DIST, ps1)
    cmd = (
        f'$err=$null; '
        f'[System.Management.Automation.Language.Parser]::ParseFile("{p}", [ref]$null, [ref]$err) | Out-Null; '
        f'if ($err.Count -gt 0) {{ $err | Write-Error; exit 1 }} else {{ Write-Output "OK" }}'
    )
    r = subprocess.run(['powershell', '-NoProfile', '-Command', cmd], capture_output=True, text=True)
    assert r.returncode == 0 and 'OK' in r.stdout, f'{ps1} error: {r.stderr}'
    print(f'PS1 syntax OK: {ps1}')

# 2. Pack clean ZIP (excluding backup/)
if os.path.exists(ZIP_PATH):
    os.remove(ZIP_PATH)

with zipfile.ZipFile(ZIP_PATH, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
    for root, dirs, files in os.walk(DIST):
        dirs[:] = [d for d in dirs if d.lower() != 'backup']
        for fn in files:
            full = os.path.join(root, fn)
            rel = os.path.relpath(full, DIST)
            arcname = os.path.join('Grok-Build-zh-Hans-v3.33.23', rel)
            zf.write(full, arcname)
            print('  +', arcname)

print(f'\nCreated shareable ZIP: {ZIP_PATH} ({os.path.getsize(ZIP_PATH):,} bytes)')
