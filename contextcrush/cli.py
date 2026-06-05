#!/usr/bin/env python3
"""
ContextCrush CLI - Command-line interface for AI context compression.
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Optional

from .core import Compressor
from .router import BatchProcessor, ContentRouter
from .utils import estimate_tokens


def create_parser() -> argparse.ArgumentParser:
    """Create the argument parser."""
    parser = argparse.ArgumentParser(
        prog="contextcrush",
        description="ContextCrush - Lightweight AI Context Intelligent Compression Engine",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  contextcrush compress input.txt -o output.txt          Compress a file
  contextcrush compress input.txt --ratio 0.3            Aggressive compression
  contextcrush stats input.txt                           Show token statistics
  contextcrush pipe --ratio 0.4 < large_log.txt          Compress from stdin
  echo '{"key": "value"}' | contextcrush pipe --type json  Compress JSON from pipe
  contextcrush batch file1.txt file2.txt -o out/         Batch compress files

For more information: https://github.com/gitstq/contextcrush
        """
    )

    parser.add_argument(
        "--version",
        action="version",
        version="%(prog)s 1.0.0"
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # compress command
    compress_parser = subparsers.add_parser(
        "compress",
        help="Compress a file or text"
    )
    compress_parser.add_argument(
        "input",
        help="Input file path (use - for stdin)"
    )
    compress_parser.add_argument(
        "-o", "--output",
        help="Output file path (default: stdout)"
    )
    compress_parser.add_argument(
        "--ratio",
        type=float,
        default=0.5,
        help="Target compression ratio (0.1-0.9, default: 0.5)"
    )
    compress_parser.add_argument(
        "--type",
        choices=["text", "json", "code", "log", "markdown"],
        help="Force content type (auto-detect if not specified)"
    )
    compress_parser.add_argument(
        "--no-structure",
        action="store_true",
        help="Don't preserve structure during compression"
    )
    compress_parser.add_argument(
        "--stats",
        action="store_true",
        help="Show compression statistics"
    )
    compress_parser.add_argument(
        "--json",
        action="store_true",
        help="Output statistics as JSON"
    )

    # stats command
    stats_parser = subparsers.add_parser(
        "stats",
        help="Show token statistics for a file"
    )
    stats_parser.add_argument(
        "input",
        help="Input file path"
    )
    stats_parser.add_argument(
        "--json",
        action="store_true",
        help="Output as JSON"
    )

    # pipe command
    pipe_parser = subparsers.add_parser(
        "pipe",
        help="Compress from stdin (for piping)"
    )
    pipe_parser.add_argument(
        "--ratio",
        type=float,
        default=0.5,
        help="Target compression ratio"
    )
    pipe_parser.add_argument(
        "--type",
        choices=["text", "json", "code", "log", "markdown"],
        help="Force content type"
    )
    pipe_parser.add_argument(
        "--no-structure",
        action="store_true",
        help="Don't preserve structure"
    )
    pipe_parser.add_argument(
        "--stats",
        action="store_true",
        help="Show statistics to stderr"
    )

    # batch command
    batch_parser = subparsers.add_parser(
        "batch",
        help="Batch compress multiple files"
    )
    batch_parser.add_argument(
        "files",
        nargs="+",
        help="Input files to compress"
    )
    batch_parser.add_argument(
        "-o", "--output-dir",
        required=True,
        help="Output directory"
    )
    batch_parser.add_argument(
        "--ratio",
        type=float,
        default=0.5,
        help="Target compression ratio"
    )
    batch_parser.add_argument(
        "--type",
        choices=["text", "json", "code", "log", "markdown"],
        help="Force content type"
    )
    batch_parser.add_argument(
        "--json",
        action="store_true",
        help="Output summary as JSON"
    )

    # detect command
    detect_parser = subparsers.add_parser(
        "detect",
        help="Detect content type of a file"
    )
    detect_parser.add_argument(
        "input",
        help="Input file path"
    )

    return parser


def read_input(source: str) -> str:
    """Read input from file or stdin."""
    if source == "-":
        return sys.stdin.read()

    path = Path(source)
    if not path.exists():
        print(f"Error: File not found: {source}", file=sys.stderr)
        sys.exit(1)

    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        print(f"Error: Cannot read file as text: {source}", file=sys.stderr)
        sys.exit(1)


def write_output(text: str, destination: Optional[str] = None) -> None:
    """Write output to file or stdout."""
    if destination:
        Path(destination).write_text(text, encoding="utf-8")
    else:
        print(text, end="")


def format_stats(result, as_json: bool = False) -> str:
    """Format compression statistics."""
    if as_json:
        return result.to_json()

    return f"""
Compression Statistics:
{'=' * 40}
Original tokens:     {result.original_tokens:,}
Compressed tokens:   {result.compressed_tokens:,}
Tokens saved:        {result.tokens_saved:,}
Savings:             {result.savings_percentage:.1f}%
Compression ratio:   {result.compression_ratio:.3f}
Algorithm:           {result.algorithm}
{'=' * 40}
"""


def handle_compress(args) -> int:
    """Handle the compress command."""
    text = read_input(args.input)

    compressor = Compressor(
        target_ratio=args.ratio,
        preserve_structure=not args.no_structure
    )

    result = compressor.compress(text, content_type=args.type)

    write_output(result.compressed_text, args.output)

    if args.stats or args.json:
        stats_text = format_stats(result, as_json=args.json)
        if args.output:
            print(stats_text, file=sys.stderr)
        else:
            print(stats_text)

    return 0


def handle_stats(args) -> int:
    """Handle the stats command."""
    text = read_input(args.input)
    tokens = estimate_tokens(text)
    lines = text.count("\n") + 1
    chars = len(text)

    data = {
        "file": args.input,
        "characters": chars,
        "lines": lines,
        "estimated_tokens": tokens,
        "estimated_cost_gpt4": f"${tokens * 0.00003:.4f}",
        "estimated_cost_gpt4o": f"${tokens * 0.000005:.4f}",
    }

    if args.json:
        print(json.dumps(data, indent=2))
    else:
        print(f"""
File Statistics: {args.input}
{'=' * 40}
Characters:          {chars:,}
Lines:               {lines:,}
Estimated tokens:    {tokens:,}
Estimated cost:
  GPT-4:             {data['estimated_cost_gpt4']}
  GPT-4o:            {data['estimated_cost_gpt4o']}
{'=' * 40}
""")

    return 0


def handle_pipe(args) -> int:
    """Handle the pipe command."""
    text = sys.stdin.read()

    compressor = Compressor(
        target_ratio=args.ratio,
        preserve_structure=not args.no_structure
    )

    result = compressor.compress(text, content_type=args.type)

    print(result.compressed_text, end="")

    if args.stats:
        stats_text = format_stats(result)
        print(stats_text, file=sys.stderr)

    return 0


def handle_batch(args) -> int:
    """Handle the batch command."""
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    texts = []
    file_names = []

    for file_path in args.files:
        text = read_input(file_path)
        texts.append(text)
        file_names.append(Path(file_path).name)

    compressor = Compressor(
        target_ratio=args.ratio,
        preserve_structure=True
    )

    processor = BatchProcessor(compressor=compressor)
    results = processor.process(texts, show_progress=True, content_type=args.type)

    # Write compressed files
    for i, (result, name) in enumerate(zip(results, file_names)):
        output_path = output_dir / f"compressed_{name}"
        output_path.write_text(result.compressed_text, encoding="utf-8")

    # Print summary
    summary = processor.get_summary(results)

    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        print(f"""
Batch Compression Summary:
{'=' * 50}
Files processed:     {summary['total_items']}
Total original:      {summary['total_original_tokens']:,} tokens
Total compressed:    {summary['total_compressed_tokens']:,} tokens
Tokens saved:        {summary['total_tokens_saved']:,}
Overall savings:     {summary['overall_savings_percentage']:.1f}%
Algorithms used:     {', '.join(summary['algorithms_used'])}
Output directory:    {output_dir}
{'=' * 50}
""")

    return 0


def handle_detect(args) -> int:
    """Handle the detect command."""
    text = read_input(args.input)

    compressor = Compressor()
    content_type = compressor.detect_content_type(text)

    print(f"Detected content type: {content_type}")
    return 0


def main() -> int:
    """Main entry point."""
    parser = create_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 1

    commands = {
        "compress": handle_compress,
        "stats": handle_stats,
        "pipe": handle_pipe,
        "batch": handle_batch,
        "detect": handle_detect,
    }

    handler = commands.get(args.command)
    if handler:
        return handler(args)

    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())