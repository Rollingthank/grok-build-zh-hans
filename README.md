# Grok Build 简体中文全局汉化包

专为 **Grok Build**（当前适配 **v3.33.23**，基于 Cursor / VS Code 1.147.0 架构）打造的双引擎全局简体中文汉化项目，持续维护更新。

覆盖从顶部多级菜单栏、命令面板、右键菜单到设置（Settings）内全部一级 / 二级 / 三级菜单及子选项，支持一键安装与一键 100% 无痕还原。

## 核心特性

1. **原生 NLS 语言包层 (`dist/extension/translations/main.i18n.json`)**
   - 完整覆盖全部 **14,680 条** `nls.messages.json` 词条（覆盖率 **100.0%**），补齐官方语言包缺失的 2,887 条新增项（涵盖 `vs/glass/*`、菜单栏、Composer、Agents 与 VS Code 1.147 原生设置项）。
   - 0 个占位符错误，严格保留 `{0}`、`{1}`、`&&` 菜单助记符、`$(icon)` 图标与命令链接。

2. **运行时无侵入 UI 汉化层 (`dist/runtime/grok-zh-hans-runtime.js`)**
   - 专门汉化未走 NLS、硬编码在 React / Glass 组件中的 **3,708 条**界面文案 + **26 条**动态模板正则。
   - 完整覆盖多级设置页面：常规、VS Code 设置、外观、趣味功能、套餐与用量、智能体、远程控制、浏览器与网络、Tab 补全、模型、语音、源代码管理、规则/技能/子智能体、插件、自定义、代码智能、工具与 MCP、钩子、测试版功能、云端智能体、工作树、开发者等全部菜单与子项。
   - 严格跳过代码编辑器（`.monaco-editor`）、终端（`.xterm`）、代码块（`pre`/`code`）、文件树文件名和用户输入区域，绝不误改代码或文件路径。
   - 安装时自动重算并同步 `product.json` 的 SHA-256 校验和，无“安装似乎已损坏”警告。

## 快速使用（Windows）

### 方式一：直接复制给 AI Agent 自动安装（最省心）

如果你正在使用 **Grok Build / Cursor / Claude Code / Antigravity / Codex** 等具备终端能力的 AI Agent，直接复制下面这段话发给它即可全自动完成安装：

```text
请帮我安装 Grok Build 简体中文全局汉化包，仓库地址：https://github.com/Rollingthank/grok-build-zh-hans

请按以下步骤执行：
1. 将仓库克隆（或下载最新 Release 压缩包解压）到本机固定目录（推荐 %USERPROFILE%\grok-build-zh-hans，请保留该目录及安装后生成的 backup 目录，方便日后一键无痕还原）。
2. 自动定位我本机的 Grok Build 安装目录（包含 resources\app\product.json 的目录）。
3. 运行汉化包中的 install.ps1（如未自动识别路径，请通过 -AppDir 参数传入你找到的安装目录）完成安装。
4. 确认安装无报错后，告诉我安装结果并提醒我完全退出后重启 Grok Build 生效。
```

如需让 AI Agent 帮你**一键无痕还原英文**，直接复制发送：

```text
请运行我本机 %USERPROFILE%\grok-build-zh-hans（或之前存放汉化包的目录）中的 uninstall.ps1，帮我将 Grok Build 无痕还原为英文原版，并提醒我重启软件。
```

### 方式二：下载 Release 压缩包手动安装
1. 前往本仓库右侧 **[Releases](https://github.com/Rollingthank/grok-build-zh-hans/releases/latest)** 页面，下载最新版压缩包并解压到固定目录。
2. 双击运行 **`一键安装汉化.bat`**（脚本会自动探测 Grok Build 安装路径；若未找到，按提示输入安装目录即可）。
3. 完全退出并重新启动 **Grok Build** 即可生效。

### 方式三：克隆仓库安装
```powershell
git clone https://github.com/Rollingthank/grok-build-zh-hans.git
cd grok-build-zh-hans\dist
.\install.ps1
```
如需手动指定安装路径：
```powershell
.\install.ps1 -AppDir "C:\Path\To\cursor"
```

### 一键无痕还原英文
- 双击运行 **`一键还原英文.bat`**（或在 PowerShell 中运行 `.\uninstall.ps1`）。
- 自动从安装时创建的 `backup/` 目录还原全部原始文件并清理语言包缓存。

## 仓库目录结构

```text
.
├── dist/                   # 可直接分发的汉化包产物与一键安装/还原脚本
│   ├── extension/          # 原生 NLS 简体中文语言包
│   ├── runtime/            # 运行时无侵入 React/Glass UI 汉化层
│   ├── install.ps1         # PowerShell 安装脚本（支持自动探测路径）
│   ├── uninstall.ps1       # PowerShell 无痕还原脚本
│   ├── 一键安装汉化.bat
│   └── 一键还原英文.bat
├── scripts/                # 提取、切块、构建与完整性校验脚本
├── work/                   # 词条提取数据、分块与译文语料（用于后续版本增量维护）
└── source_snapshot/        # (已忽略) 本地源程序快照目录，不上传至仓库
```

## 注意事项

- 如果 Grok Build 自动升级到新版本覆盖了 `workbench.html`，重新运行一次 `一键安装汉化.bat` 即可重新启用。
- 若新版本出现少量新增未汉化文案，欢迎提交 Issue 反馈，本项目会定期跟进维护。

## License

[MIT](./LICENSE)
