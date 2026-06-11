"""
ContextCrush - 智能代码上下文压缩工具

为AI Agent和LLM提供高效的代码上下文压缩能力，
在保留核心语义的前提下显著减少token消耗。
"""

__version__ = "0.1.0"
__author__ = "ContextCrush Team"

from .core import ContextCrusher, CompressionResult
from .classifier import ContentClassifier, ContentType
from .compressors import (
    CodeCompressor,
    TextCompressor,
    JSONCompressor,
    CompositeCompressor,
)
from .budget import TokenBudgetManager

__all__ = [
    "ContextCrusher",
    "CompressionResult",
    "ContentClassifier",
    "ContentType",
    "CodeCompressor",
    "TextCompressor",
    "JSONCompressor",
    "CompositeCompressor",
    "TokenBudgetManager",
]
