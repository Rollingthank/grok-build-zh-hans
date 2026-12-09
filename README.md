<div align="center">
  <img src="assets/logo.png" width="96" height="96" alt="Grok Build 简体中文完全汉化包 Logo" />
  <h1>Grok Build 简体中文完全汉化包 (v3.33.38)</h1>

  <p>
    <a href="https://github.com/Rollingthank/grok-build-zh-hans/releases/latest"><img src="https://img.shields.io/badge/version-v3.33.38-2563EB.svg" alt="Version" /></a>
    <a href="https://github.com/Rollingthank/grok-build-zh-hans"><img src="https://img.shields.io/badge/Grok%20Build-3.33.38%20(VS%20Code%201.147)-0F766E.svg" alt="Grok Build" /></a>
    <a href="https://github.com/Rollingthank/grok-build-zh-hans"><img src="https://img.shields.io/badge/NLS%20Coverage-100%25%20(14%2C684)-16A34A.svg" alt="Coverage" /></a>
    <a href="https://github.com/Rollingthank/grok-build-zh-hans"><img src="https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg" alt="Platform" /></a>
    <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="License: MIT" /></a>
  </p>
</div>

专为 **Grok Build**（当前适配 **v3.33.38**，基于 Cursor / VS Code 1.147.0 架构）打造的双引擎全局简体中文汉化方案，采用 **Skill 引导自部署** 方式：既可复制一段话交给任意 AI Agent 全自动部署、验真与维护，也支持下载压缩包双击一键安装与 100% 无痕还原。

> 供 AI Agent 读取的完整部署、验真与排障契约见仓库根目录 [`SKILL.md`](./SKILL.md)。

---

## ✨ 核心特性

1. **原生 NLS 语言包层 (`dist/extension/translations/main.i18n.json`)**
   - 完整覆盖全部 **14,684 条** `nls.messages.json` 词条（覆盖率 **100.0%**），补齐官方语言包缺失的 2,923 条新增项（涵盖 `vs/glass/*`、顶部多级菜单栏、命令面板、Composer、Agents 与 VS Code 1.147 原生设置项）。
   - 0 个占位符错误，严格保留 `{0}`、`{1}`、`&&` 菜单助记符、`$(icon)` 图标与命令链接。

2. **运行时无侵入 UI 汉化层 (`dist/runtime/grok-zh-hans-runtime.js`)**
   - 专门汉化未走 NLS、直接硬编码在 React / Glass 组件中的 **3,711 条**界面文案 + **26 条**动态模板正则。
   - 完整覆盖设置（Settings）内全部一级 / 二级 / 三级菜单及子选项：常规、VS Code 设置、外观、趣味功能、套餐与用量、智能体、远程控制、浏览器与网络、Tab 补全、模型、语音、源代码管理、规则/技能/子智能体、插件、自定义、代码智能、工具与 MCP、钩子、测试版功能、云端智能体、工作树、开发者等。
   - **安全隔离**：严格跳过代码编辑器（`.monaco-editor`）、终端（`.xterm`）、代码块（`pre`/`code`）、文件树文件名和用户输入区域，绝不误改代码、变量名或文件路径。
   - **无损坏弹窗**：安装时自动重算并同步 `product.json` 的 SHA-256 校验和，无“安装似乎已损坏”警告。

