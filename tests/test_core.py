"""测试核心功能"""

import pytest

from contextcrush.core import ContextCrusher
from contextcrush.classifier import ContentType


class TestContextCrusher:
    def test_crush_file(self, tmp_path):
        crusher = ContextCrusher()
        file = tmp_path / "test.py"
        file.write_text("x = 1\n# comment\ny = 2")

        result = crusher.crush_file(file)
        assert result.success is True
        assert "# comment" not in result.compressed_content
        assert result.stats.original_tokens > 0

    def test_crush_file_not_found(self, tmp_path):
        crusher = ContextCrusher()
        result = crusher.crush_file(tmp_path / "nonexistent.py")
        assert result.success is False
        assert "不存在" in result.error

    def test_crush_text(self):
        crusher = ContextCrusher()
        text = "x = 1\n# comment\ny = 2"
        result = crusher.crush_text(text, content_type=ContentType.PYTHON)
        assert "# comment" not in result

    def test_crush_directory(self, tmp_path):
        crusher = ContextCrusher()
        (tmp_path / "a.py").write_text("x = 1")
        (tmp_path / "b.py").write_text("y = 2")

        result = crusher.crush_directory(tmp_path)
        assert result.success_count == 2
        assert result.total_original_chars > 0
        assert result.total_compressed_chars > 0

    def test_count_tokens(self):
        crusher = ContextCrusher()
        tokens = crusher.count_tokens("hello world")
        assert tokens > 0

    def test_count_file_tokens(self, tmp_path):
        crusher = ContextCrusher()
        file = tmp_path / "test.txt"
        file.write_text("hello world")
        tokens = crusher.count_file_tokens(file)
        assert tokens > 0

    def test_result_summary(self, tmp_path):
        crusher = ContextCrusher()
        (tmp_path / "a.py").write_text("x = 1")
        result = crusher.crush_directory(tmp_path)
        summary = result.get_summary()
        assert "压缩结果摘要" in summary
        assert "文件总数" in summary
