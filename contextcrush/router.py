"""
Content routing and pipeline management for ContextCrush.
"""

from typing import Any, Dict, List, Optional

from .core import CompressionResult


class ContentRouter:
    """
    Routes content through the appropriate compression pipeline.
    Supports custom pipelines and middleware.
    """

    def __init__(self):
        self._pipelines: Dict[str, List[str]] = {
            "default": ["detect", "compress", "validate"],
            "aggressive": ["detect", "compress", "compress", "validate"],
            "minimal": ["detect", "compress"],
        }
        self._middleware: List[Any] = []

    def add_pipeline(self, name: str, steps: List[str]) -> None:
        """Add a custom pipeline."""
        self._pipelines[name] = steps

    def get_pipeline(self, name: str = "default") -> List[str]:
        """Get a pipeline by name."""
        return self._pipelines.get(name, self._pipelines["default"])

    def route(
        self,
        text: str,
        pipeline: str = "default",
        compressor=None,
        **kwargs
    ) -> CompressionResult:
        """
        Route content through a pipeline.

        Args:
            text: Content to compress
            pipeline: Pipeline name to use
            compressor: Compressor instance (created if None)
            **kwargs: Additional options

        Returns:
            CompressionResult
        """
        if compressor is None:
            from .core import Compressor
            compressor = Compressor()

        steps = self.get_pipeline(pipeline)
        result = None

        for step in steps:
            if step == "detect":
                content_type = compressor.detect_content_type(text)
                kwargs["content_type"] = kwargs.get("content_type", content_type)
            elif step == "compress":
                result = compressor.compress(text, **kwargs)
                text = result.compressed_text
            elif step == "validate":
                # Ensure compression didn't break anything critical
                if result and result.compression_ratio > 0.95 and result.original_tokens > 500:
                    # Compression was ineffective, try again with more aggressive settings
                    kwargs["target_ratio"] = kwargs.get("target_ratio", 0.5) * 0.7
                    result = compressor.compress(result.original_text, **kwargs)

        return result or compressor.compress(text, **kwargs)


class BatchProcessor:
    """Process multiple items in batch with progress tracking."""

    def __init__(self, compressor=None, router: Optional[ContentRouter] = None):
        self.compressor = compressor
        self.router = router or ContentRouter()

    def process(
        self,
        items: List[str],
        pipeline: str = "default",
        show_progress: bool = False,
        **kwargs
    ) -> List[CompressionResult]:
        """
        Process multiple items.

        Args:
            items: List of texts to compress
            pipeline: Pipeline name
            show_progress: Whether to print progress
            **kwargs: Additional options

        Returns:
            List of CompressionResult
        """
        results = []
        total = len(items)

        for i, item in enumerate(items):
            result = self.router.route(
                item,
                pipeline=pipeline,
                compressor=self.compressor,
                **kwargs
            )
            results.append(result)

            if show_progress:
                progress = (i + 1) / total * 100
                print(f"Progress: {progress:.1f}% ({i + 1}/{total})")

        return results

    def get_summary(self, results: List[CompressionResult]) -> Dict[str, Any]:
        """Get a summary of batch processing results."""
        if not results:
            return {}

        total_original = sum(r.original_tokens for r in results)
        total_compressed = sum(r.compressed_tokens for r in results)
        total_saved = total_original - total_compressed

        return {
            "total_items": len(results),
            "total_original_tokens": total_original,
            "total_compressed_tokens": total_compressed,
            "total_tokens_saved": total_saved,
            "overall_savings_percentage": (total_saved / total_original * 100) if total_original > 0 else 0,
            "average_compression_ratio": sum(r.compression_ratio for r in results) / len(results),
            "algorithms_used": list(set(r.algorithm for r in results)),
        }