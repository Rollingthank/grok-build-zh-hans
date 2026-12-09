#!/usr/bin/env bash
set -euo pipefail

# Grok Build (v3.33.38) 全局简体中文汉化包 + 原创 5 套主题 - macOS / Linux 安装脚本
# 用法:
#   bash install.sh
#   bash install.sh --app-dir "/Applications/Cursor.app"
#   bash install.sh --upgrade
#   bash install.sh --no-codesign

APP_DIR_ARG=""
DO_UPGRADE=0
NO_CODESIGN=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --app-dir)
      APP_DIR_ARG="${2:-}"
      shift 2
      ;;
    --upgrade)
      DO_UPGRADE=1
      shift
      ;;
    --no-codesign)
      NO_CODESIGN=1
      shift
      ;;
    -h|--help)
      echo "用法: bash install.sh [--app-dir <路径>] [--upgrade] [--no-codesign]"
      exit 0
      ;;
    *)
      echo "未知参数: $1" >&2
      exit 1
      ;;
  esac
done

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKUP_DIR="$SCRIPT_DIR/backup"
EXT_SRC_DIR="$SCRIPT_DIR/extension"
THEMES_EXT_SRC_DIR="$SCRIPT_DIR/themes-extension"
MAIN_I18N_SRC="$EXT_SRC_DIR/translations/main.i18n.json"
RUNTIME_JS_SRC="$SCRIPT_DIR/runtime/grok-zh-hans-runtime.js"
OS_NAME="$(uname -s)"

echo "===================================================="
echo "  Grok Build (v3.33.38) 全局汉化与主题套件 - 安装程序"
echo "===================================================="

