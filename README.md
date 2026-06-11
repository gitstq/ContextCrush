# 🎯 ContextCrush

> 智能代码上下文压缩工具 — 为AI Agent精简代码库，保留核心语义

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-0.1.0-orange)](https://github.com/gitstq/contextcrush/releases)
[![Tests](https://img.shields.io/badge/tests-34%20passing-brightgreen)](tests/)

---

## 🎉 项目介绍

**ContextCrush** 是一款专为 AI Agent 和 LLM 设计的智能代码上下文压缩工具。在将代码库发送给 AI 之前，ContextCrush 能够自动识别内容类型、移除冗余信息、压缩空白字符，并在保留核心语义的前提下显著减少 token 消耗。

### 为什么需要 ContextCrush？

- 💰 **降低 API 成本** — 减少 30%-70% 的 token 消耗
- ⚡ **加速 AI 响应** — 更短的上下文 = 更快的推理速度
- 🎯 **保留核心语义** — 智能压缩，不丢失关键逻辑
- 🔧 **开箱即用** — 支持多种语言和文件格式

---

## ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🐍 **多语言支持** | Python, JavaScript, TypeScript, Java, Go, Rust, C/C++, HTML, CSS |
| 📦 **多格式支持** | JSON, YAML, Markdown, 纯文本 |
| 🧠 **智能分类** | 自动识别文件类型，选择最优压缩策略 |
| 💬 **Token 预算** | 基于 tiktoken 的精确 token 计数与预算管理 |
| 🌳 **Git 感知** | 自动尊重 `.gitignore` 规则 |
| 🖥️ **美观 CLI** | 基于 Rich 的终端输出，支持树形目录展示 |
| 🔌 **Python API** | 程序化调用，轻松集成到现有工作流 |
| 📊 **压缩统计** | 详细的压缩率报告，直观了解节省效果 |

---

## 🚀 快速开始

### 安装

```bash
# 基础安装
pip install contextcrush

# 完整安装（含 AI 摘要和开发依赖）
pip install "contextcrush[all]"
```

### 一分钟上手

```bash
# 压缩单个文件
ccrush compress example.py --max-tokens 500

# 压缩整个目录
ccrush compress ./src --max-tokens 2000 --output crushed.txt

# 统计 token 数量
ccrush count ./src --pattern "*.py"

# 查看目录结构
ccrush tree ./project
```

### Python API 使用

```python
from contextcrush import ContextCrusher
from contextcrush.classifier import ContentType

# 创建压缩器
crusher = ContextCrusher(model="gpt-4", max_tokens=1000)

# 压缩文件
result = crusher.crush_file("my_script.py")
print(f"节省: {result.stats.token_savings * 100:.1f}%")

# 压缩目录
result = crusher.crush_directory("./src", pattern="*.py")
print(result.get_summary())

# 直接压缩文本
code = """
def hello():  # 问候函数
    print("Hello!")  # 打印
"""
compressed = crusher.crush_text(code, ContentType.PYTHON)
print(compressed)
```

---

## 📖 详细使用指南

### CLI 命令

#### `compress` — 压缩文件或目录

```bash
# 基本用法
ccrush compress <path>

# 指定 token 预算
ccrush compress ./src -t 2000

# 输出到文件
ccrush compress ./src -o output.txt

# 只处理特定类型文件
ccrush compress ./src -p "*.py"

# 忽略 .gitignore
ccrush compress ./src --no-gitignore

# 显示详细信息
ccrush compress ./src -v
```

#### `count` — 统计 token 数量

```bash
# 统计单个文件
ccrush count file.py

# 统计目录
ccrush count ./src

# 按模式过滤
ccrush count ./src -p "*.js"
```

#### `tree` — 树形展示目录

```bash
ccrush tree ./project
```

#### `info` — 显示工具信息

```bash
ccrush info
```

### 压缩策略

ContextCrush 根据内容类型自动选择最优压缩策略：

| 内容类型 | 压缩策略 |
|----------|----------|
| 代码文件 | 移除注释、压缩空白、简化格式 |
| JSON | 紧凑格式（移除换行和多余空格）|
| YAML/Markdown/文本 | 压缩连续空行、简化空白 |
| 未知类型 | 安全文本压缩 |

---

## 💡 设计思路与迭代规划

### 设计哲学

1. **保留语义优先** — 压缩的目标是减少 token，不是混淆代码
2. **零配置使用** — 智能识别，无需手动指定文件类型
3. **管道友好** — 支持 stdin/stdout，易于集成到 shell 管道
4. **预算驱动** — 以 token 预算为核心，而非简单的字符压缩

### 技术架构

```
Input (文件/目录/stdin)
    ↓
ContentClassifier (内容类型识别)
    ↓
StrategyRouter (策略路由)
    ├─ CodeCompressor (代码压缩)
    ├─ TextCompressor (文本压缩)
    └─ JSONCompressor (JSON压缩)
    ↓
TokenBudgetManager (token计数与预算控制)
    ↓
Output (压缩后内容)
```

### 迭代规划

- [x] v0.1.0 — 核心压缩功能、CLI、Python API
- [ ] v0.2.0 — AST 感知压缩（基于 tree-sitter）
- [ ] v0.3.0 — AI 辅助智能摘要
- [ ] v0.4.0 — MCP Server 模式
- [ ] v0.5.0 — 增量压缩与缓存

---

## 📦 打包与部署指南

### 开发环境搭建

```bash
git clone https://github.com/gitstq/contextcrush.git
cd contextcrush
make install-dev
```

### 运行测试

```bash
make test
```

### 代码格式化

```bash
make format
```

### 构建发布

```bash
make build
```

---

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'feat: add amazing feature'`)
4. 推送分支 (`git push origin feature/amazing-feature`)
5. 创建 Pull Request

请确保：
- 代码通过所有测试 (`make test`)
- 代码符合格式规范 (`make lint`)
- 提交信息遵循 [Conventional Commits](https://www.conventionalcommits.org/) 规范

---

## 📄 开源协议

本项目采用 [MIT License](LICENSE) 开源协议。

---

## 🙏 致谢

- 灵感来源于 [headroom](https://github.com/chopratejas/headroom) 项目
- Token 计数基于 [tiktoken](https://github.com/openai/tiktoken)
- CLI 界面基于 [Rich](https://github.com/Textualize/rich)
- 路径匹配基于 [pathspec](https://github.com/cpburnz/python-pathspec)

---

<p align="center">Made with ❤️ for AI Agent developers</p>
