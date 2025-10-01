# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Python project named `capa-rc-dummy` managed with `uv` (Python package installer and resolver). The project uses Python 3.13+ and includes dependencies for working with Excel files (openpyxl) and data analysis (pandas).

## Development Setup

This project uses `uv` for dependency management. The virtual environment is located at `.venv/`.

**Install dependencies:**
```bash
uv sync
```

**Run the main script:**
```bash
uv run python main.py
```

## Project Structure

Currently a minimal Python project with:
- `main.py` - Entry point with a simple main() function
- `pyproject.toml` - Project configuration and dependencies managed by uv
- No test suite or source directory structure yet

## Dependencies

- `openpyxl>=3.1.5` - Excel file manipulation
- `pandas>=2.3.3` - Data analysis and manipulation
