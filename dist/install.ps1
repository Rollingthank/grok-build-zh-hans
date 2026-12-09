param(
    [string]$AppDir = "",
    [switch]$Upgrade
)

$ErrorActionPreference = "Stop"
$Utf8NoBom = New-Object System.Text.UTF8Encoding $false

if ($Upgrade) {
    $ScriptDirTmp = Split-Path -Parent $MyInvocation.MyCommand.Path
    Write-Host "====================================================" -ForegroundColor Cyan
    Write-Host "  Grok Build 汉化包 - 正在从 GitHub 检查并拉取最新版本..." -ForegroundColor Cyan
    Write-Host "====================================================" -ForegroundColor Cyan
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    $rel = Invoke-RestMethod -Uri "https://api.github.com/repos/Rollingthank/grok-build-zh-hans/releases/latest" -Headers @{ "User-Agent" = "grok-build-zh-hans-updater" }
    $asset = $rel.assets | Where-Object { $_.name -like "*.zip" } | Select-Object -First 1
    if (-not $asset) { throw "未在最新 Release 中找到安装包 (.zip)" }
    Write-Host "  [发现] 最新版本: $($rel.tag_name) ($($asset.name))" -ForegroundColor Green
    $tmpZip = Join-Path $env:TEMP ("grok-zh-upgrade-" + [Guid]::NewGuid().ToString("N") + ".zip")
    $tmpDir = Join-Path $env:TEMP ("grok-zh-upgrade-" + [Guid]::NewGuid().ToString("N"))
    try {
        Invoke-WebRequest -Uri $asset.browser_download_url -OutFile $tmpZip -UseBasicParsing
        Add-Type -AssemblyName System.IO.Compression.FileSystem
        [System.IO.Compression.ZipFile]::ExtractToDirectory($tmpZip, $tmpDir)
        Get-ChildItem -LiteralPath $tmpDir | Where-Object { $_.Name -ne "backup" } | ForEach-Object {
            Copy-Item -LiteralPath $_.FullName -Destination $ScriptDirTmp -Recurse -Force
        }
        Write-Host "  [更新] 已原地更新本地汉化包（已完整保留 backup 目录）" -ForegroundColor Green
    } finally {
        if (Test-Path $tmpZip) { Remove-Item -LiteralPath $tmpZip -Force -ErrorAction SilentlyContinue }
        if (Test-Path $tmpDir) { Remove-Item -LiteralPath $tmpDir -Recurse -Force -ErrorAction SilentlyContinue }
    }
}

function Resolve-GrokAppDir([string]$ExplicitDir) {
    if ($ExplicitDir) {
        return $ExplicitDir.Trim().Trim('"')
    }

    $candidates = New-Object System.Collections.Generic.List[string]

    # 1. Running process path
    $proc = Get-Process -Name "Cursor" -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($proc -and $proc.Path) {
        $candidates.Add((Split-Path -Parent $proc.Path))
    }

    # 2. PATH lookup (e.g. ...\resources\app\bin\cursor.cmd)
    $cmd = Get-Command cursor -ErrorAction SilentlyContinue
    if ($cmd -and $cmd.Source) {
        $binDir = Split-Path -Parent $cmd.Source
        $maybeRoot = Split-Path -Parent (Split-Path -Parent (Split-Path -Parent $binDir))
        if ($maybeRoot) { $candidates.Add($maybeRoot) }
    }

    # 3. Common installation directories
    $commonDirs = @(
        (Join-Path $env:LOCALAPPDATA "Programs\cursor"),
        (Join-Path $env:LOCALAPPDATA "Programs\grok-build"),
        "C:\Program Files\cursor",
        "C:\Program Files (x86)\cursor",
        "D:\Program Files\cursor",
        "D:\Program Files (x86)\cursor",
        "C:\Program Files\Grok Build",
        "D:\Program Files\Grok Build"
    )
    foreach ($d in $commonDirs) {
        if ($d) { $candidates.Add($d) }
    }

    foreach ($dir in ($candidates | Select-Object -Unique)) {
        if ($dir -and (Test-Path (Join-Path $dir "resources\app\product.json"))) {
            return $dir
        }
    }

    Write-Host "[提示] 未能自动定位 Grok Build 安装目录。" -ForegroundColor Yellow
    $inputDir = Read-Host "请输入 Grok Build 安装目录（包含 resources\app\product.json 的目录，直接回车取消）"
    if ($inputDir) {
        return $inputDir.Trim().Trim('"')
    }
    return ""
}

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$BackupDir = Join-Path $ScriptDir "backup"
$ExtSrcDir = Join-Path $ScriptDir "extension"
$ThemesExtSrcDir = Join-Path $ScriptDir "themes-extension"
$MainI18nSrc = Join-Path $ExtSrcDir "translations\main.i18n.json"
$RuntimeJsSrc = Join-Path $ScriptDir "runtime\grok-zh-hans-runtime.js"

