"""命令行接口"""

import sys
from pathlib import Path
from typing import Optional

import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.tree import Tree

from . import __version__
from .classifier import ContentClassifier
from .core import ContextCrusher
from .utils import format_size, get_file_icon

console = Console()


@click.group()
@click.version_option(version=__version__, prog_name="contextcrush")
def main():
    """ContextCrush - 智能代码上下文压缩工具"""
    pass


@main.command()
@click.argument("path", type=click.Path(exists=True))
@click.option("--max-tokens", "-t", type=int, help="最大token预算")
@click.option("--model", "-m", default="gpt-4", help="用于计费的模型名称")
@click.option("--output", "-o", type=click.Path(), help="输出文件路径")
@click.option("--pattern", "-p", help="文件匹配模式（如 '*.py'）")
@click.option("--no-gitignore", is_flag=True, help="忽略.gitignore规则")
@click.option("--verbose", "-v", is_flag=True, help="显示详细信息")
def compress(
    path: str,
    max_tokens: Optional[int],
    model: str,
    output: Optional[str],
    pattern: Optional[str],
    no_gitignore: bool,
    verbose: bool,
):
    """压缩文件或目录"""
    path = Path(path)
    crusher = ContextCrusher(model=model, max_tokens=max_tokens)

    if path.is_file():
        result = crusher.crush_file(path, max_tokens=max_tokens, respect_gitignore=not no_gitignore)
        results = [result]
        compression_result = None
    else:
        compression_result = crusher.crush_directory(
            path,
            max_tokens=max_tokens,
            respect_gitignore=not no_gitignore,
            pattern=pattern,
        )
        results = compression_result.files

    # 输出结果
    output_lines = []
    for result in results:
        if not result.success:
            if verbose:
                console.print(f"[red]✗ {result.path}: {result.error}[/red]")
            continue

        icon = get_file_icon(result.content_type)
        if verbose:
            console.print(
                f"{icon} [green]{result.path}[/green] | "
                f"{result.stats.original_tokens} → {result.stats.compressed_tokens} tokens | "
                f"{result.stats.token_savings * 100:.1f}% 节省"
            )

        output_lines.append(f"# {result.path}\n")
        output_lines.append(result.compressed_content)
        output_lines.append("\n" + "=" * 60 + "\n")

    output_text = "\n".join(output_lines)

    if output:
        Path(output).write_text(output_text, encoding="utf-8")
        console.print(f"\n[green]结果已保存到: {output}[/green]")
    else:
        console.print(output_text)

    # 显示摘要
    if compression_result:
        console.print(Panel(compression_result.get_summary(), title="📊 压缩摘要", border_style="blue"))
    elif results and results[0].success:
        r = results[0]
        console.print(
            f"\n[blue]Token: {r.stats.original_tokens} → {r.stats.compressed_tokens} "
            f"({r.stats.token_savings * 100:.1f}% 节省)[/blue]"
        )


@main.command()
@click.argument("path", type=click.Path(exists=True))
@click.option("--model", "-m", default="gpt-4", help="用于计费的模型名称")
@click.option("--pattern", "-p", help="文件匹配模式")
@click.option("--no-gitignore", is_flag=True, help="忽略.gitignore规则")
def count(path: str, model: str, pattern: Optional[str], no_gitignore: bool):
    """统计文件或目录的token数量"""
    path = Path(path)
    crusher = ContextCrusher(model=model)

    if path.is_file():
        tokens = crusher.count_file_tokens(path)
        content = path.read_text(encoding="utf-8", errors="replace")
        console.print(f"📄 {path}")
        console.print(f"   字符数: {len(content):,}")
        console.print(f"   Token数: {tokens:,}")
        console.print(f"   预估: {format_size(len(content))} → ~{tokens} tokens")
    else:
        if not no_gitignore:
            crusher.gitignore.load_from_directory(path)

        files = crusher._collect_files(path, pattern, not no_gitignore)
        table = Table(title=f"📁 {path} 的Token统计")
        table.add_column("文件", style="cyan")
        table.add_column("类型", style="magenta")
        table.add_column("Token", justify="right", style="green")
        table.add_column("大小", justify="right", style="blue")

        total_tokens = 0
        for file_path in files:
            try:
                content = file_path.read_text(encoding="utf-8", errors="replace")
                tokens = crusher.count_tokens(content)
                total_tokens += tokens
                content_type = ContentClassifier.from_file(file_path)
                icon = get_file_icon(content_type)
                rel_path = file_path.relative_to(path)
                table.add_row(str(rel_path), icon, f"{tokens:,}", format_size(len(content)))
            except IOError:
                continue

        table.add_row("", "", "", "")
        table.add_row("[bold]总计[/bold]", "", f"[bold]{total_tokens:,}[/bold]", "", style="bold green")
        console.print(table)


@main.command()
@click.argument("path", type=click.Path(exists=True))
@click.option("--pattern", "-p", help="文件匹配模式")
@click.option("--no-gitignore", is_flag=True, help="忽略.gitignore规则")
def tree(path: str, pattern: Optional[str], no_gitignore: bool):
    """以树形结构显示目录内容"""
    path = Path(path)
    crusher = ContextCrusher()

    if not no_gitignore:
        crusher.gitignore.load_from_directory(path)

    files = crusher._collect_files(path, pattern, not no_gitignore)

    tree = Tree(f"📁 {path.name}")
    nodes = {path: tree}

    for file_path in sorted(files):
        rel = file_path.relative_to(path)
        current = path
        node = tree

        for part in rel.parts[:-1]:
            current = current / part
            if current not in nodes:
                new_node = Tree(f"📁 {part}")
                nodes[current] = new_node
                node.add(new_node)
            node = nodes[current]

        content_type = ContentClassifier.from_file(file_path)
        icon = get_file_icon(content_type)
        node.add(f"{icon} {rel.name}")

    console.print(tree)
    console.print(f"\n[blue]共 {len(files)} 个文件[/blue]")


@main.command()
def info():
    """显示工具信息"""
    console.print(Panel.fit(
        f"[bold blue]ContextCrush v{__version__}[/bold blue]\n"
        "智能代码上下文压缩工具\n"
        "\n"
        "[green]用法示例:[/green]\n"
        "  ccrush compress file.py -t 500\n"
        "  ccrush compress ./src -o output.txt\n"
        "  ccrush count ./src --pattern '*.py'\n"
        "  ccrush tree ./project\n",
        title="ℹ️  信息",
        border_style="green"
    ))


if __name__ == "__main__":
    main()
