#!/usr/bin/env python3
"""
TokenSaver - Statistics manager.
轻量级CLI命令输出Token智能压缩引擎 - 统计管理器

Tracks compression statistics over time.
Statistics are stored in ~/.tokensaver/stats.json
"""

import json
import os
import time
from pathlib import Path
from typing import Any, Dict, List, Optional
from collections import defaultdict


class StatsManager:
    """Manages TokenSaver compression statistics."""

    def __init__(self, config=None):
        """Initialize statistics manager."""
        self.config = config
        self.stats_dir = Path.home() / ".tokensaver"
        self.stats_file = self.stats_dir / "stats.json"
        self._stats: Dict[str, Any] = {}
        self._load()

    def _load(self) -> None:
        """Load statistics from file."""
        if self.stats_file.exists():
            try:
                with open(self.stats_file, 'r', encoding='utf-8') as f:
                    self._stats = json.load(f)
            except (json.JSONDecodeError, IOError):
                self._init_stats()
        else:
            self._init_stats()

    def _init_stats(self) -> None:
        """Initialize empty statistics."""
        self._stats = {
            "total_runs": 0,
            "total_raw_tokens": 0,
            "total_compressed_tokens": 0,
            "total_saved_tokens": 0,
            "total_time": 0.0,
            "commands": {},
            "history": [],
        }

    def _save(self) -> None:
        """Save statistics to file."""
        if self.config and not self.config.get("stats_enabled", True):
            return

        self.stats_dir.mkdir(parents=True, exist_ok=True)
        try:
            with open(self.stats_file, 'w', encoding='utf-8') as f:
                json.dump(self._stats, f, indent=2, ensure_ascii=False)
        except IOError:
            pass

    def record(self, command: str, raw_tokens: int, compressed_tokens: int,
               saved_tokens: int, elapsed: float) -> None:
        """
        Record a compression run.

        Args:
            command: Command name
            raw_tokens: Original token count
            compressed_tokens: Compressed token count
            saved_tokens: Tokens saved
            elapsed: Time elapsed in seconds
        """
        self._stats["total_runs"] += 1
        self._stats["total_raw_tokens"] += raw_tokens
        self._stats["total_compressed_tokens"] += compressed_tokens
        self._stats["total_saved_tokens"] += saved_tokens
        self._stats["total_time"] += elapsed

        # Per-command stats
        if command not in self._stats["commands"]:
            self._stats["commands"][command] = {
                "runs": 0,
                "raw_tokens": 0,
                "compressed_tokens": 0,
                "saved_tokens": 0,
                "total_time": 0.0,
            }

        cmd_stats = self._stats["commands"][command]
        cmd_stats["runs"] += 1
        cmd_stats["raw_tokens"] += raw_tokens
        cmd_stats["compressed_tokens"] += compressed_tokens
        cmd_stats["saved_tokens"] += saved_tokens
        cmd_stats["total_time"] += elapsed

        # History (keep last 100 entries)
        self._stats["history"].append({
            "command": command,
            "raw_tokens": raw_tokens,
            "compressed_tokens": compressed_tokens,
            "saved_tokens": saved_tokens,
            "elapsed": round(elapsed, 2),
            "timestamp": time.time(),
        })
        if len(self._stats["history"]) > 100:
            self._stats["history"] = self._stats["history"][-100:]

        self._save()

    def get_summary(self) -> Dict[str, Any]:
        """
        Get statistics summary.

        Returns:
            Dictionary with summary statistics
        """
        total_runs = self._stats["total_runs"]
        total_raw = self._stats["total_raw_tokens"]
        total_saved = self._stats["total_saved_tokens"]
        avg_savings = (total_saved / total_raw * 100) if total_raw > 0 else 0.0

        # Top commands by savings
        top_commands = []
        for cmd, data in self._stats["commands"].items():
            cmd_total_raw = data["raw_tokens"]
            cmd_saved = data["saved_tokens"]
            cmd_savings_rate = (cmd_saved / cmd_total_raw * 100) if cmd_total_raw > 0 else 0.0
            top_commands.append({
                "command": cmd,
                "runs": data["runs"],
                "raw_tokens": cmd_total_raw,
                "saved_tokens": cmd_saved,
                "savings_rate": cmd_savings_rate,
            })

        top_commands.sort(key=lambda x: x["saved_tokens"], reverse=True)

        return {
            "total_runs": total_runs,
            "total_raw_tokens": total_raw,
            "total_compressed_tokens": self._stats["total_compressed_tokens"],
            "total_saved_tokens": total_saved,
            "avg_savings_rate": round(avg_savings, 1),
            "total_time": round(self._stats["total_time"], 1),
            "top_commands": top_commands,
            "command_count": len(self._stats["commands"]),
        }

    def reset(self) -> None:
        """Reset all statistics."""
        self._init_stats()
        self._save()
