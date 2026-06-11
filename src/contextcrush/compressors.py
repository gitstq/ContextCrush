"""压缩器模块 - 各类内容的压缩策略"""

import json
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional

from .classifier import ContentType


@dataclass
class CompressionStats:
    """压缩统计信息"""

    original_chars: int
    compressed_chars: int
    original_tokens: int
    compressed_tokens: int
    method: str

    @property
    def char_ratio(self) -> float:
        """字符压缩率"""
        if self.original_chars == 0:
            return 1.0
        return self.compressed_chars / self.original_chars

    @property
    def token_ratio(self) -> float:
        """Token压缩率"""
        if self.original_tokens == 0:
            return 1.0
        return self.compressed_tokens / self.original_tokens

    @property
    def token_savings(self) -> float:
        """Token节省比例"""
        return 1.0 - self.token_ratio


class BaseCompressor(ABC):
    """压缩器基类"""

    @abstractmethod
    def compress(self, content: str, max_tokens: Optional[int] = None) -> str:
        """压缩内容，返回压缩后的字符串"""
        pass

    @abstractmethod
    def get_stats(self) -> Optional[CompressionStats]:
        """获取上次压缩的统计信息"""
        pass


class CodeCompressor(BaseCompressor):
    """代码压缩器 - 基于正则和规则的代码压缩"""

    def __init__(self):
        self._last_stats: Optional[CompressionStats] = None

    def compress(self, content: str, max_tokens: Optional[int] = None) -> str:
        """压缩代码内容"""
        original = content

        # 1. 移除行尾注释 (保留文档字符串)
        content = self._remove_inline_comments(content)

        # 2. 压缩空白字符
        content = self._compress_whitespace(content)

        # 3. 移除空行
        content = self._remove_empty_lines(content)

        # 4. 简化import语句（Python）
        content = self._simplify_imports(content)

        # 计算统计
        self._last_stats = CompressionStats(
            original_chars=len(original),
            compressed_chars=len(content),
            original_tokens=0,  # 由调用者填充
            compressed_tokens=0,
            method="code_ast_heuristic",
        )

        return content

    def _remove_inline_comments(self, content: str) -> str:
        """移除行内注释，保留文档字符串"""
        lines = []
        in_docstring = False
        docstring_char = None

        for line in content.split("\n"):
            stripped = line.strip()

            # 处理文档字符串
            if not in_docstring:
                if stripped.startswith('"""') or stripped.startswith("'''"):
                    if stripped.count('"""') == 1 or stripped.count("'''") == 1:
                        in_docstring = True
                        docstring_char = '"""' if '"""' in stripped else "'''"
                    lines.append(line)
                    continue
            else:
                lines.append(line)
                if docstring_char and docstring_char in stripped:
                    in_docstring = False
                    docstring_char = None
                continue

            # 移除行内注释
            if "#" in line:
                # 保留字符串中的#
                line = self._remove_line_comment(line)

            lines.append(line)

        return "\n".join(lines)

    def _remove_line_comment(self, line: str) -> str:
        """安全移除单行注释"""
        in_string = False
        string_char = None
        result = []

        for i, char in enumerate(line):
            if not in_string:
                if char in ('"', "'"):
                    in_string = True
                    string_char = char
                elif char == "#":
                    break
            else:
                if char == string_char and (i == 0 or line[i - 1] != "\\"):
                    in_string = False
                    string_char = None

            result.append(char)

        return "".join(result).rstrip()

    def _compress_whitespace(self, content: str) -> str:
        """压缩空白字符"""
        # 将多个空格压缩为单个
        content = re.sub(r"[ \t]+", " ", content)
        return content

    def _remove_empty_lines(self, content: str) -> str:
        """移除连续空行，最多保留一个"""
        lines = content.split("\n")
        result = []
        last_empty = False

        for line in lines:
            is_empty = not line.strip()
            if is_empty and last_empty:
                continue
            result.append(line)
            last_empty = is_empty

        return "\n".join(result)

    def _simplify_imports(self, content: str) -> str:
        """简化Python import语句（合并同类import）"""
        # 这是一个简化版本，实际可以更复杂
        return content

    def get_stats(self) -> Optional[CompressionStats]:
        return self._last_stats


