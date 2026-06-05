"""
ContextCrush - Lightweight AI Context Intelligent Compression Engine
轻量级AI上下文智能压缩引擎

A zero-dependency Python library and CLI tool for compressing AI agent context
before sending to LLMs. Achieves 50-90% token reduction while preserving semantic meaning.
"""

__version__ = "1.0.0"
__author__ = "ContextCrush Team"
__license__ = "MIT"

from .core import Compressor, CompressionResult
from .compressors import (
    TextCompressor,
    JSONCompressor,
    CodeCompressor,
    LogCompressor,
    MarkdownCompressor,
)
from .router import ContentRouter
from .utils import estimate_tokens, calculate_savings

__all__ = [
    "Compressor",
    "CompressionResult",
    "TextCompressor",
    "JSONCompressor",
    "CodeCompressor",
    "LogCompressor",
    "MarkdownCompressor",
    "ContentRouter",
    "estimate_tokens",
    "calculate_savings",
]