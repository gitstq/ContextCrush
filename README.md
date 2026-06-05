<div align="center">

# 🗜️ ContextCrush

**Lightweight AI Context Intelligent Compression Engine**

*轻量级AI上下文智能压缩引擎 · 零依赖 · 50-90% Token 削减*

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-brightgreen)](requirements.txt)
[![Tests](https://img.shields.io/badge/Tests-22%20passed-success)](tests/)

[English](#english) · [简体中文](#简体中文) · [繁體中文](#繁體中文)

</div>

---

## <a name="english"></a> 🎉 English

### Introduction

ContextCrush is a **zero-dependency** Python library and CLI tool that intelligently compresses AI agent context before sending to LLMs. It automatically detects content types (JSON, code, logs, markdown, text) and applies specialized compression algorithms to achieve **50-90% token reduction** while preserving semantic meaning.

**Why ContextCrush?**
- 💰 **Save money** — Reduce API costs by 50-90%
- ⚡ **Faster responses** — Shorter prompts = faster LLM inference
- 🔒 **Privacy-first** — Runs entirely locally, no data leaves your machine
- 🎯 **Smart detection** — Auto-detects content type and applies optimal compression
- 🛠️ **CLI + Library** — Use as a command-line tool or Python library

### ✨ Core Features

| Feature | Description |
|---------|-------------|
| 🧠 **Smart Content Routing** | Auto-detects JSON, code, logs, markdown, and plain text |
| 📦 **JSON Compressor** | Collapses large arrays, truncates long strings, preserves structure |
| 💻 **Code Compressor** | Removes comments, deduplicates lines, preserves function signatures |
| 📋 **Log Compressor** | Groups similar lines, keeps errors, summarizes repetitive patterns |
| 📝 **Markdown Compressor** | Preserves headers and structure, compresses paragraph content |
| 📄 **Text Compressor** | Extracts key sentences, removes boilerplate, compresses whitespace |
| 🔧 **CLI Tool** | Pipe-friendly command-line interface with multiple commands |
| 📊 **Batch Processing** | Compress multiple files with progress tracking |

### 🚀 Quick Start

#### Installation

```bash
# Install from source
pip install git+https://github.com/gitstq/ContextCrush.git

# Or clone and install locally
git clone https://github.com/gitstq/ContextCrush.git
cd ContextCrush
pip install -e .
```

#### CLI Usage

```bash
# Compress a file
contextcrush compress input.txt -o output.txt --stats

# Pipe mode (perfect for AI agents)
cat large_log.txt | contextcrush pipe --type log --ratio 0.3

# Batch compress multiple files
contextcrush batch *.log -o compressed/ --ratio 0.4

# Check token statistics
contextcrush stats document.md

# Detect content type
contextcrush detect file.txt
```

#### Python Library

```python
from contextcrush import Compressor

# Create compressor with 50% target reduction
compressor = Compressor(target_ratio=0.5)

# Compress text (auto-detects content type)
result = compressor.compress(your_long_text)

print(f"Saved {result.tokens_saved} tokens ({result.savings_percentage:.1f}%)")
print(result.compressed_text)

# Force specific content type
result = compressor.compress(json_text, content_type="json")

# Batch processing
from contextcrush.router import BatchProcessor

processor = BatchProcessor(compressor=compressor)
results = processor.process([text1, text2, text3])
summary = processor.get_summary(results)
print(f"Overall savings: {summary['overall_savings_percentage']:.1f}%")
```

### 📖 Detailed Usage

#### Compression Ratios

| Ratio | Use Case |
|-------|----------|
| `0.3` | Aggressive — Maximum savings, for large logs/code |
| `0.5` | Balanced — Default, good for most content |
| `0.7` | Conservative — Minimal compression, preserves more detail |

#### Content Type Detection

ContextCrush automatically detects:
- **JSON** — `{...}` or `[...]` structures
- **Code** — Function/class definitions, imports
- **Logs** — Timestamped entries with log levels
- **Markdown** — Headers, lists, code blocks
- **Text** — General prose and documents

#### CLI Commands

```bash
contextcrush compress <file> [options]
  -o, --output       Output file path
  --ratio            Target compression ratio (0.1-0.9)
  --type             Force content type
  --no-structure     Don't preserve structure
  --stats            Show compression statistics
  --json             Output stats as JSON

contextcrush stats <file>
  --json             Output as JSON

contextcrush pipe [options]
  --ratio            Target compression ratio
  --type             Force content type
  --stats            Show statistics to stderr

contextcrush batch <files...> -o <dir>
  --ratio            Target compression ratio
  --type             Force content type
  --json             Output summary as JSON

contextcrush detect <file>
```

### 💡 Design Philosophy

ContextCrush was inspired by the need to reduce token usage when working with AI coding agents and LLM applications. Unlike generic compression tools, ContextCrush:

1. **Understands content types** — Different compression strategies for JSON vs code vs logs
2. **Preserves semantics** — Maintains the meaning and structure critical for LLM comprehension
3. **Runs locally** — No external APIs, no data transmission, complete privacy
4. **Zero dependencies** — Pure Python standard library, no installation headaches

### 📦 Packaging & Deployment

```bash
# Build package
make build

# Run tests
make test

# Install locally
make install

# Quick demo
make demo
```

### 🤝 Contributing

Contributions are welcome! Please feel free to submit issues and pull requests.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

## <a name="简体中文"></a> 🎉 简体中文

### 项目介绍

ContextCrush 是一个**零依赖**的 Python 库和 CLI 工具，能够在将 AI Agent 上下文发送给大语言模型之前进行智能压缩。它可以自动检测内容类型（JSON、代码、日志、Markdown、文本），并应用专门的压缩算法，实现 **50-90% 的 Token 削减**，同时保留语义信息。

**为什么选择 ContextCrush？**
- 💰 **省钱** — 减少 50-90% 的 API 调用成本
- ⚡ **响应更快** — 更短的提示词 = 更快的 LLM 推理速度
- 🔒 **隐私优先** — 完全本地运行，数据不会离开你的机器
- 🎯 **智能检测** — 自动检测内容类型并应用最优压缩策略
- 🛠️ **CLI + 库** — 既可作为命令行工具，也可作为 Python 库使用

### ✨ 核心特性

| 特性 | 说明 |
|------|------|
| 🧠 **智能内容路由** | 自动检测 JSON、代码、日志、Markdown 和普通文本 |
| 📦 **JSON 压缩器** | 折叠大数组、截断长字符串、保留结构 |
| 💻 **代码压缩器** | 移除注释、去重行、保留函数签名 |
| 📋 **日志压缩器** | 分组相似行、保留错误信息、总结重复模式 |
| 📝 **Markdown 压缩器** | 保留标题和结构、压缩段落内容 |
| 📄 **文本压缩器** | 提取关键句子、移除样板内容、压缩空白 |
| 🔧 **CLI 工具** | 支持管道的命令行界面，多种命令 |
| 📊 **批处理** | 批量压缩多个文件，带进度跟踪 |

### 🚀 快速开始

#### 安装

```bash
# 从源码安装
pip install git+https://github.com/gitstq/ContextCrush.git

# 或克隆后本地安装
git clone https://github.com/gitstq/ContextCrush.git
cd ContextCrush
pip install -e .
```

#### CLI 使用

```bash
# 压缩文件
contextcrush compress input.txt -o output.txt --stats

# 管道模式（适合 AI Agent）
cat large_log.txt | contextcrush pipe --type log --ratio 0.3

# 批量压缩多个文件
contextcrush batch *.log -o compressed/ --ratio 0.4

# 查看 Token 统计
contextcrush stats document.md

# 检测内容类型
contextcrush detect file.txt
```

#### Python 库

```python
from contextcrush import Compressor

# 创建压缩器，目标减少 50%
compressor = Compressor(target_ratio=0.5)

# 压缩文本（自动检测内容类型）
result = compressor.compress(your_long_text)

print(f"节省了 {result.tokens_saved} 个 Token ({result.savings_percentage:.1f}%)")
print(result.compressed_text)

# 强制指定内容类型
result = compressor.compress(json_text, content_type="json")

# 批量处理
from contextcrush.router import BatchProcessor

processor = BatchProcessor(compressor=compressor)
results = processor.process([text1, text2, text3])
summary = processor.get_summary(results)
print(f"总体节省: {summary['overall_savings_percentage']:.1f}%")
```

### 📖 详细使用指南

#### 压缩比例

| 比例 | 使用场景 |
|------|----------|
| `0.3` | 激进模式 — 最大节省，适合大日志/代码 |
| `0.5` | 平衡模式 — 默认，适合大多数内容 |
| `0.7` | 保守模式 — 最小压缩，保留更多细节 |

#### 内容类型检测

ContextCrush 自动检测：
- **JSON** — `{...}` 或 `[...]` 结构
- **代码** — 函数/类定义、导入语句
- **日志** — 带时间戳和日志级别的条目
- **Markdown** — 标题、列表、代码块
- **文本** — 普通散文和文档

### 💡 设计思路

ContextCrush 的设计灵感来源于减少 AI 编程助手和 LLM 应用中的 Token 使用需求。与通用压缩工具不同，ContextCrush：

1. **理解内容类型** — 针对 JSON、代码、日志采用不同的压缩策略
2. **保留语义** — 维护对 LLM 理解至关重要的含义和结构
3. **本地运行** — 不调用外部 API，不传输数据，完全保护隐私
4. **零依赖** — 纯 Python 标准库，安装无忧

### 📦 打包与部署

```bash
# 构建包
make build

# 运行测试
make test

# 本地安装
make install

# 快速演示
make demo
```

### 🤝 贡献指南

欢迎贡献！请随时提交 Issue 和 Pull Request。

1. Fork 本仓库
2. 创建你的功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交你的更改 (`git commit -m 'feat: add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 打开 Pull Request

### 📄 开源协议

本项目采用 MIT 协议 — 详见 [LICENSE](LICENSE) 文件。

---

## <a name="繁體中文"></a> 🎉 繁體中文

### 專案介紹

ContextCrush 是一個**零依賴**的 Python 函式庫和 CLI 工具，能夠在將 AI Agent 上下文發送給大型語言模型之前進行智慧壓縮。它可以自動偵測內容類型（JSON、程式碼、日誌、Markdown、文字），並應用專門的壓縮演算法，實現 **50-90% 的 Token 削減**，同時保留語意資訊。

**為什麼選擇 ContextCrush？**
- 💰 **省錢** — 減少 50-90% 的 API 呼叫成本
- ⚡ **回應更快** — 更短的提示詞 = 更快的 LLM 推理速度
- 🔒 **隱私優先** — 完全本地執行，資料不會離開你的機器
- 🎯 **智慧偵測** — 自動偵測內容類型並應用最佳壓縮策略
- 🛠️ **CLI + 函式庫** — 既可作為命令列工具，也可作為 Python 函式庫使用

### ✨ 核心特性

| 特性 | 說明 |
|------|------|
| 🧠 **智慧內容路由** | 自動偵測 JSON、程式碼、日誌、Markdown 和普通文字 |
| 📦 **JSON 壓縮器** | 折疊大陣列、截斷長字串、保留結構 |
| 💻 **程式碼壓縮器** | 移除註解、去重行、保留函式簽名 |
| 📋 **日誌壓縮器** | 分組相似行、保留錯誤資訊、總結重複模式 |
| 📝 **Markdown 壓縮器** | 保留標題和結構、壓縮段落內容 |
| 📄 **文字壓縮器** | 提取關鍵句子、移除樣板內容、壓縮空白 |
| 🔧 **CLI 工具** | 支援管道的命令列介面，多種命令 |
| 📊 **批次處理** | 批次壓縮多個檔案，帶進度追蹤 |

### 🚀 快速開始

#### 安裝

```bash
# 從原始碼安裝
pip install git+https://github.com/gitstq/ContextCrush.git

# 或複製後本地安裝
git clone https://github.com/gitstq/ContextCrush.git
cd ContextCrush
pip install -e .
```

#### CLI 使用

```bash
# 壓縮檔案
contextcrush compress input.txt -o output.txt --stats

# 管道模式（適合 AI Agent）
cat large_log.txt | contextcrush pipe --type log --ratio 0.3

# 批次壓縮多個檔案
contextcrush batch *.log -o compressed/ --ratio 0.4

# 查看 Token 統計
contextcrush stats document.md

# 偵測內容類型
contextcrush detect file.txt
```

#### Python 函式庫

```python
from contextcrush import Compressor

# 建立壓縮器，目標減少 50%
compressor = Compressor(target_ratio=0.5)

# 壓縮文字（自動偵測內容類型）
result = compressor.compress(your_long_text)

print(f"節省了 {result.tokens_saved} 個 Token ({result.savings_percentage:.1f}%)")
print(result.compressed_text)

# 強制指定內容類型
result = compressor.compress(json_text, content_type="json")

# 批次處理
from contextcrush.router import BatchProcessor

processor = BatchProcessor(compressor=compressor)
results = processor.process([text1, text2, text3])
summary = processor.get_summary(results)
print(f"總體節省: {summary['overall_savings_percentage']:.1f}%")
```

### 📖 詳細使用指南

#### 壓縮比例

| 比例 | 使用場景 |
|------|----------|
| `0.3` | 激進模式 — 最大節省，適合大日誌/程式碼 |
| `0.5` | 平衡模式 — 預設，適合大多數內容 |
| `0.7` | 保守模式 — 最小壓縮，保留更多細節 |

#### 內容類型偵測

ContextCrush 自動偵測：
- **JSON** — `{...}` 或 `[...]` 結構
- **程式碼** — 函式/類別定義、匯入陳述式
- **日誌** — 帶時間戳和日誌層級的條目
- **Markdown** — 標題、清單、程式碼區塊
- **文字** — 普通散文和文件

### 💡 設計理念

ContextCrush 的設計靈感來源於減少 AI 程式設計助手和 LLM 應用中的 Token 使用需求。與通用壓縮工具不同，ContextCrush：

1. **理解內容類型** — 針對 JSON、程式碼、日誌採用不同的壓縮策略
2. **保留語意** — 維護對 LLM 理解至關重要的含義和結構
3. **本地執行** — 不呼叫外部 API，不傳輸資料，完全保護隱私
4. **零依賴** — 純 Python 標準函式庫，安裝無憂

### 📦 打包與部署

```bash
# 建置套件
make build

# 執行測試
make test

# 本地安裝
make install

# 快速演示
make demo
```

### 🤝 貢獻指南

歡迎貢獻！請隨時提交 Issue 和 Pull Request。

1. Fork 本倉庫
2. 建立你的功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交你的更改 (`git commit -m 'feat: add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 開啟 Pull Request

### 📄 開源協議

本專案採用 MIT 協議 — 詳見 [LICENSE](LICENSE) 檔案。

---

<div align="center">

**Made with ❤️ for the AI community**

[⭐ Star this repo](https://github.com/gitstq/ContextCrush) · [🐛 Report Issue](https://github.com/gitstq/ContextCrush/issues) · [🤝 Contribute](https://github.com/gitstq/ContextCrush/pulls)

</div>