class TextCompressor(BaseCompressor):
    """文本压缩器 - 针对自然文本的压缩"""

    def __init__(self):
        self._last_stats: Optional[CompressionStats] = None

    def compress(self, content: str, max_tokens: Optional[int] = None) -> str:
        """压缩文本内容"""
        original = content

        # 1. 压缩空白
        content = re.sub(r"\n{3,}", "\n\n", content)
        content = re.sub(r"[ \t]+", " ", content)

        # 2. 如果设置了max_tokens，进行段落级截断
        if max_tokens and max_tokens < len(content) / 3:
            content = self._truncate_by_paragraphs(content, max_tokens)

        self._last_stats = CompressionStats(
            original_chars=len(original),
            compressed_chars=len(content),
            original_tokens=0,
            compressed_tokens=0,
            method="text_heuristic",
        )

        return content

    def _truncate_by_paragraphs(self, content: str, max_tokens: int) -> str:
        """按段落截断文本"""
        paragraphs = content.split("\n\n")
        result = []
        total_chars = max_tokens * 3  # 粗略估计

        for para in paragraphs:
            if sum(len(p) for p in result) + len(para) > total_chars:
                break
            result.append(para)

        return "\n\n".join(result) + "\n\n[... truncated ...]"

    def get_stats(self) -> Optional[CompressionStats]:
        return self._last_stats


class JSONCompressor(BaseCompressor):
    """JSON压缩器"""

    def __init__(self):
        self._last_stats: Optional[CompressionStats] = None

    def compress(self, content: str, max_tokens: Optional[int] = None) -> str:
        """压缩JSON内容"""
        original = content

        try:
            data = json.loads(content)
            # 紧凑格式输出
            compressed = json.dumps(data, separators=(",", ":"), ensure_ascii=False)
        except json.JSONDecodeError:
            compressed = content

        self._last_stats = CompressionStats(
            original_chars=len(original),
            compressed_chars=len(compressed),
            original_tokens=0,
            compressed_tokens=0,
            method="json_compact",
        )

        return compressed

    def get_stats(self) -> Optional[CompressionStats]:
        return self._last_stats


class CompositeCompressor(BaseCompressor):
    """组合压缩器 - 根据内容类型自动选择压缩策略"""

    def __init__(self):
        self._compressors = {
            ContentType.PYTHON: CodeCompressor(),
            ContentType.JAVASCRIPT: CodeCompressor(),
            ContentType.TYPESCRIPT: CodeCompressor(),
            ContentType.JAVA: CodeCompressor(),
            ContentType.GO: CodeCompressor(),
            ContentType.RUST: CodeCompressor(),
            ContentType.CPP: CodeCompressor(),
            ContentType.HTML: CodeCompressor(),
            ContentType.CSS: CodeCompressor(),
            ContentType.JSON: JSONCompressor(),
            ContentType.YAML: TextCompressor(),
            ContentType.MARKDOWN: TextCompressor(),
            ContentType.TEXT: TextCompressor(),
            ContentType.UNKNOWN: TextCompressor(),
        }
        self._last_stats: Optional[CompressionStats] = None

    def compress(
        self,
        content: str,
        content_type: ContentType = ContentType.UNKNOWN,
        max_tokens: Optional[int] = None,
    ) -> str:
        """根据内容类型选择压缩器"""
        compressor = self._compressors.get(content_type, self._compressors[ContentType.UNKNOWN])
        result = compressor.compress(content, max_tokens)
        self._last_stats = compressor.get_stats()
        return result

    def get_stats(self) -> Optional[CompressionStats]:
        return self._last_stats
