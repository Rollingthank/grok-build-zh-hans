import json
import os
import re
import glob
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from themes_data import THEMES, build_vscode_theme_json

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BASE, 'source_snapshot')
WORK = os.path.join(BASE, 'work')
DIST = os.path.join(BASE, 'dist')
EXT_DIR = os.path.join(DIST, 'extension')
EXT_TRANS_DIR = os.path.join(EXT_DIR, 'translations')
THEMES_EXT_DIR = os.path.join(DIST, 'themes-extension')
THEMES_JSON_DIR = os.path.join(THEMES_EXT_DIR, 'themes')
RUNTIME_DIR = os.path.join(DIST, 'runtime')

os.makedirs(EXT_TRANS_DIR, exist_ok=True)
os.makedirs(THEMES_JSON_DIR, exist_ok=True)
os.makedirs(RUNTIME_DIR, exist_ok=True)

# 1. Load all translated chunks and reconstruct en -> zh master dictionary
master_en2zh = {}

# Load reused official translations first
reused = json.load(open(os.path.join(WORK, 'reused_zh.json'), encoding='utf-8'))
master_en2zh.update(reused)

skipped = json.load(open(os.path.join(WORK, 'skipped_zh.json'), encoding='utf-8'))
master_en2zh.update(skipped)

chunk_files = sorted(glob.glob(os.path.join(WORK, 'chunks', 'chunk_*.json')))
total_chunk_items = 0
placeholder_issues = []

for cf in chunk_files:
    bn = os.path.basename(cf).replace('.json', '_zh.json')
    zf = os.path.join(WORK, 'translated', bn)
    assert os.path.exists(zf), f'Missing translated file: {zf}'
    en_map = json.load(open(cf, encoding='utf-8'))
    zh_map = json.load(open(zf, encoding='utf-8'))
    assert set(en_map.keys()) == set(zh_map.keys()), f'Key mismatch in {bn}'
    for k, en in en_map.items():
        zh = zh_map[k]
        # Verify {0}, {1}, ... placeholders
        en_ph = sorted(re.findall(r'\{\d+\}', en))
        zh_ph = sorted(re.findall(r'\{\d+\}', zh))
        if en_ph != zh_ph:
            placeholder_issues.append((bn, k, en, zh))
            # Safe fallback to original if placeholder broken
            zh = en
        master_en2zh[en] = zh
        total_chunk_items += 1

print(f'Loaded {total_chunk_items} translated items from {len(chunk_files)} chunks.')
print(f'Placeholder issues: {len(placeholder_issues)}')
for iss in placeholder_issues[:10]:
    print('  ISSUE:', iss)

# Curated high-priority overrides for Settings multi-level menus, top menus, and common UI labels
CURATED_OVERRIDES = {
    'You have {0} in Projects credits waiting': '您有 {0} 的项目额度待使用',
    'Use your credits to run parallel cloud agents in a Project.': '使用您的额度在项目中并行运行云端智能体。',
    'Start a Project': '创建项目',
    'Dismiss': '忽略',
    'General': '常规',
    'VS Code Settings': 'VS Code 设置',
    'Appearance': '外观',
    'Fun': '趣味功能',
    'Plan & Usage': '套餐与用量',
    'Agents': '智能体',
    'Agent': '智能体',
    'Remote Control': '远程控制',
    'Browser & Network': '浏览器与网络',
    'Tab': 'Tab 补全',
    'Models': '模型',
    'Voice': '语音',
    'Source Control': '源代码管理',
    'Rules, Skills, Subagents': '规则、技能与子智能体',
    'Plugins': '插件',
    'Customize': '自定义',
    'Code Intelligence': '代码智能',
    'Tools & MCPs': '工具与 MCP',
    'Hooks': '钩子',
    'Beta': '测试版功能',
    'Network': '网络',
    'Cloud Agents': '云端智能体',
    'Worktrees': '工作树',
    'Developer': '开发者',
    'Docs': '文档',
    'Contact': '联系我们',
    'Cursor Settings': 'Grok Build 设置',
    'Grok Build Settings': 'Grok Build 设置',
    'Settings': '设置',
    'Search settings': '搜索设置',
    'Search settings...': '搜索设置...',
    'Search models': '搜索模型',
    'Search models...': '搜索模型...',
    'Search': '搜索',
    'Search...': '搜索...',
    'Enabled': '已启用',
    'Disabled': '已禁用',
    'Enable': '启用',
    'Disable': '禁用',
    'On': '开启',
    'Off': '关闭',
    'Default': '默认',
    'Custom': '自定义',
    'System': '跟随系统',
    'Light': '浅色',
    'Dark': '深色',
    'Auto': '自动',
    'Always': '始终',
    'Never': '从不',
    'Ask': '询问',
    'Allow': '允许',
    'Deny': '拒绝',
    'Save': '保存',
    'Cancel': '取消',
    'Close': '关闭',
    'Done': '完成',
    'Reset': '重置',
    'Reset to Default': '恢复默认',
    'Delete': '删除',
    'Remove': '移除',
    'Add': '添加',
    'Edit': '编辑',
    'Copy': '复制',
    'Copied': '已复制',
    'Refresh': '刷新',
    'Reload': '重新加载',
    'Manage': '管理',
    'Configure': '配置',
    'Open': '打开',
    'View': '查看',
    'Learn more': '了解更多',
    'Learn More': '了解更多',
    'Sign In': '登录',
    'Sign Out': '退出登录',
    'Log In': '登录',
    'Log Out': '退出登录',
    'Upgrade': '升级',
    'Account': '账户',
    'Preferences': '首选项',
    'Keyboard Shortcuts': '键盘快捷方式',
    'Editor Settings': '编辑器设置',
    'Notifications': '通知',
    'Layout': '布局',
    'Startup': '启动',
    'Privacy': '隐私',
    'Security': '安全',
    'Billing': '账单',
    'Usage': '用量',
    'Extensions': '扩展',
    'Terminal': '终端',
    'Editor': '编辑器',
    'Files': '文件',
    'Workspace': '工作区',
    'User': '用户',
    'Global': '全局',
    'Project': '项目',
    'Team': '团队',
    'Local': '本地',
    'Cloud': '云端',
    'Advanced': '高级',
    'Experimental': '实验性功能',
    'All': '全部',
    'None': '无',
    'Active': '已激活',
    'Inactive': '未激活',
    'Connected': '已连接',
    'Disconnected': '未连接',
    'Connecting...': '正在连接...',
    'Loading...': '正在加载...',
    'Saving...': '正在保存...',
    'New': '新建',
    'Create': '创建',
    'Import': '导入',
    'Export': '导出',
    'Install': '安装',
    'Uninstall': '卸载',
    'Update': '更新',
    'Apply': '应用',
    'Confirm': '确认',
    'Continue': '继续',
    'Back': '返回',
    'Next': '下一步',
    'Previous': '上一步',
    'Skip': '跳过',
    'Dismiss': '忽略',
    'Retry': '重试',
    'Clear': '清除',
    'Clear All': '全部清除',
    'Select All': '全选',
    'Show More': '显示更多',
    'Show Less': '收起',
    'Expand': '展开',
    'Collapse': '折叠',
    'Filter': '筛选',
    'Sort': '排序',
    'Details': '详情',
    'Overview': '概览',
    'History': '历史记录',
    'Logs': '日志',
    'Status': '状态',
    'Help': '帮助',
    'Feedback': '反馈',
    'Report Bug': '报告问题',
    'Version': '版本',
    'About': '关于',
}
master_en2zh.update(CURATED_OVERRIDES)

