"""ContextCrush 使用示例"""

from pathlib import Path

from contextcrush import ContextCrusher
from contextcrush.classifier import ContentClassifier, ContentType


def example_single_file():
    """示例1: 压缩单个文件"""
    print("=" * 60)
    print("示例1: 压缩单个文件")
    print("=" * 60)

    crusher = ContextCrusher(model="gpt-4", max_tokens=500)

    sample_file = Path(__file__).parent / "sample_code.py"
    if sample_file.exists():
        result = crusher.crush_file(sample_file)

        if result.success:
            print(f"文件: {result.path}")
            print(f"类型: {ContentClassifier.get_language_name(result.content_type)}")
            print(f"原始Token: {result.stats.original_tokens}")
            print(f"压缩后Token: {result.stats.compressed_tokens}")
            print(f"节省: {result.stats.token_savings * 100:.1f}%")
            print("\n压缩后内容 (前500字符):")
            print(result.compressed_content[:500])
        else:
            print(f"失败: {result.error}")
    else:
        print(f"示例文件不存在: {sample_file}")


def example_directory():
    """示例2: 压缩目录"""
    print("\n" + "=" * 60)
    print("示例2: 压缩目录")
    print("=" * 60)

    crusher = ContextCrusher(model="gpt-4", max_tokens=2000)

    src_dir = Path(__file__).parent.parent / "src" / "contextcrush"
    if src_dir.exists():
        result = crusher.crush_directory(src_dir, pattern="*.py")
        print(result.get_summary())
    else:
        print(f"目录不存在: {src_dir}")


def example_text():
    """示例3: 直接压缩文本"""
    print("\n" + "=" * 60)
    print("示例3: 直接压缩文本")
    print("=" * 60)

    crusher = ContextCrusher()

    code = '''
# 这是一个示例函数
def hello(name):
    """问候函数"""
    # 打印问候语
    print(f"Hello, {name}!")
    return True  # 返回成功
'''

    compressed = crusher.crush_text(code, ContentType.PYTHON)
    print("原始代码:")
    print(code)
    print("\n压缩后:")
    print(compressed)


def example_token_count():
    """示例4: Token计数"""
    print("\n" + "=" * 60)
    print("示例4: Token计数")
    print("=" * 60)

    crusher = ContextCrusher()

    texts = [
        "Hello, world!",
        "print('hello')",
        "def function():\n    pass",
    "这是一个中文测试",
    "import os\nimport sys\nfrom pathlib import Path",
    "class MyClass:\n    def __init__(self):\n        self.value = 0",
    "for i in range(10):\n    print(i)",
    "if x > 0:\n    return True\nelse:\n    return False",
    "try:\n    result = 1 / 0\nexcept ZeroDivisionError:\n    pass",
        "@decorator\ndef wrapped():\n    pass",
    ]

    for text in texts:
        tokens = crusher.count_tokens(text)
        print(f"{tokens:3d} tokens | {text[:40]:40s}")


if __name__ == "__main__":
    example_single_file()
    example_directory()
    example_text()
    example_token_count()
