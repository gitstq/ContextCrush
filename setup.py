#!/usr/bin/env python3
"""
Setup script for ContextCrush.
"""

from setuptools import find_packages, setup

with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="contextcrush",
    version="1.0.0",
    author="ContextCrush Team",
    author_email="hello@contextcrush.dev",
    description="Lightweight AI Context Intelligent Compression Engine",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/gitstq/contextcrush",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Text Processing :: General",
    ],
    python_requires=">=3.8",
    entry_points={
        "console_scripts": [
            "contextcrush=contextcrush.cli:main",
            "ccrush=contextcrush.cli:main",
        ],
    },
    keywords="ai llm context compression tokens optimization cli",
    project_urls={
        "Bug Reports": "https://github.com/gitstq/contextcrush/issues",
        "Source": "https://github.com/gitstq/contextcrush",
        "Documentation": "https://github.com/gitstq/contextcrush#readme",
    },
)