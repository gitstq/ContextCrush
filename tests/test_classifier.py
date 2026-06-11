"""测试内容分类器"""

import pytest

from contextcrush.classifier import ContentClassifier, ContentType


class TestContentClassifier:
    def test_from_file_python(self, tmp_path):
        file = tmp_path / "test.py"
        file.write_text("print('hello')")
        assert ContentClassifier.from_file(file) == ContentType.PYTHON

    def test_from_file_javascript(self, tmp_path):
        file = tmp_path / "test.js"
        file.write_text("console.log('hello')")
        assert ContentClassifier.from_file(file) == ContentType.JAVASCRIPT

    def test_from_file_json(self, tmp_path):
        file = tmp_path / "test.json"
        file.write_text('{"key": "value"}')
        assert ContentClassifier.from_file(file) == ContentType.JSON

    def test_from_file_unknown(self, tmp_path):
        file = tmp_path / "test.xyz"
        file.write_text("hello")
        assert ContentClassifier.from_file(file) == ContentType.UNKNOWN

    def test_from_content_python(self):
        content = "import os\ndef main():\n    pass"
        assert ContentClassifier.from_content(content) == ContentType.PYTHON

    def test_from_content_json(self):
        content = '{"name": "test", "value": 123}'
        assert ContentClassifier.from_content(content) == ContentType.JSON

    def test_from_content_text(self):
        content = "This is just some plain text."
        assert ContentClassifier.from_content(content) == ContentType.TEXT

    def test_is_code(self):
        assert ContentClassifier.is_code(ContentType.PYTHON) is True
        assert ContentClassifier.is_code(ContentType.TEXT) is False

    def test_get_language_name(self):
        assert ContentClassifier.get_language_name(ContentType.PYTHON) == "python"
        assert ContentClassifier.get_language_name(ContentType.UNKNOWN) == "unknown"
