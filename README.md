<p align="center">
  <h1 align="center">🪙 TokenSaver</h1>
  <p align="center">
    <strong>Lightweight CLI Command Output Token Intelligent Compression Engine</strong><br>
    轻量级CLI命令输出Token智能压缩引擎
  </p>
  <p align="center">
    <a href="#-english">English</a> ·
    <a href="#-简体中文">简体中文</a> ·
    <a href="#-繁體中文">繁體中文</a>
  </p>
  <p align="center">
    <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python 3.8+">
    <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License">
    <img src="https://img.shields.io/badge/Zero_Dependencies-✓-success.svg" alt="Zero Dependencies">
    <img src="https://img.shields.io/badge/Cross_Platform-✓-success.svg" alt="Cross Platform">
  </p>
</p>

---

<a id="-english"></a>

## 🎉 About TokenSaver

**TokenSaver** is a lightweight, zero-dependency CLI tool that intelligently compresses command-line output to dramatically reduce token consumption when using AI coding tools like **Claude Code**, **Cursor**, **Copilot**, **Windsurf**, and more.

### 💡 The Problem

Every time you run `git status`, `npm test`, `docker ps`, or any CLI command in an AI coding session, the full output consumes valuable tokens from your context window. A single `git log` with 500 lines can waste thousands of tokens — most of which are noise.

### 🚀 The Solution

TokenSaver intercepts command output and applies intelligent compression:
- **🧠 Smart Filtering**: Removes noise (empty lines, separators, progress bars) while preserving errors and important changes
- **📊 Aggregation**: Groups similar lines with counts (`Same line  [×50]`)
- **✂️ Deduplication**: Removes consecutive and exact duplicates
- **🎯 Context-Aware Truncation**: Keeps head, tail, and high-importance lines

### ✨ Key Features

- **📦 Zero Dependencies** — Pure Python 3.8+, no pip install needed
- **⚡ Blazing Fast** — <10ms overhead per command
- **🔧 35+ Built-in Command Profiles** — Optimized settings for git, npm, docker, kubectl, pytest, etc.
- **📊 Compression Statistics** — Track token savings over time with `tokensaver stats`
- **🪝 Shell Hook** — Auto-compress commands transparently (Bash/Zsh/Fish)
- **🎨 4 Compression Strategies** — smart, truncate, aggregate, dedup
- **🌐 Cross-Platform** — Works on Windows, macOS, Linux
- **⚙️ Fully Configurable** — Custom commands, strategies, and line limits
- **📋 Pipe Support** — Compress any command output via pipe: `cmd | tokensaver pipe`

### 📊 Typical Savings

| Command | Raw Tokens | Compressed | Savings |
|---------|-----------|------------|---------|
| `git status` | ~800 | ~200 | **75%** |
| `git log --oneline` (500 commits) | ~4,000 | ~600 | **85%** |
| `npm install` | ~3,000 | ~400 | **87%** |
| `docker ps -a` | ~1,200 | ~300 | **75%** |
| `pytest` (100 tests) | ~5,000 | ~800 | **84%** |

---

## 🚀 Quick Start

### Option 1: Direct Run (No Installation)

```bash
# Clone the repository
git clone https://github.com/gitstq/TokenSaver.git
cd TokenSaver

# Run a command with compression
python -m src.cli run git status
python -m src.cli run npm test
python -m src.cli run docker ps -a
```

### Option 2: Install as CLI Tool

```bash
# Clone and install
git clone https://github.com/gitstq/TokenSaver.git
cd TokenSaver
pip install -e .

# Now use directly
tokensaver run git status
tokensaver run npm test
```

### Option 3: Pipe Mode

```bash
# Compress any command output
git log --oneline | python -m src.cli pipe
find . -name "*.py" | python -m src.cli pipe
```

### Option 4: Shell Hook (Auto-Compress)