3. **原创 5+1 主题套件 + 中英零重刷热切换 + 面板内热更新**
   - 内置 **5 套原创配色主题**（原生 VS Code 代码高亮扩展 + 运行时 `--cursor-*` / `--cursor-icon-*` / `--cursor-stroke-*` / `--glass-*` 全量语义令牌双同步，零守护进程开销）：
     - 浅色系：**`素笺` (Ivory)**（温润米白纸感 + 焦糖琥珀）、**`星雾` (Silver)**（冷调银灰极简 + 冰川蓝）、**`青岚` (Sage)**（淡雅灰绿雾底 + 翡翠松青）
     - 深色系：**`深空` (Orbit)**（黑曜石微蓝炭底 + 星轨青）、**`暮炭` (Ash)**（低蓝光暖褐炭黑 + 柔和琥珀）
   - **外观设置卡片 & 右下角悬浮胶囊**：自动与原版设置卡片等宽对齐嵌入「设置 → 外观」顶部，亦可通过窗口右下角悬浮胶囊或全局快捷键 **`Alt+Shift+T`** 随时呼出，支持 **`[ 原版 | 素笺 | 星雾 | 青岚 | 深空 | 暮炭 ]`** 秒切与 **`[ 中文 | EN ]`** 零重刷语言双切。
   - **应用内手动检查更新 & 零重启热更新**：外观控制卡内置「汉化与主题版本」与 **`[ 检查更新 ]`** 按钮（优先走零限流 `raw.githubusercontent.com` 静态直链，发现新版本后一键 **`[ 立即热更新 ]`**，`<100ms` 热合并最新词典与主题，无需重启客户端）。
   - 同时支持在原生颜色主题（`Ctrl+K Ctrl+T`）中选择同名主题，实现代码语法高亮与 Glass 对话界面 100% 统一。

4. **Skill 引导自部署 + 一键无痕还原**
   - 仓库内置面向 AI Agent 的标准 [`SKILL.md`](./SKILL.md) 契约，支持自动探测安装目录、权限识别、客观验真与防自断会话保护。
   - 首次安装自动备份所有原始文件至 `dist/backup/`，随时可一键 100% 无痕还原英文原貌。

---

## 🎨 原创主题实机预览

在 **设置 → 外观** 顶部或点击右下角悬浮胶囊（快捷键 `Alt + Shift + T`），即可在 **`[ 原版 | 素笺 | 星雾 | 青岚 | 深空 | 暮炭 ]`** 之间 `<10ms` 秒切，支持 **`[ 中文 | EN ]`** 零重刷语言双切与面板内免重启热更新：

<p align="center">
  <a href="assets/preview-qinglan.png"><img src="assets/preview-qinglan.png" width="100%" alt="青岚 (Sage) 主题实机预览" /></a>
  <br/>
  <b>🌿 青岚 (Sage · 推荐主推)</b> — 淡雅灰绿雾底 + 深松墨字 + 翡翠松青点缀，低饱和久看不累。
</p>

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="assets/preview-sujian.png"><img src="assets/preview-sujian.png" width="100%" alt="素笺 (Ivory) 主题实机预览" /></a>
      <p><b>📜 素笺 (Ivory)</b><br/>温润米白纸感底 + 墨灰正文 + 焦糖琥珀点缀，适合白天长时间阅读对话与写文档。</p>
    </td>
    <td width="50%" valign="top">
      <a href="assets/preview-xingwu.png"><img src="assets/preview-xingwu.png" width="100%" alt="星雾 (Silver) 主题实机预览" /></a>
      <p><b>❄️ 星雾 (Silver)</b><br/>冷调银灰微蓝纸面 + 锐利墨黑 + 冰川蓝点缀，干练耐看的极简工程质感。</p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="assets/preview-shenkong.png"><img src="assets/preview-shenkong.png" width="100%" alt="深空 (Orbit) 主题实机预览" /></a>
      <p><b>🌌 深空 (Orbit)</b><br/>Grok 宇宙黑曜石微蓝炭底 + 柔白正文 + 星轨青高亮，硬核极客深色模式。</p>
    </td>
    <td width="50%" valign="top">
      <a href="assets/preview-mutan.png"><img src="assets/preview-mutan.png" width="100%" alt="暮炭 (Ash) 主题实机预览" /></a>
      <p><b>🪵 暮炭 (Ash)</b><br/>低蓝光暖褐炭黑底 + 羊皮暖白正文 + 柔和琥珀点缀，深夜写代码极度护眼。</p>
    </td>
  </tr>
</table>

---

## 🚀 安装、升级与日常维护（Windows / macOS / Linux）

