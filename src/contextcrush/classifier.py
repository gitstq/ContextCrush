"""内容分类器 - 自动识别输入内容类型"""

import json
import mimetypes
from enum import Enum, auto
from pathlib import Path
from typing import Optional, Union


class ContentType(Enum):
    """支持的内容类型"""

    PYTHON = auto()
    JAVASCRIPT = auto()
    TYPESCRIPT = auto()
    JAVA = auto()
    GO = auto()
    RUST = auto()
    CPP = auto()
    HTML = auto()
    CSS = auto()
    JSON = auto()
    YAML = auto()
    MARKDOWN = auto()
    TEXT = auto()
    BINARY = auto()
    UNKNOWN = auto()


# 文件扩展名到内容类型的映射
EXTENSION_MAP = {
    ".py": ContentType.PYTHON,
    ".pyw": ContentType.PYTHON,
    ".js": ContentType.JAVASCRIPT,
    ".jsx": ContentType.JAVASCRIPT,
    ".mjs": ContentType.JAVASCRIPT,
    ".ts": ContentType.TYPESCRIPT,
    ".tsx": ContentType.TYPESCRIPT,
    ".java": ContentType.JAVA,
    ".go": ContentType.GO,
    ".rs": ContentType.RUST,
    ".cpp": ContentType.CPP,
    ".cc": ContentType.CPP,
    ".cxx": ContentType.CPP,
    ".hpp": ContentType.CPP,
    ".h": ContentType.CPP,
    ".html": ContentType.HTML,
    ".htm": ContentType.HTML,
    ".css": ContentType.CSS,
    ".scss": ContentType.CSS,
    ".sass": ContentType.CSS,
    ".less": ContentType.CSS,
    ".json": ContentType.JSON,
    ".yaml": ContentType.YAML,
    ".yml": ContentType.YAML,
    ".md": ContentType.MARKDOWN,
    ".mdx": ContentType.MARKDOWN,
    ".txt": ContentType.TEXT,
    ".rst": ContentType.TEXT,
    ".log": ContentType.TEXT,
}

# 代码类型集合
CODE_TYPES = {
    ContentType.PYTHON,
    ContentType.JAVASCRIPT,
    ContentType.TYPESCRIPT,
    ContentType.JAVA,
    ContentType.GO,
    ContentType.RUST,
    ContentType.CPP,
    ContentType.HTML,
    ContentType.CSS,
}


class ContentClassifier:
    """内容分类器"""

    @classmethod
    def from_file(cls, path: Union[str, Path]) -> ContentType:
        """根据文件路径判断内容类型"""
        path = Path(path)
        suffix = path.suffix.lower()

        if suffix in EXTENSION_MAP:
            return EXTENSION_MAP[suffix]

        # 尝试通过mimetypes判断
        mime, _ = mimetypes.guess_type(str(path))
        if mime:
            if mime.startswith("text/"):
                return ContentType.TEXT
            elif mime.startswith("application/") and "json" in mime:
                return ContentType.JSON

        return ContentType.UNKNOWN

    @classmethod
    def from_content(cls, content: str, hint: Optional[str] = None) -> ContentType:
        """根据内容判断类型"""
        # 如果有文件名提示，优先使用
        if hint:
            file_type = cls.from_file(hint)
            if file_type != ContentType.UNKNOWN:
                return file_type

        content = content.strip()
        if not content:
            return ContentType.TEXT

        # JSON检测
        if content.startswith(("{", "[")):
            try:
                json.loads(content)
                return ContentType.JSON
            except json.JSONDecodeError:
                pass

        # YAML检测
        if content.startswith(("---", "name:", "version:", "import:", "from:")):
            return ContentType.YAML

        # Python检测
        if any(
            content.startswith(kw)
            for kw in ("import ", "from ", "def ", "class ", "# ", "\"\"\"", "'''")
        ):
            return ContentType.PYTHON

        # 通用代码检测 - 查找常见代码模式
        code_indicators = [
            "function ", "const ", "let ", "var ", "=>", ";\n", "{\n", "}\n",
            "#include", "package ", "public ", "private ", "func ", "fn ",
        ]
        if any(ind in content[:500] for ind in code_indicators):
            return ContentType.TEXT  # 无法确定具体语言，返回TEXT

        return ContentType.TEXT

    @classmethod
    def is_code(cls, content_type: ContentType) -> bool:
        """判断是否为代码类型"""
        return content_type in CODE_TYPES

    @classmethod
    def get_language_name(cls, content_type: ContentType) -> str:
        """获取语言名称"""
        names = {
            ContentType.PYTHON: "python",
            ContentType.JAVASCRIPT: "javascript",
            ContentType.TYPESCRIPT: "typescript",
            ContentType.JAVA: "java",
            ContentType.GO: "go",
            ContentType.RUST: "rust",
            ContentType.CPP: "cpp",
            ContentType.HTML: "html",
            ContentType.CSS: "css",
            ContentType.JSON: "json",
            ContentType.YAML: "yaml",
            ContentType.MARKDOWN: "markdown",
            ContentType.TEXT: "text",
            ContentType.BINARY: "binary",
            ContentType.UNKNOWN: "unknown",
        }
        return names.get(content_type, "unknown")