```bash
# Install shell hook for transparent compression
python -m src.cli hook install

# Now all supported commands are auto-compressed!
git status    # Automatically compressed
npm test      # Automatically compressed
docker ps     # Automatically compressed

# Uninstall when needed
python -m src.cli hook uninstall
```

---

## 📖 Detailed Usage Guide

### Run Commands

```bash
# Basic usage
tokensaver run <command> [args...]

# With specific strategy
tokensaver run git log --oneline -s truncate

# With custom line limit
tokensaver run docker ps -a -m 50

# Strip ANSI colors
tokensaver run npm test --no-color

# Raw output (no stats footer)
tokensaver run git status --raw
```

### Compression Strategies

| Strategy | Description | Best For |
|----------|-------------|----------|
| `smart` | Multi-stage intelligent pipeline (default) | Most commands |
| `truncate` | Simple head/tail truncation | Very long outputs |
| `aggregate` | Group similar lines with counts | Repetitive output |
| `dedup` | Remove duplicate lines | Logs, listings |

### View Statistics

```bash
# Show compression statistics
tokensaver stats

# Output as JSON
tokensaver stats --json

# Reset statistics
tokensaver stats --reset
```

### Configuration

```bash
# Show all configuration
tokensaver config --show

# Get specific value
tokensaver config --get default_max_lines

# Set configuration
tokensaver config --set default_max_lines 300
tokensaver config --set default_strategy aggregate

# Reset to defaults
tokensaver config --reset
```

### List Supported Commands

```bash
tokensaver list
```

---

## 💡 Design Philosophy & Roadmap

### Design Principles

1. **Zero Dependencies** — Works everywhere Python runs, no setup friction
2. **Transparent** — Doesn't change command behavior, only compresses output
3. **Smart by Default** — "smart" strategy handles most cases well
4. **Extensible** — Custom command profiles and strategies
5. **Privacy-First** — All processing happens locally, no data leaves your machine

### Roadmap

- [ ] **v1.1**: LLM-aware compression (understand code semantics)
- [ ] **v1.2**: MCP Server integration (compress for AI agents directly)
- [ ] **v1.3**: Per-command custom filter rules via YAML config
- [ ] **v1.4**: Real-time streaming compression
- [ ] **v2.0**: Machine learning-based importance scoring

### Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

---

## 📦 Installation & Deployment

### Requirements

- Python 3.8 or higher
- No external dependencies

### Install from Source

```bash
git clone https://github.com/gitstq/TokenSaver.git
cd TokenSaver
pip install -e .
```

### Run Tests

```bash
python -m unittest discover tests -v
```

### Uninstall

```bash
pip uninstall tokensaver
```

---

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feat/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. Push to the branch (`git push origin feat/amazing-feature`)
5. Open a Pull Request

Please read [CONTRIBUTING.md](CONTRIBUTING.md) for details on our code of conduct and the process for submitting pull requests.

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

<a id="-简体中文"></a>

## 🎉 项目介绍

**TokenSaver** 是一款轻量级、零依赖的CLI工具，能够智能压缩命令行输出，大幅减少使用 **Claude Code**、**Cursor**、**Copilot**、**Windsurf** 等AI编码工具时的Token消耗。

### 💡 解决的痛点

每次在AI编码会话中运行 `git status`、`npm test`、`docker ps` 等命令时，完整输出会消耗上下文窗口中宝贵的Token。一次包含500行的 `git log` 可能浪费数千个Token——其中大部分是噪音。

### 🚀 解决方案

TokenSaver 拦截命令输出并应用智能压缩：
- **🧠 智能过滤**：移除噪音（空行、分隔符、进度条），保留错误和重要变更
- **📊 聚合压缩**：将相似行分组计数（`Same line  [×50]`）
- **✂️ 去重处理**：移除连续和完全重复的行
- **🎯 上下文感知截断**：保留头部、尾部和高重要性行

### ✨ 核心特性