### 一、新用户首次安装（推荐：复制发给 AI Agent 自动部署）

直接复制下面这段引导词，发送给你正在使用的任意 AI Agent（**Grok Build / Cursor / Claude Code / Antigravity / Codex** 等）：

```text
请帮我克隆 https://github.com/Rollingthank/grok-build-zh-hans.git 到固定目录（Windows 为 %USERPROFILE%\grok-build-zh-hans，macOS/Linux 为 ~/grok-build-zh-hans；如果本机没有 git，请从该仓库最新 Release 下载压缩包并解压到该目录的 dist 下，保留该目录以便保存 backup 备份）。

请先完整阅读仓库根目录的 SKILL.md，然后按其中的契约执行：
1. 自动定位我本机的 Grok Build 安装目录（包含 product.json）。
2. 根据我当前操作系统运行对应安装脚本：
   - Windows：运行 dist\install.ps1（若目标目录受系统权限保护导致写入被拒，请提示我以管理员权限执行）。
   - macOS / Linux：运行 bash dist/install.sh（macOS 修改 .app 后脚本会自动尝试 ad-hoc 本地自签名，若需提权请提示我手动执行 sudo codesign）。
3. 按 SKILL.md 第三节逐项完成安装后验真（检查 argv.json、grok-zh-hans-runtime.js、workbench.html 与 molten/dist/renderer/index.html 注入及 product.json SHA-256 校验和一致性）。
4. 重要：如果你当前正运行在 Grok Build 内部对话中，请勿强杀进程重启客户端以免中断对话，验收通过后提醒我手动完全退出（macOS 按 Cmd+Q）并重启 Grok Build 即可。
```

### 二、客户端自动升级 / 汉化包版本更新（一键重装）

- **小版本词条与主题更新（免重启热更新）**：直接在 Grok Build「设置 → 外观」顶部控制卡（或右下角悬浮胶囊）点击 **`[ 检查更新 ]` → `[ 立即热更新 ]`** 即可毫秒级生效。
- **Grok Build 客户端自动升级后恢复汉化**：直接复制发送给 AI Agent：

```text
请进入我本机的 grok-build-zh-hans 目录（Windows 为 %USERPROFILE%\grok-build-zh-hans，macOS/Linux 为 ~/grok-build-zh-hans），拉取最新代码（git pull --ff-only），阅读 SKILL.md 后重新运行对应安装脚本（Windows 运行 dist\install.ps1，macOS/Linux 运行 bash dist/install.sh）并完成验真；不要强杀当前客户端进程，完成后提醒我重启 Grok Build 生效。
```

### 三、一键无痕还原英文

想随时恢复英文原版，直接复制发送给 AI Agent：

```text
请按我本机 grok-build-zh-hans 目录中的 SKILL.md 还原说明，运行对应卸载脚本（Windows 运行 dist\uninstall.ps1，macOS/Linux 运行 bash dist/uninstall.sh）将 Grok Build 100% 无痕还原为英文原版，完成后提醒我重启客户端。
```

---

### 四、手动安装方式（不使用 AI Agent）

