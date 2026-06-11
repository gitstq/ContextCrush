# 🎯 ContextCrush

> Intelligent Code Context Compression Tool — Streamline Codebases for AI Agents While Preserving Core Semantics

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-0.1.0-orange)](https://github.com/gitstq/contextcrush/releases)
[![Tests](https://img.shields.io/badge/tests-34%20passing-brightgreen)](tests/)

---

## 🎉 Introduction

**ContextCrush** is an intelligent code context compression tool designed specifically for AI Agents and LLMs. Before sending your codebase to AI, ContextCrush automatically identifies content types, removes redundant information, compresses whitespace, and significantly reduces token consumption while preserving core semantics.

### Why ContextCrush?

- 💰 **Reduce API Costs** — Save 30%-70% on token consumption
- ⚡ **Faster AI Responses** — Shorter context = faster inference
- 🎯 **Preserve Semantics** — Smart compression without losing critical logic
- 🔧 **Works Out of the Box** — Supports multiple languages and file formats

---

## ✨ Key Features

| Feature | Description |
|---------|-------------|
| 🐍 **Multi-Language Support** | Python, JavaScript, TypeScript, Java, Go, Rust, C/C++, HTML, CSS |
| 📦 **Multi-Format Support** | JSON, YAML, Markdown, Plain Text |
| 🧠 **Smart Classification** | Auto-detect file types and select optimal compression strategy |
| 💬 **Token Budget** | Precise token counting and budget management via tiktoken |
| 🌳 **Git-Aware** | Automatically respects `.gitignore` rules |
| 🖥️ **Beautiful CLI** | Rich terminal output with tree view support |
| 🔌 **Python API** | Programmatic access for easy integration |
| 📊 **Compression Stats** | Detailed reports showing savings |

---

## 🚀 Quick Start

### Installation

```bash
# Basic installation
pip install contextcrush

# Full installation (with AI summary and dev dependencies)
pip install "contextcrush[all]"
```

### One-Minute Tutorial

```bash
# Compress a single file
ccrush compress example.py --max-tokens 500

# Compress an entire directory
ccrush compress ./src --max-tokens 2000 --output crushed.txt

# Count tokens
ccrush count ./src --pattern "*.py"

# View directory structure
ccrush tree ./project
```

### Python API Usage

```python
from contextcrush import ContextCrusher
from contextcrush.classifier import ContentType

# Create crusher
crusher = ContextCrusher(model="gpt-4", max_tokens=1000)

# Compress a file
result = crusher.crush_file("my_script.py")
print(f"Savings: {result.stats.token_savings * 100:.1f}%")

# Compress a directory
result = crusher.crush_directory("./src", pattern="*.py")
print(result.get_summary())

# Compress text directly
code = """
def hello():  # greeting function
    print("Hello!")  # print
"""
compressed = crusher.crush_text(code, ContentType.PYTHON)
print(compressed)
```

---

## 📖 Detailed Usage Guide

### CLI Commands

#### `compress` — Compress files or directories

```bash
# Basic usage
ccrush compress <path>

# Specify token budget
ccrush compress ./src -t 2000

# Output to file
ccrush compress ./src -o output.txt

# Filter by pattern
ccrush compress ./src -p "*.py"

# Ignore .gitignore
ccrush compress ./src --no-gitignore

# Verbose output
ccrush compress ./src -v
```

#### `count` — Count tokens

```bash
# Count single file
ccrush count file.py

# Count directory
ccrush count ./src

# Filter by pattern
ccrush count ./src -p "*.js"
```

#### `tree` — Tree view of directory

```bash
ccrush tree ./project
```

#### `info` — Show tool information

```bash
ccrush info
```

### Compression Strategies

ContextCrush automatically selects the optimal strategy based on content type:

| Content Type | Strategy |
|--------------|----------|
| Code Files | Remove comments, compress whitespace, simplify formatting |
| JSON | Compact format (remove newlines and extra spaces) |
| YAML/Markdown/Text | Compress consecutive blank lines, simplify whitespace |
| Unknown | Safe text compression |

---

## 💡 Design Philosophy & Roadmap

### Design Principles

1. **Semantics First** — Compression reduces tokens, not readability
2. **Zero Configuration** — Intelligent detection, no manual file type specification
3. **Pipe Friendly** — Supports stdin/stdout for easy shell integration
4. **Budget Driven** — Token budget as the core, not simple character compression

### Architecture

```
Input (file/directory/stdin)
    ↓
ContentClassifier (content type detection)
    ↓
StrategyRouter (strategy routing)
    ├─ CodeCompressor (code compression)
    ├─ TextCompressor (text compression)
    └─ JSONCompressor (JSON compression)
    ↓
TokenBudgetManager (token counting & budget control)
    ↓
Output (compressed content)
```

### Roadmap

- [x] v0.1.0 — Core compression, CLI, Python API
- [ ] v0.2.0 — AST-aware compression (tree-sitter based)
- [ ] v0.3.0 — AI-assisted intelligent summarization
- [ ] v0.4.0 — MCP Server mode
- [ ] v0.5.0 — Incremental compression & caching

---

## 📦 Build & Deploy Guide

### Development Setup

```bash
git clone https://github.com/gitstq/contextcrush.git
cd contextcrush
make install-dev
```

### Run Tests

```bash
make test
```

### Code Formatting

```bash
make format
```

### Build Release

```bash
make build
```

---

## 🤝 Contributing

Issues and Pull Requests are welcome!

1. Fork this repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'feat: add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Create a Pull Request

Please ensure:
- All tests pass (`make test`)
- Code follows style guidelines (`make lint`)
- Commits follow [Conventional Commits](https://www.conventionalcommits.org/)

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

---

## 🙏 Acknowledgments

- Inspired by [headroom](https://github.com/chopratejas/headroom)
- Token counting via [tiktoken](https://github.com/openai/tiktoken)
- CLI interface via [Rich](https://github.com/Textualize/rich)
- Path matching via [pathspec](https://github.com/cpburnz/python-pathspec)

---

<p align="center">Made with ❤️ for AI Agent developers</p>