- **📦 零依赖** — 纯Python 3.8+实现，无需pip安装
- **⚡ 极速处理** — 每条命令额外开销 <10ms
- **🔧 35+ 内置命令配置** — 为git、npm、docker、kubectl、pytest等优化
- **📊 压缩统计** — 通过 `tokensaver stats` 跟踪Token节省情况
- **🪝 Shell钩子** — 透明自动压缩（Bash/Zsh/Fish）
- **🎨 4种压缩策略** — smart、truncate、aggregate、dedup
- **🌐 跨平台** — 支持Windows、macOS、Linux
- **⚙️ 完全可配置** — 自定义命令、策略和行数限制
- **📋 管道支持** — 通过管道压缩任意命令输出：`cmd | tokensaver pipe`

### 📊 典型节省效果

| 命令 | 原始Token | 压缩后 | 节省比例 |
|------|----------|--------|---------|
| `git status` | ~800 | ~200 | **75%** |
| `git log --oneline`（500条提交） | ~4,000 | ~600 | **85%** |
| `npm install` | ~3,000 | ~400 | **87%** |
| `docker ps -a` | ~1,200 | ~300 | **75%** |
| `pytest`（100个测试） | ~5,000 | ~800 | **84%** |

---

## 🚀 快速开始

### 方式一：直接运行（无需安装）

```bash
# 克隆仓库
git clone https://github.com/gitstq/TokenSaver.git
cd TokenSaver

# 带压缩运行命令
python -m src.cli run git status
python -m src.cli run npm test
python -m src.cli run docker ps -a
```

### 方式二：安装为CLI工具

```bash
# 克隆并安装
git clone https://github.com/gitstq/TokenSaver.git
cd TokenSaver
pip install -e .

# 直接使用
tokensaver run git status
tokensaver run npm test
```

### 方式三：管道模式

```bash
# 压缩任意命令输出
git log --oneline | python -m src.cli pipe
find . -name "*.py" | python -m src.cli pipe
```

### 方式四：Shell钩子（自动压缩）

```bash
# 安装Shell钩子实现透明压缩
python -m src.cli hook install

# 现在所有支持的命令都会自动压缩！
git status    # 自动压缩
npm test      # 自动压缩
docker ps     # 自动压缩

# 需要时卸载
python -m src.cli hook uninstall
```

---

## 📖 详细使用指南

### 运行命令

```bash
# 基本用法
tokensaver run <命令> [参数...]

# 指定压缩策略
tokensaver run git log --oneline -s truncate

# 自定义行数限制
tokensaver run docker ps -a -m 50

# 去除ANSI颜色码
tokensaver run npm test --no-color

# 纯净输出（无统计信息）
tokensaver run git status --raw
```

### 压缩策略

| 策略 | 说明 | 适用场景 |
|------|------|---------|
| `smart` | 多阶段智能管道（默认） | 大多数命令 |
| `truncate` | 简单的头尾截断 | 超长输出 |
| `aggregate` | 相似行分组计数 | 重复性输出 |
| `dedup` | 移除重复行 | 日志、列表 |

### 查看统计

```bash
# 显示压缩统计
tokensaver stats

# JSON格式输出
tokensaver stats --json

# 重置统计
tokensaver stats --reset
```

### 配置管理

```bash
# 显示所有配置
tokensaver config --show

# 获取特定值
tokensaver config --get default_max_lines

# 设置配置
tokensaver config --set default_max_lines 300
tokensaver config --set default_strategy aggregate

# 重置为默认值
tokensaver config --reset
```

### 查看支持的命令

```bash
tokensaver list
```

---

## 💡 设计思路与迭代规划

### 设计原则

1. **零依赖** — 有Python就能运行，无安装摩擦
2. **透明无感** — 不改变命令行为，只压缩输出
3. **智能默认** — "smart"策略能处理好大多数场景
4. **可扩展** — 自定义命令配置和策略
5. **隐私优先** — 所有处理在本地完成，数据不离开你的机器

### 迭代规划

