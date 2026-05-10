#!/usr/bin/env python3
"""
TokenSaver - Configuration manager.
轻量级CLI命令输出Token智能压缩引擎 - 配置管理器

Manages user preferences and custom command profiles.
Configuration is stored in ~/.tokensaver/config.json
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional


DEFAULT_CONFIG = {
    "default_strategy": "smart",
    "default_max_lines": 200,
    "command_timeout": 300,
    "auto_hook": False,
    "stats_enabled": True,
    "color_output": True,
    "compact_mode": False,
    "preserve_headers": True,
    "preserve_errors": True,
    "custom_commands": {},
    "excluded_commands": [],
}


class ConfigManager:
    """Manages TokenSaver configuration."""

    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize configuration manager.

        Args:
            config_path: Custom config file path (default: ~/.tokensaver/config.json)
        """
        self.config_dir = Path.home() / ".tokensaver"
        self.config_file = Path(config_path) if config_path else self.config_dir / "config.json"
        self._config: Dict[str, Any] = {}
        self._load()

    def _load(self) -> None:
        """Load configuration from file."""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    self._config = json.load(f)
                # Merge with defaults for any missing keys
                for key, value in DEFAULT_CONFIG.items():
                    if key not in self._config:
                        self._config[key] = value
            except (json.JSONDecodeError, IOError):
                self._config = dict(DEFAULT_CONFIG)
        else:
            self._config = dict(DEFAULT_CONFIG)

    def _save(self) -> None:
        """Save configuration to file."""
        self.config_dir.mkdir(parents=True, exist_ok=True)
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self._config, f, indent=2, ensure_ascii=False)
        except IOError as e:
            print(f"[TokenSaver] Warning: Could not save config: {e}")

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get a configuration value.

        Args:
            key: Configuration key
            default: Default value if key not found

        Returns:
            Configuration value
        """
        return self._config.get(key, default)

    def set(self, key: str, value: Any) -> None:
        """
        Set a configuration value.

        Args:
            key: Configuration key
            value: Value to set
        """
        self._config[key] = value
        self._save()

    def get_all(self) -> Dict[str, Any]:
        """Get all configuration values."""
        return dict(self._config)

    def reset(self) -> None:
        """Reset configuration to defaults."""
        self._config = dict(DEFAULT_CONFIG)
        self._save()

    def add_custom_command(self, name: str, strategy: str, max_lines: int,
                           description: str = "") -> None:
        """
        Add a custom command profile.

        Args:
            name: Command name
            strategy: Compression strategy
            max_lines: Maximum output lines
            description: Command description
        """
        custom = self._config.get("custom_commands", {})
        custom[name] = {
            "strategy": strategy,
            "max_lines": max_lines,
            "description": description,
        }
        self._config["custom_commands"] = custom
        self._save()

    def remove_custom_command(self, name: str) -> bool:
        """
        Remove a custom command profile.

        Args:
            name: Command name to remove

        Returns:
            True if removed, False if not found
        """
        custom = self._config.get("custom_commands", {})
        if name in custom:
            del custom[name]
            self._config["custom_commands"] = custom
            self._save()
            return True
        return False
