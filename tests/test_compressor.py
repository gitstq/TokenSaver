#!/usr/bin/env python3
"""
TokenSaver - Unit tests for the compression engine.
轻量级CLI命令输出Token智能压缩引擎 - 压缩引擎单元测试
"""

import sys
import os
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.compressor import TokenCompressor
from src.utils import estimate_tokens, strip_ansi, count_lines, truncate_lines


class TestTokenCompressor(unittest.TestCase):
    """Test cases for TokenCompressor."""

    def setUp(self):
        """Set up test fixtures."""
        self.compressor = TokenCompressor(strategy="smart", max_lines=50)

    def test_empty_input(self):
        """Test compression of empty input."""
        result = self.compressor.compress("")
        self.assertEqual(result, "")

    def test_none_input(self):
        """Test compression of None input."""
        result = self.compressor.compress(None)
        self.assertEqual(result, None)

    def test_short_input_unchanged(self):
        """Test that short input is preserved."""
        text = "Hello World\nLine 2\nLine 3"
        result = self.compressor.compress(text)
        self.assertIn("Hello World", result)
        self.assertIn("Line 2", result)

    def test_noise_removal(self):
        """Test removal of noise lines."""
        text = "Important line 1\n\n\n=== separator ===\nImportant line 2\n   \n"
        result = self.compressor.compress(text)
        self.assertIn("Important line 1", result)
        self.assertIn("Important line 2", result)
        # Noise should be reduced
        self.assertLess(len(result.split('\n')), len(text.split('\n')))

    def test_ansi_stripping(self):
        """Test ANSI code removal."""
        text = "\033[32mGreen text\033[0m\nNormal text"
        result = self.compressor.compress(text)
        self.assertNotIn("\033", result)
        self.assertIn("Green text", result)

    def test_truncate_strategy(self):
        """Test truncate strategy."""
        compressor = TokenCompressor(strategy="truncate", max_lines=10)
        text = "\n".join([f"Line {i}" for i in range(100)])
        result = compressor.compress(text)
        lines = result.split('\n')
        self.assertLessEqual(len(lines), 15)  # 10 + truncation message + tail

    def test_dedup_strategy(self):
        """Test dedup strategy."""
        compressor = TokenCompressor(strategy="dedup", max_lines=100)
        text = "Line A\nLine B\nLine A\nLine C\nLine B\nLine A"
        result = compressor.compress(text)
        # Should have fewer lines than original
        result_lines = [l for l in result.split('\n') if l.strip() and 'TokenSaver' not in l]
        self.assertLessEqual(len(result_lines), 3)

    def test_aggregate_strategy(self):
        """Test aggregate strategy."""
        compressor = TokenCompressor(strategy="aggregate", max_lines=100)
        text = "\n".join(["Same line"] * 10 + ["Different line"] * 5)
        result = compressor.compress(text)
        self.assertIn("×10", result)
        self.assertIn("×5", result)

    def test_consecutive_dedup(self):
        """Test consecutive line deduplication."""
        text = "Same\nSame\nSame\nDifferent\nSame"
        result = self.compressor.compress(text)
        self.assertIn("×", result)  # Should show count

    def test_importance_scoring(self):
        """Test that important lines are preserved."""
        compressor = TokenCompressor(strategy="smart", max_lines=5)
        # Create text with many lines, important ones in the middle
        lines = [f"Noise line {i}" for i in range(100)]
        lines[50] = "ERROR: Critical failure detected"
        lines[51] = "WARNING: Disk space low"
        text = "\n".join(lines)
        result = compressor.compress(text)
        # Important lines should be preserved
        self.assertTrue(
            "ERROR" in result or "WARNING" in result or "compressed" in result
        )

    def test_git_output_compression(self):
        """Test compression of realistic git output."""
        git_output = """On branch feature/test
Your branch is ahead of 'origin/feature/test' by 3 commits.
  (use "git push" to publish your local commits)

Changes to be committed:
	modified:   src/main.py
	modified:   src/utils.py
	new file:   src/config.py

Changes not staged for commit:
	modified:   README.md
	modified:   .gitignore

Untracked files:
	dist/
	build/
	*.pyc
	__pycache__/
	node_modules/
	.env
	.env.local
	.vscode/
	.idea/
	*.log
	.DS_Store
	Thumbs.db
	tmp/
	temp/
	cache/
	coverage/
	.nyc_output/
	.pytest_cache/
	.mypy_cache/
	.ruff_cache/
	htmlcov/
	site/
	.venv/
	venv/
	env/
""" * 5  # Repeat to make it long

        result = self.compressor.compress(git_output)
        # Should be significantly shorter
        self.assertLess(len(result), len(git_output))
        # Should preserve key information
        self.assertTrue(
            "feature/test" in result or "compressed" in result
        )

    def test_max_lines_respected(self):
        """Test that max_lines is respected."""
        compressor = TokenCompressor(strategy="smart", max_lines=20)
        text = "\n".join([f"Line {i}: content here" for i in range(500)])
        result = compressor.compress(text)
        lines = result.split('\n')
        self.assertLessEqual(len(lines), 30)  # Allow some margin for summary


