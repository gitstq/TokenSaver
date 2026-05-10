#!/usr/bin/env python3
"""
TokenSaver - Utility functions.
轻量级CLI命令输出Token智能压缩引擎 - 工具函数

Common utility functions used across the project.
"""

import re
import sys
import os
from typing import List, Tuple


def estimate_tokens(text: str) -> int:
    """
    Estimate token count for text.

    Uses a rough approximation:
    - English: ~4 characters per token
    - CJK (Chinese, Japanese, Korean): ~1.5 characters per token

    Args:
        text: Input text

    Returns:
        Estimated token count
    """
    if not text:
        return 0

    cjk_count = 0
    for c in text:
        cp = ord(c)
        if (0x4E00 <= cp <= 0x9FFF or    # CJK Unified Ideographs
            0x3400 <= cp <= 0x4DBF or    # CJK Extension A
            0x3040 <= cp <= 0x309F or    # Hiragana
            0x30A0 <= cp <= 0x30FF or    # Katakana
            0xAC00 <= cp <= 0xD7AF or    # Korean Hangul
            0xF900 <= cp <= 0xFAFF):     # CJK Compatibility
            cjk_count += 1

    non_cjk_count = len(text) - cjk_count
    return int(cjk_count / 1.5 + non_cjk_count / 4)


def strip_ansi(text: str) -> str:
    """
    Remove ANSI escape sequences from text.

    Args:
        text: Text with potential ANSI codes

    Returns:
        Clean text without ANSI codes
    """
    ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
    return ansi_escape.sub('', text)


def count_lines(text: str) -> int:
    """Count non-empty lines in text."""
    return sum(1 for line in text.split('\n') if line.strip())


def truncate_lines(text: str, max_lines: int) -> Tuple[str, int]:
    """
    Truncate text to max_lines, preserving head and tail.

    Args:
        text: Input text
        max_lines: Maximum lines to keep

    Returns:
        Tuple of (truncated text, number of lines removed)
    """
    lines = text.split('\n')
    if len(lines) <= max_lines:
        return text, 0

    head = max_lines // 2
    tail = max_lines - head
    removed = len(lines) - max_lines

    result = lines[:head]
    result.append(f"\n... [{removed} lines compressed by TokenSaver] ...")
    result.extend(lines[-tail:])

    return '\n'.join(result), removed


def format_number(n: int) -> str:
    """Format a number with thousands separator."""
    return f"{n:,}"


def format_percentage(value: float) -> str:
    """Format a percentage value."""
    return f"{value:.1f}%"


def format_duration(seconds: float) -> str:
    """Format duration in human-readable format."""
    if seconds < 1:
        return f"{seconds * 1000:.0f}ms"
    elif seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes}m {secs}s"
    else:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        return f"{hours}h {minutes}m"


def detect_platform() -> str:
    """Detect the current platform."""
    if sys.platform == "win32":
        return "windows"
    elif sys.platform == "darwin":
        return "macos"
    else:
        return "linux"


def is_color_supported() -> bool:
    """Check if the terminal supports color output."""
    if os.environ.get("NO_COLOR"):
        return False
    if not sys.stdout.isatty():
        return False
    if sys.platform == "win32":
        return os.environ.get("ANSICON") is not None or \
               os.environ.get("WT_SESSION") is not None  # Windows Terminal
    return True


def print_color(text: str, color: str = "reset") -> None:
    """
    Print colored text to terminal.

    Args:
        text: Text to print
        color: Color name (red, green, yellow, blue, magenta, cyan, reset)
    """
    colors = {
        "reset": "\033[0m",
        "red": "\033[31m",
        "green": "\033[32m",
        "yellow": "\033[33m",
        "blue": "\033[34m",
        "magenta": "\033[35m",
        "cyan": "\033[36m",
        "bold": "\033[1m",
        "dim": "\033[2m",
    }

    if is_color_supported():
        prefix = colors.get(color, "")
        suffix = colors.get("reset", "")
        print(f"{prefix}{text}{suffix}")
    else:
        print(text)
