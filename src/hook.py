#!/usr/bin/env python3
"""
TokenSaver - Shell hook manager.
轻量级CLI命令输出Token智能压缩引擎 - Shell钩子管理器

Manages automatic shell hook installation for transparent command interception.
Supports Bash and Zsh shells.
"""

import os
import sys
from pathlib import Path
from typing import Optional


class HookManager:
    """Manages shell hook installation and removal."""

    # Commands that benefit most from compression
    DEFAULT_HOOK_COMMANDS = [
        "git", "npm", "yarn", "pnpm", "pip", "cargo",
        "docker", "kubectl", "make", "pytest", "jest",
        "go", "gradle", "mvn", "cmake",
    ]

    def __init__(self, config=None):
        """Initialize hook manager."""
        self.config = config
        self._detect_shell()

    def _detect_shell(self) -> None:
        """Detect the current shell."""
        self.shell = os.environ.get("SHELL", "/bin/bash")
        self.shell_name = Path(self.shell).stem  # bash, zsh, fish, etc.

    def _get_rc_file(self) -> Optional[Path]:
        """Get the appropriate RC file for the current shell."""
        home = Path.home()
        if self.shell_name == "bash":
            # Check for .bashrc, then .bash_profile
            if (home / ".bashrc").exists():
                return home / ".bashrc"
            return home / ".bash_profile"
        elif self.shell_name == "zsh":
            return home / ".zshrc"
        elif self.shell_name == "fish":
            return home / ".config" / "fish" / "config.fish"
        return None

    def _get_hook_script(self) -> str:
        """Generate the hook script content."""
        commands = " ".join(self.DEFAULT_HOOK_COMMANDS)

        if self.shell_name == "fish":
            return f"""
# TokenSaver - Auto-compression hook
# Installed by TokenSaver v1.0.0
function tokensaver_hook --on-event fish_preexec
    set -l cmd (string split ' ' $argv[1])[1]
    set -l ts_commands {commands}
    if contains $cmd $ts_commands
        # Let the command run normally, then compress output
    end
end
"""
        else:
            return f"""
# TokenSaver - Auto-compression hook
# Installed by TokenSaver v1.0.0
# Compresses CLI output to save tokens for AI coding tools
_tokensaver_hook() {{
    local cmd="$1"
    shift
    local ts_commands="{commands}"

    # Check if command should be intercepted
    for ts_cmd in $ts_commands; do
        if [ "$cmd" = "$ts_cmd" ]; then
            # Find tokensaver in PATH
            local ts_bin=$(command -v tokensaver 2>/dev/null || command -v python3 2>/dev/null)
            if [ -n "$ts_bin" ]; then
                if command -v tokensaver &>/dev/null; then
                    tokensaver run "$cmd" "$@"
                    return $?
                elif [ -n "$TOKENSAVER_PATH" ]; then
                    python3 "$TOKENSAVER_PATH" run "$cmd" "$@"
                    return $?
                fi
            fi
            break
        fi
    done

    # Fallback to original command
    command "$cmd" "$@"
}}

# Only hook if not already in a tokensaver context
if [ -z "$TOKENSAVER_SKIP_HOOK" ]; then
    # Override specific commands
    for _ts_cmd in {commands}; do
        eval "$_ts_cmd() {{ _tokensaver_hook $_ts_cmd \"\\$@\"; }}"
    done
fi
"""

    def _get_marker(self) -> str:
        """Get the marker string used to identify TokenSaver hook in RC files."""
        return "# TokenSaver - Auto-compression hook"

    def install(self) -> bool:
        """
        Install the shell hook.

        Returns:
            True if installation succeeded
        """
        rc_file = self._get_rc_file()
        if not rc_file:
            print(f"[TokenSaver] Unsupported shell: {self.shell_name}", file=sys.stderr)
            print(f"[TokenSaver] Supported shells: bash, zsh, fish", file=sys.stderr)
            return False

        # Check if already installed
        if self.is_installed(rc_file):
            print(f"[TokenSaver] Hook already installed in {rc_file}")
            return True

        # Read existing content
        content = ""
        if rc_file.exists():
            content = rc_file.read_text(encoding='utf-8')

        # Append hook
        hook_script = self._get_hook_script()
        new_content = content.rstrip() + "\n" + hook_script + "\n"

        try:
            rc_file.parent.mkdir(parents=True, exist_ok=True)
            rc_file.write_text(new_content, encoding='utf-8')
            return True
        except IOError as e:
            print(f"[TokenSaver] Failed to write to {rc_file}: {e}", file=sys.stderr)
            return False

    def uninstall(self) -> bool:
        """
        Uninstall the shell hook.

        Returns:
            True if uninstallation succeeded
        """
        rc_file = self._get_rc_file()
        if not rc_file:
            return False

        if not rc_file.exists():
            print("[TokenSaver] RC file not found.")
            return True

        try:
            content = rc_file.read_text(encoding='utf-8')
            marker = self._get_marker()

            if marker not in content:
                print("[TokenSaver] Hook not found in RC file.")
                return True

            # Remove hook block
            lines = content.split('\n')
            new_lines = []
            in_hook = False
            skip_empty = False

            for line in lines:
                if marker in line:
                    in_hook = True
                    skip_empty = True
                    continue

                if in_hook:
                    # End of hook block (next non-comment, non-empty line that isn't part of hook)
                    if line.strip() and not line.strip().startswith('#') and \
                       'tokensaver' not in line.lower() and \
                       '_tokensaver' not in line and \
                       'ts_cmd' not in line and \
                       'TOKENSAVER' not in line:
                        in_hook = False
                        skip_empty = False
                    else:
                        continue

                if skip_empty and not line.strip():
                    continue
                skip_empty = False

                new_lines.append(line)

            rc_file.write_text('\n'.join(new_lines), encoding='utf-8')
            return True
        except IOError as e:
            print(f"[TokenSaver] Failed to write to {rc_file}: {e}", file=sys.stderr)
            return False

    def is_installed(self, rc_file: Path = None) -> bool:
        """
        Check if hook is installed.

        Args:
            rc_file: RC file to check (default: auto-detect)

        Returns:
            True if hook is installed
        """
        rc_file = rc_file or self._get_rc_file()
        if not rc_file or not rc_file.exists():
            return False

        try:
            content = rc_file.read_text(encoding='utf-8')
            return self._get_marker() in content
        except IOError:
            return False

    def status(self) -> bool:
        """
        Get hook installation status.

        Returns:
            True if installed
        """
        return self.is_installed()
