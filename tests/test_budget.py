"""测试Token预算管理器"""

import pytest

from contextcrush.budget import TokenBudgetManager


class TestTokenBudgetManager:
    def test_count_tokens(self):
        manager = TokenBudgetManager("gpt-4")
        tokens = manager.count_tokens("hello world")
        assert tokens > 0

    def test_is_within_budget(self):
        manager = TokenBudgetManager("gpt-4")
        assert manager.is_within_budget("hi", 100) is True

    def test_truncate_to_budget(self):
        manager = TokenBudgetManager("gpt-4")
        text = "word " * 1000
        truncated = manager.truncate_to_budget(text, 10)
        assert "[... truncated ...]" in truncated
        assert manager.count_tokens(truncated) <= 20  # 允许一些余量（含截断标记）

    def test_truncate_from_end(self):
        manager = TokenBudgetManager("gpt-4")
        text = "word " * 1000
        truncated = manager.truncate_to_budget(text, 10, from_end=True)
        assert "[... truncated ...]" in truncated

    def test_estimate_chars_per_token(self):
        manager = TokenBudgetManager("gpt-4")
        ratio = manager.estimate_chars_per_token("hello world test")
        assert 2.0 < ratio < 10.0

    def test_get_budget_info(self):
        manager = TokenBudgetManager("gpt-4")
        info = manager.get_budget_info("hello", 100)
        assert "current_tokens" in info
        assert "max_tokens" in info
        assert info["max_tokens"] == 100
        assert info["is_over_budget"] is False

    def test_unknown_model(self):
        manager = TokenBudgetManager("unknown-model")
        tokens = manager.count_tokens("hello")
        assert tokens > 0
