param(
    [string]$AppDir = ""
)

$ErrorActionPreference = "Stop"

function Resolve-GrokAppDir([string]$ExplicitDir) {
    if ($ExplicitDir) {
        return $ExplicitDir.Trim().Trim('"')
    }

    $candidates = New-Object System.Collections.Generic.List[string]
    $proc = Get-Process -Name "Cursor" -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($proc -and $proc.Path) {
        $candidates.Add((Split-Path -Parent $proc.Path))
    }

    $cmd = Get-Command cursor -ErrorAction SilentlyContinue
    if ($cmd -and $cmd.Source) {
        $binDir = Split-Path -Parent $cmd.Source
        $maybeRoot = Split-Path -Parent (Split-Path -Parent (Split-Path -Parent $binDir))
        if ($maybeRoot) { $candidates.Add($maybeRoot) }
    }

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

Write-Host "====================================================" -ForegroundColor Yellow
Write-Host "  Grok Build 全局汉化包 - 一键无痕还原程序" -ForegroundColor Yellow
Write-Host "====================================================" -ForegroundColor Yellow

if (-not (Test-Path $BackupDir)) {
    Write-Host "[提示] 未找到 backup 目录，可能尚未安装汉化包。" -ForegroundColor Red
    exit 1
}

$AppDir = Resolve-GrokAppDir $AppDir
if (-not $AppDir -or -not (Test-Path (Join-Path $AppDir "resources\app\product.json"))) {
    throw "未找到有效的 Grok Build 安装目录：$AppDir`n请使用参数 -AppDir 指定正确的安装路径。"
}
Write-Host "  [目标] 已定位安装目录: $AppDir" -ForegroundColor Gray

$WorkbenchDir = Join-Path $AppDir "resources\app\out\vs\code\electron-sandbox\workbench"
$WorkbenchHtmlPath = Join-Path $WorkbenchDir "workbench.html"
$RuntimeJsDst = Join-Path $WorkbenchDir "grok-zh-hans-runtime.js"
$ProductJsonPath = Join-Path $AppDir "resources\app\product.json"

# 1. Restore workbench.html & remove runtime js
if (Test-Path (Join-Path $BackupDir "workbench.html")) {
    Copy-Item -LiteralPath (Join-Path $BackupDir "workbench.html") -Destination $WorkbenchHtmlPath -Force
    Write-Host "  [还原] workbench.html" -ForegroundColor Green
}
if (Test-Path $RuntimeJsDst) {
    Remove-Item -LiteralPath $RuntimeJsDst -Force
    Write-Host "  [移除] grok-zh-hans-runtime.js" -ForegroundColor Green
}

# 1b. Restore Molten/Glass renderer index.html & remove runtime js
$MoltenRendererDir = Join-Path $AppDir "resources\app\molten\dist\renderer"
$MoltenIndexPath = Join-Path $MoltenRendererDir "index.html"
$MoltenRuntimeDst = Join-Path $MoltenRendererDir "grok-zh-hans-runtime.js"
if (Test-Path (Join-Path $BackupDir "molten_index.html")) {
    Copy-Item -LiteralPath (Join-Path $BackupDir "molten_index.html") -Destination $MoltenIndexPath -Force
    Write-Host "  [还原] molten\dist\renderer\index.html" -ForegroundColor Green
}
if (Test-Path $MoltenRuntimeDst) {
    Remove-Item -LiteralPath $MoltenRuntimeDst -Force
    Write-Host "  [移除] molten\dist\renderer\grok-zh-hans-runtime.js" -ForegroundColor Green
}

# 2. Restore product.json
if (Test-Path (Join-Path $BackupDir "product.json")) {
    Copy-Item -LiteralPath (Join-Path $BackupDir "product.json") -Destination $ProductJsonPath -Force
    Write-Host "  [还原] product.json" -ForegroundColor Green
}

# 3. Restore original NLS language pack files
$ExtRoot = Join-Path $env:USERPROFILE ".cursor\extensions"
$bakI18nFiles = Get-ChildItem -Path $BackupDir -Filter "existing_zh_main.i18n.json.*" -ErrorAction SilentlyContinue
foreach ($bf in $bakI18nFiles) {
    $packName = $bf.Name.Substring("existing_zh_main.i18n.json.".Length)
    $target = Join-Path $ExtRoot "$packName\translations\main.i18n.json"
    if (Test-Path (Split-Path -Parent $target)) {
        Copy-Item -LiteralPath $bf.FullName -Destination $target -Force
        Write-Host "  [还原] $packName\translations\main.i18n.json" -ForegroundColor Green
    }
}

Get-ChildItem -Path $ExtRoot -Directory -Filter "grok-build-local.grok-build-language-pack-zh-hans-*" -ErrorAction SilentlyContinue | ForEach-Object {
    Remove-Item -LiteralPath $_.FullName -Recurse -Force
    Write-Host "  [移除] $($_.FullName)" -ForegroundColor Green
}
Get-ChildItem -Path $ExtRoot -Directory -Filter "grok-build-local.grok-build-themes-*" -ErrorAction SilentlyContinue | ForEach-Object {
    Remove-Item -LiteralPath $_.FullName -Recurse -Force
    Write-Host "  [移除] $($_.FullName)" -ForegroundColor Green
}
$builtinThemesDir = Join-Path $AppDir "resources\app\extensions\theme-grok-build-zh"
if (Test-Path $builtinThemesDir) {
    Remove-Item -LiteralPath $builtinThemesDir -Recurse -Force
    Write-Host "  [移除] $builtinThemesDir" -ForegroundColor Green
}

# 4. Restore argv.json
$ArgvPath = Join-Path $env:USERPROFILE ".cursor\argv.json"
if (Test-Path (Join-Path $BackupDir "argv.json")) {
    Copy-Item -LiteralPath (Join-Path $BackupDir "argv.json") -Destination $ArgvPath -Force
    Write-Host "  [还原] argv.json" -ForegroundColor Green
}

# 5. Clear clp cache
$ClpDir = Join-Path $env:APPDATA "Cursor\clp"
if (Test-Path $ClpDir) {
    Remove-Item -LiteralPath $ClpDir -Recurse -Force -ErrorAction SilentlyContinue
    Write-Host "  [缓存] 已清理 NLS 语言包缓存" -ForegroundColor Green
}

Write-Host "`n====================================================" -ForegroundColor Yellow
Write-Host "  已 100% 无痕还原！请重启 Grok Build。" -ForegroundColor Green
Write-Host "====================================================" -ForegroundColor Yellow
