"""测试压缩器"""

import pytest

from contextcrush.classifier import ContentType
from contextcrush.compressors import (
    CodeCompressor,
    CompositeCompressor,
    JSONCompressor,
    TextCompressor,
)


class TestCodeCompressor:
    def test_remove_comments(self):
        compressor = CodeCompressor()
        code = """import os
# This is a comment
x = 1  # inline comment
# Another comment
y = 2
"""
        result = compressor.compress(code)
        assert "# This is a comment" not in result
        assert "# inline comment" not in result
        assert "import os" in result
        assert "x = 1" in result

    def test_compress_whitespace(self):
        compressor = CodeCompressor()
        code = "x =    1\ny    =   2"
        result = compressor.compress(code)
        assert "x = 1" in result

    def test_remove_empty_lines(self):
        compressor = CodeCompressor()
        code = "line1\n\n\n\nline2"
        result = compressor.compress(code)
        assert "\n\n\n" not in result

    def test_stats(self):
        compressor = CodeCompressor()
        code = "x = 1\n# comment\ny = 2"
        result = compressor.compress(code)
        stats = compressor.get_stats()
        assert stats is not None
        assert stats.original_chars > stats.compressed_chars
        assert stats.method == "code_ast_heuristic"


class TestTextCompressor:
    def test_compress_whitespace(self):
        compressor = TextCompressor()
        text = "Paragraph 1\n\n\n\nParagraph 2"
        result = compressor.compress(text)
        assert "\n\n\n" not in result

    def test_truncate(self):
        compressor = TextCompressor()
        text = "word " * 1000
        result = compressor.compress(text, max_tokens=10)
        assert "[... truncated ...]" in result


class TestJSONCompressor:
    def test_compact_json(self):
        compressor = JSONCompressor()
        json_text = '{\n  "name": "test",\n  "value": 123\n}'
        result = compressor.compress(json_text)
        assert "\n" not in result
        assert result == '{"name":"test","value":123}'

    def test_invalid_json(self):
        compressor = JSONCompressor()
        text = "not json"
        result = compressor.compress(text)
        assert result == "not json"


class TestCompositeCompressor:
    def test_compress_code(self):
        compressor = CompositeCompressor()
        code = "x = 1\n# comment"
        result = compressor.compress(code, ContentType.PYTHON)
        assert "# comment" not in result

    def test_compress_json(self):
        compressor = CompositeCompressor()
        json_text = '{"a": 1}'
        result = compressor.compress(json_text, ContentType.JSON)
        assert result == '{"a":1}'

    def test_compress_unknown(self):
        compressor = CompositeCompressor()
        text = "some text"
        result = compressor.compress(text, ContentType.UNKNOWN)
        assert result == "some text"
