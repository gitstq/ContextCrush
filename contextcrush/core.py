"""
Core compression engine for ContextCrush.
"""

import json
import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Union


@dataclass
class CompressionResult:
    """Result of a compression operation."""
    original_text: str
    compressed_text: str
    original_tokens: int
    compressed_tokens: int
    compression_ratio: float
    algorithm: str
    metadata: Dict[str, Any] = field(default_factory=dict)

    @property
    def tokens_saved(self) -> int:
        return self.original_tokens - self.compressed_tokens

    @property
    def savings_percentage(self) -> float:
        if self.original_tokens == 0:
            return 0.0
        return (self.tokens_saved / self.original_tokens) * 100

    def to_dict(self) -> Dict[str, Any]:
        return {
            "original_tokens": self.original_tokens,
            "compressed_tokens": self.compressed_tokens,
            "tokens_saved": self.tokens_saved,
            "compression_ratio": round(self.compression_ratio, 3),
            "savings_percentage": round(self.savings_percentage, 1),
            "algorithm": self.algorithm,
            "metadata": self.metadata,
        }

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=False)


class Compressor:
    """
    Main compression engine that routes content to appropriate compressors.
    """

    def __init__(self, target_ratio: float = 0.5, preserve_structure: bool = True):
        """
        Initialize the compressor.

        Args:
            target_ratio: Target compression ratio (0.0-1.0, where 0.5 means 50% reduction)
            preserve_structure: Whether to preserve structural elements
        """
        self.target_ratio = max(0.1, min(0.9, target_ratio))
        self.preserve_structure = preserve_structure
        self._compressors = {}
        self._init_compressors()

    def _init_compressors(self):
        """Initialize all built-in compressors."""
        from .compressors import (
            CodeCompressor,
            JSONCompressor,
            LogCompressor,
            MarkdownCompressor,
            TextCompressor,
        )

        self._compressors = {
            "text": TextCompressor(),
            "json": JSONCompressor(),
            "code": CodeCompressor(),
            "log": LogCompressor(),
            "markdown": MarkdownCompressor(),
        }

    def detect_content_type(self, text: str) -> str:
        """
        Detect the content type of the input text.

        Returns one of: 'json', 'code', 'log', 'markdown', 'text'
        """
        text_stripped = text.strip()

        if not text_stripped:
            return "text"

        # Check for JSON
        if (text_stripped.startswith("{") and text_stripped.endswith("}")) or \
           (text_stripped.startswith("[") and text_stripped.endswith("]")):
            try:
                json.loads(text_stripped)
                return "json"
            except json.JSONDecodeError:
                pass

        # Check for log files
        log_patterns = [
            r'^\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}',  # ISO timestamp
            r'^\[\d{4}-\d{2}-\d{2}',  # [YYYY-MM-DD
            r'^(DEBUG|INFO|WARN|ERROR|FATAL|TRACE)\s*[\[|:]',  # Log levels
            r'^\d{2}:\d{2}:\d{2}\.\d+\s+(DEBUG|INFO|WARN|ERROR)',  # Time + level
        ]
        log_line_count = 0
        lines = text_stripped.split('\n')[:20]
        for line in lines:
            for pattern in log_patterns:
                if re.match(pattern, line.strip()):
                    log_line_count += 1
                    break
        if len(lines) > 0 and log_line_count / len(lines) >= 0.3:
            return "log"

        # Check for code
        code_indicators = [
            r'^\s*(def |class |import |from |const |let |var |function |=> |#include |package )',
            r'^\s*[\{\}\(\)\[\];]+$',
            r'^(\s{2,}|\t).*[;:\(\)\{\}]',
        ]
        code_line_count = 0
        for line in lines[:30]:
            for pattern in code_indicators:
                if re.match(pattern, line):
                    code_line_count += 1
                    break
        if len(lines) > 0 and code_line_count / min(len(lines), 30) >= 0.2:
            return "code"

        # Check for markdown
        md_indicators = ['# ', '## ', '### ', '- ', '* ', '> ', '```', '| ', '[', '![' ]
        md_count = sum(1 for indicator in md_indicators if indicator in text_stripped[:1000])
        if md_count >= 2:
            return "markdown"

        return "text"

    def compress(
        self,
        text: str,
        content_type: Optional[str] = None,
        **kwargs
    ) -> CompressionResult:
        """
        Compress the given text.

        Args:
            text: The text to compress
            content_type: Force a specific content type, or auto-detect if None
            **kwargs: Additional options passed to the compressor

        Returns:
            CompressionResult with compression statistics
        """
        if not text:
            return CompressionResult(
                original_text="",
                compressed_text="",
                original_tokens=0,
                compressed_tokens=0,
                compression_ratio=1.0,
                algorithm="none",
            )

        detected_type = content_type or self.detect_content_type(text)
        compressor = self._compressors.get(detected_type, self._compressors["text"])

        from .utils import estimate_tokens

        original_tokens = estimate_tokens(text)

        compressed = compressor.compress(
            text,
            target_ratio=self.target_ratio,
            preserve_structure=self.preserve_structure,
            **kwargs
        )

        compressed_tokens = estimate_tokens(compressed)

        ratio = compressed_tokens / original_tokens if original_tokens > 0 else 1.0

        return CompressionResult(
            original_text=text,
            compressed_text=compressed,
            original_tokens=original_tokens,
            compressed_tokens=compressed_tokens,
            compression_ratio=ratio,
            algorithm=detected_type,
            metadata={
                "content_type": detected_type,
                "compressor": compressor.__class__.__name__,
            }
        )

    def compress_batch(
        self,
        texts: List[str],
        content_type: Optional[str] = None,
        **kwargs
    ) -> List[CompressionResult]:
        """Compress multiple texts."""
        return [self.compress(text, content_type, **kwargs) for text in texts]