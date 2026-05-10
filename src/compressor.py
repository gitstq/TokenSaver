#!/usr/bin/env python3
"""
TokenSaver - Core compression engine.
轻量级CLI命令输出Token智能压缩引擎 - 核心压缩引擎

Implements multiple compression strategies:
- smart: Intelligent filtering based on command type and content patterns
- truncate: Simple line count truncation
- aggregate: Group similar lines and show counts
- dedup: Remove duplicate lines while preserving order
"""

import re
import os
from typing import Dict, List, Optional, Tuple


class TokenCompressor:
    """Core token compression engine with multiple strategies."""

    def __init__(
        self,
        strategy: str = "smart",
        max_lines: int = 200,
        config=None
    ):
        """
        Initialize the compressor.

        Args:
            strategy: Compression strategy (smart, truncate, aggregate, dedup)
            max_lines: Maximum output lines after compression
            config: Configuration manager instance
        """
        self.strategy = strategy
        self.max_lines = max_lines
        self.config = config

        # Load filter patterns
        self._noise_patterns = self._build_noise_patterns()
        self._importance_keywords = self._build_importance_keywords()

    def compress(self, text: str, cmd_name: str = "unknown") -> str:
        """
        Compress the given text using the configured strategy.

        Args:
            text: Raw command output text
            cmd_name: Name of the command that generated the output

        Returns:
            Compressed text
        """
        if not text or not text.strip():
            return text

        # Pre-processing: normalize line endings
        text = text.replace('\r\n', '\n').replace('\r', '\n')

        # Route to strategy
        if self.strategy == "smart":
            return self._smart_compress(text, cmd_name)
        elif self.strategy == "truncate":
            return self._truncate_compress(text)
        elif self.strategy == "aggregate":
            return self._aggregate_compress(text)
        elif self.strategy == "dedup":
            return self._dedup_compress(text)
        else:
            return self._smart_compress(text, cmd_name)

    def _smart_compress(self, text: str, cmd_name: str) -> str:
        """
        Smart compression: multi-stage pipeline.
        1. Remove noise lines (empty, whitespace-only, known noise patterns)
        2. Remove ANSI escape codes
        3. Deduplicate consecutive similar lines
        4. Truncate to max_lines
        5. Add summary footer if truncated
        """
        lines = text.split('\n')

        # Stage 1: Remove noise
        filtered = self._filter_noise(lines, cmd_name)

        # Stage 2: Remove ANSI codes
        cleaned = [self._strip_ansi(line) for line in filtered]

        # Stage 3: Deduplicate consecutive similar lines
        deduped = self._dedup_consecutive(cleaned)

        # Stage 4: Apply importance scoring and sort
        scored = self._score_lines(deduped, cmd_name)

        # Stage 5: Truncate with context preservation
        result = self._context_aware_truncate(scored)

        # Stage 6: Add summary if truncated
        if len(result) < len(deduped):
            removed = len(deduped) - len(result)
            result.append(f"\n... [{removed} lines compressed by TokenSaver]")

        return '\n'.join(result)

    def _truncate_compress(self, text: str) -> str:
        """Simple truncation to max_lines."""
        lines = text.split('\n')
        if len(lines) <= self.max_lines:
            return text

        head = self.max_lines // 2
        tail = self.max_lines - head
        removed = len(lines) - self.max_lines

        result = lines[:head]
        result.append(f"\n... [{removed} lines truncated by TokenSaver] ...")
        result.extend(lines[-tail:])
        return '\n'.join(result)

    def _aggregate_compress(self, text: str) -> str:
        """Aggregate similar lines with counts."""
        lines = text.split('\n')
        groups: Dict[str, List[int]] = {}
        order = []

        for i, line in enumerate(lines):
            # Normalize line for grouping
            normalized = self._normalize_for_grouping(line)
            if not normalized:
                continue

            if normalized not in groups:
                groups[normalized] = []
                order.append(normalized)
            groups[normalized].append(i)

        # Build output
        result = []
        for key in order:
            indices = groups[key]
            original = lines[indices[0]]
            if len(indices) > 1:
                result.append(f"{original}  [×{len(indices)}]")
            else:
                result.append(original)

        output = '\n'.join(result)
        if len(result) > self.max_lines:
            output = self._truncate_compress(output)

        return output

    def _dedup_compress(self, text: str) -> str:
        """Remove duplicate lines while preserving order."""
        lines = text.split('\n')
        seen = set()
        result = []

        for line in lines:
            stripped = line.strip()
            if stripped and stripped not in seen:
                seen.add(stripped)
                result.append(line)

        output = '\n'.join(result)
        if len(result) > self.max_lines:
            output = self._truncate_compress(output)

        return output

    def _filter_noise(self, lines: List[str], cmd_name: str) -> List[str]:
        """Filter out noise lines based on patterns."""
        result = []
        for line in lines:
            stripped = line.strip()

            # Skip empty lines (but keep some for readability)
            if not stripped:
                # Keep empty lines only if previous non-empty line exists
                if result and result[-1].strip():
                    result.append(line)
                continue

            # Skip lines matching noise patterns
            is_noise = False
            for pattern in self._noise_patterns:
                if pattern.search(stripped):
                    is_noise = True
                    break

            if not is_noise:
                result.append(line)

        return result

    def _dedup_consecutive(self, lines: List[str]) -> List[str]:
        """Remove consecutive duplicate lines."""
        if not lines:
            return lines

        result = [lines[0]]
        for line in lines[1:]:
            if line.strip() != result[-1].strip():
                result.append(line)
            else:
                # Collapse consecutive duplicates
                if result and result[-1].strip() == line.strip():
                    # Add count if not already counted
                    if not result[-1].endswith("  [×2]"):
                        result[-1] = result[-1] + "  [×2]"
                    else:
                        # Increment count
                        match = re.search(r'\[×(\d+)\]$', result[-1])
                        if match:
                            count = int(match.group(1)) + 1
                            result[-1] = re.sub(r'\[×\d+\]$', f'[×{count}]', result[-1])

        return result

    def _score_lines(self, lines: List[str], cmd_name: str) -> List[Tuple[str, float]]:
        """Score each line by importance."""
        scored = []
        for line in lines:
            score = self._calculate_importance(line, cmd_name)
            scored.append((line, score))
        return scored

    def _calculate_importance(self, line: str, cmd_name: str) -> float:
        """Calculate importance score for a line (0.0 - 1.0)."""
        score = 0.5  # Base score
        stripped = line.strip().lower()

        # Boost for important keywords
        for keyword in self._importance_keywords:
            if keyword in stripped:
                score += 0.15

        # Boost for error/warning indicators
        if any(w in stripped for w in ['error', 'fail', 'warn', 'exception', 'traceback']):
            score += 0.3

        # Boost for lines with actual content (not just separators)
        if stripped and not re.match(r'^[\s\-=_*#|]+$', stripped):
            score += 0.1

        # Penalize very long lines (likely noise)
        if len(stripped) > 200:
            score -= 0.2

        # Penalize lines that are mostly whitespace or punctuation
        alpha_ratio = sum(1 for c in stripped if c.isalnum()) / max(len(stripped), 1)
        if alpha_ratio < 0.3:
            score -= 0.2

        return max(0.0, min(1.0, score))

    def _context_aware_truncate(self, scored: List[Tuple[str, float]]) -> List[str]:
        """Truncate while preserving important lines (head, tail, and high-score)."""
        if len(scored) <= self.max_lines:
            return [line for line, _ in scored]

        # Always keep first and last few lines
        head_count = min(20, self.max_lines // 3)
        tail_count = min(20, self.max_lines // 3)
        middle_budget = self.max_lines - head_count - tail_count

        # Select highest-scoring middle lines
        middle = scored[head_count:-tail_count] if tail_count > 0 else scored[head_count:]
        middle.sort(key=lambda x: x[1], reverse=True)
        selected_middle = [line for line, _ in middle[:middle_budget]]
        selected_middle.sort(key=lambda x: scored.index((x, next(s for l, s in scored if l == x))))

        result = [line for line, _ in scored[:head_count]]
        result.extend(selected_middle)
        if tail_count > 0:
            result.extend([line for line, _ in scored[-tail_count:]])

        return result

    def _strip_ansi(self, text: str) -> str:
        """Remove ANSI escape sequences."""
        ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
        return ansi_escape.sub('', text)

    def _normalize_for_grouping(self, line: str) -> str:
        """Normalize a line for grouping/aggregation."""
        # Remove numbers, paths, and variable parts
        normalized = line.strip()
        normalized = re.sub(r'\d+', '#', normalized)
        normalized = re.sub(r'[a-f0-9]{7,}', '<hash>', normalized)
        normalized = re.sub(r'/[\w/_.-]+', '<path>', normalized)
        normalized = re.sub(r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b', '<ip>', normalized)
        normalized = re.sub(r'\b[\w.+-]+@[\w-]+\.[\w.]+\b', '<email>', normalized)
        return normalized

    def _build_noise_patterns(self) -> List:
        """Build regex patterns for noise detection."""
        patterns = [
            # Progress indicators
            re.compile(r'^\s*[\d%]+\s*$', re.IGNORECASE),
            re.compile(r'^\s*[=─\-]{20,}\s*$'),
            re.compile(r'^\s*\.{3,}\s*$'),
            # Common noise prefixes
            re.compile(r'^\s*(INFO|DEBUG|TRACE)\s*:', re.IGNORECASE),
            re.compile(r'^\s*Compiling\s+\S+\s*$'),
            re.compile(r'^\s*Downloading\s+'),
            re.compile(r'^\s*Resolving\s+'),
            # Whitespace-only
            re.compile(r'^\s+$'),
        ]
        return patterns

    def _build_importance_keywords(self) -> List[str]:
        """Build list of importance-boosting keywords."""
        return [
            'error', 'warning', 'fail', 'success', 'pass',
            'changed', 'modified', 'added', 'removed', 'deleted',
            'fix', 'bug', 'issue', 'todo', 'hack',
            'critical', 'important', 'note', 'attention',
            'vulnerability', 'security', 'deprecated',
            'breaking', 'migration', 'upgrade',
            'uncommitted', 'ahead', 'behind', 'diverged',
            'conflict', 'merge', 'rebase',
            'test', 'spec', 'coverage',
            'build', 'deploy', 'release',
        ]