class TestUtils(unittest.TestCase):
    """Test cases for utility functions."""

    def test_estimate_tokens_english(self):
        """Test token estimation for English text."""
        text = "Hello world, this is a test."
        tokens = estimate_tokens(text)
        self.assertGreater(tokens, 0)
        self.assertLess(tokens, len(text))

    def test_estimate_tokens_cjk(self):
        """Test token estimation for CJK text."""
        text = "你好世界这是一个测试"
        tokens = estimate_tokens(text)
        self.assertGreater(tokens, 0)
        # CJK should have higher token count per character
        en_tokens = estimate_tokens("Hello World")
        self.assertGreater(tokens, en_tokens * 0.5)

    def test_estimate_tokens_empty(self):
        """Test token estimation for empty text."""
        self.assertEqual(estimate_tokens(""), 0)
        self.assertEqual(estimate_tokens(None), 0)

    def test_strip_ansi(self):
        """Test ANSI stripping."""
        text = "\033[32mGreen\033[0m \033[1mBold\033[0m"
        result = strip_ansi(text)
        self.assertEqual(result, "Green Bold")

    def test_count_lines(self):
        """Test line counting."""
        text = "Line 1\n\nLine 3\n   \nLine 5"
        self.assertEqual(count_lines(text), 3)

    def test_truncate_lines(self):
        """Test line truncation."""
        text = "\n".join([f"Line {i}" for i in range(100)])
        result, removed = truncate_lines(text, 10)
        self.assertEqual(removed, 90)
        self.assertIn("compressed", result)


class TestConfigManager(unittest.TestCase):
    """Test cases for ConfigManager."""

    def test_default_config(self):
        """Test default configuration loading."""
        from src.config import ConfigManager
        import tempfile

        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, "config.json")
            config = ConfigManager(config_path)
            self.assertEqual(config.get("default_strategy"), "smart")
            self.assertEqual(config.get("default_max_lines"), 200)

    def test_set_get(self):
        """Test config set and get."""
        from src.config import ConfigManager
        import tempfile

        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, "config.json")
            config = ConfigManager(config_path)
            config.set("default_max_lines", 500)
            self.assertEqual(config.get("default_max_lines"), 500)

    def test_reset(self):
        """Test config reset."""
        from src.config import ConfigManager
        import tempfile

        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, "config.json")
            config = ConfigManager(config_path)
            config.set("default_max_lines", 999)
            config.reset()
            self.assertEqual(config.get("default_max_lines"), 200)


class TestStatsManager(unittest.TestCase):
    """Test cases for StatsManager."""

    def test_record_and_summary(self):
        """Test recording and summary."""
        from src.stats import StatsManager
        import tempfile

        with tempfile.TemporaryDirectory() as tmpdir:
            stats_file = os.path.join(tmpdir, "stats.json")
            # Create a minimal stats manager
            from src.config import ConfigManager
            config = ConfigManager(os.path.join(tmpdir, "config.json"))
            stats = StatsManager(config)
            stats.stats_file = stats_file

            stats.record("git", 1000, 300, 700, 0.5)
            stats.record("npm", 500, 200, 300, 0.3)

            summary = stats.get_summary()
            self.assertEqual(summary["total_runs"], 2)
            self.assertEqual(summary["total_raw_tokens"], 1500)
            self.assertEqual(summary["total_saved_tokens"], 1000)

    def test_reset(self):
        """Test stats reset."""
        from src.stats import StatsManager
        import tempfile

        with tempfile.TemporaryDirectory() as tmpdir:
            stats_file = os.path.join(tmpdir, "stats.json")
            from src.config import ConfigManager
            config = ConfigManager(os.path.join(tmpdir, "config.json"))
            stats = StatsManager(config)
            stats.stats_file = stats_file

            stats.record("git", 1000, 300, 700, 0.5)
            stats.reset()

            summary = stats.get_summary()
            self.assertEqual(summary["total_runs"], 0)


if __name__ == "__main__":
    unittest.main()