- [ ] **v1.1**: LLM感知压缩（理解代码语义）
- [ ] **v1.2**: MCP Server集成（直接为AI Agent压缩）
- [ ] **v1.3**: 通过YAML配置自定义过滤规则
- [ ] **v1.4**: 实时流式压缩
- [ ] **v2.0**: 基于机器学习的重要性评分

### 贡献

欢迎贡献！请参阅 [CONTRIBUTING.md](CONTRIBUTING.md) 了解指南。

---

## 📦 安装与部署

### 环境要求

- Python 3.8 或更高版本
- 无外部依赖

### 从源码安装

```bash
git clone https://github.com/gitstq/TokenSaver.git
cd TokenSaver
pip install -e .
```

### 运行测试

```bash
python -m unittest discover tests -v
```

### 卸载

```bash
pip uninstall tokensaver
```

---

## 🤝 贡献指南

1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feat/amazing-feature`)
3. 提交更改 (`git commit -m 'feat: add amazing feature'`)
4. 推送到分支 (`git push origin feat/amazing-feature`)
5. 发起 Pull Request

请阅读 [CONTRIBUTING.md](CONTRIBUTING.md) 了解行为准则和PR提交流程。

## 📄 开源协议

本项目基于 MIT 协议开源 — 详见 [LICENSE](LICENSE) 文件。

---

<a id="-繁體中文"></a>

## 🎉 專案介紹

**TokenSaver** 是一款輕量級、零依賴的CLI工具，能夠智慧壓縮命令列輸出，大幅減少使用 **Claude Code**、**Cursor**、**Copilot**、**Windsurf** 等AI編碼工具時的Token消耗。

### 💡 解決的痛點

每次在AI編碼會話中執行 `git status`、`npm test`、`docker ps` 等命令時，完整輸出會消耗上下文視窗中寶貴的Token。一次包含500行的 `git log` 可能浪費數千個Token——其中大部分是雜訊。

### 🚀 解決方案

TokenSaver 攔截命令輸出並應用智慧壓縮：
- **🧠 智慧過濾**：移除雜訊（空行、分隔符、進度條），保留錯誤和重要變更
- **📊 聚合壓縮**：將相似行分組計數（`Same line  [×50]`）
- **✂️ 去重處理**：移除連續和完全重複的行
- **🎯 上下文感知截斷**：保留頭部、尾部和高重要性行

### ✨ 核心特性

- **📦 零依賴** — 純Python 3.8+實現，無需pip安裝
- **⚡ 極速處理** — 每條命令額外開銷 <10ms
- **🔧 35+ 內建命令設定** — 為git、npm、docker、kubectl、pytest等最佳化
- **📊 壓縮統計** — 透過 `tokensaver stats` 追蹤Token節省情況
- **🪝 Shell鉤子** — 透明自動壓縮（Bash/Zsh/Fish）
- **🎨 4種壓縮策略** — smart、truncate、aggregate、dedup
- **🌐 跨平台** — 支援Windows、macOS、Linux
- **⚙️ 完全可配置** — 自訂命令、策略和行數限制
- **📋 管道支援** — 透過管道壓縮任意命令輸出：`cmd | tokensaver pipe`

### 📊 典型節省效果

| 命令 | 原始Token | 壓縮後 | 節省比例 |
|------|----------|--------|---------|
| `git status` | ~800 | ~200 | **75%** |
| `git log --oneline`（500筆提交） | ~4,000 | ~600 | **85%** |
| `npm install` | ~3,000 | ~400 | **87%** |
| `docker ps -a` | ~1,200 | ~300 | **75%** |
| `pytest`（100個測試） | ~5,000 | ~800 | **84%** |

---

## 🚀 快速開始

### 方式一：直接執行（無需安裝）

```bash
# 克隆倉庫
git clone https://github.com/gitstq/TokenSaver.git
cd TokenSaver

# 帶壓縮執行命令
python -m src.cli run git status
python -m src.cli run npm test
python -m src.cli run docker ps -a
```

### 方式二：安裝為CLI工具

```bash
# 克隆並安裝
git clone https://github.com/gitstq/TokenSaver.git
cd TokenSaver
pip install -e .

