# 🤝 Contributing to ContextCrush

感谢您对 ContextCrush 的兴趣！我们欢迎所有形式的贡献。

## 如何贡献

### 报告问题

如果您发现了 bug 或有功能建议，请通过 [GitHub Issues](https://github.com/gitstq/contextcrush/issues) 提交。

提交问题时请包含：
- 问题的清晰描述
- 复现步骤
- 期望行为 vs 实际行为
- 环境信息（Python版本、操作系统）

### 提交代码

1. Fork 本仓库
2. 创建功能分支：`git checkout -b feature/your-feature-name`
3. 编写代码和测试
4. 确保测试通过：`make test`
5. 格式化代码：`make format`
6. 提交更改：`git commit -m "feat: add your feature"`
7. 推送分支：`git push origin feature/your-feature-name`
8. 创建 Pull Request

### 提交信息规范

我们遵循 [Conventional Commits](https://www.conventionalcommits.org/) 规范：

- `feat:` 新功能
- `fix:` 修复 bug
- `docs:` 文档更新
- `style:` 代码格式调整（不影响功能）
- `refactor:` 代码重构
- `test:` 测试相关
- `chore:` 构建/工具相关

### 开发环境

```bash
# 克隆仓库
git clone https://github.com/gitstq/contextcrush.git
cd contextcrush

# 安装开发依赖
make install-dev

# 运行测试
make test

# 代码检查
make lint

# 格式化
make format
```

## 代码规范

- 遵循 PEP 8 风格指南
- 使用类型注解
- 编写文档字符串（docstring）
- 保持测试覆盖率 > 80%

## 行为准则

- 尊重所有参与者
- 接受建设性批评
- 关注对社区最有利的事情