#### Windows
1. 前往 **[Releases](https://github.com/Rollingthank/grok-build-zh-hans/releases/latest)** 下载最新版 `grok-build-zh-hans-v*.zip` 并解压到固定目录（请勿解压后删除，内部会存放 `backup/` 备份）。
2. 双击运行 **`一键安装汉化.bat`**（若安装目录在 `C:\Program Files`，请右键选择 **以管理员身份运行**）。
3. 完全退出并重新启动 **Grok Build** 即可生效；后续可双击 **`一键更新汉化.bat`** 全量更新，或双击 **`一键还原英文.bat`** 无痕还原。

#### macOS / Linux
```bash
git clone https://github.com/Rollingthank/grok-build-zh-hans.git ~/grok-build-zh-hans
cd ~/grok-build-zh-hans/dist
bash install.sh
```
- 手动指定路径：`bash install.sh --app-dir "/Applications/Cursor.app"`
- 从 GitHub Release 一键全量更新：`bash install.sh --upgrade`
- 一键无痕还原英文：`bash uninstall.sh`
- **macOS 签名提示**：由于注入 Molten/Glass 渲染入口会修改 `.app` 包内文件，`install.sh` 会在安装末尾自动执行本地自签名（`codesign --force --deep --sign -`）；若系统提示权限不足，按终端提示运行一次 `sudo codesign` 即可。

---

## 🔄 Grok Build 自动升级后，汉化会掉吗？需要重装吗？

基于 `v3.33.23 → v3.33.38` 实测，双引擎在客户端自动更新后的表现如下：

| 汉化层 | 存放位置 | 客户端升级后是否保留 | 说明 |
| :--- | :--- | :---: | :--- |
| **第一引擎：原生 NLS 语言包** | `%USERPROFILE%\.cursor\extensions\` 与 `argv.json` | ✅ **不掉** | 位于用户目录，升级不覆盖；顶部菜单栏、命令面板、右键菜单与原生设置依然保持中文 |
| **第二引擎：运行时 React/Glass UI 汉化** | `<安装目录>\resources\app\...\workbench\` | ⚠️ **会掉** | 客户端更新会整包替换 `resources\app\`，清除 `grok-zh-hans-runtime.js` 并还原 `workbench.html`，设置页里的 React/Glass 面板会回到英文 |

**结论：需要重新运行一次安装脚本（约 3 秒完成）。**
- 直接双击本地保留的 **`一键安装汉化.bat`**（或复制上方「二、客户端自动升级」引导词发给 AI Agent）。
- `install.ps1` 检测到新版纯净 `workbench.html` 时，会**自动刷新备份新版的原版 `workbench.html` 与 `product.json`**，既无缝恢复 100% 双引擎汉化，又保证日后一键还原与当前版本完全匹配。

---

## 📁 仓库目录结构

```text
.
├── SKILL.md                # 面向 AI Agent 的标准部署、验真与运维契约
├── README.md               # 项目说明与一键引导词
├── dist/                   # 可直接分发的汉化包产物与一键安装/更新/还原脚本
│   ├── extension/          # 原生 NLS 简体中文语言包 (14,684 条 100% 覆盖)
│   ├── themes-extension/   # 原创 5 套原生 VS Code 配色主题 (素笺/星雾/青岚/深空/暮炭)
│   ├── runtime/            # 运行时无侵入 Molten/Glass 汉化、主题与热更新引擎
│   ├── hot-patch.json      # 轻量热更新包（支持面板内免重启热更新词典与主题）
│   ├── version.json        # 最新版本元数据（零限流静态检查更新）
│   ├── install.ps1         # Windows PowerShell 安装/升级脚本（支持 -Upgrade）
│   ├── uninstall.ps1       # Windows PowerShell 一键无痕还原脚本
│   ├── install.sh          # macOS / Linux 安装/升级脚本（支持 --upgrade & 自动自签名）
│   ├── uninstall.sh        # macOS / Linux 一键无痕还原脚本
│   ├── 一键安装汉化.bat
│   ├── 一键更新汉化.bat
│   └── 一键还原英文.bat
├── scripts/                # 词条提取、切块、构建与完整性校验脚本
├── work/                   # 提取数据、分块与译文语料（用于后续版本增量维护）
└── source_snapshot/        # (已忽略) 本地源程序快照目录，不上传至仓库
```

## 📌 注意事项与反馈

- 本项目持续随 Grok Build 版本迭代维护；若新版本出现少量新增未汉化文案或适配问题，欢迎提交 [Issue](https://github.com/Rollingthank/grok-build-zh-hans/issues) 反馈。
- 本项目仅做本地界面语言汉化，不修改任何网络请求、账号凭据或核心业务逻辑，支持随时一键无痕还原。

## License

[MIT](./LICENSE)
