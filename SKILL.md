---
name: grok-build-zh-hans
description: Grok Build 简体中文完全汉化包（当前适配 v3.33.38 / VS Code 1.147.0 架构）的 AI Agent 自动化部署、升级、验真与无痕还原契约。采用「原生 NLS 语言包 100% 覆盖 (14,684 条) + 运行时无侵入 React/Glass UI 汉化层 (3,711 条 + 26 条动态正则) + product.json SHA-256 校验和同步」双引擎方案。当用户提到"安装 Grok Build 汉化"、"升级/修复 Grok Build 中文语言包"、"Grok Build 更新后汉化失效"或"还原 Grok Build 英文原版"时触发。
---

# Grok Build 简体中文完全汉化包 — AI Agent 部署与运维契约

> **核心摘要（致执行端 AI Agent）**：
> - **仓库地址**：`https://github.com/Rollingthank/grok-build-zh-hans`
> - **当前适配版本**：Grok Build `v3.33.38`（基于 Cursor / VS Code `1.147.0` 架构，支持 **Windows / macOS / Linux**）
> - **双引擎架构**：
>   1. **原生 NLS 语言包层 (`dist/extension/translations/main.i18n.json`)**：100% 覆盖全部 `14,684` 条 `nls.messages.json` 词条，0 占位符错误；自动更新已有中文语言包或安装独立语言包，写入 `%USERPROFILE%\.cursor\argv.json` 的 `"locale": "zh-cn"` 并清理 `%APPDATA%\Cursor\clp` 编译缓存。
>   2. **运行时无侵入 UI 汉化与主题热更新引擎 (`dist/runtime/grok-zh-hans-runtime.js`)**：覆盖 `3,711` 条未走 NLS 的 React/Glass 硬编码界面文案与 `26` 条动态模板正则（严格跳过 `.monaco-editor`、`.xterm`、`pre`/`code`、文件树文件名与用户输入区）；内置 **5 套原创主题（素笺 / 星雾 / 青岚 / 深空 / 暮炭）+ 原版** 秒切引擎、**`[ 中文 | EN ]`** 零重刷热切换与 **应用内手动检查/免重启热更新**（优先通过 `raw.githubusercontent.com` 静态直链拉取 `dist/version.json` 与 `dist/hot-patch.json`，0 后台守护进程）；同时部署至传统 `workbench.html` 与 Molten/Glass 主渲染器 `resources\app\molten\dist\renderer\index.html`（幂等放行 CSP `connect-src` 只读 GitHub 域名，并自动重算同步 `product.json` 的 SHA-256 校验和）。
>   3. **原生 VS Code 配色主题扩展 (`dist/themes-extension/`)**：自动安装至 `<AppDir>\resources\app\extensions\theme-grok-build-zh\`（内置扩展目录自动发现，卸载时一并移除），支持在原生 `Ctrl+K Ctrl+T` 颜色主题列表中同步切换代码语法高亮。
> - **安全红线**：
>   - **绝不强杀正在承载当前对话的客户端**：如果当前 Agent 正运行在 Grok Build / Cursor 内部对话中，**禁止**执行 `Stop-Process -Name Cursor` 强行关闭或重启客户端（会直接中断当前对话），安装完成后提示用户手动完全退出并重启即可。
>   - **必须使用固定本地目录保留 `backup/`**：切勿将汉化包下载到临时目录后删除，否则会丢失首次安装时自动备份的 `dist/backup/`（包含原版 `workbench.html`、`product.json`、`argv.json` 与原语言包），影响日后一键无痕还原。

---

## 一、推荐本地部署目录

统一推荐使用固定目录（避免误删备份）：
- **默认本地路径**：
  - Windows：`%USERPROFILE%\grok-build-zh-hans`（PowerShell：`$HOME\grok-build-zh-hans`）
  - macOS / Linux：`~/grok-build-zh-hans`

### 获取或更新汉化包
- **若本机已安装 `git`**：
  - 首次安装：
    ```powershell
    git clone https://github.com/Rollingthank/grok-build-zh-hans.git "$HOME\grok-build-zh-hans"
    ```
  - 后续升级（保留本地 `dist\backup\` 不受影响，因 `.gitignore` 已忽略 `dist/backup/`）：
    ```powershell
    git -C "$HOME\grok-build-zh-hans" pull --ff-only
    ```
- **若本机未安装 `git`**：
  - 从 GitHub Releases 最新版下载压缩包 `grok-build-zh-hans-v*.zip`（`https://github.com/Rollingthank/grok-build-zh-hans/releases/latest`）并解压至 `$HOME\grok-build-zh-hans\dist`（若本地已有 `dist\backup\`，覆盖解压时切勿删除 `backup\`）。

---

## 二、标准安装流程

