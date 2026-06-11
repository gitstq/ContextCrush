"""
这是一个示例Python文件，用于演示ContextCrush的压缩效果。

这个模块包含一些简单的数学工具函数，
用于展示ContextCrush如何移除注释和空白字符。
"""

import math
import random
from typing import List, Optional


# 常量定义
PI = 3.141592653589793
E = 2.718281828459045


def calculate_circle_area(radius: float) -> float:
    """
    计算圆的面积。

    Args:
        radius: 圆的半径

    Returns:
        圆的面积
    """
    # 使用公式: A = π * r²
    return PI * radius ** 2


def calculate_factorial(n: int) -> int:
    """计算阶乘"""
    if n < 0:
        raise ValueError("n必须是非负整数")

    result = 1
    for i in range(1, n + 1):
        result *= i  # 累乘

    return result


def generate_random_numbers(count: int, min_val: int = 0, max_val: int = 100) -> List[int]:
    """
    生成随机数列表。

    这个函数使用random模块生成指定数量的随机整数。
    """
    numbers = []
    for _ in range(count):
        num = random.randint(min_val, max_val)  # 生成随机数
        numbers.append(num)

    return numbers


class MathUtils:
    """数学工具类"""

    def __init__(self, precision: int = 2):
        self.precision = precision  # 精度设置

    def round_value(self, value: float) -> float:
        """四舍五入"""
        return round(value, self.precision)

    def sum_values(self, values: List[float]) -> float:
        """求和"""
        total = 0.0
        for v in values:
            total += v  # 累加
        return total


if __name__ == "__main__":
    # 主程序入口
    print("数学工具示例")

    area = calculate_circle_area(5.0)
    print(f"圆面积: {area}")

    fact = calculate_factorial(5)
    print(f"5的阶乘: {fact}")

    numbers = generate_random_numbers(10)
    print(f"随机数: {numbers}")