# 2. Build 100% complete NLS main.i18n.json
LEGACY_PLACEHOLDER_FIXES = {
    ('vs/editor/common/standaloneStrings', 'chatEditing.navigation'): '在编辑器中的编辑之间导航：上一个{0}、下一个{1}，并对当前更改执行接受{2}、拒绝{3}或查看差异{4}。',
    ('vs/editor/contrib/gotoError/browser/gotoErrorWidget', 'marker aria'): '{0}，位于 {1}。',
    ('vs/editor/contrib/hover/browser/markdownHoverParticipant', 'stopped rendering'): '出于性能考虑，已暂停渲染过长的行。可通过 `editor.stopRenderingLineAfter` 配置此设置。',
    ('vs/editor/contrib/hover/browser/markdownHoverParticipant', 'too many characters'): '出于性能考虑，已跳过过长行的词法分析。可通过 `editor.maxTokenizationLineLength` 配置此设置。',
    ('vs/platform/extensionManagement/common/abstractExtensionManagementService', 'notFoundCompatibleDependency'): '无法安装“{0}”扩展，因为它与当前版本的 {1}（版本 {2}，VS Code 版本 {3}）不兼容。',
    ('vs/platform/extensionManagement/node/extensionManagementService', 'restartCode'): '请在重新安装 {0} 之前重新启动 {1}。',
    ('vs/platform/externalTerminal/node/externalTerminalService', 'console.title'): '{0} 控制台',
    ('vs/platform/telemetry/common/telemetryService', 'telemetry.docsStatement'): '详细了解 [隐私政策]({0}) 和 [安全说明]({1})。',
    ('vs/workbench/api/browser/statusBarExtensionPoint', 'text'): "要为该条目显示的文本。可使用 `$(<name>)` 语法在文本中嵌入图标，例如 'Hello $(globe)!'",
    ('vs/workbench/browser/workbench.contribution', 'workbench.editor.editorActionsLocation.titleBar'): '在窗口标题栏中显示编辑器操作。',
    ('vs/workbench/browser/workbench.contribution', 'navigationControlEnabled'): '控制是否在标题栏中显示导航控件。',
    ('vs/workbench/browser/workbench.contribution', 'layoutControlEnabled'): '控制是否在标题栏中显示布局控件。',
    ('vs/workbench/browser/workbench.contribution', 'appName'): '`${appName}`：例如 {0}。',
    ('vs/workbench/browser/workbench.contribution', 'window.commandCenter'): '将命令启动器与窗口标题一起显示。',
    ('vs/workbench/browser/workbench.contribution', 'window.menuBarVisibility.compact'): '菜单将在侧边栏中显示为紧凑按钮。当 {0} 为 {1} 时将忽略此值。',
    ('vs/workbench/contrib/comments/browser/commentsAccessibility', 'escape'): '- 关闭评论 (Escape)',
    ('vs/workbench/contrib/extensions/browser/extensionsActions', 'deprecated with alternate settings message'): '此扩展已弃用，因为该功能现已内置于 {0}。',
    ('vs/workbench/contrib/extensions/browser/extensionsActions', 'deprecated with alternate settings tooltip'): '此扩展已弃用，因为该功能现已内置于 {1}。配置这些 {0} 以使用此功能。',
    ('vs/workbench/contrib/files/browser/files.contribution', 'explorer.autoRevealExclude.when'): '对匹配文件的同级项进行额外检查。使用 $(basename) 作为匹配文件名的变量。',
    ('vs/workbench/contrib/mcp/common/mcpConfiguration', 'mcp.discovery.source.cursor-global'): '{0}（全局）',
    ('vs/workbench/contrib/mcp/common/mcpConfiguration', 'mcp.discovery.source.cursor-workspace'): '{0}（工作区）',
    ('vs/workbench/contrib/mcp/common/mcpRegistry', 'mcp.trust.details'): '{0} 从 {1} (`{2}`) 发现了模型上下文协议 (MCP) 服务器。{0} 可以在对话中使用它们的能力。\n\n是否允许运行来自 {3} 的 MCP 服务器？',
    ('vs/workbench/contrib/notebook/browser/contrib/cellDiagnostics/diagnosticCellStatusBarContrib', 'notebook.cell.status.diagnostic'): '快速操作 {0}',
    ('vs/workbench/contrib/scm/browser/scmHistoryViewPane', 'scmGraphViewOutdated'): '请使用刷新操作 ($(refresh)) 刷新图形。',
    ('vs/workbench/contrib/share/browser/share.contribution', 'experimental.share.enabled'): '控制是否启用实验性的“共享”命令。',
    ('vs/workbench/contrib/tasks/browser/abstractTaskService', 'TerminateAction.noProcess'): '已启动的进程不再存在。如果任务生成了后台任务，退出 {0} 可能会导致出现孤立进程。',
    ('vs/workbench/contrib/terminal/browser/terminalView', 'terminal.monospaceOnly'): '终端仅支持等宽字体。如果这是新安装的字体，请确保重新启动 {0}。',
    ('vs/workbench/contrib/terminalContrib/suggest/common/terminalSuggestConfiguration', 'suggest.enabled'): '当 {1} 设置为 {2} 时，为受支持的 Shell ({0}) 启用终端 IntelliSense 建议（预览）。',
    ('vs/workbench/services/auxiliaryWindow/browser/auxiliaryWindowService', 'unableToOpenWindowDetail'): '为避免将来再次出现此问题，请确保允许此网站打开弹出窗口。',
    ('vs/workbench/services/textfile/browser/textFileService', 'fileBinaryError'): '{0}',
    ('vs/workbench/services/userDataProfile/browser/userDataProfileManagement', 'reload message'): '切换配置文件需要重新加载 {0}。',
}

keys = json.load(open(os.path.join(SRC, 'nls.keys.json'), encoding='utf-8'))
msgs = json.load(open(os.path.join(SRC, 'nls.messages.json'), encoding='utf-8'))
existing_lp = json.load(open(os.path.join(SRC, 'existing_zh_main.i18n.json'), encoding='utf-8'))
contents = existing_lp.get('contents', {})

# Also build official en->zh for runtime dictionary enrichment
official_en2zh = {}

filled_count = 0
still_missing = 0
idx = 0
for mod, ks in keys:
    if mod not in contents:
        contents[mod] = {}
    mod_map = contents[mod]
    for k in ks:
        key_name = k['key'] if isinstance(k, dict) else k
        eng = msgs[idx]
        if (mod, key_name) in LEGACY_PLACEHOLDER_FIXES:
            mod_map[key_name] = LEGACY_PLACEHOLDER_FIXES[(mod, key_name)]
            filled_count += 1
        elif key_name in mod_map:
            if isinstance(mod_map[key_name], str) and eng not in official_en2zh:
                official_en2zh[eng] = mod_map[key_name]
        else:
            if eng in master_en2zh:
                mod_map[key_name] = master_en2zh[eng]
                filled_count += 1
            else:
                mod_map[key_name] = eng
                still_missing += 1
        idx += 1

