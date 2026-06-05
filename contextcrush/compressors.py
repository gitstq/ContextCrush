"""
Specialized compressors for different content types.
"""

import json
import re
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from .utils import (
    compress_whitespace,
    deduplicate_lines,
    estimate_tokens,
    extract_key_sentences,
    remove_boilerplate,
    truncate_text,
)


class BaseCompressor(ABC):
    """Base class for all compressors."""

    @abstractmethod
    def compress(
        self,
        text: str,
        target_ratio: float = 0.5,
        preserve_structure: bool = True,
        **kwargs
    ) -> str:
        """Compress the given text and return the compressed version."""
        pass

    def _should_compress(self, text: str, target_ratio: float) -> bool:
        """Check if compression is needed based on token count."""
        tokens = estimate_tokens(text)
        # Only compress if text is long enough
        return tokens > 50


class TextCompressor(BaseCompressor):
    """General text compressor using summarization and deduplication."""

    def compress(
        self,
        text: str,
        target_ratio: float = 0.5,
        preserve_structure: bool = True,
        **kwargs
    ) -> str:
        if not self._should_compress(text, target_ratio):
            return text

        # Step 1: Remove boilerplate
        text = remove_boilerplate(text)

        # Step 2: Compress whitespace
        text = compress_whitespace(text)

        # Step 3: If still too long, extract key sentences
        original_tokens = estimate_tokens(text)
        target_tokens = int(original_tokens * target_ratio)

        if original_tokens <= target_tokens:
            return text

        # Try sentence extraction first
        sentences = extract_key_sentences(text, num_sentences=max(3, target_tokens // 20))
        extracted = ' '.join(sentences)

        if estimate_tokens(extracted) <= target_tokens:
            return extracted

        # Fall back to truncation
        return truncate_text(text, target_tokens)


class JSONCompressor(BaseCompressor):
    """JSON-specific compressor that preserves structure while reducing size."""

    def compress(
        self,
        text: str,
        target_ratio: float = 0.5,
        preserve_structure: bool = True,
        max_array_items: int = 10,
        max_string_length: int = 200,
        **kwargs
    ) -> str:
        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            return TextCompressor().compress(text, target_ratio, preserve_structure)

        original_tokens = estimate_tokens(text)
        target_tokens = int(original_tokens * target_ratio)

        compressed = self._compress_value(
            data,
            preserve_structure=preserve_structure,
            max_array_items=max_array_items,
            max_string_length=max_string_length,
            depth=0,
        )

        result = json.dumps(compressed, ensure_ascii=False, separators=(',', ':'))

        # If still too large, fall back to summary
        if estimate_tokens(result) > target_tokens:
            return self._summarize_json(data, target_tokens)

        return result

    def _compress_value(
        self,
        value: Any,
        preserve_structure: bool = True,
        max_array_items: int = 10,
        max_string_length: int = 200,
        depth: int = 0,
    ) -> Any:
        """Recursively compress JSON values."""
        if isinstance(value, dict):
            return {
                k: self._compress_value(
                    v, preserve_structure, max_array_items, max_string_length, depth + 1
                )
                for k, v in value.items()
            }
        elif isinstance(value, list):
            if len(value) > max_array_items:
                # Keep first few, last few, and indicate skipped items
                head = value[:max_array_items // 2]
                tail = value[-max_array_items // 2:] if max_array_items >= 2 else []
                compressed_list = head + tail

                # Add marker if structure is preserved
                if preserve_structure and len(compressed_list) < len(value):
                    marker = f"... ({len(value) - len(compressed_list)} items omitted)"
                    if isinstance(head[0] if head else None, dict):
                        compressed_list.append({"__omitted__": len(value) - len(compressed_list)})
                    return compressed_list
                return compressed_list
            else:
                return [
                    self._compress_value(
                        v, preserve_structure, max_array_items, max_string_length, depth + 1
                    )
                    for v in value
                ]
        elif isinstance(value, str):
            if len(value) > max_string_length:
                return value[:max_string_length] + "..."
            return value
        else:
            return value

    def _summarize_json(self, data: Any, target_tokens: int) -> str:
        """Create a text summary of JSON data when it's too large."""
        if isinstance(data, dict):
            keys = list(data.keys())[:20]
            summary = f"JSON object with {len(data)} keys: {', '.join(keys)}"
            if len(data) > 20:
                summary += f", ... ({len(data) - 20} more)"
            return summary
        elif isinstance(data, list):
            return f"JSON array with {len(data)} items"
        else:
            return str(data)[:200]


class CodeCompressor(BaseCompressor):
    """Code-specific compressor that removes comments and whitespace."""

    def compress(
        self,
        text: str,
        target_ratio: float = 0.5,
        preserve_structure: bool = True,
        remove_comments: bool = True,
        **kwargs
    ) -> str:
        if not self._should_compress(text, target_ratio):
            return text

        lines = text.split('\n')

        # Step 1: Remove comments
        if remove_comments:
            lines = self._remove_comments(lines)

        # Step 2: Remove empty lines and compress whitespace
        lines = [line.rstrip() for line in lines if line.strip()]

        # Step 3: Deduplicate similar consecutive lines
        lines = deduplicate_lines(lines, similarity_threshold=0.95)

        result = '\n'.join(lines)

        # Step 4: If still too long, keep structure (function/class signatures)
        original_tokens = estimate_tokens(text)
        target_tokens = int(original_tokens * target_ratio)

        if estimate_tokens(result) > target_tokens and preserve_structure:
            result = self._preserve_structure_only(result)

        return result

    def _remove_comments(self, lines: List[str]) -> List[str]:
        """Remove common comment patterns."""
        result = []
        in_block_comment = False

        for line in lines:
            original = line

            # Handle block comments /* */
            if in_block_comment:
                if '*/' in line:
                    line = line[line.index('*/') + 2:]
                    in_block_comment = False
                else:
                    continue

            while '/*' in line:
                start = line.index('/*')
                if '*/' in line[start:]:
                    end = line.index('*/', start) + 2
                    line = line[:start] + line[end:]
                else:
                    in_block_comment = True
                    line = line[:start]
                    break

            # Handle line comments - process from right to left to handle multiple
            for marker in ['# ', '// ', '-- ', '; ']:
                if marker in line:
                    # Find the rightmost occurrence to avoid issues with strings containing markers
                    idx = line.rfind(marker)
                    # Check if it's inside a string
                    prefix = line[:idx]
                    if prefix.count('"') % 2 == 0 and prefix.count("'") % 2 == 0:
                        line = prefix

            # Handle docstrings (simplified)
            stripped = line.strip()
            if stripped.startswith('"""') or stripped.startswith("'''"):
                continue

            # Only append non-empty lines (after comment removal)
            if line.strip():
                result.append(line)

        return result

    def _preserve_structure_only(self, text: str) -> str:
        """Keep only function/class signatures and key structure."""
        lines = text.split('\n')
        result = []

        structure_patterns = [
            r'^\s*(def |class |function |const |let |var |import |from |export |#include |namespace |public |private |protected )',
            r'^\s*[\}\)]\s*$',
            r'^\s*(if|for|while|switch|try|catch|finally|with)\s*[\(\{]',
            r'^\s*(return|yield|break|continue|throw)\s+',
        ]

        indent_stack = [0]
        for line in lines:
            stripped = line.strip()
            indent = len(line) - len(line.lstrip())

            is_structure = False
            for pattern in structure_patterns:
                if re.match(pattern, line):
                    is_structure = True
                    break

            if is_structure:
                # Adjust indentation tracking
                if stripped.endswith('{') or stripped.endswith(':'):
                    result.append(line)
                    indent_stack.append(indent)
                elif stripped in ['}', ']', ')']:
                    if indent_stack:
                        indent_stack.pop()
                    result.append(line)
                else:
                    result.append(line)
            elif stripped == '' or stripped.startswith('//'):
                continue
            elif len(stripped) < 50 and ('=' in stripped or ':' in stripped):
                # Keep short assignments that might be important
                result.append(line)

        return '\n'.join(result) if result else text[:1000] + "..."


class LogCompressor(BaseCompressor):
    """Log file compressor that extracts patterns and removes duplicates."""

    def compress(
        self,
        text: str,
        target_ratio: float = 0.5,
        preserve_structure: bool = True,
        **kwargs
    ) -> str:
        lines = text.split('\n')
        original_tokens = estimate_tokens(text)
        target_tokens = int(original_tokens * target_ratio)

        # Step 1: Group similar log lines
        grouped = self._group_similar_lines(lines)

        # Step 2: Summarize each group
        result_lines = []
        for group in grouped:
            if len(group) == 1:
                result_lines.append(group[0])
            else:
                summary = self._summarize_group(group)
                result_lines.append(summary)

        result = '\n'.join(result_lines)

        # Step 3: If still too long, keep only error/warning lines
        if estimate_tokens(result) > target_tokens:
            result = self._keep_important_only(lines)

        return result

    def _group_similar_lines(self, lines: List[str]) -> List[List[str]]:
        """Group similar log lines together."""
        if not lines:
            return []

        groups: List[List[str]] = [[lines[0]]]

        for line in lines[1:]:
            # Normalize line for comparison (remove timestamps, numbers)
            normalized = re.sub(r'\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}[\.\d]*', '[TIME]', line)
            normalized = re.sub(r'\d+\.\d+\.\d+\.\d+', '[IP]', normalized)
            normalized = re.sub(r'0x[0-9a-fA-F]+', '[ADDR]', normalized)
            normalized = re.sub(r'\d+', '[N]', normalized)

            last_normalized = re.sub(r'\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}[\.\d]*', '[TIME]', groups[-1][-1])
            last_normalized = re.sub(r'\d+\.\d+\.\d+\.\d+', '[IP]', last_normalized)
            last_normalized = re.sub(r'0x[0-9a-fA-F]+', '[ADDR]', last_normalized)
            last_normalized = re.sub(r'\d+', '[N]', last_normalized)

            if normalized == last_normalized:
                groups[-1].append(line)
            else:
                groups.append([line])

        return groups

    def _summarize_group(self, group: List[str]) -> str:
        """Summarize a group of similar log lines."""
        if len(group) <= 2:
            return '\n'.join(group)

        first = group[0]
        last = group[-1]

        # Extract the common pattern
        pattern = re.sub(r'\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}[\.\d]*', '[TIME]', first)
        pattern = re.sub(r'\d+', '[N]', pattern)

        return f"{first}\n... ({len(group) - 2} similar lines omitted)\n{last}" if len(group) > 3 else '\n'.join(group)

    def _keep_important_only(self, lines: List[str]) -> str:
        """Keep only ERROR, WARN, FATAL lines and a sample of others."""
        important = []
        other_sample = []

        for line in lines:
            if re.search(r'\b(ERROR|FATAL|CRITICAL|EXCEPTION)\b', line, re.IGNORECASE):
                important.append(line)
            elif re.search(r'\b(WARN|WARNING)\b', line, re.IGNORECASE):
                important.append(line)
            elif len(other_sample) < 10:
                other_sample.append(line)

        result = important + (['\n--- Sample of other logs ---'] + other_sample if other_sample else [])
        return '\n'.join(result)


class MarkdownCompressor(BaseCompressor):
    """Markdown compressor that preserves structure while reducing content."""

    def compress(
        self,
        text: str,
        target_ratio: float = 0.5,
        preserve_structure: bool = True,
        **kwargs
    ) -> str:
        if not self._should_compress(text, target_ratio):
            return text

        lines = text.split('\n')
        result_lines = []
        in_code_block = False

        for line in lines:
            stripped = line.strip()

            # Preserve code blocks
            if stripped.startswith('```'):
                in_code_block = not in_code_block
                result_lines.append(line)
                continue

            if in_code_block:
                result_lines.append(line)
                continue

            # Preserve headers
            if stripped.startswith('#'):
                result_lines.append(line)
                continue

            # Preserve tables (simplified)
            if '|' in stripped and stripped.startswith('|'):
                result_lines.append(line)
                continue

            # Compress list items - keep structure but shorten content
            if re.match(r'^\s*[-*+]\s', stripped):
                content = re.sub(r'^\s*[-*+]\s', '', stripped)
                if len(content) > 100:
                    line = line[:line.index(content) + 100] + "..."
                result_lines.append(line)
                continue

            # Compress regular paragraphs
            if stripped:
                if len(stripped) > 200:
                    # Keep first sentence or first 200 chars
                    match = re.match(r'^[^.!?。！？]+[.!?。！？]', stripped)
                    if match:
                        line = match.group(0)
                    else:
                        line = stripped[:200] + "..."
                result_lines.append(line)
            else:
                # Keep some empty lines for structure
                if result_lines and result_lines[-1].strip():
                    result_lines.append('')

        result = '\n'.join(result_lines)

        # If still too long, keep only headers and first paragraph under each
        original_tokens = estimate_tokens(text)
        target_tokens = int(original_tokens * target_ratio)

        if estimate_tokens(result) > target_tokens:
            result = self._structure_only(lines)

        return result

    def _structure_only(self, lines: List[str]) -> str:
        """Keep only the structure (headers, lists) without detailed content."""
        result = []
        for line in lines:
            stripped = line.strip()
            if stripped.startswith('#'):
                result.append(line)
            elif re.match(r'^\s*[-*+]\s', stripped):
                # Keep list item but truncate content
                content = re.sub(r'^\s*[-*+]\s', '', stripped)
                result.append(re.sub(r'^\s*', '', line)[:line.index(content) if content in line else 0] + content[:50] + ("..." if len(content) > 50 else ""))
            elif stripped.startswith('```'):
                result.append(line)
        return '\n'.join(result) if result else text[:500] + "..."