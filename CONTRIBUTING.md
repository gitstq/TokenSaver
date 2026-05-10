# Contributing to TokenSaver 🎉

Thank you for your interest in contributing to TokenSaver! This document provides guidelines for contributing.

## Development Setup

1. Clone the repository:
```bash
git clone https://github.com/gitstq/TokenSaver.git
cd TokenSaver
```

2. No external dependencies required! TokenSaver uses only Python standard library.

3. Run tests:
```bash
python -m unittest discover tests -v
```

## Code Style

- Follow PEP 8 guidelines
- Use 4 spaces for indentation
- Maximum line length: 100 characters
- Add docstrings to all public functions and classes
- Write tests for new features

## Commit Messages

Follow [Conventional Commits](https://www.conventionalcommits.org/):

- `feat: add new compression strategy`
- `fix: resolve deduplication bug`
- `docs: update README`
- `refactor: improve compressor pipeline`
- `test: add tests for aggregate strategy`
- `chore: update dependencies`

## Pull Request Process

1. Fork the repository
2. Create a feature branch: `git checkout -b feat/your-feature`
3. Make your changes with tests
4. Ensure all tests pass: `python -m unittest discover tests -v`
5. Commit with conventional commit message
6. Push and create a Pull Request

## Reporting Issues

When reporting issues, please include:
- Python version
- Operating system
- Command that caused the issue
- Expected vs actual behavior
- Error output (if any)

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
