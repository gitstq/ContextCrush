"""工具函数"""

import os
from pathlib import Path
from typing import List, Optional, Set

from pathspec import PathSpec
from pathspec.patterns import GitWildMatchPattern


def format_size(size: int) -> str:
    """格式化大小显示"""
    if size < 1024:
        return f"{size}B"
    elif size < 1024 * 1024:
        return f"{size / 1024:.1f}KB"
    else:
        return f"{size / (1024 * 1024):.1f}MB"


class GitignoreFilter:
    """.gitignore规则过滤器"""

    def __init__(self):
        self._spec: Optional[PathSpec] = None
        self._base_path: Optional[Path] = None

    def load_from_directory(self, directory: Path) -> None:
        """从目录加载.gitignore规则"""
        gitignore_path = directory / ".gitignore"
        if gitignore_path.exists():
            self.load_from_file(gitignore_path)
        else:
            self._spec = None
            self._base_path = directory

    def load_from_file(self, path: Path) -> None:
        """从文件加载.gitignore规则"""
        try:
            content = path.read_text(encoding="utf-8")
            patterns = [line.strip() for line in content.splitlines() if line.strip() and not line.startswith("#")]
            self._spec = PathSpec.from_lines(GitWildMatchPattern, patterns)
            self._base_path = path.parent
        except IOError:
            self._spec = None
            self._base_path = path.parent

    def is_ignored(self, path: Path) -> bool:
        """检查路径是否被忽略"""
        if self._spec is None:
            return False

        # 计算相对路径
        if self._base_path:
            try:
                rel_path = path.relative_to(self._base_path)
                return self._spec.match_file(str(rel_path))
            except ValueError:
                pass

        return False

    def set_default_patterns(self, patterns: List[str]) -> None:
        """设置默认忽略模式"""
        self._spec = PathSpec.from_lines(GitWildMatchPattern, patterns)


def get_file_icon(content_type) -> str:
    """根据内容类型返回图标"""
    from .classifier import ContentType

    icons = {
        ContentType.PYTHON: "🐍",
        ContentType.JAVASCRIPT: "📜",
        ContentType.TYPESCRIPT: "📘",
        ContentType.JAVA: "☕",
        ContentType.GO: "🐹",
        ContentType.RUST: "⚙️",
        ContentType.CPP: "🔧",
        ContentType.HTML: "🌐",
        ContentType.CSS: "🎨",
        ContentType.JSON: "📋",
        ContentType.YAML: "📄",
        ContentType.MARKDOWN: "📝",
        ContentType.TEXT: "📄",
        ContentType.BINARY: "💾",
        ContentType.UNKNOWN: "❓",
    }
    return icons.get(content_type, "📄")
