#!/usr/bin/env python3
"""
TokenSaver - Main Entry Point
轻量级CLI命令输出Token智能压缩引擎 - 主入口

Usage:
    python -m src.cli [command] [args...]
    # or via pipe:
    some_command | python -m src.cli pipe
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.cli import main

if __name__ == "__main__":
    main()