Write-Host "====================================================" -ForegroundColor Cyan
Write-Host "  Grok Build (v3.33.38) 全局简体中文汉化包 - 安装程序" -ForegroundColor Cyan
Write-Host "====================================================" -ForegroundColor Cyan

$AppDir = Resolve-GrokAppDir $AppDir
if (-not $AppDir -or -not (Test-Path (Join-Path $AppDir "resources\app\product.json"))) {
    throw "未找到有效的 Grok Build 安装目录：$AppDir`n请使用参数 -AppDir 指定正确的安装路径。"
}
Write-Host "  [目标] 已定位安装目录: $AppDir" -ForegroundColor Gray

# Check running processes
$running = Get-Process -Name "Cursor" -ErrorAction SilentlyContinue
if ($running) {
    Write-Host "[提示] 检测到 Grok Build (Cursor.exe) 正在运行，安装完成后请完全关闭并重新启动以使全部汉化生效。" -ForegroundColor Yellow
}

New-Item -ItemType Directory -Force -Path $BackupDir | Out-Null

function Backup-File([string]$SourcePath, [string]$BackupName, [switch]$ForceRefresh) {
    $dst = Join-Path $BackupDir $BackupName
    if ((Test-Path $SourcePath) -and ($ForceRefresh -or (-not (Test-Path $dst)))) {
        Copy-Item -LiteralPath $SourcePath -Destination $dst -Force
        if ($ForceRefresh) {
            Write-Host "  [更新备份] $BackupName (匹配当前新版本)" -ForegroundColor DarkGray
        } else {
            Write-Host "  [备份] $BackupName" -ForegroundColor DarkGray
        }
    }
}

function Get-VSCodeChecksum([string]$FilePath) {
    $bytes = [System.IO.File]::ReadAllBytes($FilePath)
    $sha = [System.Security.Cryptography.SHA256]::Create()
    try {
        $hash = $sha.ComputeHash($bytes)
        return ([System.Convert]::ToBase64String($hash)).TrimEnd('=')
    } finally {
        $sha.Dispose()
    }
}

# 1. Install / Upgrade NLS Language Pack (100% coverage of all 14,680 keys)
Write-Host "`n[1/4] 正在部署完整原生 NLS 简体中文语言包 (14,684 条 100% 覆盖)..." -ForegroundColor Green
$ExtRoot = Join-Path $env:USERPROFILE ".cursor\extensions"
New-Item -ItemType Directory -Force -Path $ExtRoot | Out-Null

$existingZhPacks = Get-ChildItem -Path $ExtRoot -Directory -Filter "ms-ceintl.vscode-language-pack-zh-hans-*" -ErrorAction SilentlyContinue
if ($existingZhPacks) {
    foreach ($pack in $existingZhPacks) {
        $targetI18n = Join-Path $pack.FullName "translations\main.i18n.json"
        if (Test-Path $targetI18n) {
            Backup-File $targetI18n ("existing_zh_main.i18n.json." + $pack.Name)
            Copy-Item -LiteralPath $MainI18nSrc -Destination $targetI18n -Force
            Write-Host "  [更新] 已升级语言包: $($pack.Name)" -ForegroundColor Gray
        }
    }
} else {
    Get-ChildItem -Path $ExtRoot -Directory -Filter "grok-build-local.grok-build-language-pack-zh-hans-*" -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
    $customPackDir = Join-Path $ExtRoot "grok-build-local.grok-build-language-pack-zh-hans-3.33.38"
    New-Item -ItemType Directory -Force -Path (Join-Path $customPackDir "translations") | Out-Null
    Copy-Item -LiteralPath (Join-Path $ExtSrcDir "package.json") -Destination (Join-Path $customPackDir "package.json") -Force
    Copy-Item -LiteralPath $MainI18nSrc -Destination (Join-Path $customPackDir "translations\main.i18n.json") -Force
    Write-Host "  [安装] 已安装独立语言包: $customPackDir" -ForegroundColor Gray
}

