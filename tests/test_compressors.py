"""
Unit tests for specialized compressors.
"""

import json
import unittest

from contextcrush.compressors import (
    CodeCompressor,
    JSONCompressor,
    LogCompressor,
    MarkdownCompressor,
    TextCompressor,
)


class TestTextCompressor(unittest.TestCase):
    def setUp(self):
        self.compressor = TextCompressor()

    def test_compress_long_text(self):
        text = "This is a repetitive sentence. " * 100
        result = self.compressor.compress(text, target_ratio=0.3)
        self.assertLess(len(result), len(text))

    def test_short_text_unchanged(self):
        text = "Short text."
        result = self.compressor.compress(text)
        self.assertEqual(result, text)


class TestJSONCompressor(unittest.TestCase):
    def setUp(self):
        self.compressor = JSONCompressor()

    def test_compress_large_array(self):
        data = {"users": [{"id": i, "name": f"user_{i}"} for i in range(50)]}
        text = json.dumps(data)
        result = self.compressor.compress(text, target_ratio=0.3)
        # Verify it's still valid JSON
        parsed = json.loads(result)
        self.assertIn("users", parsed)

    def test_compress_nested_object(self):
        data = {"a": {"b": {"c": "deeply nested value" * 20}}}
        text = json.dumps(data)
        result = self.compressor.compress(text, target_ratio=0.5)
        self.assertTrue(len(result) < len(text))


class TestCodeCompressor(unittest.TestCase):
    def setUp(self):
        self.compressor = CodeCompressor()

    def test_remove_comments(self):
        # Use a longer code block to ensure compression is triggered (>100 tokens)
        code = """
def hello():
    # This is a comment that should be removed
    x = 1
    y = 2
    z = 3
    a = 4
    b = 5
    c = 6
    d = 7
    e = 8
    f = 9
    g = 10
    return 'world'  # inline comment should be removed

// Another comment line to remove
"""
        result = self.compressor.compress(code, remove_comments=True)
        self.assertNotIn("# This is a comment", result)
        self.assertNotIn("// Another comment", result)

    def test_compress_functions(self):
        code = """
def long_function():
    x = 1
    y = 2
    z = 3
    a = 4
    b = 5
    return x + y + z + a + b
"""
        result = self.compressor.compress(code, target_ratio=0.3)
        self.assertIn("def long_function", result)


class TestLogCompressor(unittest.TestCase):
    def setUp(self):
        self.compressor = LogCompressor()

    def test_group_similar_lines(self):
        # Use a longer log to ensure compression is triggered (>100 tokens)
        logs = """2024-01-01 10:00:00 INFO Request processed in 12ms
2024-01-01 10:00:01 INFO Request processed in 15ms
2024-01-01 10:00:02 INFO Request processed in 11ms
2024-01-01 10:00:03 INFO Request processed in 14ms
2024-01-01 10:00:04 INFO Request processed in 13ms
2024-01-01 10:00:05 INFO Request processed in 16ms
2024-01-01 10:00:06 ERROR Database connection failed
2024-01-01 10:00:07 INFO Request processed in 10ms
2024-01-01 10:00:08 INFO Request processed in 12ms
2024-01-01 10:00:09 INFO Request processed in 15ms
2024-01-01 10:00:10 INFO Request processed in 11ms
2024-01-01 10:00:11 INFO Request processed in 14ms
2024-01-01 10:00:12 INFO Request processed in 13ms
2024-01-01 10:00:13 INFO Request processed in 16ms
2024-01-01 10:00:14 INFO Request processed in 10ms
2024-01-01 10:00:15 INFO Request processed in 12ms
2024-01-01 10:00:16 INFO Request processed in 15ms
2024-01-01 10:00:17 INFO Request processed in 11ms
2024-01-01 10:00:18 INFO Request processed in 14ms
2024-01-01 10:00:19 INFO Request processed in 13ms
2024-01-01 10:00:20 INFO Request processed in 16ms"""
        result = self.compressor.compress(logs, target_ratio=0.5)
        self.assertIn("similar lines omitted", result)
        self.assertIn("ERROR", result)

    def test_keep_errors(self):
        logs = """2024-01-01 10:00:00 INFO Starting
2024-01-01 10:00:01 DEBUG Config loaded
2024-01-01 10:00:02 ERROR Something went wrong
2024-01-01 10:00:03 INFO Continuing"""
        result = self.compressor.compress(logs, target_ratio=0.1)
        self.assertIn("ERROR", result)


class TestMarkdownCompressor(unittest.TestCase):
    def setUp(self):
        self.compressor = MarkdownCompressor()

    def test_preserve_headers(self):
        md = "# Title\n\n## Section\n\nSome content here."
        result = self.compressor.compress(md, target_ratio=0.5)
        self.assertIn("# Title", result)
        self.assertIn("## Section", result)

    def test_compress_lists(self):
        md = "- " + "Very long item description. " * 20 + "\n- Another item"
        result = self.compressor.compress(md, target_ratio=0.3)
        self.assertIn("-", result)


if __name__ == "__main__":
    unittest.main()