if [[ "$DO_UPGRADE" -eq 1 ]]; then
  echo "[升级] 正在从 GitHub 拉取最新 Release 安装包..."
  TMP_ZIP="$(mktemp -t grok-zh-upgrade.XXXXXX.zip)"
  TMP_DIR="$(mktemp -d -t grok-zh-upgrade.XXXXXX)"
  cleanup_tmp() { rm -rf "$TMP_ZIP" "$TMP_DIR"; }
  trap cleanup_tmp EXIT

  ZIP_URL="$(curl -fsSL -H "User-Agent: grok-build-zh-hans-updater" \
    "https://api.github.com/repos/Rollingthank/grok-build-zh-hans/releases/latest" \
    | python3 -c "import sys,json; d=json.load(sys.stdin); assets=[a for a in d.get('assets',[]) if a.get('name','').endswith('.zip')]; print(assets[0]['browser_download_url'] if assets else '')")"

  if [[ -z "$ZIP_URL" ]]; then
    echo "[错误] 未能在最新 Release 中找到 .zip 安装包，请检查网络后重试。" >&2
    exit 1
  fi

  curl -fsSL "$ZIP_URL" -o "$TMP_ZIP"
  unzip -qo "$TMP_ZIP" -d "$TMP_DIR"
  for item in "$TMP_DIR"/*; do
    base="$(basename "$item")"
    if [[ "$base" != "backup" ]]; then
      cp -Rf "$item" "$SCRIPT_DIR/"
    fi
  done
  echo "  [更新] 已原地更新本地汉化包（已保留 backup 目录）"
fi

normalize_app_root() {
  local raw="$1"
  raw="${raw%/}"
  if [[ -f "$raw/product.json" ]]; then
    echo "$raw"
  elif [[ -f "$raw/Contents/Resources/app/product.json" ]]; then
    echo "$raw/Contents/Resources/app"
  elif [[ -f "$raw/resources/app/product.json" ]]; then
    echo "$raw/resources/app"
  else
    echo ""
  fi
}

resolve_app_root() {
  if [[ -n "$APP_DIR_ARG" ]]; then
    normalize_app_root "$APP_DIR_ARG"
    return
  fi

  local candidates=()
  if [[ "$OS_NAME" == "Darwin" ]]; then
    candidates=(
      "/Applications/Grok Build.app"
      "/Applications/Cursor.app"
      "$HOME/Applications/Grok Build.app"
      "$HOME/Applications/Cursor.app"
    )
  else
    candidates=(
      "/usr/share/cursor"
      "/opt/Cursor"
      "/opt/cursor"
      "$HOME/.local/share/cursor"
    )
  fi

  for c in "${candidates[@]}"; do
    local found
    found="$(normalize_app_root "$c")"
    if [[ -n "$found" ]]; then
      echo "$found"
      return
    fi
  done
  echo ""
}

APP_ROOT="$(resolve_app_root)"
if [[ -z "$APP_ROOT" ]]; then
  echo "[提示] 未能自动定位 Grok Build 安装目录。"
  read -r -p "请输入 Grok Build 安装路径（如 /Applications/Cursor.app）: " USER_APP_DIR
  APP_ROOT="$(normalize_app_root "$USER_APP_DIR")"
fi

if [[ -z "$APP_ROOT" || ! -f "$APP_ROOT/product.json" ]]; then
  echo "[错误] 未找到有效的 Grok Build 安装目录（缺少 product.json）。请使用 --app-dir 指定正确路径。" >&2
  exit 1
fi

echo "  [目标] 已定位应用资源目录: $APP_ROOT"

if pgrep -ix "Cursor" >/dev/null 2>&1 || pgrep -if "Grok Build" >/dev/null 2>&1; then
  echo "[提示] 检测到 Grok Build 正在运行，安装完成后请完全退出 (Cmd+Q) 并重新启动以使全部汉化与主题生效。"
fi

mkdir -p "$BACKUP_DIR"

backup_file() {
  local src="$1"
  local name="$2"
  local force="${3:-0}"
  local dst="$BACKUP_DIR/$name"
  if [[ -f "$src" ]] && [[ "$force" -eq 1 || ! -f "$dst" ]]; then
    cp -f "$src" "$dst"
    if [[ "$force" -eq 1 ]]; then
      echo "  [更新备份] $name (匹配当前新版本)"
    else
      echo "  [备份] $name"
    fi
  fi
}

calc_vscode_checksum() {
  openssl dgst -sha256 -binary "$1" | openssl base64 -A | tr -d '='
}

# 1. Deploy 100% NLS Language Pack & Native Themes
echo ""
echo "[1/4] 正在部署完整原生 NLS 简体中文语言包 (14,684 条 100% 覆盖) 与 5 套原创主题..."
EXT_ROOT="$HOME/.cursor/extensions"
mkdir -p "$EXT_ROOT"

UPDATED_EXISTING=0
shopt -s nullglob
for pack in "$EXT_ROOT"/ms-ceintl.vscode-language-pack-zh-hans-*; do
  if [[ -d "$pack" && -f "$pack/translations/main.i18n.json" ]]; then
    backup_file "$pack/translations/main.i18n.json" "existing_zh_main.i18n.json.$(basename "$pack")" 0
    cp -f "$MAIN_I18N_SRC" "$pack/translations/main.i18n.json"
    echo "  [更新] 已升级语言包: $(basename "$pack")"
    UPDATED_EXISTING=1
  fi
done
shopt -u nullglob

if [[ "$UPDATED_EXISTING" -eq 0 ]]; then
  rm -rf "$EXT_ROOT"/grok-build-local.grok-build-language-pack-zh-hans-*
  CUSTOM_PACK_DIR="$EXT_ROOT/grok-build-local.grok-build-language-pack-zh-hans-3.33.38"
  mkdir -p "$CUSTOM_PACK_DIR/translations"
  cp -f "$EXT_SRC_DIR/package.json" "$CUSTOM_PACK_DIR/package.json"
  cp -f "$MAIN_I18N_SRC" "$CUSTOM_PACK_DIR/translations/main.i18n.json"
  echo "  [安装] 已安装独立语言包: $CUSTOM_PACK_DIR"
fi

# Register 5 original native themes into built-in extensions dir
if [[ -f "$THEMES_EXT_SRC_DIR/package.json" ]]; then
  BUILTIN_THEMES_DIR="$APP_ROOT/extensions/theme-grok-build-zh"
  rm -rf "$BUILTIN_THEMES_DIR"
  cp -Rf "$THEMES_EXT_SRC_DIR" "$BUILTIN_THEMES_DIR"
  echo "  [主题] 已注册 5 套原创原生配色主题至内置扩展 (素笺/星雾/青岚/深空/暮炭)"
fi

# Ensure locale=zh-cn in ~/.cursor/argv.json
ARGV_PATH="$HOME/.cursor/argv.json"
mkdir -p "$HOME/.cursor"
if [[ -f "$ARGV_PATH" ]]; then
  backup_file "$ARGV_PATH" "argv.json" 0
  python3 - "$ARGV_PATH" <<'PYEOF'
import re, sys
p = sys.argv[1]
raw = open(p, encoding='utf-8').read()
if not re.search(r'"locale"\s*:\s*"zh-cn"', raw):
    if re.search(r'"locale"\s*:\s*"[^"]*"', raw):
        raw = re.sub(r'"locale"\s*:\s*"[^"]*"', '"locale": "zh-cn"', raw, count=1)
    else:
        raw = re.sub(r'(\{\s*)', r'\1\n\t"locale": "zh-cn",\n', raw, count=1)
    open(p, 'w', encoding='utf-8').write(raw)
PYEOF
  echo "  [配置] 已在 argv.json 中启用 zh-cn"
else
  printf '{\n\t"locale": "zh-cn"\n}\n' > "$ARGV_PATH"
  echo "  [配置] 已创建 argv.json 并启用 zh-cn"
fi

# Clear compiled language pack cache (clp)
if [[ "$OS_NAME" == "Darwin" ]]; then
  CLP_DIR="$HOME/Library/Application Support/Cursor/clp"
else
  CLP_DIR="$HOME/.config/Cursor/clp"
fi
if [[ -d "$CLP_DIR" ]]; then
  rm -rf "$CLP_DIR"
  echo "  [缓存] 已清理旧 NLS 语言包缓存 ($CLP_DIR)"
fi

# 2. Deploy Runtime UI Localization & Theme Engine
echo ""
echo "[2/4] 正在部署运行时 UI 汉化与主题引擎..."
WORKBENCH_DIR="$APP_ROOT/out/vs/code/electron-sandbox/workbench"
WORKBENCH_HTML="$WORKBENCH_DIR/workbench.html"
RUNTIME_JS_DST="$WORKBENCH_DIR/grok-zh-hans-runtime.js"

IS_FRESH_WB=0
if ! grep -q "grok-zh-hans-runtime\.js" "$WORKBENCH_HTML"; then
  IS_FRESH_WB=1
fi
backup_file "$WORKBENCH_HTML" "workbench.html" "$IS_FRESH_WB"
cp -f "$RUNTIME_JS_SRC" "$RUNTIME_JS_DST"
echo "  [部署] $RUNTIME_JS_DST"

# 3. Inject into workbench.html & Molten/Glass renderer index.html
echo ""
echo "[3/4] 正在安全注入 workbench.html 与 Molten/Glass 渲染入口..."
python3 - "$WORKBENCH_HTML" <<'PYEOF'
import re, sys
p = sys.argv[1]
html = open(p, encoding='utf-8').read()
tag = '<script src="./grok-zh-hans-runtime.js" type="module"></script>'
if re.search(r'<script\s+src="\./grok-zh-hans-runtime\.js"></script>', html):
    html = re.sub(r'<script\s+src="\./grok-zh-hans-runtime\.js"></script>', tag, html)
    open(p, 'w', encoding='utf-8').write(html)
    print('  [升级] 已将 workbench.html 运行时加载标签升级为 ES Module 模式')
elif 'grok-zh-hans-runtime.js' not in html:
    html = re.sub(r'(<script\s+src="\./workbench\.js"\s+type="module"></script>)', r'\1\n\t' + tag, html, count=1)
    open(p, 'w', encoding='utf-8').write(html)
    print('  [注入] workbench.html 已写入运行时加载标签')
else:
    print('  [跳过] workbench.html 已包含 ES Module 运行时加载标签')
PYEOF

MOLTEN_RENDERER_DIR="$APP_ROOT/molten/dist/renderer"
MOLTEN_INDEX="$MOLTEN_RENDERER_DIR/index.html"
if [[ -f "$MOLTEN_INDEX" ]]; then
  IS_FRESH_MOLTEN=0
  if ! grep -q "grok-zh-hans-runtime\.js" "$MOLTEN_INDEX"; then
    IS_FRESH_MOLTEN=1
  fi
  backup_file "$MOLTEN_INDEX" "molten_index.html" "$IS_FRESH_MOLTEN"
  cp -f "$RUNTIME_JS_SRC" "$MOLTEN_RENDERER_DIR/grok-zh-hans-runtime.js"
  python3 - "$MOLTEN_INDEX" <<'PYEOF'
import re, sys
p = sys.argv[1]
html = open(p, encoding='utf-8').read()
changed = False
if 'https://api.github.com' not in html:
    html = re.sub(r'(connect-src\s+[^;]+)(;)', r'\1 https://api.github.com https://raw.githubusercontent.com\2', html, count=1)
    changed = True
    print('  [权限] 已在 Molten CSP connect-src 放行 GitHub 只读热更新域名')
if 'grok-zh-hans-runtime.js' not in html:
    inject = '    <script type="module" src="./grok-zh-hans-runtime.js"></script>'
    html = html.replace('</body>', inject + '\n  </body>', 1)
    changed = True
    print('  [注入] Molten/Glass 主界面 (molten/dist/renderer/index.html) 已启用汉化与主题引擎')
else:
    print('  [更新] Molten/Glass 主界面运行时脚本已更新')
if changed:
    open(p, 'w', encoding='utf-8').write(html)
PYEOF
fi

# 4. Sync product.json SHA-256 checksum
echo ""
echo "[4/4] 正在同步更新 product.json 校验和 (避免损坏提示弹窗)..."
PRODUCT_JSON="$APP_ROOT/product.json"
backup_file "$PRODUCT_JSON" "product.json" "$IS_FRESH_WB"
NEW_CHECKSUM="$(calc_vscode_checksum "$WORKBENCH_HTML")"
python3 - "$PRODUCT_JSON" "$NEW_CHECKSUM" <<'PYEOF'
import re, sys
p, cs = sys.argv[1], sys.argv[2]
raw = open(p, encoding='utf-8').read()
updated = re.sub(
    r'("vs/code/electron-sandbox/workbench/workbench\.html"\s*:\s*")([^"]+)(")',
    r'\g<1>' + cs + r'\g<3>',
    raw,
    count=1,
)
open(p, 'w', encoding='utf-8').write(updated)
PYEOF
echo "  [校验] 新 SHA-256 校验和已同步: $NEW_CHECKSUM"

# 5. macOS ad-hoc codesign to prevent "App is damaged" gatekeeper error on Apple Silicon
if [[ "$OS_NAME" == "Darwin" && "$NO_CODESIGN" -eq 0 ]]; then
  APP_BUNDLE="${APP_ROOT%/Contents/Resources/app}"
  if [[ "$APP_BUNDLE" == *.app && -d "$APP_BUNDLE" ]]; then
    echo ""
    echo "[macOS] 正在对应用执行本地自签名 (codesign --force --deep --sign -)..."
    if codesign --force --deep --sign - "$APP_BUNDLE" >/dev/null 2>&1; then
      echo "  [签名] 本地自签名成功: $APP_BUNDLE"
    else
      echo "  [提示] 自动自签名未获得权限，若启动时提示应用已损坏，请手动执行："
      echo "         sudo codesign --force --deep --sign - \"$APP_BUNDLE\""
    fi
  fi
fi

echo ""
echo "===================================================="
echo "  安装成功！请完全退出 (Cmd+Q) 并重新启动 Grok Build。"
echo "  如需恢复英文原版，请运行同目录下的 bash uninstall.sh"
echo "===================================================="