# Install standalone original themes into built-in extensions dir (auto-discovered without editing extensions.json)
if (Test-Path (Join-Path $ThemesExtSrcDir "package.json")) {
    # Clean up any legacy unregistered user-dir copy
    Get-ChildItem -Path $ExtRoot -Directory -Filter "grok-build-local.grok-build-themes-*" -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
    $builtinThemesDir = Join-Path $AppDir "resources\app\extensions\theme-grok-build-zh"
    if (Test-Path $builtinThemesDir) {
        Remove-Item -LiteralPath $builtinThemesDir -Recurse -Force
    }
    Copy-Item -LiteralPath $ThemesExtSrcDir -Destination $builtinThemesDir -Recurse -Force
    Write-Host "  [主题] 已注册 5 套原创原生配色主题至内置扩展 (素笺/星雾/青岚/深空/暮炭)" -ForegroundColor Gray
}

# Ensure locale is set to zh-cn in ~/.cursor/argv.json
$ArgvPath = Join-Path $env:USERPROFILE ".cursor\argv.json"
if (Test-Path $ArgvPath) {
    Backup-File $ArgvPath "argv.json"
    $argvRaw = [System.IO.File]::ReadAllText($ArgvPath, $Utf8NoBom)
    if ($argvRaw -notmatch '"locale"\s*:\s*"zh-cn"') {
        if ($argvRaw -match '"locale"\s*:\s*"[^"]*"') {
            $argvNew = [regex]::Replace($argvRaw, '"locale"\s*:\s*"[^"]*"', '"locale": "zh-cn"')
        } else {
            $argvNew = [regex]::Replace($argvRaw, '(\{\s*)', "`$1`n`t`"locale`": `"zh-cn`",`n", 1)
        }
        [System.IO.File]::WriteAllText($ArgvPath, $argvNew, $Utf8NoBom)
        Write-Host "  [配置] 已在 argv.json 中启用 zh-cn" -ForegroundColor Gray
    }
} else {
    $argvNew = "{`n`t`"locale`": `"zh-cn`"`n}`n"
    [System.IO.File]::WriteAllText($ArgvPath, $argvNew, $Utf8NoBom)
    Write-Host "  [配置] 已创建 argv.json 并启用 zh-cn" -ForegroundColor Gray
}

# Clear compiled language pack cache (clp) so Grok Build rebuilds with 100% full translations
$ClpDir = Join-Path $env:APPDATA "Cursor\clp"
if (Test-Path $ClpDir) {
    Remove-Item -LiteralPath $ClpDir -Recurse -Force -ErrorAction SilentlyContinue
    Write-Host "  [缓存] 已清理旧 NLS 语言包缓存 ($ClpDir)" -ForegroundColor Gray
}

# 2. Deploy Runtime UI Localization Layer for hardcoded React/Glass Settings & Menus
Write-Host "`n[2/4] 正在部署运行时 UI 汉化层 (覆盖多级设置菜单与全部硬编码 React/Glass 界面)..." -ForegroundColor Green
$WorkbenchDir = Join-Path $AppDir "resources\app\out\vs\code\electron-sandbox\workbench"
$WorkbenchHtmlPath = Join-Path $WorkbenchDir "workbench.html"
$RuntimeJsDst = Join-Path $WorkbenchDir "grok-zh-hans-runtime.js"

$htmlBefore = [System.IO.File]::ReadAllText($WorkbenchHtmlPath, $Utf8NoBom)
$isFreshOrUpgraded = ($htmlBefore -notmatch 'grok-zh-hans-runtime\.js')
if ($isFreshOrUpgraded) {
    Backup-File $WorkbenchHtmlPath "workbench.html" -ForceRefresh
} else {
    Backup-File $WorkbenchHtmlPath "workbench.html"
}
Copy-Item -LiteralPath $RuntimeJsSrc -Destination $RuntimeJsDst -Force
Write-Host "  [部署] $RuntimeJsDst" -ForegroundColor Gray

# 3. Inject script tag into workbench.html & molten renderer index.html (idempotent, ESM type="module")
Write-Host "`n[3/4] 正在安全注入 workbench.html 与 Molten/Glass 渲染入口..." -ForegroundColor Green
$html = [System.IO.File]::ReadAllText($WorkbenchHtmlPath, $Utf8NoBom)
$injectTag = '<script src="./grok-zh-hans-runtime.js" type="module"></script>'
if ($html -match '<script\s+src="\./grok-zh-hans-runtime\.js"></script>') {
    $html = $html -replace '<script\s+src="\./grok-zh-hans-runtime\.js"></script>', $injectTag
    [System.IO.File]::WriteAllText($WorkbenchHtmlPath, $html, $Utf8NoBom)
    Write-Host "  [升级] 已将 workbench.html 运行时加载标签升级为 ES Module 模式" -ForegroundColor Gray
} elseif ($html -notmatch 'grok-zh-hans-runtime\.js') {
    $html = $html -replace '(<script\s+src="\./workbench\.js"\s+type="module"></script>)', ("`$1`n`t" + $injectTag)
    [System.IO.File]::WriteAllText($WorkbenchHtmlPath, $html, $Utf8NoBom)
    Write-Host "  [注入] workbench.html 已写入运行时加载标签" -ForegroundColor Gray
} else {
    Write-Host "  [跳过] workbench.html 已包含 ES Module 运行时加载标签" -ForegroundColor Gray
}

# Also deploy & inject into Grok Build Molten/Glass renderer (cursor-glass://renderer/index.html)
$MoltenRendererDir = Join-Path $AppDir "resources\app\molten\dist\renderer"
$MoltenIndexPath = Join-Path $MoltenRendererDir "index.html"
if (Test-Path $MoltenIndexPath) {
    $moltenHtml = [System.IO.File]::ReadAllText($MoltenIndexPath, $Utf8NoBom)
    $moltenFresh = ($moltenHtml -notmatch 'grok-zh-hans-runtime\.js')
    if ($moltenFresh) {
        Backup-File $MoltenIndexPath "molten_index.html" -ForceRefresh
    } else {
        Backup-File $MoltenIndexPath "molten_index.html"
    }
    $MoltenRuntimeDst = Join-Path $MoltenRendererDir "grok-zh-hans-runtime.js"
    Copy-Item -LiteralPath $RuntimeJsSrc -Destination $MoltenRuntimeDst -Force
    $moltenChanged = $false
    if ($moltenHtml -notmatch 'https://api\.github\.com') {
        $moltenHtml = [regex]::Replace(
            $moltenHtml,
            '(connect-src\s+[^;]+)(;)',
            '$1 https://api.github.com https://raw.githubusercontent.com$2',
            1
        )
        $moltenChanged = $true
        Write-Host "  [权限] 已在 Molten CSP connect-src 放行 GitHub 只读热更新域名" -ForegroundColor Gray
    }
    if ($moltenFresh) {
        $moltenInject = '    <script type="module" src="./grok-zh-hans-runtime.js"></script>'
        $moltenHtml = $moltenHtml -replace '(</body>)', ($moltenInject + "`n  `$1")
        $moltenChanged = $true
        Write-Host "  [注入] Molten/Glass 主界面 (molten\dist\renderer\index.html) 已启用汉化与主题引擎" -ForegroundColor Gray
    } else {
        Write-Host "  [更新] Molten/Glass 主界面运行时脚本已更新" -ForegroundColor Gray
    }
    if ($moltenChanged) {
        [System.IO.File]::WriteAllText($MoltenIndexPath, $moltenHtml, $Utf8NoBom)
    }
}

# 4. Update product.json checksum to prevent "corrupt installation" warning
Write-Host "`n[4/4] 正在同步更新 product.json 校验和 (避免损坏提示弹窗)..." -ForegroundColor Green
$ProductJsonPath = Join-Path $AppDir "resources\app\product.json"
if ($isFreshOrUpgraded) {
    Backup-File $ProductJsonPath "product.json" -ForceRefresh
} else {
    Backup-File $ProductJsonPath "product.json"
}

$newChecksum = Get-VSCodeChecksum $WorkbenchHtmlPath
$productRaw = [System.IO.File]::ReadAllText($ProductJsonPath, $Utf8NoBom)
$updatedProduct = [regex]::Replace(
    $productRaw,
    '("vs/code/electron-sandbox/workbench/workbench\.html"\s*:\s*")([^"]+)(")',
    ('${1}' + $newChecksum + '${3}')
)
[System.IO.File]::WriteAllText($ProductJsonPath, $updatedProduct, $Utf8NoBom)
Write-Host "  [校验] 新 SHA-256 校验和已同步: $newChecksum" -ForegroundColor Gray

Write-Host "`n====================================================" -ForegroundColor Cyan
Write-Host "  安装成功！请完全退出并重新启动 Grok Build。" -ForegroundColor Green
Write-Host "  如需恢复英文原版，请运行同目录下的 uninstall.ps1" -ForegroundColor Cyan
Write-Host "====================================================" -ForegroundColor Cyan
