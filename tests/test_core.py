"""
Unit tests for ContextCrush core functionality.
"""

import json
import unittest

from contextcrush.core import Compressor, CompressionResult
from contextcrush.utils import estimate_tokens


class TestCompressionResult(unittest.TestCase):
    def test_basic_properties(self):
        result = CompressionResult(
            original_text="hello world",
            compressed_text="hi",
            original_tokens=10,
            compressed_tokens=2,
            compression_ratio=0.2,
            algorithm="text",
        )
        self.assertEqual(result.tokens_saved, 8)
        self.assertEqual(result.savings_percentage, 80.0)

    def test_to_dict(self):
        result = CompressionResult(
            original_text="test",
            compressed_text="t",
            original_tokens=4,
            compressed_tokens=1,
            compression_ratio=0.25,
            algorithm="text",
        )
        d = result.to_dict()
        self.assertEqual(d["original_tokens"], 4)
        self.assertEqual(d["algorithm"], "text")


class TestCompressor(unittest.TestCase):
    def setUp(self):
        self.compressor = Compressor()

    def test_detect_json(self):
        text = '{"key": "value", "number": 123}'
        self.assertEqual(self.compressor.detect_content_type(text), "json")

    def test_detect_code(self):
        text = "def hello():\n    return 'world'\n\nclass Foo:\n    pass"
        self.assertEqual(self.compressor.detect_content_type(text), "code")

    def test_detect_log(self):
        text = """2024-01-01 10:00:00 INFO Starting application
2024-01-01 10:00:01 DEBUG Loading config
2024-01-01 10:00:02 INFO Ready"""
        self.assertEqual(self.compressor.detect_content_type(text), "log")

    def test_detect_markdown(self):
        text = "# Title\n\n## Section\n\n- Item 1\n- Item 2"
        self.assertEqual(self.compressor.detect_content_type(text), "markdown")

    def test_compress_text(self):
        text = "This is a test sentence. " * 50
        result = self.compressor.compress(text)
        self.assertIsInstance(result, CompressionResult)
        self.assertLess(result.compressed_tokens, result.original_tokens)

    def test_compress_json(self):
        data = {"items": [{"id": i, "name": f"item_{i}"} for i in range(100)]}
        text = json.dumps(data)
        result = self.compressor.compress(text)
        self.assertEqual(result.algorithm, "json")
        self.assertLess(result.compressed_tokens, result.original_tokens)

    def test_compress_empty(self):
        result = self.compressor.compress("")
        self.assertEqual(result.original_tokens, 0)

    def test_compress_short_text(self):
        result = self.compressor.compress("Hello")
        self.assertEqual(result.compressed_text, "Hello")


class TestUtils(unittest.TestCase):
    def test_estimate_tokens_ascii(self):
        text = "a" * 400
        self.assertAlmostEqual(estimate_tokens(text), 100, delta=10)

    def test_estimate_tokens_cjk(self):
        text = "中" * 100
        self.assertAlmostEqual(estimate_tokens(text), 50, delta=5)


if __name__ == "__main__":
    unittest.main()
