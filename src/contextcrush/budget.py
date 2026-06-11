"""Token预算管理器"""

from typing import Optional

import tiktoken


class TokenBudgetManager:
    """管理token预算，确保输出在预算范围内"""

    def __init__(self, model: str = "gpt-4"):
        """
        初始化预算管理器

        Args:
            model: 用于计费的模型名称，影响tiktoken编码器选择
        """
        self.model = model
        self._encoder = self._get_encoder(model)

    def _get_encoder(self, model: str):
        """获取tiktoken编码器"""
        try:
            return tiktoken.encoding_for_model(model)
        except KeyError:
            # 如果模型未知，使用cl100k_base（GPT-4默认）
            return tiktoken.get_encoding("cl100k_base")

    def count_tokens(self, text: str) -> int:
        """计算文本的token数量"""
        return len(self._encoder.encode(text))

    def count_tokens_for_file(self, content: str, filename: Optional[str] = None) -> int:
        """计算文件内容的token数量"""
        return self.count_tokens(content)

    def is_within_budget(self, text: str, max_tokens: int) -> bool:
        """检查文本是否在预算内"""
        return self.count_tokens(text) <= max_tokens

    def truncate_to_budget(self, text: str, max_tokens: int, from_end: bool = False) -> str:
        """
        将文本截断到预算范围内

        Args:
            text: 输入文本
            max_tokens: 最大token数
            from_end: 是否从末尾保留（默认从开头保留）

        Returns:
            截断后的文本
        """
        tokens = self._encoder.encode(text)

        if len(tokens) <= max_tokens:
            return text

        if from_end:
            truncated = tokens[-max_tokens:]
            return "[... truncated ...]\n" + self._encoder.decode(truncated)
        else:
            truncated = tokens[:max_tokens]
            return self._encoder.decode(truncated) + "\n[... truncated ...]"

    def estimate_chars_per_token(self, text: str) -> float:
        """估算每个token对应的字符数"""
        if not text:
            return 4.0  # 默认估计值
        tokens = self.count_tokens(text)
        return len(text) / max(tokens, 1)

    def get_budget_info(self, text: str, max_tokens: int) -> dict:
        """获取预算信息"""
        current_tokens = self.count_tokens(text)
        return {
            "current_tokens": current_tokens,
            "max_tokens": max_tokens,
            "remaining_tokens": max(0, max_tokens - current_tokens),
            "is_over_budget": current_tokens > max_tokens,
            "usage_ratio": current_tokens / max(max_tokens, 1),
        }