existing_lp['contents'] = contents
out_main_i18n = os.path.join(EXT_TRANS_DIR, 'main.i18n.json')
json.dump(existing_lp, open(out_main_i18n, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(f'NLS main.i18n.json built: total={idx}, newly_filled={filled_count}, still_missing={still_missing}')

# Write extension package.json
ext_pkg = {
    "name": "grok-build-language-pack-zh-hans",
    "displayName": "Grok Build 中文(简体) 全局语言包",
    "description": "Grok Build 3.33.38 (VS Code 1.147.0) 完整简体中文语言包，覆盖全部菜单、设置与 Glass/Agent 界面",
    "version": "3.33.38",
    "publisher": "grok-build-local",
    "engines": {
        "vscode": "^1.100.0"
    },
    "categories": [
        "Language Packs"
    ],
    "contributes": {
        "localizations": [
            {
                "languageId": "zh-cn",
                "languageName": "Chinese Simplified",
                "localizedLanguageName": "中文(简体)",
                "translations": [
                    {
                        "id": "vscode",
                        "path": "./translations/main.i18n.json"
                    }
                ]
            }
        ]
    }
}
json.dump(ext_pkg, open(os.path.join(EXT_DIR, 'package.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)

# Write standalone original themes extension (5 native VS Code Color Themes)
theme_contributes = []
for th in THEMES:
    rel_path = f"./themes/grok-build-{th['id']}.json"
    out_theme_path = os.path.join(THEMES_JSON_DIR, f"grok-build-{th['id']}.json")
    json.dump(build_vscode_theme_json(th), open(out_theme_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    theme_contributes.append({
        "label": th["label"],
        "uiTheme": th["uiTheme"],
        "path": rel_path,
    })

themes_ext_pkg = {
    "name": "grok-build-themes",
    "displayName": "Grok Build 原创主题套件 (素笺/星雾/青岚/深空/暮炭)",
    "description": "Grok Build 原创 5 套配色主题（素笺、星雾、青岚、深空、暮炭），完整支持代码高亮与界面语义配色",
    "version": "3.33.38",
    "publisher": "grok-build-local",
    "engines": {
        "vscode": "^1.100.0"
    },
    "categories": [
        "Themes"
    ],
    "contributes": {
        "themes": theme_contributes
    }
}
json.dump(themes_ext_pkg, open(os.path.join(THEMES_EXT_DIR, 'package.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print(f'Native VS Code themes built: {len(theme_contributes)} presets -> {THEMES_EXT_DIR}')

# 3. Build Runtime DOM UI Dictionary (Hardcoded React/Glass UI + Curated + clean short NLS menu/button labels)
hardcoded_ui = json.load(open(os.path.join(WORK, 'hardcoded_ui.json'), encoding='utf-8'))

runtime_dict = {}

# Add curated overrides first
for en, zh in CURATED_OVERRIDES.items():
    runtime_dict[en] = zh

# Add all hardcoded UI strings that have a Chinese translation different from English
for item in hardcoded_ui:
    en = item['en'].strip()
    if not en:
        continue
    zh = master_en2zh.get(item['en']) or master_en2zh.get(en)
    if zh and zh != en and re.search(r'[\u4e00-\u9fff]', zh):
        # Skip single very short ambiguous words that might appear as code/model tokens
        if en in {'AI', 'UI', 'OS', 'ID', 'IP', 'OK', 'PR', 'PRs', 'MCP', 'CLI', 'API', 'SDK', 'SSH', 'WSL', 'Git', 'Tab', 'Pro', 'Max', 'MAX', 'Fast', 'Slow'}:
            if en != 'Tab':
                continue
        runtime_dict[en] = zh.strip()

# Also add clean short menu/command/glass labels from missing_nls (no {0} placeholders, no && mnemonics)
missing_nls = json.load(open(os.path.join(WORK, 'missing_nls.json'), encoding='utf-8'))
for item in missing_nls:
    en = item['en']
    if '{0}' in en or '{1}' in en or '&&' in en or '\n' in en:
        continue
    en_s = en.strip()
    if len(en_s) < 2 or len(en_s) > 220:
        continue
    zh = master_en2zh.get(en)
    if zh and zh != en and re.search(r'[\u4e00-\u9fff]', zh):
        if en_s not in runtime_dict:
            runtime_dict[en_s] = zh.strip()

# Remove overly generic single-letter or risky keys
for risky in ['A', 'I', 'In', 'To', 'By', 'Or', 'At', 'Of', 'Up', 'Go', 'No', 'Do', 'Be', 'If', 'As', 'Is', 'It', 'My', 'Us', 'We', 'He', 'Me']:
    runtime_dict.pop(risky, None)

print(f'Runtime DOM UI dictionary entries: {len(runtime_dict)}')

# 4. Generate self-contained grok-zh-hans-runtime.js
runtime_js_template = r'''/* Grok Build Global Simplified Chinese Runtime Localization Layer (v3.33.38)
 * Covers all hardcoded React/SolidJS UI (Settings multi-level menus, Customize, Agents, Models, Glass UI).
 * Strictly skips code editors, terminals, code blocks, file trees, and user input values.
 */
(function () {
  'use strict';
  if (window.__GROK_ZH_HANS_ACTIVE__) return;
  window.__GROK_ZH_HANS_ACTIVE__ = true;

  const DICT = __DICT_JSON__;
  let THEMES = __THEMES_JSON__;
  const BUILTIN_VERSION = '3.33.38';
  const GITHUB_REPO = 'Rollingthank/grok-build-zh-hans';
  const THEME_STORAGE_KEY = 'grok-zh-hans:theme';
  const LANG_STORAGE_KEY = 'grok-zh-hans:lang';
  const HOT_PATCH_KEY = 'grok-zh-hans:hot-patch';
  const LAST_CHECK_KEY = 'grok-zh-hans:last-check';

  let activeVersion = BUILTIN_VERSION;
  let latestRemoteVersion = null;
  let latestRemoteUrl = null;
  let updateState = 'idle'; // idle | checking | latest | available | updating | updated | error
  let updateMessage = '';
  let lastCheckedAt = '';

  function compareVersions(a, b) {
    const pa = String(a || '').replace(/^v/i, '').split(/[.-]/).map((x) => (/^\d+$/.test(x) ? parseInt(x, 10) : x));
    const pb = String(b || '').replace(/^v/i, '').split(/[.-]/).map((x) => (/^\d+$/.test(x) ? parseInt(x, 10) : x));
    const len = Math.max(pa.length, pb.length);
    for (let i = 0; i < len; i++) {
      const va = pa[i] === undefined ? 0 : pa[i];
      const vb = pb[i] === undefined ? 0 : pb[i];
      if (va === vb) continue;
      if (typeof va === 'number' && typeof vb === 'number') return va > vb ? 1 : -1;
      return String(va) > String(vb) ? 1 : -1;
    }
    return 0;
  }

  function formatNow() {
    const d = new Date();
    const pad = (n) => String(n).padStart(2, '0');
    return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`;
  }

  function mergeHotPatchObject(patch) {
    if (!patch || typeof patch !== 'object') return false;
    if (patch.dict && typeof patch.dict === 'object') {
      Object.assign(DICT, patch.dict);
    }
    if (Array.isArray(patch.themes) && patch.themes.length > 0) {
      THEMES = patch.themes;
    }
    if (patch.version) {
      activeVersion = String(patch.version).replace(/^v/i, '');
    }
    return true;
  }

  // Hydrate persisted hot-patch on startup if >= builtin version
  try {
    lastCheckedAt = localStorage.getItem(LAST_CHECK_KEY) || '';
    const cachedRaw = localStorage.getItem(HOT_PATCH_KEY);
    if (cachedRaw) {
      const cached = JSON.parse(cachedRaw);
      if (cached && cached.version && compareVersions(cached.version, BUILTIN_VERSION) >= 0) {
        mergeHotPatchObject(cached);
      } else {
        localStorage.removeItem(HOT_PATCH_KEY);
      }
    }
  } catch (_) {}

  let currentLang = 'zh';
  let currentTheme = 'native';
  try {
    const savedLang = localStorage.getItem(LANG_STORAGE_KEY);
    if (savedLang === 'en' || savedLang === 'zh') currentLang = savedLang;
    const savedTheme = localStorage.getItem(THEME_STORAGE_KEY);
    if (savedTheme && (savedTheme === 'native' || THEMES.some((t) => t.id === savedTheme))) {
      currentTheme = savedTheme;
    }
  } catch (_) {}

  // Dynamic template patterns for parameterized UI labels
  const PATTERNS = [
    [/^Show (\d+) more$/i, '显示其余 $1 项'],
    [/^Hide (\d+) more$/i, '隐藏其余 $1 项'],
    [/^(\d+) selected$/i, '已选择 $1 项'],
    [/^(\d+) enabled$/i, '已启用 $1 项'],
    [/^(\d+) disabled$/i, '已禁用 $1 项'],
    [/^(\d+) active$/i, '$1 个已激活'],
    [/^(\d+) models? enabled$/i, '已启用 $1 个模型'],
    [/^(\d+) models?$/i, '$1 个模型'],
    [/^(\d+) rules?$/i, '$1 条规则'],
    [/^(\d+) skills?$/i, '$1 个技能'],
    [/^(\d+) tools?$/i, '$1 个工具'],
    [/^(\d+) servers?$/i, '$1 个服务器'],
    [/^(\d+) plugins?$/i, '$1 个插件'],
    [/^(\d+) hooks?$/i, '$1 个钩子'],
    [/^(\d+) agents?$/i, '$1 个智能体'],
    [/^(\d+) files?$/i, '$1 个文件'],
    [/^(\d+) items?$/i, '$1 项'],
    [/^(\d+) results?$/i, '$1 条结果'],
    [/^Showing (\d+) of (\d+)$/i, '显示 $1 / $2'],
    [/^Updated (\d+) seconds? ago$/i, '$1 秒前更新'],
    [/^Updated (\d+) minutes? ago$/i, '$1 分钟前更新'],
    [/^Updated (\d+) hours? ago$/i, '$1 小时前更新'],
    [/^Updated (\d+) days? ago$/i, '$1 天前更新'],
    [/^(\d+) seconds? ago$/i, '$1 秒前'],
    [/^(\d+) minutes? ago$/i, '$1 分钟前'],
    [/^(\d+) hours? ago$/i, '$1 小时前'],
    [/^(\d+) days? ago$/i, '$1 天前'],
    [/^Version (.+)$/i, '版本 $1'],
    [/^Search (.+)\.\.\.$/i, (m, g1) => {
      const sub = DICT[g1] || DICT[g1.charAt(0).toUpperCase() + g1.slice(1)];
      return sub ? `搜索${sub}...` : m;
    }],
  ];

  // Skip selectors: never touch code editors, terminals, code blocks, file names, or editable areas
  const SKIP_SELECTOR = [
    '.monaco-editor',
    '.monaco-diff-editor',
    '.view-lines',
    '.view-line',
    '.xterm',
    '.terminal-wrapper',
    '.explorer-folders-view .label-name',
    '.tabs-container .label-name',
    'pre',
    'code',
    'script',
    'style',
    'svg',
    'canvas',
    'textarea',
    '[contenteditable="true"]',
    '[data-grok-i18n-skip="1"]',
    '[data-grok-theme-ui="1"]',
  ].join(',');

  function shouldSkipElement(el) {
    if (!el || el.nodeType !== 1) return false;
    const tag = el.tagName;
    if (tag === 'SCRIPT' || tag === 'STYLE' || tag === 'SVG' || tag === 'CANVAS' || tag === 'PRE' || tag === 'CODE' || tag === 'TEXTAREA') {
      return true;
    }
    try {
      if (el.closest && el.closest(SKIP_SELECTOR)) return true;
    } catch (_) {}
    return false;
  }

  function lookup(raw) {
    if (!raw || raw.length < 2 || raw.length > 360) return null;
    // Fast skip if no ASCII letter
    if (!/[A-Za-z]/.test(raw)) return null;
    // Fast skip if already mostly Chinese
    if (/[\u4e00-\u9fff]/.test(raw) && !/[A-Za-z]{4,}/.test(raw)) return null;

    const trimmed = raw.trim();
    if (!trimmed) return null;

    let hit = DICT[trimmed];
    if (hit) {
      return raw.replace(trimmed, hit);
    }

    // Try stripping trailing colon or ellipsis
    if (trimmed.endsWith(':')) {
      const base = trimmed.slice(0, -1).trim();
      hit = DICT[base];
      if (hit) return raw.replace(trimmed, hit + '：');
    } else if (trimmed.endsWith('...')) {
      const base = trimmed.slice(0, -3).trim();
      hit = DICT[base];
      if (hit) return raw.replace(trimmed, hit + '...');
    } else if (trimmed.endsWith('…')) {
      const base = trimmed.slice(0, -1).trim();
      hit = DICT[base];
      if (hit) return raw.replace(trimmed, hit + '…');
    }

    // Try dynamic patterns
    for (let i = 0; i < PATTERNS.length; i++) {
      const [re, rep] = PATTERNS[i];
      if (re.test(trimmed)) {
        const out = trimmed.replace(re, rep);
        if (out !== trimmed) return raw.replace(trimmed, out);
      }
    }

    return null;
  }

  const translatedTextCache = new WeakMap();
  const originalTextMap = new WeakMap();
  const originalAttrMap = new WeakMap();

  function translateTextNode(node) {
    if (currentLang !== 'zh') return;
    const val = node.nodeValue;
    if (!val) return;
    if (translatedTextCache.get(node) === val) return;
    const parent = node.parentElement;
    if (parent && shouldSkipElement(parent)) return;

    const translated = lookup(val);
    if (translated && translated !== val) {
      if (!originalTextMap.has(node)) {
        originalTextMap.set(node, val);
      }
      translatedTextCache.set(node, translated);
      node.nodeValue = translated;
    } else {
      translatedTextCache.set(node, val);
    }
  }

  const ATTRS = ['placeholder', 'title', 'aria-label'];
  function translateAttributes(el) {
    if (currentLang !== 'zh') return;
    if (!el || el.nodeType !== 1) return;
    if (shouldSkipElement(el)) return;
    for (let i = 0; i < ATTRS.length; i++) {
      const attr = ATTRS[i];
      if (el.hasAttribute(attr)) {
        const val = el.getAttribute(attr);
        if (val) {
          const translated = lookup(val);
          if (translated && translated !== val) {
            let map = originalAttrMap.get(el);
            if (!map) {
              map = {};
              originalAttrMap.set(el, map);
            }
            if (!(attr in map)) map[attr] = val;
            el.setAttribute(attr, translated);
          }
        }
      }
    }
  }

  function restoreSubtreeToEnglish(root) {
    if (!root) return;
    const walker = document.createTreeWalker(
      root,
      NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT,
      {
        acceptNode(node) {
          if (node.nodeType === 1 && shouldSkipElement(node)) {
            return NodeFilter.FILTER_REJECT;
          }
          return NodeFilter.FILTER_ACCEPT;
        },
      }
    );
    let curr;
    while ((curr = walker.nextNode())) {
      if (curr.nodeType === 3) {
        const orig = originalTextMap.get(curr);
        if (orig !== undefined && curr.nodeValue !== orig) {
          curr.nodeValue = orig;
          translatedTextCache.delete(curr);
        }
      } else if (curr.nodeType === 1) {
        const map = originalAttrMap.get(curr);
        if (map) {
          for (const attr of Object.keys(map)) {
            if (curr.getAttribute(attr) !== map[attr]) {
              curr.setAttribute(attr, map[attr]);
            }
          }
        }
      }
    }
  }

  // ===== Original 5-Theme Engine (素笺 / 星雾 / 青岚 / 深空 / 暮炭) =====
  function buildThemeCss(themeId) {
    if (!themeId || themeId === 'native') return '';
    const th = THEMES.find((t) => t.id === themeId);
    if (!th) return '';
    const p = th.p;
    return `
:root, html, html[data-theme], html[data-theme-id], :root:not([data-reduce-transparency]), body, #root, .monaco-workbench {
  color-scheme: ${th.mode} !important;
  --glass-surface-background: ${p.bg} !important;
  --cursor-base: ${p.bg} !important;
  --cursor-chrome: ${p.chrome} !important;
  --cursor-sidebar: ${p.sidebar} !important;
  --cursor-elevated: ${p.elevated} !important;
  --cursor-bg-primary: ${p.bg} !important;
  --cursor-bg-editor: ${p.bg} !important;
  --cursor-bg-chrome: ${p.chrome} !important;
  --cursor-bg-sidebar: ${p.sidebar} !important;
  --cursor-bg-card: ${p.card} !important;
  --cursor-bg-elevated: ${p.elevated} !important;
  --cursor-bg-secondary: ${p.chrome} !important;
  --cursor-bg-tertiary: ${p.controlTrack || p.active} !important;
  --cursor-bg-quaternary: ${p.controlTrack || p.active} !important;
  --cursor-bg-input: ${p.input} !important;
  --cursor-bg-input-field: ${p.input} !important;
  --cursor-bg-input-surface: ${p.input} !important;
  --cursor-bg-hover: ${p.hover} !important;
  --cursor-bg-active: ${p.active} !important;
  --cursor-bg-focused: ${p.hover} !important;
  --cursor-input-border: ${p.border} !important;
  --cursor-text-primary: ${p.fg} !important;
  --cursor-text-secondary: ${p.fgSecondary} !important;
  --cursor-text-tertiary: ${p.fgTertiary} !important;
  --cursor-text-quaternary: ${p.fgMuted} !important;
  --cursor-text-active: ${p.fg} !important;
  --cursor-text-focused: ${p.fg} !important;
  --cursor-text-gray-primary: ${p.fg} !important;
  --cursor-text-gray-primary-hover: ${p.fg} !important;
  --cursor-text-gray-secondary: ${p.fgSecondary} !important;
  --cursor-text-gray-tertiary: ${p.fgTertiary} !important;
  --cursor-text-gray-quaternary: ${p.fgMuted} !important;
  --cursor-text-invert: ${p.bg} !important;
  --cursor-text-on-gray: ${p.fg} !important;
  --cursor-text-link: ${p.accent} !important;
  --cursor-text-link-active: ${p.accentHover} !important;
  --cursor-text-on-primary: ${p.onAccent} !important;
  --cursor-text-on-primary-secondary: ${p.onAccent} !important;
  --cursor-text-code-block-background: ${p.codeBg} !important;
  --cursor-icon-primary: ${p.fg} !important;
  --cursor-icon-secondary: ${p.fgSecondary} !important;
  --cursor-icon-tertiary: ${p.fgTertiary} !important;
  --cursor-icon-quaternary: ${p.fgMuted} !important;
  --cursor-icon-content: ${p.fgSecondary} !important;
  --cursor-icon-gray-primary: ${p.fg} !important;
  --cursor-icon-gray-secondary: ${p.fgSecondary} !important;
  --cursor-icon-gray-tertiary: ${p.fgTertiary} !important;
  --cursor-icon-gray-quaternary: ${p.fgMuted} !important;
  --cursor-icon-luminous-primary: ${p.fg} !important;
  --cursor-icon-luminous-tertiary: ${p.fgSecondary} !important;
  --cursor-icon-on-primary: ${p.onAccent} !important;
  --cursor-icon-on-primary-secondary: ${p.onAccent} !important;
  --cursor-icon-accent-primary: ${p.accent} !important;
  --cursor-icon-accent-secondary: ${p.accent} !important;
  --cursor-icon-accent-tertiary: ${p.accentHover} !important;
  --cursor-icon-accent-quaternary: ${p.accentBorder} !important;
  --cursor-stroke-primary: ${p.border} !important;
  --cursor-stroke-secondary: ${p.border} !important;
  --cursor-stroke-tertiary: ${p.borderSubtle} !important;
  --cursor-stroke-tertiary-opaque: ${p.borderSubtle} !important;
  --cursor-stroke-quaternary: ${p.borderSubtle} !important;
  --cursor-stroke-gray-primary: ${p.border} !important;
  --cursor-stroke-gray-secondary: ${p.border} !important;
  --cursor-stroke-gray-tertiary: ${p.borderSubtle} !important;
  --cursor-stroke-gray-quaternary: ${p.borderSubtle} !important;
  --cursor-stroke-control-divider: ${p.borderSubtle} !important;
  --cursor-stroke-control-divider-monochrome: ${p.borderSubtle} !important;
  --cursor-stroke-focus-ring: ${p.accent} !important;
  --cursor-stroke-focused: ${p.accent} !important;
  --cursor-stroke-high-contrast: ${p.fgSecondary} !important;
  --cursor-stroke-high-contrast-tertiary: ${p.border} !important;
  --cursor-bg-neutral-primary: ${p.controlTrack || p.active} !important;
  --cursor-bg-gray-primary: ${p.controlTrack || p.active} !important;
  --cursor-bg-gray-primary-hover: ${p.active} !important;
  --cursor-bg-gray-primary-pressed: ${p.controlTrack || p.active} !important;
  --cursor-bg-gray-secondary: ${p.controlTrack || p.active} !important;
  --cursor-bg-gray-tertiary: ${p.hover} !important;
  --cursor-bg-gray-quaternary: ${p.card} !important;
  --cursor-bg-gray-quinary: ${p.bg} !important;
  --cursor-accent: ${p.accent} !important;
  --cursor-accent-primary: ${p.accent} !important;
  --cursor-accent-fill: ${p.accent} !important;
  --cursor-button-primary-background: ${p.accent} !important;
  --cursor-button-primary-foreground: ${p.onAccent} !important;
  --cursor-button-primary-hover-background: ${p.accentHover} !important;
  --cursor-foreground-muted: ${p.fgTertiary} !important;
  --bg-elevated: ${p.elevated} !important;
  --card-border-color: ${p.border} !important;
  --border-secondary: ${p.border} !important;
  --border-tertiary: ${p.borderSubtle} !important;
  --border-quaternary: ${p.borderSubtle} !important;
  --composer-pane-background: ${p.chatSurface} !important;
  --conversation-filled-bubble-background: ${p.chatBubble} !important;
  --cursor-bg-accent: ${p.accent} !important;
  --cursor-bg-accent-primary: ${p.accent} !important;
  --cursor-bg-accent-primary-hover: ${p.accentHover} !important;
  --cursor-bg-accent-primary-pressed: ${p.accentHover} !important;
  --cursor-bg-accent-secondary: ${p.accentSoft} !important;
  --cursor-bg-accent-tertiary: ${p.accentSoft} !important;
  --cursor-text-accent: ${p.accent} !important;
  --cursor-text-accent-primary: ${p.accent} !important;
  --cursor-stroke-accent: ${p.accentBorder} !important;
  --glass-surface-background: ${p.bg} !important;
  --glass-sidebar-surface-background: ${p.sidebar} !important;
  --glass-pane-surface-background: ${p.bg} !important;
  --glass-tab-surface-background: ${p.chrome} !important;
  --glass-editor-surface-background: ${p.bg} !important;
  --glass-project-pane-background: ${p.bg} !important;
  --glass-project-elevated-background: ${p.elevated} !important;
  --glass-project-chat-surface-background: ${p.chatSurface} !important;
  --glass-project-chat-bubble-background: ${p.chatBubble} !important;
  --glass-editor-placeholder-foreground: ${p.fgMuted} !important;
  --glass-window-border-color: ${p.borderSubtle} !important;
  --glass-focus-ring-color: ${p.accent} !important;
  --glass-sidebar-row-highlight-ring: ${p.accentBorder} !important;
  --glass-chat-backdrop: ${p.chatSurface} !important;
  --glass-chat-surface-background: ${p.chatSurface} !important;
  --glass-chat-bubble-background: ${p.chatBubble} !important;
  --glass-empty-state-background: ${p.chatSurface} !important;
  --glass-subagent-breadcrumb-border-bottom: ${p.borderSubtle} !important;
  --vscode-foreground: ${p.fg} !important;
  --vscode-descriptionForeground: ${p.fgSecondary} !important;
  --vscode-focusBorder: ${p.accent} !important;
  --vscode-editor-background: ${p.bg} !important;
  --vscode-editor-foreground: ${p.fg} !important;
  --vscode-sideBar-background: ${p.sidebar} !important;
  --vscode-sideBar-foreground: ${p.fg} !important;
  --vscode-sideBar-border: ${p.borderSubtle} !important;
  --vscode-activityBar-background: ${p.chrome} !important;
  --vscode-activityBar-foreground: ${p.fg} !important;
  --vscode-titleBar-activeBackground: ${p.chrome} !important;
  --vscode-titleBar-activeForeground: ${p.fg} !important;
  --vscode-titleBar-inactiveBackground: ${p.chrome} !important;
  --vscode-statusBar-background: ${p.chrome} !important;
  --vscode-statusBar-foreground: ${p.fgSecondary} !important;
  --vscode-panel-background: ${p.sidebar} !important;
  --vscode-panel-border: ${p.borderSubtle} !important;
  --vscode-editorGroupHeader-tabsBackground: ${p.chrome} !important;
  --vscode-tab-activeBackground: ${p.bg} !important;
  --vscode-tab-inactiveBackground: ${p.chrome} !important;
  --vscode-input-background: ${p.input} !important;
  --vscode-input-foreground: ${p.fg} !important;
  --vscode-input-border: ${p.border} !important;
  --vscode-button-background: ${p.accent} !important;
  --vscode-button-foreground: ${p.onAccent} !important;
  --vscode-button-hoverBackground: ${p.accentHover} !important;
  --vscode-list-hoverBackground: ${p.hover} !important;
  --vscode-list-activeSelectionBackground: ${p.active} !important;
  --vscode-menu-background: ${p.elevated} !important;
  --vscode-menu-foreground: ${p.fg} !important;
  --vscode-quickInput-background: ${p.elevated} !important;
}
body, body[data-surface="fill"], #root, .monaco-workbench {
  background-color: ${p.bg} !important;
  color: ${p.fg} !important;
}
input[type="range"]::-webkit-slider-runnable-track {
  background: ${p.controlTrack || p.active} !important;
}
input[type="range"]::-webkit-slider-thumb {
  background: ${p.fg} !important;
  border: 2px solid ${p.bg} !important;
}
[role="switch"][aria-checked="false"] {
  background-color: ${p.controlTrack || p.active} !important;
  border: 1px solid ${p.border} !important;
}
[role="switch"][aria-checked="true"] {
  background-color: ${p.accent} !important;
}
`;
  }

  function ensureBaseUiStyle() {
    if (document.getElementById('grok-zh-ui-style')) return;
    const st = document.createElement('style');
    st.id = 'grok-zh-ui-style';
    st.textContent = `
.grok-theme-panel {
  width: 100%;
  box-sizing: border-box;
  border: 1px solid var(--cursor-stroke-tertiary, var(--cursor-input-border, rgba(128,128,128,0.22)));
  background: var(--cursor-bg-card, var(--vscode-sideBar-background, rgba(128,128,128,0.06)));
  border-radius: 14px;
  padding: 14px 18px;
  margin: 0 0 16px 0;
  display: flex;
  flex-direction: column;
  gap: 12px;
  font-family: inherit;
}
.grok-theme-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 8px;
}
.grok-theme-label {
  font-size: 12px;
  font-weight: 600;
  color: var(--cursor-text-primary, var(--vscode-foreground, inherit));
  display: flex;
  align-items: center;
  gap: 6px;
}
.grok-theme-sub {
  font-size: 11px;
  font-weight: 400;
  color: var(--cursor-text-tertiary, var(--vscode-descriptionForeground, #888));
}
.grok-pill-group {
  display: inline-flex;
  flex-wrap: wrap;
  gap: 4px;
  padding: 3px;
  border-radius: 8px;
  background: var(--cursor-bg-secondary, rgba(128,128,128,0.10));
  border: 1px solid var(--cursor-input-border, rgba(128,128,128,0.18));
}
.grok-pill-btn {
  appearance: none;
  border: 1px solid transparent;
  background: transparent;
  color: var(--cursor-text-secondary, var(--vscode-foreground, inherit));
  font-size: 12px;
  line-height: 1.2;
  padding: 5px 10px;
  border-radius: 6px;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 5px;
  transition: background 0.12s ease, border-color 0.12s ease, color 0.12s ease;
}
.grok-pill-btn:hover {
  background: var(--cursor-bg-hover, rgba(128,128,128,0.16));
  color: var(--cursor-text-primary, inherit);
}
.grok-pill-btn.active {
  background: var(--cursor-bg-elevated, var(--vscode-editor-background, #fff));
  color: var(--cursor-text-primary, var(--vscode-foreground, inherit));
  border-color: var(--cursor-stroke-accent, var(--cursor-accent, rgba(128,128,128,0.35)));
  font-weight: 600;
  box-shadow: 0 1px 2px rgba(0,0,0,0.08);
}
.grok-swatch {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  border: 1px solid rgba(128,128,128,0.38);
  display: inline-block;
  flex-shrink: 0;
}
.grok-theme-hint {
  font-size: 11px;
  color: var(--cursor-text-tertiary, #888);
  line-height: 1.4;
}
.grok-theme-divider {
  height: 1px;
  background: var(--cursor-stroke-tertiary, var(--cursor-input-border, rgba(128,128,128,0.18)));
  margin: 2px 0;
}
.grok-version-badge {
  display: inline-flex;
  align-items: center;
  padding: 2px 8px;
  border-radius: 999px;
  font-size: 11px;
  font-weight: 500;
  background: var(--cursor-bg-accent-secondary, rgba(56,189,248,0.14));
  color: var(--cursor-text-accent, var(--cursor-accent, #2563eb));
  border: 1px solid var(--cursor-stroke-accent, rgba(56,189,248,0.32));
}
.grok-action-btn {
  appearance: none;
  border: 1px solid var(--cursor-input-border, rgba(128,128,128,0.28));
  background: var(--cursor-bg-elevated, var(--vscode-editor-background, #fff));
  color: var(--cursor-text-primary, var(--vscode-foreground, inherit));
  font-size: 12px;
  padding: 5px 12px;
  border-radius: 7px;
  cursor: pointer;
  transition: background 0.12s ease, border-color 0.12s ease, opacity 0.12s ease;
}
.grok-action-btn:hover:not(:disabled) {
  background: var(--cursor-bg-hover, rgba(128,128,128,0.14));
}
.grok-action-btn.primary {
  background: var(--cursor-accent, #2563eb);
  color: var(--cursor-text-on-primary, #fff);
  border-color: transparent;
  font-weight: 600;
}
.grok-action-btn.primary:hover:not(:disabled) {
  background: var(--cursor-bg-accent-primary-hover, #1d4ed8);
}
.grok-action-btn:disabled {
  opacity: 0.6;
  cursor: wait;
}
#grok-floating-bar {
  position: fixed;
  bottom: 52px;
  right: 16px;
  z-index: 2147483647;
  width: 540px;
  max-width: calc(100vw - 32px);
  margin: 0;
  background: var(--cursor-bg-elevated, var(--vscode-editor-background, #ffffff));
  box-shadow: 0 12px 36px rgba(0,0,0,0.22);
  backdrop-filter: blur(16px);
}
#grok-fab-trigger {
  position: fixed;
  right: 16px;
  bottom: 14px;
  z-index: 2147483646;
  appearance: none;
  border: 1px solid var(--cursor-input-border, rgba(128,128,128,0.28));
  background: var(--cursor-bg-elevated, var(--vscode-editor-background, rgba(255,255,255,0.88)));
  color: var(--cursor-text-primary, var(--vscode-foreground, #222));
  border-radius: 999px;
  padding: 5px 11px;
  font-size: 12px;
  line-height: 1.2;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  box-shadow: 0 4px 14px rgba(0,0,0,0.14);
  backdrop-filter: blur(10px);
  opacity: 0.78;
  transition: opacity 0.15s ease, transform 0.15s ease;
}
#grok-fab-trigger:hover {
  opacity: 1;
  transform: translateY(-1px);
}
`;
    (document.head || document.documentElement).appendChild(st);
  }

  function applyTheme(themeId, persist = true) {
    if (themeId !== 'native' && !THEMES.some((t) => t.id === themeId)) {
      themeId = 'native';
    }
    currentTheme = themeId;
    if (persist) {
      try { localStorage.setItem(THEME_STORAGE_KEY, themeId); } catch (_) {}
    }
    let st = document.getElementById('grok-zh-theme-style');
    if (!st) {
      st = document.createElement('style');
      st.id = 'grok-zh-theme-style';
      (document.head || document.documentElement).appendChild(st);
    }
    st.textContent = buildThemeCss(themeId);
    document.documentElement.setAttribute('data-grok-theme', themeId);
    syncAllControlBars();
  }

  function setLang(lang, persist = true) {
    if (lang !== 'zh' && lang !== 'en') return;
    currentLang = lang;
    if (persist) {
      try { localStorage.setItem(LANG_STORAGE_KEY, lang); } catch (_) {}
    }
    if (lang === 'en') {
      restoreSubtreeToEnglish(document.body);
    } else {
      walkSubtree(document.body);
    }
    syncAllControlBars();
  }

  function getPolarityHint() {
    if (currentTheme === 'native') return '';
    const th = THEMES.find((t) => t.id === currentTheme);
    if (!th) return '';
    const wb = document.querySelector('.monaco-workbench');
    const dt = (document.documentElement.getAttribute('data-theme') || '').toLowerCase();
    const isWbDark = dt ? dt.includes('dark') : (wb ? (wb.classList.contains('vs-dark') || wb.classList.contains('hc-black')) : false);
    const isWbLight = dt ? dt.includes('light') : (wb ? (wb.classList.contains('vs') || wb.classList.contains('hc-light')) : false);
    if ((th.mode === 'light' && isWbDark) || (th.mode === 'dark' && isWbLight)) {
      return `提示：当前代码区为${isWbDark ? '深色' : '浅色'}高亮，按 Ctrl+K Ctrl+T 选择「${th.label}」即可同步代码语法高亮。`;
    }
    return `当前预设：${th.name} (${th.en}) — ${th.desc}`;
  }

  function makeLabel(title, sub) {
    const lbl = document.createElement('div');
    lbl.className = 'grok-theme-label';
    const s1 = document.createElement('span');
    s1.textContent = title;
    const s2 = document.createElement('span');
    s2.className = 'grok-theme-sub';
    s2.textContent = sub;
    lbl.appendChild(s1);
    lbl.appendChild(s2);
    return lbl;
  }

  async function checkForUpdate() {
    if (updateState === 'checking' || updateState === 'updating') return;
    updateState = 'checking';
    updateMessage = '';
    syncAllControlBars();
    const ts = Date.now();
    const sources = [
      {
        url: `https://raw.githubusercontent.com/${GITHUB_REPO}/main/dist/version.json?t=${ts}`,
        parse: (d) => String(d.version || '').replace(/^v/i, ''),
      },
      {
        url: `https://raw.githubusercontent.com/${GITHUB_REPO}/main/dist/extension/package.json?t=${ts}`,
        parse: (d) => String(d.version || '').replace(/^v/i, ''),
      },
      {
        url: `https://api.github.com/repos/${GITHUB_REPO}/releases/latest`,
        headers: { Accept: 'application/vnd.github+json' },
        parse: (d) => String(d.tag_name || '').replace(/^v/i, ''),
      },
    ];
    let lastErr = '';
    for (let i = 0; i < sources.length; i++) {
      const src = sources[i];
      try {
        const resp = await fetch(src.url, { headers: src.headers || {}, cache: 'no-store' });
        if (!resp.ok) {
          lastErr = `HTTP ${resp.status}`;
          continue;
        }
        const data = await resp.json();
        const tag = src.parse(data);
        if (!tag) continue;
        lastCheckedAt = formatNow();
        try { localStorage.setItem(LAST_CHECK_KEY, lastCheckedAt); } catch (_) {}
        latestRemoteUrl = `https://github.com/${GITHUB_REPO}/releases/latest`;
        if (compareVersions(tag, activeVersion) > 0) {
          latestRemoteVersion = tag;
          updateState = 'available';
          updateMessage = `发现新版本 v${tag}，点击右侧按钮可免重启热更新词典与主题`;
        } else {
          latestRemoteVersion = tag;
          updateState = 'latest';
          updateMessage = '';
        }
        syncAllControlBars();
        return;
      } catch (err) {
        lastErr = err && err.message ? err.message : '网络不可达';
      }
    }
    updateState = 'error';
    updateMessage = `检查失败 (${lastErr || '网络不可达'})，请确认网络可访问 GitHub`;
    syncAllControlBars();
  }

  async function applyHotUpdate(overrideUrl) {
    if (updateState === 'updating') return;
    updateState = 'updating';
    updateMessage = '正在拉取最新热更新包...';
    syncAllControlBars();
    try {
      const targetUrl = overrideUrl || `https://raw.githubusercontent.com/${GITHUB_REPO}/main/dist/hot-patch.json?t=${Date.now()}`;
      const resp = await fetch(targetUrl, { cache: 'no-store' });
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const patch = await resp.json();
      if (!patch || !patch.version || !patch.dict) {
        throw new Error('热更新包格式校验失败');
      }
      mergeHotPatchObject(patch);
      try {
        localStorage.setItem(HOT_PATCH_KEY, JSON.stringify(patch));
        lastCheckedAt = formatNow();
        localStorage.setItem(LAST_CHECK_KEY, lastCheckedAt);
      } catch (_) {}
      // Hot-apply theme & DOM translations immediately without restarting
      applyTheme(currentTheme, false);
      if (currentLang === 'zh') {
        walkSubtree(document.body);
      }
      updateState = 'updated';
      updateMessage = `已热更新至 v${activeVersion}（词典 ${Object.keys(DICT).length} 条 · 无需重启已生效）`;
    } catch (err) {
      updateState = 'error';
      updateMessage = `热更新失败 (${err && err.message ? err.message : '拉取异常'})`;
    }
    syncAllControlBars();
  }

  function buildControlCard(isFloating) {
    ensureBaseUiStyle();
    const wrap = document.createElement('div');
    wrap.className = 'grok-theme-panel';
    wrap.setAttribute('data-grok-theme-ui', '1');
    if (isFloating) wrap.id = 'grok-floating-bar';

    // Row 1: Theme switcher
    const row1 = document.createElement('div');
    row1.className = 'grok-theme-row';
    const lbl1 = makeLabel('主题风格', 'Alt+Shift+T 随时切换');
    const pills1 = document.createElement('div');
    pills1.className = 'grok-pill-group';

    const items = [{ id: 'native', name: '原版', swatch: 'linear-gradient(135deg,#fff 50%,#18181b 50%)', dot: '' }]
      .concat(THEMES.map((t) => ({ id: t.id, name: t.name, swatch: t.swatch, dot: t.dot })));

    items.forEach((it) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'grok-pill-btn';
      btn.setAttribute('data-theme-id', it.id);
      const sw = document.createElement('span');
      sw.className = 'grok-swatch';
      sw.style.background = it.dot
        ? `radial-gradient(circle at 68% 68%, ${it.dot} 0 42%, ${it.swatch} 44% 100%)`
        : it.swatch;
      btn.appendChild(sw);
      btn.appendChild(document.createTextNode(it.name));
      btn.addEventListener('click', (e) => {
        e.stopPropagation();
        applyTheme(it.id, true);
      });
      pills1.appendChild(btn);
    });
    row1.appendChild(lbl1);
    row1.appendChild(pills1);

    // Row 2: Language hot-toggle
    const row2 = document.createElement('div');
    row2.className = 'grok-theme-row';
    const lbl2 = makeLabel('界面语言', '运行时零重刷双切');
    const pills2 = document.createElement('div');
    pills2.className = 'grok-pill-group';
    [
      { id: 'zh', label: '中文' },
      { id: 'en', label: 'EN' },
    ].forEach((lg) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'grok-pill-btn';
      btn.setAttribute('data-lang-id', lg.id);
      btn.textContent = lg.label;
      btn.addEventListener('click', (e) => {
        e.stopPropagation();
        setLang(lg.id, true);
      });
      pills2.appendChild(btn);
    });
    row2.appendChild(lbl2);
    row2.appendChild(pills2);

    // Divider + Row 3: Patch Version & Hot Update
    const divLine = document.createElement('div');
    divLine.className = 'grok-theme-divider';

    const row3 = document.createElement('div');
    row3.className = 'grok-theme-row';
    const verLeft = document.createElement('div');
    verLeft.style.cssText = 'display:flex;flex-direction:column;gap:3px;';
    const verTop = document.createElement('div');
    verTop.className = 'grok-theme-label';
    const verTitle = document.createElement('span');
    verTitle.textContent = '汉化与主题版本';
    const verBadge = document.createElement('span');
    verBadge.className = 'grok-version-badge';
    verBadge.setAttribute('data-role', 'ver-badge');
    verTop.appendChild(verTitle);
    verTop.appendChild(verBadge);

    const verSub = document.createElement('div');
    verSub.className = 'grok-theme-sub';
    verSub.setAttribute('data-role', 'ver-sub');
    verLeft.appendChild(verTop);
    verLeft.appendChild(verSub);

    const verActions = document.createElement('div');
    verActions.style.cssText = 'display:inline-flex;align-items:center;gap:6px;';
    const updBtn = document.createElement('button');
    updBtn.type = 'button';
    updBtn.className = 'grok-action-btn';
    updBtn.setAttribute('data-role', 'upd-btn');
    updBtn.textContent = '检查更新';
    updBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      if (updateState === 'available') {
        applyHotUpdate();
      } else {
        checkForUpdate();
      }
    });
    verActions.appendChild(updBtn);

    row3.appendChild(verLeft);
    row3.appendChild(verActions);

    const hint = document.createElement('div');
    hint.className = 'grok-theme-hint';

    wrap.appendChild(row1);
    wrap.appendChild(row2);
    wrap.appendChild(divLine);
    wrap.appendChild(row3);
    wrap.appendChild(hint);
    return wrap;
  }

  function syncAllControlBars() {
    const bars = document.querySelectorAll('[data-grok-theme-ui="1"]');
    const hintText = getPolarityHint();
    bars.forEach((bar) => {
      bar.querySelectorAll('[data-theme-id]').forEach((btn) => {
        btn.classList.toggle('active', btn.getAttribute('data-theme-id') === currentTheme);
      });
      bar.querySelectorAll('[data-lang-id]').forEach((btn) => {
        btn.classList.toggle('active', btn.getAttribute('data-lang-id') === currentLang);
      });
      const badge = bar.querySelector('[data-role="ver-badge"]');
      if (badge) {
        if (updateState === 'available' && latestRemoteVersion) {
          badge.textContent = `v${activeVersion} → 有新版 v${latestRemoteVersion}`;
        } else if (updateState === 'updated') {
          badge.textContent = `v${activeVersion} · 热更新已生效`;
        } else if (updateState === 'latest') {
          badge.textContent = `v${activeVersion} · 已是最新`;
        } else {
          badge.textContent = `v${activeVersion}`;
        }
      }
      const sub = bar.querySelector('[data-role="ver-sub"]');
      if (sub) {
        sub.textContent = updateMessage || (lastCheckedAt ? `上次检查：${lastCheckedAt}` : '点击右侧按钮检查 GitHub 最新版本');
      }
      const updBtn = bar.querySelector('[data-role="upd-btn"]');
      if (updBtn) {
        updBtn.disabled = (updateState === 'checking' || updateState === 'updating');
        updBtn.classList.toggle('primary', updateState === 'available');
        if (updateState === 'checking') updBtn.textContent = '检查中...';
        else if (updateState === 'updating') updBtn.textContent = '热更新中...';
        else if (updateState === 'available') updBtn.textContent = '立即热更新';
        else updBtn.textContent = '检查更新';
      }
      const h = bar.querySelector('.grok-theme-hint');
      if (h) {
        h.textContent = hintText;
        h.style.display = hintText ? 'block' : 'none';
      }
    });
    const sbLabel = document.getElementById('grok-theme-statusbar-label');
    if (sbLabel) {
      const th = THEMES.find((t) => t.id === currentTheme);
      sbLabel.textContent = th ? `主题: ${th.name}` : '主题: 原版';
    }
    const fabDot = document.getElementById('grok-fab-dot');
    if (fabDot) {
      const th = THEMES.find((t) => t.id === currentTheme);
      fabDot.style.background = th
        ? `radial-gradient(circle at 68% 68%, ${th.dot} 0 42%, ${th.swatch} 44% 100%)`
        : 'linear-gradient(135deg,#fff 50%,#18181b 50%)';
    }
  }

  function tryMountAppearancePanel() {
    if (document.getElementById('grok-appearance-card')) return;
    const candidates = document.querySelectorAll('h1, h2, h3, [role="heading"], div, span');
    let headingEl = null;
    for (let i = 0; i < candidates.length; i++) {
      const el = candidates[i];
      if (el.childElementCount > 0) continue;
      if (el.closest('[data-grok-theme-ui="1"]')) continue;
      const txt = (el.textContent || '').trim();
      if (txt === '外观' || txt === 'Appearance') {
        const rect = el.getBoundingClientRect();
        if (rect.width === 0 || rect.height === 0) continue;
        if (rect.left < 180) continue;
        const fs = parseFloat(window.getComputedStyle(el).fontSize || '0');
        if (fs < 15) continue;
        headingEl = el;
        break;
      }
    }
    if (!headingEl) return;

    // Walk up from headingEl to find the main settings column whose children include the native cards
    let mountParent = headingEl.parentElement;
    let insertAfterEl = headingEl;
    let cur = headingEl;
    for (let depth = 0; depth < 6 && cur && cur.parentElement; depth++) {
      const parent = cur.parentElement;
      const nextSib = cur.nextElementSibling;
      if (nextSib) {
        const sibRect = nextSib.getBoundingClientRect();
        const curRect = cur.getBoundingClientRect();
        // If next sibling is a wide settings card/section (>= 360px), mount directly into this shared column
        if (sibRect.width >= 360 && Math.abs(sibRect.left - curRect.left) <= 24) {
          mountParent = parent;
          insertAfterEl = cur;
          break;
        }
      }
      cur = parent;
    }

    const card = buildControlCard(false);
    card.id = 'grok-appearance-card';
    if (mountParent && insertAfterEl && insertAfterEl.parentElement === mountParent) {
      // Match native card border-radius & horizontal alignment if next sibling is a card
      const refCard = insertAfterEl.nextElementSibling;
      if (refCard) {
        const cs = window.getComputedStyle(refCard);
        if (cs.borderRadius && cs.borderRadius !== '0px') {
          card.style.borderRadius = cs.borderRadius;
        }
      }
      insertAfterEl.insertAdjacentElement('afterend', card);
    } else {
      headingEl.insertAdjacentElement('afterend', card);
    }
    syncAllControlBars();
  }

  function ensureStatusBarTrigger() {
    if (document.getElementById('grok-fab-trigger')) return;
    if (!document.body) return;
    ensureBaseUiStyle();
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.id = 'grok-fab-trigger';
    btn.setAttribute('data-grok-theme-ui', '1');
    btn.title = '切换 Grok Build 原创主题与界面语言 (Alt+Shift+T)';
    const dot = document.createElement('span');
    dot.id = 'grok-fab-dot';
    dot.className = 'grok-swatch';
    const label = document.createElement('span');
    label.id = 'grok-theme-statusbar-label';
    label.textContent = '主题: 原版';
    btn.appendChild(dot);
    btn.appendChild(label);
    btn.addEventListener('click', (e) => {
      e.stopPropagation();
      toggleFloatingBar();
    });
    document.body.appendChild(btn);
    syncAllControlBars();
  }

  function toggleFloatingBar(forceState) {
    const existing = document.getElementById('grok-floating-bar');
    const shouldShow = typeof forceState === 'boolean' ? forceState : !existing;
    if (!shouldShow) {
      if (existing) existing.remove();
      return;
    }
    if (!existing) {
      const bar = buildControlCard(true);
      document.body.appendChild(bar);
      syncAllControlBars();
    }
  }

  function walkSubtree(root) {
    if (!root) return;
    if (root.nodeType === 3) {
      translateTextNode(root);
      return;
    }
    if (root.nodeType !== 1 && root.nodeType !== 11) return;
    if (root.nodeType === 1 && shouldSkipElement(root)) return;

    if (root.nodeType === 1) {
      translateAttributes(root);
    }

    const walker = document.createTreeWalker(
      root,
      NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT,
      {
        acceptNode(node) {
          if (node.nodeType === 1 && shouldSkipElement(node)) {
            return NodeFilter.FILTER_REJECT;
          }
          return NodeFilter.FILTER_ACCEPT;
        },
      }
    );

    let curr;
    while ((curr = walker.nextNode())) {
      if (curr.nodeType === 3) {
        translateTextNode(curr);
      } else if (curr.nodeType === 1) {
        translateAttributes(curr);
      }
    }
  }

  // Batched MutationObserver via requestAnimationFrame
  const pendingNodes = new Set();
  let rafScheduled = false;

  function flushQueue() {
    rafScheduled = false;
    const batch = Array.from(pendingNodes);
    pendingNodes.clear();
    if (currentLang === 'zh') {
      for (let i = 0; i < batch.length; i++) {
        const node = batch[i];
        if (node.isConnected) {
          walkSubtree(node);
        }
      }
    }
    tryMountAppearancePanel();
    ensureStatusBarTrigger();
  }

  function scheduleNode(node) {
    if (!node) return;
    pendingNodes.add(node);
    if (!rafScheduled) {
      rafScheduled = true;
      requestAnimationFrame(flushQueue);
    }
  }

  function start() {
    if (!document.body) {
      document.addEventListener('DOMContentLoaded', start, { once: true });
      return;
    }
    ensureBaseUiStyle();
    applyTheme(currentTheme, false);
    if (currentLang === 'zh') {
      walkSubtree(document.body);
    }
    tryMountAppearancePanel();
    ensureStatusBarTrigger();
    setInterval(() => {
      tryMountAppearancePanel();
      ensureStatusBarTrigger();
    }, 800);

    // Global shortcut: Alt+Shift+T to toggle floating theme/language bar
    window.addEventListener('keydown', (e) => {
      if (e.altKey && e.shiftKey && (e.key === 'T' || e.key === 't')) {
        e.preventDefault();
        toggleFloatingBar();
      } else if (e.key === 'Escape') {
        toggleFloatingBar(false);
      }
    });
    document.addEventListener('mousedown', (e) => {
      const fb = document.getElementById('grok-floating-bar');
      if (fb && !fb.contains(e.target)) {
        fb.remove();
      }
    });

    const observer = new MutationObserver((mutations) => {
      for (let i = 0; i < mutations.length; i++) {
        const m = mutations[i];
        if (m.type === 'childList') {
          for (let j = 0; j < m.addedNodes.length; j++) {
            scheduleNode(m.addedNodes[j]);
          }
        } else if (m.type === 'characterData') {
          scheduleNode(m.target);
        } else if (m.type === 'attributes') {
          scheduleNode(m.target);
        }
      }
    });

    observer.observe(document.body, {
      childList: true,
      subtree: true,
      characterData: true,
      attributes: true,
      attributeFilter: ATTRS,
    });

    // Expose debug/toggle helper on window
    window.__GROK_ZH_HANS__ = {
      version: activeVersion,
      getVersion: () => activeVersion,
      dictSize: Object.keys(DICT).length,
      themes: THEMES.map((t) => ({ id: t.id, name: t.name, en: t.en, mode: t.mode, label: t.label })),
      getTheme: () => currentTheme,
      setTheme: (id) => applyTheme(id, true),
      getLang: () => currentLang,
      setLang: (lg) => setLang(lg, true),
      toggleBar: (state) => toggleFloatingBar(state),
      checkUpdate: () => checkForUpdate(),
      applyHotUpdate: (url) => applyHotUpdate(url),
      clearHotPatch: () => { try { localStorage.removeItem(HOT_PATCH_KEY); } catch (_) {} },
      rescan: () => { if (currentLang === 'zh') walkSubtree(document.body); tryMountAppearancePanel(); },
    };
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', start, { once: true });
  } else {
    start();
  }
})();
'''

dict_json = json.dumps(runtime_dict, ensure_ascii=False, separators=(',', ':'))
themes_json = json.dumps(THEMES, ensure_ascii=False, separators=(',', ':'))
runtime_js = runtime_js_template.replace('__DICT_JSON__', dict_json).replace('__THEMES_JSON__', themes_json)
out_runtime_js = os.path.join(RUNTIME_DIR, 'grok-zh-hans-runtime.js')
open(out_runtime_js, 'w', encoding='utf-8').write(runtime_js)
print(f'Generated runtime script: {out_runtime_js} ({len(runtime_js):,} bytes)')

# 5. Generate lightweight dist/hot-patch.json for zero-restart in-app hot updates
hot_patch = {
    "version": "3.33.38",
    "builtAt": datetime.now().strftime('%Y-%m-%d %H:%M'),
    "dict": runtime_dict,
    "themes": THEMES,
}
out_hot_patch = os.path.join(DIST, 'hot-patch.json')
json.dump(hot_patch, open(out_hot_patch, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(f'Generated hot-patch.json: {out_hot_patch} ({os.path.getsize(out_hot_patch):,} bytes)')

version_meta = {
    "version": "3.33.38",
    "builtAt": hot_patch["builtAt"],
    "dictSize": len(runtime_dict),
    "themeCount": len(THEMES),
}
out_version = os.path.join(DIST, 'version.json')
json.dump(version_meta, open(out_version, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print(f'Generated version.json: {out_version}')
