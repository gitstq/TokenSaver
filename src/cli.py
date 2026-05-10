#!/usr/bin/env python3
"""
TokenSaver CLI - Command-line interface for the token compression engine.
轻量级CLI命令输出Token智能压缩引擎 - 命令行接口

Usage:
    tokensaver run <command> [args...]    Run a command with output compression
    tokensaver pipe                       Compress piped stdin
    tokensaver stats                      Show compression statistics
    tokensaver config                     Manage configuration
    tokensaver hook [install|uninstall]   Manage shell hook
    tokensaver list                       List supported commands
    tokensaver version                    Show version info
"""

import sys
import os
import argparse
import json
import subprocess
import time
import tempfile
from pathlib import Path

# Ensure src package is importable
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.compressor import TokenCompressor
from src.config import ConfigManager
from src.stats import StatsManager
from src.hook import HookManager
from src.commands import BUILTIN_COMMANDS


def create_parser() -> argparse.ArgumentParser:
    """Create the argument parser for TokenSaver CLI."""
    parser = argparse.ArgumentParser(
        prog="tokensaver",
        description="TokenSaver - Lightweight CLI Command Output Token Intelligent Compression Engine\n"
                    "轻量级CLI命令输出Token智能压缩引擎",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  tokensaver run git status          Run 'git status' with compression
  tokensaver run npm test            Run 'npm test' with compression
  tokensaver run docker ps -a        Run 'docker ps -a' with compression
  git log --oneline | tokensaver pipe  Compress piped output
  tokensaver stats                  Show compression statistics
  tokensaver hook install           Install shell hook for auto-compression
  tokensaver list                   List all supported commands
        """
    )
    parser.add_argument("-v", "--version", action="version", version=f"TokenSaver v{__import__('src').__version__}")
    subparsers = parser.add_subparsers(dest="action", help="Available actions")

    # run command
    run_parser = subparsers.add_parser("run", help="Run a command with output compression")
    run_parser.add_argument("cmd", nargs="+", help="Command to run (e.g., 'git status')")
    run_parser.add_argument("-s", "--strategy", choices=["smart", "truncate", "aggregate", "dedup"],
                            default=None, help="Compression strategy (default: auto-detect)")
    run_parser.add_argument("-m", "--max-lines", type=int, default=None,
                            help="Maximum output lines (default: from config)")
    run_parser.add_argument("--no-color", action="store_true", help="Strip ANSI color codes")
    run_parser.add_argument("--raw", action="store_true", help="Output raw compressed text without stats")

    # pipe command
    pipe_parser = subparsers.add_parser("pipe", help="Compress piped stdin")
    pipe_parser.add_argument("-s", "--strategy", choices=["smart", "truncate", "aggregate", "dedup"],
                             default=None, help="Compression strategy")
    pipe_parser.add_argument("-m", "--max-lines", type=int, default=None,
                             help="Maximum output lines")
    pipe_parser.add_argument("--raw", action="store_true", help="Output without stats")

    # stats command
    stats_parser = subparsers.add_parser("stats", help="Show compression statistics")
    stats_parser.add_argument("--reset", action="store_true", help="Reset statistics")
    stats_parser.add_argument("--json", action="store_true", help="Output in JSON format")

    # config command
    config_parser = subparsers.add_parser("config", help="Manage configuration")
    config_parser.add_argument("--get", metavar="KEY", help="Get a config value")
    config_parser.add_argument("--set", nargs=2, metavar=("KEY", "VALUE"), help="Set a config value")
    config_parser.add_argument("--show", action="store_true", help="Show all config")
    config_parser.add_argument("--reset", action="store_true", help="Reset to defaults")

    # hook command
    hook_parser = subparsers.add_parser("hook", help="Manage shell hook")
    hook_parser.add_argument("hook_action", choices=["install", "uninstall", "status"],
                             help="Hook action")

    # list command
    subparsers.add_parser("list", help="List all supported commands")

    return parser


def cmd_run(args, config: ConfigManager, stats: StatsManager) -> int:
    """Execute a command with output compression."""
    cmd_str = " ".join(args.cmd)
    cmd_name = args.cmd[0] if args.cmd else "unknown"

    # Find matching command profile
    cmd_profile = BUILTIN_COMMANDS.get(cmd_name)
    strategy = args.strategy or (cmd_profile["strategy"] if cmd_profile else "smart")
    max_lines = args.max_lines or (cmd_profile["max_lines"] if cmd_profile else config.get("default_max_lines", 200))

    try:
        start_time = time.time()
        result = subprocess.run(
            args.cmd,
            capture_output=True,
            text=True,
            timeout=config.get("command_timeout", 300)
        )
        elapsed = time.time() - start_time

        # Combine stdout and stderr
        raw_output = result.stdout
        if result.stderr:
            raw_output += "\n" + result.stderr

        if not raw_output.strip():
            print("[TokenSaver] Command produced no output.")
            return result.returncode

        # Strip ANSI codes if requested
        if args.no_color:
            raw_output = strip_ansi(raw_output)

        # Compress output
        compressor = TokenCompressor(
            strategy=strategy,
            max_lines=max_lines,
            config=config
        )
        compressed = compressor.compress(raw_output, cmd_name=cmd_name)

        # Calculate statistics
        raw_tokens = estimate_tokens(raw_output)
        compressed_tokens = estimate_tokens(compressed)
        saved_tokens = raw_tokens - compressed_tokens
        saved_ratio = (saved_tokens / raw_tokens * 100) if raw_tokens > 0 else 0

        # Record stats
        stats.record(cmd_name, raw_tokens, compressed_tokens, saved_tokens, elapsed)

        # Output
        if args.raw:
            print(compressed)
        else:
            print(compressed)
            print(f"\n{'─' * 50}")
            print(f"📊 TokenSaver | {cmd_str}")
            print(f"   Tokens: {raw_tokens} → {compressed_tokens} (saved {saved_ratio:.1f}%)")
            print(f"   Time: {elapsed:.2f}s | Strategy: {strategy}")

        return result.returncode

    except subprocess.TimeoutExpired:
        print(f"[TokenSaver] Command timed out after {config.get('command_timeout', 300)}s", file=sys.stderr)
        return 124
    except FileNotFoundError:
        print(f"[TokenSaver] Command not found: {cmd_name}", file=sys.stderr)
        return 127
    except Exception as e:
        print(f"[TokenSaver] Error: {e}", file=sys.stderr)
        return 1


def cmd_pipe(args, config: ConfigManager, stats: StatsManager) -> int:
    """Compress piped stdin."""
    if sys.stdin.isatty():
        print("[TokenSaver] No piped input detected. Use: command | tokensaver pipe", file=sys.stderr)
        return 1

    raw_output = sys.stdin.read()
    if not raw_output.strip():
        return 0

    strategy = args.strategy or config.get("default_strategy", "smart")
    max_lines = args.max_lines or config.get("default_max_lines", 200)

    start_time = time.time()
    compressor = TokenCompressor(strategy=strategy, max_lines=max_lines, config=config)
    compressed = compressor.compress(raw_output)

    raw_tokens = estimate_tokens(raw_output)
    compressed_tokens = estimate_tokens(compressed)
    saved_tokens = raw_tokens - compressed_tokens
    saved_ratio = (saved_tokens / raw_tokens * 100) if raw_tokens > 0 else 0
    elapsed = time.time() - start_time

    stats.record("pipe", raw_tokens, compressed_tokens, saved_tokens, elapsed)

    if args.raw:
        print(compressed)
    else:
        print(compressed)
        print(f"\n{'─' * 50}")
        print(f"📊 TokenSaver Pipe | Tokens: {raw_tokens} → {compressed_tokens} (saved {saved_ratio:.1f}%)")

    return 0


def cmd_stats(args, config: ConfigManager, stats: StatsManager) -> int:
    """Show compression statistics."""
    if args.reset:
        stats.reset()
        print("✅ Statistics reset.")
        return 0

    data = stats.get_summary()

    if args.json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return 0

    print(f"\n{'═' * 55}")
    print(f"  📊 TokenSaver Compression Statistics")
    print(f"{'═' * 55}")

    if data["total_runs"] == 0:
        print("\n  No compression runs recorded yet.")
        print("  Run 'tokensaver run <command>' to start saving tokens!")
        return 0

    print(f"\n  🏃 Total Runs:        {data['total_runs']}")
    print(f"  📝 Total Raw Tokens:  {data['total_raw_tokens']:,}")
    print(f"  ✂️  Total Saved Tokens: {data['total_saved_tokens']:,}")
    print(f"  💰 Savings Rate:       {data['avg_savings_rate']:.1f}%")
    print(f"  ⏱️  Total Time Saved:   {data['total_time']:.1f}s")

    if data["top_commands"]:
        print(f"\n  🏆 Top Commands by Token Savings:")
        for i, cmd in enumerate(data["top_commands"][:5], 1):
            bar = "█" * int(cmd["savings_rate"] / 5) + "░" * (20 - int(cmd["savings_rate"] / 5))
            print(f"    {i}. {cmd['command']:<20} {bar} {cmd['savings_rate']:.1f}%")

    print(f"\n{'═' * 55}\n")
    return 0


def cmd_config(args, config: ConfigManager, stats: StatsManager) -> int:
    """Manage configuration."""
    if args.reset:
        config.reset()
        print("✅ Configuration reset to defaults.")
        return 0

    if args.show:
        print(f"\n{'═' * 45}")
        print("  ⚙️  TokenSaver Configuration")
        print(f"{'═' * 45}")
        for key, value in config.get_all().items():
            print(f"  {key:<30} = {value}")
        print(f"{'═' * 45}\n")
        return 0

    if args.get:
        value = config.get(args.get)
        if value is not None:
            print(value)
        else:
            print(f"Key not found: {args.get}", file=sys.stderr)
            return 1
        return 0

    if args.set:
        key, value = args.set
        config.set(key, value)
        print(f"✅ Set {key} = {value}")
        return 0

    # No sub-action, show config
    return cmd_config(type("Args", (), {"show": True, "get": None, "set": None, "reset": False}),
                      config, stats)


def cmd_hook(args, config: ConfigManager, stats: StatsManager) -> int:
    """Manage shell hook."""
    manager = HookManager(config)

    if args.hook_action == "install":
        success = manager.install()
        if success:
            print("✅ Shell hook installed successfully!")
            print("   Restart your terminal or run: source ~/.bashrc (or ~/.zshrc)")
        else:
            print("❌ Failed to install hook.", file=sys.stderr)
            return 1
        return 0

    elif args.hook_action == "uninstall":
        success = manager.uninstall()
        if success:
            print("✅ Shell hook uninstalled.")
        else:
            print("❌ Failed to uninstall hook.", file=sys.stderr)
            return 1
        return 0

    elif args.hook_action == "status":
        status = manager.status()
        print(f"Hook Status: {'✅ Installed' if status else '❌ Not installed'}")
        return 0


def cmd_list(args, config: ConfigManager, stats: StatsManager) -> int:
    """List all supported commands."""
    print(f"\n{'═' * 65}")
    print("  📋 TokenSaver Supported Commands")
    print(f"{'═' * 65}")
    print(f"  {'Command':<20} {'Strategy':<12} {'Max Lines':<12} {'Description'}")
    print(f"  {'─' * 63}")

    for cmd, profile in sorted(BUILTIN_COMMANDS.items()):
        desc = profile.get("description", "")
        if len(desc) > 25:
            desc = desc[:22] + "..."
        print(f"  {cmd:<20} {profile['strategy']:<12} {profile['max_lines']:<12} {desc}")

    print(f"\n  💡 Custom commands can be added via: tokensaver config --set custom_commands <json>")
    print(f"{'═' * 65}\n")
    return 0


def strip_ansi(text: str) -> str:
    """Remove ANSI escape sequences from text."""
    import re
    ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
    return ansi_escape.sub('', text)


def estimate_tokens(text: str) -> int:
    """Estimate token count for text (rough approximation: ~4 chars per token)."""
    if not text:
        return 0
    # Rough estimation: average 4 characters per token for English
    # For CJK text, average 1.5 characters per token
    cjk_count = sum(1 for c in text if '\u4e00' <= c <= '\u9fff' or '\u3040' <= c <= '\u309f' or '\u30a0' <= c <= '\u30ff')
    non_cjk_count = len(text) - cjk_count
    return int(cjk_count / 1.5 + non_cjk_count / 4)


def main():
    """Main entry point for TokenSaver CLI."""
    parser = create_parser()
    args = parser.parse_args()

    if not args.action:
        parser.print_help()
        return 0

    # Initialize managers
    config = ConfigManager()
    stats = StatsManager(config)

    # Dispatch command
    action_map = {
        "run": cmd_run,
        "pipe": cmd_pipe,
        "stats": cmd_stats,
        "config": cmd_config,
        "hook": cmd_hook,
        "list": cmd_list,
    }

    handler = action_map.get(args.action)
    if handler:
        return handler(args, config, stats)
    else:
        parser.print_help()
        return 1


if __name__ == "__main__":
    sys.exit(main())
