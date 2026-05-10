#!/usr/bin/env python3
"""
TokenSaver - Built-in command profiles.
轻量级CLI命令输出Token智能压缩引擎 - 内置命令配置

Defines compression profiles for commonly used CLI commands.
Each profile specifies the optimal strategy and line limits.
"""

# Built-in command compression profiles
BUILTIN_COMMANDS = {
    # Git commands
    "git": {
        "strategy": "smart",
        "max_lines": 150,
        "description": "Git version control commands",
    },
    "npm": {
        "strategy": "smart",
        "max_lines": 100,
        "description": "Node.js package manager",
    },
    "yarn": {
        "strategy": "smart",
        "max_lines": 100,
        "description": "Yarn package manager",
    },
    "pnpm": {
        "strategy": "smart",
        "max_lines": 100,
        "description": "pnpm package manager",
    },
    "pip": {
        "strategy": "smart",
        "max_lines": 100,
        "description": "Python package installer",
    },
    "pip3": {
        "strategy": "smart",
        "max_lines": 100,
        "description": "Python 3 package installer",
    },
    "cargo": {
        "strategy": "smart",
        "max_lines": 150,
        "description": "Rust package manager",
    },
    "go": {
        "strategy": "smart",
        "max_lines": 100,
        "description": "Go toolchain",
    },
    "docker": {
        "strategy": "smart",
        "max_lines": 150,
        "description": "Docker container engine",
    },
    "kubectl": {
        "strategy": "smart",
        "max_lines": 150,
        "description": "Kubernetes CLI",
    },
    "make": {
        "strategy": "smart",
        "max_lines": 200,
        "description": "Build automation tool",
    },
    "pytest": {
        "strategy": "smart",
        "max_lines": 200,
        "description": "Python testing framework",
    },
    "jest": {
        "strategy": "smart",
        "max_lines": 200,
        "description": "JavaScript testing framework",
    },
    "gradle": {
        "strategy": "smart",
        "max_lines": 150,
        "description": "Gradle build tool",
    },
    "mvn": {
        "strategy": "smart",
        "max_lines": 150,
        "description": "Maven build tool",
    },
    "cmake": {
        "strategy": "smart",
        "max_lines": 150,
        "description": "CMake build system",
    },
    "brew": {
        "strategy": "smart",
        "max_lines": 100,
        "description": "Homebrew package manager",
    },
    "apt": {
        "strategy": "smart",
        "max_lines": 100,
        "description": "APT package manager",
    },
    "dnf": {
        "strategy": "smart",
        "max_lines": 100,
        "description": "DNF package manager",
    },
    "terraform": {
        "strategy": "smart",
        "max_lines": 150,
        "description": "Terraform IaC tool",
    },
    "ansible": {
        "strategy": "smart",
        "max_lines": 200,
        "description": "Ansible automation",
    },
    "ls": {
        "strategy": "truncate",
        "max_lines": 80,
        "description": "List directory contents",
    },
    "find": {
        "strategy": "truncate",
        "max_lines": 100,
        "description": "Find files",
    },
    "grep": {
        "strategy": "smart",
        "max_lines": 150,
        "description": "Search text patterns",
    },
    "ps": {
        "strategy": "truncate",
        "max_lines": 80,
        "description": "Process status",
    },
    "netstat": {
        "strategy": "truncate",
        "max_lines": 80,
        "description": "Network statistics",
    },
    "curl": {
        "strategy": "smart",
        "max_lines": 100,
        "description": "HTTP client",
    },
    "wget": {
        "strategy": "smart",
        "max_lines": 80,
        "description": "Download tool",
    },
    "python": {
        "strategy": "smart",
        "max_lines": 200,
        "description": "Python interpreter",
    },
    "python3": {
        "strategy": "smart",
        "max_lines": 200,
        "description": "Python 3 interpreter",
    },
    "node": {
        "strategy": "smart",
        "max_lines": 200,
        "description": "Node.js runtime",
    },
    "rustc": {
        "strategy": "smart",
        "max_lines": 150,
        "description": "Rust compiler",
    },
    "gcc": {
        "strategy": "smart",
        "max_lines": 150,
        "description": "GCC compiler",
    },
    "clang": {
        "strategy": "smart",
        "max_lines": 150,
        "description": "Clang compiler",
    },
    "java": {
        "strategy": "smart",
        "max_lines": 150,
        "description": "Java runtime",
    },
    "javac": {
        "strategy": "smart",
        "max_lines": 150,
        "description": "Java compiler",
    },
}
