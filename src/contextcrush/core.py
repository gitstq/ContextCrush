"""核心模块 - ContextCrush主类"""

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Union

from .budget import TokenBudgetManager
from .classifier import ContentClassifier, ContentType
from .compressors import CompositeCompressor, CompressionStats
from .utils import GitignoreFilter, format_size


@dataclass
class FileResult:
    """单个文件的压缩结果"""

    path: str
    content_type: ContentType
    original_content: str
    compressed_content: str
    stats: CompressionStats
    success: bool = True
    error: Optional[str] = None


@dataclass
class CompressionResult:
    """压缩结果"""

    files: List[FileResult] = field(default_factory=list)
    total_original_tokens: int = 0
    total_compressed_tokens: int = 0
    total_original_chars: int = 0
    total_compressed_chars: int = 0
    errors: List[str] = field(default_factory=list)

    @property
    def token_savings(self) -> float:
        """Token节省比例"""
        if self.total_original_tokens == 0:
            return 0.0
        return 1.0 - (self.total_compressed_tokens / self.total_original_tokens)

    @property
    def char_savings(self) -> float:
        """字符节省比例"""
        if self.total_original_chars == 0:
            return 0.0
        return 1.0 - (self.total_compressed_chars / self.total_original_chars)

    @property
    def success_count(self) -> int:
        """成功处理的文件数"""
        return sum(1 for f in self.files if f.success)

    @property
    def failed_count(self) -> int:
        """处理失败的文件数"""
        return sum(1 for f in self.files if not f.success)

    def get_summary(self) -> str:
        """获取结果摘要"""
        lines = [
            "📊 压缩结果摘要",
            f"  文件总数: {len(self.files)}",
            f"  成功: {self.success_count} | 失败: {self.failed_count}",
            f"  原始字符: {format_size(self.total_original_chars)}",
            f"  压缩后字符: {format_size(self.total_compressed_chars)}",
            f"  字符压缩率: {self.char_savings * 100:.1f}%",
            f"  原始Token: {self.total_original_tokens:,}",
            f"  压缩后Token: {self.total_compressed_tokens:,}",
            f"  Token节省: {self.token_savings * 100:.1f}%",
        ]
        return "\n".join(lines)