# 直接使用
tokensaver run git status
tokensaver run npm test
```

### 方式三：管道模式

```bash
# 壓縮任意命令輸出
git log --oneline | python -m src.cli pipe
find . -name "*.py" | python -m src.cli pipe
```

### 方式四：Shell鉤子（自動壓縮）

```bash
# 安裝Shell鉤子實現透明壓縮
python -m src.cli hook install

# 現在所有支援的命令都會自動壓縮！
git status    # 自動壓縮
npm test      # 自動壓縮
docker ps     # 自動壓縮

# 需要時解除安裝
python -m src.cli hook uninstall
```

---

## 📖 詳細使用指南

### 執行命令

```bash
# 基本用法
tokensaver run <命令> [參數...]

# 指定壓縮策略
tokensaver run git log --oneline -s truncate

# 自訂行數限制
tokensaver run docker ps -a -m 50

# 去除ANSI顏色碼
tokensaver run npm test --no-color

# 純淨輸出（無統計資訊）
tokensaver run git status --raw
```

### 壓縮策略

| 策略 | 說明 | 適用場景 |
|------|------|---------|
| `smart` | 多階段智慧管道（預設） | 大多數命令 |
| `truncate` | 簡單的頭尾截斷 | 超長輸出 |
| `aggregate` | 相似行分組計數 | 重複性輸出 |
| `dedup` | 移除重複行 | 日誌、列表 |

### 查看統計

```bash
# 顯示壓縮統計
tokensaver stats

# JSON格式輸出
tokensaver stats --json

# 重置統計
tokensaver stats --reset
```

### 設定管理

```bash
# 顯示所有設定
tokensaver config --show

# 取得特定值
tokensaver config --get default_max_lines

# 設定配置
tokensaver config --set default_max_lines 300
tokensaver config --set default_strategy aggregate

# 重置為預設值
tokensaver config --reset
```

### 查看支援的命令

```bash
tokensaver list
```

---

## 💡 設計思路與迭代規劃

### 設計原則

1. **零依賴** — 有Python就能執行，無安裝摩擦
2. **透明無感** — 不改變命令行為，只壓縮輸出
3. **智慧預設** — "smart"策略能處理好大多數場景
4. **可擴展** — 自訂命令設定和策略
5. **隱私優先** — 所有處理在本地完成，資料不離開你的機器

### 迭代規劃

- [ ] **v1.1**: LLM感知壓縮（理解程式碼語義）
- [ ] **v1.2**: MCP Server整合（直接為AI Agent壓縮）
- [ ] **v1.3**: 透過YAML設定自訂過濾規則
- [ ] **v1.4**: 即時串流壓縮
- [ ] **v2.0**: 基於機器學習的重要性評分

### 貢獻

歡迎貢獻！請參閱 [CONTRIBUTING.md](CONTRIBUTING.md) 了解指南。

---

## 📦 安裝與部署

### 環境要求

- Python 3.8 或更高版本
- 無外部依賴

### 從原始碼安裝

```bash
git clone https://github.com/gitstq/TokenSaver.git
cd TokenSaver
pip install -e .
```

### 執行測試

```bash
python -m unittest discover tests -v
```

### 解除安裝

```bash
pip uninstall tokensaver
```

---

## 🤝 貢獻指南

1. Fork 本倉庫
2. 建立功能分支 (`git checkout -b feat/amazing-feature`)
3. 提交變更 (`git commit -m 'feat: add amazing feature'`)
4. 推送到分支 (`git push origin feat/amazing-feature`)
5. 發起 Pull Request

請閱讀 [CONTRIBUTING.md](CONTRIBUTING.md) 了解行為準則和PR提交流程。

## 📄 開源協議

本專案基於 MIT 協議開源 — 詳見 [LICENSE](LICENSE) 檔案。
