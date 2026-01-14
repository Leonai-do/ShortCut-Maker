# Project Context: Shortcut Maker

## Purpose

A cross-platform Python TUI tool for creating shortcuts (symbolic links on Linux/macOS, `.lnk` files on Windows) to files and folders. The tool provides an interactive terminal interface where users can paste multiple paths and create shortcuts in their current working directory.

## Tech Stack

- **Language:** Python 3.10+
- **TUI Framework:** Textual + Rich
- **Windows Shortcuts:** pywin32 (COM IShellLink)
- **Linux/macOS Shortcuts:** os.symlink (stdlib)
- **Path Handling:** pathlib.Path
- **Testing:** pytest
- **Formatting:** black, ruff

## Project Conventions

### Code Style

- Black formatter with 88 character line length
- Ruff linter with standard rules
- Type hints on all public functions
- Docstrings in Google style

### Architecture Patterns

- **Layered Architecture:**
  - `app.py` - Textual App (UI layer)
  - `parser.py` - Path parsing logic (core)
  - `shortcuts.py` - Shortcut creation (core)
  - `detector.py` - OS/Terminal detection (core)
- **Dataclasses for DTOs** (ParsedPath, ShortcutResult, etc.)
- **Enums for status codes** (ShortcutStatus)

### Testing Strategy

- Unit tests for all core modules (parser, shortcuts, detector)
- Mocked filesystem for CI
- Real filesystem tests for local development
- Coverage target: 80%+

### Git Workflow

- Never work on `main` directly
- Feature branches: `feature/<name>`
- `guardian-state` as backup of `main`
- Commit convention: `type(scope): message`

## Domain Context

**Shortcut Types by Platform:**

| Platform | Type | Extension |
|:---------|:-----|:----------|
| Linux | Symbolic link | none |
| macOS | Symbolic link | none |
| Windows | Shell Link | `.lnk` |
| WSL | Symbolic link | none |

**Supported Input Formats:**

- Double quotes: `"/path/one", "/path/two"`
- Brackets: `["/path/one", "/path/two"]`
- Braces: `{"/path/one", "/path/two"}`

## Important Constraints

- **No elevated privileges:** Tool must work without sudo/admin
- **No auto-overwrite:** Always prompt before overwriting existing shortcuts
- **Cross-platform:** Must work on Windows 10+, Ubuntu 22.04+, macOS, WSL2
- **Personal use:** Not a distributable package (yet)

## External Dependencies

| Dependency | Condition | Purpose |
|:-----------|:----------|:--------|
| textual | Required | TUI framework |
| rich | Required | Terminal formatting |
| pywin32 | Windows only | .lnk file creation |
