#!/usr/bin/env bash
set -euo pipefail

# Grok Build 全局汉化与主题套件 - macOS / Linux 一键无痕还原脚本
# 用法:
#   bash uninstall.sh
#   bash uninstall.sh --app-dir "/Applications/Cursor.app"

APP_DIR_ARG=""
NO_CODESIGN=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --app-dir)
      APP_DIR_ARG="${2:-}"
      shift 2
      ;;
    --no-codesign)
      NO_CODESIGN=1
      shift
      ;;
    -h|--help)
      echo "用法: bash uninstall.sh [--app-dir <路径>] [--no-codesign]"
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
OS_NAME="$(uname -s)"

echo "===================================================="
echo "  Grok Build 全局汉化与主题套件 - 一键无痕还原程序"
echo "===================================================="

if [[ ! -d "$BACKUP_DIR" ]]; then
  echo "[提示] 未找到 backup 目录，可能尚未安装汉化包。" >&2
  exit 1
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
  read -r -p "请输入 Grok Build 安装路径（如 /Applications/Cursor.app）: " USER_APP_DIR
  APP_ROOT="$(normalize_app_root "$USER_APP_DIR")"
fi

if [[ -z "$APP_ROOT" || ! -f "$APP_ROOT/product.json" ]]; then
  echo "[错误] 未找到有效的 Grok Build 安装目录（缺少 product.json）。" >&2
  exit 1
fi

echo "  [目标] 已定位应用资源目录: $APP_ROOT"

# 1. Restore workbench.html & remove runtime js
WORKBENCH_DIR="$APP_ROOT/out/vs/code/electron-sandbox/workbench"
if [[ -f "$BACKUP_DIR/workbench.html" ]]; then
  cp -f "$BACKUP_DIR/workbench.html" "$WORKBENCH_DIR/workbench.html"
  echo "  [还原] workbench.html"
fi
if [[ -f "$WORKBENCH_DIR/grok-zh-hans-runtime.js" ]]; then
  rm -f "$WORKBENCH_DIR/grok-zh-hans-runtime.js"
  echo "  [移除] workbench/grok-zh-hans-runtime.js"
fi

# 1b. Restore Molten/Glass renderer index.html & remove runtime js
MOLTEN_RENDERER_DIR="$APP_ROOT/molten/dist/renderer"
if [[ -f "$BACKUP_DIR/molten_index.html" && -d "$MOLTEN_RENDERER_DIR" ]]; then
  cp -f "$BACKUP_DIR/molten_index.html" "$MOLTEN_RENDERER_DIR/index.html"
  echo "  [还原] molten/dist/renderer/index.html"
fi
if [[ -f "$MOLTEN_RENDERER_DIR/grok-zh-hans-runtime.js" ]]; then
  rm -f "$MOLTEN_RENDERER_DIR/grok-zh-hans-runtime.js"
  echo "  [移除] molten/dist/renderer/grok-zh-hans-runtime.js"
fi

# 2. Restore product.json
if [[ -f "$BACKUP_DIR/product.json" ]]; then
  cp -f "$BACKUP_DIR/product.json" "$APP_ROOT/product.json"
  echo "  [还原] product.json"
fi

# 3. Restore NLS language packs & remove built-in themes extension
EXT_ROOT="$HOME/.cursor/extensions"
shopt -s nullglob
for bf in "$BACKUP_DIR"/existing_zh_main.i18n.json.*; do
  pack_name="${bf##*existing_zh_main.i18n.json.}"
  target="$EXT_ROOT/$pack_name/translations/main.i18n.json"
  if [[ -d "$(dirname "$target")" ]]; then
    cp -f "$bf" "$target"
    echo "  [还原] $pack_name/translations/main.i18n.json"
  fi
done
for d in "$EXT_ROOT"/grok-build-local.grok-build-language-pack-zh-hans-* "$EXT_ROOT"/grok-build-local.grok-build-themes-*; do
  rm -rf "$d"
  echo "  [移除] $d"
done
shopt -u nullglob

if [[ -d "$APP_ROOT/extensions/theme-grok-build-zh" ]]; then
  rm -rf "$APP_ROOT/extensions/theme-grok-build-zh"
  echo "  [移除] $APP_ROOT/extensions/theme-grok-build-zh"
fi

# 4. Restore argv.json
if [[ -f "$BACKUP_DIR/argv.json" ]]; then
  cp -f "$BACKUP_DIR/argv.json" "$HOME/.cursor/argv.json"
  echo "  [还原] argv.json"
fi

# 5. Clear clp cache
if [[ "$OS_NAME" == "Darwin" ]]; then
  CLP_DIR="$HOME/Library/Application Support/Cursor/clp"
else
  CLP_DIR="$HOME/.config/Cursor/clp"
fi
if [[ -d "$CLP_DIR" ]]; then
  rm -rf "$CLP_DIR"
  echo "  [缓存] 已清理 NLS 语言包缓存"
fi

if [[ "$OS_NAME" == "Darwin" && "$NO_CODESIGN" -eq 0 ]]; then
  APP_BUNDLE="${APP_ROOT%/Contents/Resources/app}"
  if [[ "$APP_BUNDLE" == *.app && -d "$APP_BUNDLE" ]]; then
    codesign --force --deep --sign - "$APP_BUNDLE" >/dev/null 2>&1 || true
  fi
fi

echo ""
echo "===================================================="
echo "  已 100% 无痕还原！请重启 Grok Build。"
echo "===================================================="