class ContextCrusher:
    """ContextCrush核心类"""

    def __init__(self, model: str = "gpt-4", max_tokens: Optional[int] = None):
        """
        初始化ContextCrusher

        Args:
            model: 用于token计费的模型名称
            max_tokens: 全局最大token预算
        """
        self.model = model
        self.max_tokens = max_tokens
        self.budget = TokenBudgetManager(model)
        self.compressor = CompositeCompressor()
        self.gitignore = GitignoreFilter()

    def crush_file(
        self,
        path: Union[str, Path],
        max_tokens: Optional[int] = None,
        respect_gitignore: bool = True,
    ) -> FileResult:
        """
        压缩单个文件

        Args:
            path: 文件路径
            max_tokens: 文件级token预算
            respect_gitignore: 是否尊重.gitignore规则

        Returns:
            FileResult对象
        """
        path = Path(path)

        if not path.exists():
            return FileResult(
                path=str(path),
                content_type=ContentType.UNKNOWN,
                original_content="",
                compressed_content="",
                stats=CompressionStats(0, 0, 0, 0, "none"),
                success=False,
                error=f"文件不存在: {path}",
            )

        if respect_gitignore and self.gitignore.is_ignored(path):
            return FileResult(
                path=str(path),
                content_type=ContentType.UNKNOWN,
                original_content="",
                compressed_content="",
                stats=CompressionStats(0, 0, 0, 0, "skipped"),
                success=False,
                error="被.gitignore排除",
            )

        try:
            content = path.read_text(encoding="utf-8", errors="replace")
        except (IOError, UnicodeDecodeError) as e:
            return FileResult(
                path=str(path),
                content_type=ContentType.UNKNOWN,
                original_content="",
                compressed_content="",
                stats=CompressionStats(0, 0, 0, 0, "none"),
                success=False,
                error=f"读取失败: {e}",
            )

        content_type = ContentClassifier.from_file(path)
        original_tokens = self.budget.count_tokens(content)

        # 压缩
        budget = max_tokens or self.max_tokens
        compressed = self.compressor.compress(content, content_type, budget)

        # 如果超出预算，截断
        if budget:
            compressed_tokens = self.budget.count_tokens(compressed)
            if compressed_tokens > budget:
                compressed = self.budget.truncate_to_budget(compressed, budget)

        compressed_tokens = self.budget.count_tokens(compressed)
        stats = CompressionStats(
            original_chars=len(content),
            compressed_chars=len(compressed),
            original_tokens=original_tokens,
            compressed_tokens=compressed_tokens,
            method=self.compressor.get_stats().method if self.compressor.get_stats() else "unknown",
        )

        return FileResult(
            path=str(path),
            content_type=content_type,
            original_content=content,
            compressed_content=compressed,
            stats=stats,
            success=True,
        )

    def crush_directory(
        self,
        path: Union[str, Path],
        max_tokens: Optional[int] = None,
        respect_gitignore: bool = True,
        pattern: Optional[str] = None,
    ) -> CompressionResult:
        """
        压缩目录中的所有文件

        Args:
            path: 目录路径
            max_tokens: 全局token预算
            respect_gitignore: 是否尊重.gitignore规则
            pattern: 文件匹配模式（如 '*.py'）

        Returns:
            CompressionResult对象
        """
        path = Path(path)
        result = CompressionResult()
        budget = max_tokens or self.max_tokens
        remaining_budget = budget

        if respect_gitignore:
            self.gitignore.load_from_directory(path)

        files = self._collect_files(path, pattern, respect_gitignore)

        for file_path in files:
            file_budget = None
            if remaining_budget:
                file_budget = max(1, remaining_budget // max(len(files) - len(result.files), 1))

            file_result = self.crush_file(file_path, file_budget, respect_gitignore=False)
            result.files.append(file_result)

            if file_result.success:
                result.total_original_tokens += file_result.stats.original_tokens
                result.total_compressed_tokens += file_result.stats.compressed_tokens
                result.total_original_chars += file_result.stats.original_chars
                result.total_compressed_chars += file_result.stats.compressed_chars

                if remaining_budget:
                    remaining_budget -= file_result.stats.compressed_tokens
            else:
                result.errors.append(f"{file_path}: {file_result.error}")

        return result

    def crush_text(
        self,
        content: str,
        content_type: ContentType = ContentType.TEXT,
        max_tokens: Optional[int] = None,
    ) -> str:
        """
        压缩文本内容

        Args:
            content: 文本内容
            content_type: 内容类型
            max_tokens: 最大token预算

        Returns:
            压缩后的文本
        """
        budget = max_tokens or self.max_tokens
        compressed = self.compressor.compress(content, content_type, budget)

        if budget:
            compressed = self.budget.truncate_to_budget(compressed, budget)

        return compressed

    def _collect_files(
        self,
        path: Path,
        pattern: Optional[str] = None,
        respect_gitignore: bool = True,
    ) -> List[Path]:
        """收集目录中的文件"""
        files = []

        for item in path.rglob("*"):
            if not item.is_file():
                continue

            if respect_gitignore and self.gitignore.is_ignored(item):
                continue

            if pattern and not item.match(pattern):
                continue

            # 跳过二进制文件
            if self._is_binary(item):
                continue

            files.append(item)

        return sorted(files)

    def _is_binary(self, path: Path, sample_size: int = 8192) -> bool:
        """检测文件是否为二进制"""
        try:
            with open(path, "rb") as f:
                chunk = f.read(sample_size)
                if b"\x00" in chunk:
                    return True
                # 如果非文本字符比例过高
                text_chars = bytearray({7, 8, 9, 10, 12, 13, 27} | set(range(0x20, 0x100)) - {0x7F})
                non_text = sum(1 for byte in chunk if byte not in text_chars)
                return non_text / len(chunk) > 0.30 if chunk else False
        except IOError:
            return True

    def count_tokens(self, text: str) -> int:
        """计算文本token数"""
        return self.budget.count_tokens(text)

    def count_file_tokens(self, path: Union[str, Path]) -> int:
        """计算文件token数"""
        content = Path(path).read_text(encoding="utf-8", errors="replace")
        return self.budget.count_tokens(content)