1. **检查安装目录（自动探测 + 手动兜底）**：
   `dist\install.ps1` 已内置自动探测逻辑，按以下顺序定位包含 `resources\app\product.json` 的目录：
   - 正在运行的 `Cursor` 进程可执行文件目录
   - `PATH` 中的 `cursor` 命令溯源
   - 常见安装路径：`%LOCALAPPDATA%\Programs\cursor`、`%LOCALAPPDATA%\Programs\grok-build`、`C:\Program Files\cursor`、`C:\Program Files (x86)\cursor`、`D:\Program Files\cursor`、`D:\Program Files (x86)\cursor`、`C:\Program Files\Grok Build`、`D:\Program Files\Grok Build`

   如果用户将 Grok Build 安装在自定义目录，Agent 应先在本地搜索 `resources\app\product.json`（确认其 `nameShort` / `applicationName` 对应目标客户端），再通过 `-AppDir` 显式传入。

2. **执行安装脚本**：
   - **Windows**：
     ```powershell
     powershell -NoProfile -ExecutionPolicy Bypass -File "$HOME\grok-build-zh-hans\dist\install.ps1"
     ```
     或指定目录：`... -AppDir "<Grok Build 安装目录>"`
   - **macOS / Linux**：
     ```bash
     bash "$HOME/grok-build-zh-hans/dist/install.sh"
     ```
     或指定目录：`bash "$HOME/grok-build-zh-hans/dist/install.sh" --app-dir "/Applications/Cursor.app"`（macOS 修改 `.app` 后会自动执行 ad-hoc 自签名 `codesign --force --deep --sign -`，如无权限则提示用户执行 `sudo codesign`）。

3. **权限处理（UAC）**：
   - 若目标安装目录位于 `C:\Program Files` 或 `C:\Program Files (x86)` 等受系统保护目录，写入 `workbench.html` / `product.json` 时可能出现 `Access to the path ... is denied`。
   - 此时请告知用户需要管理员权限，并提示用户右键以管理员身份运行 `一键安装汉化.bat`，或在提权终端执行上述 `install.ps1` 命令。

---

## 三、安装后客观验真清单（Agent 必须核对）

安装脚本执行返回码 `0` 后，Agent 需核对以下 4 项均满足，才向用户报告安装成功：

1. **语言配置已启用**：`%USERPROFILE%\.cursor\argv.json` 包含 `"locale": "zh-cn"`。
2. **运行时文件已落盘**：`<AppDir>\resources\app\out\vs\code\electron-sandbox\workbench\grok-zh-hans-runtime.js` 存在且非空。
3. **HTML 注入已生效**：`<AppDir>\resources\app\out\vs\code\electron-sandbox\workbench\workbench.html` 包含 `grok-zh-hans-runtime.js`（且仅出现一次，无重复注入）。
4. **校验和已同步**：计算当前 `workbench.html` 的 Base64 SHA-256（去尾部 `=`），与 `<AppDir>\resources\app\product.json` 中 `"vs/code/electron-sandbox/workbench/workbench.html"` 的值完全一致。

全部通过后，**提醒用户完全退出 Grok Build（含系统托盘图标）并重新启动**即可看到完整中文界面。

---

## 四、客户端升级后重新启用 / 更新汉化包

- **场景 A：Grok Build 客户端自动升级后部分恢复成英文**
  - **实测机制**：客户端升级**不会**清除用户目录下的原生 NLS 语言包（菜单栏/命令面板仍是中文），但会整包替换 `<AppDir>\resources\app\`，清除 `grok-zh-hans-runtime.js` 并还原 `workbench.html`，导致 React/Glass 设置页恢复英文。
  - **处理**：先 `git -C "$HOME\grok-build-zh-hans" pull --ff-only` 拉取最新汉化包（若有更新），再重新运行一次 `dist\install.ps1` 即可 3 秒恢复。
  - **自动备份同步**：新版 `install.ps1` 检测到纯净 `workbench.html`（未含注入标签）时会自动刷新备份新版本的 `workbench.html` 与 `product.json`，无需手动清理旧备份。

---

## 五、一键无痕还原英文

运行同一目录下的还原脚本：
- **Windows**：
  ```powershell
  powershell -NoProfile -ExecutionPolicy Bypass -File "$HOME\grok-build-zh-hans\dist\uninstall.ps1"
  ```
- **macOS / Linux**：
  ```bash
  bash "$HOME/grok-build-zh-hans/dist/uninstall.sh"
  ```
脚本会自动从 `dist\backup\` 还原：
- `workbench.html` 与 `product.json`，并移除 `grok-zh-hans-runtime.js`
- 原生语言包与 `%USERPROFILE%\.cursor\argv.json`
- 清理 `%APPDATA%\Cursor\clp` 缓存

完成后提醒用户完全退出并重启 Grok Build 即可 100% 恢复英文原貌。
