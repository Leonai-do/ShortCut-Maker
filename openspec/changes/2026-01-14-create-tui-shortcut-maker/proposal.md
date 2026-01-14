# Proposal: Create TUI Shortcut Maker

**Change ID:** `create-tui-shortcut-maker`
**Date:** 2026-01-14
**Status:** Draft

---

## Why

### Problem Statement

Creating shortcuts (symbolic links on Linux, `.lnk` files on Windows) is a common development workflow task, but the process differs significantly between operating systems and requires manual terminal commands or GUI navigation. Developers frequently need to create multiple shortcuts at once from various source paths, which is tedious and error-prone, especially when dealing with:

- **Path format differences** (`/` vs `\`)
- **Spaces in file paths**
- **Different shortcut mechanisms** per OS
- **Batch operations** without scripting

### Value Proposition

A cross-platform Python TUI tool that:

1. **Unifies the shortcut creation experience** across Windows (CMD, PowerShell, Windows Terminal), Linux (bash, zsh), and WSL
2. **Provides intelligent path parsing** that handles various input formats and path conventions
3. **Offers a modern, user-friendly interface** using Textual/Rich for visual feedback
4. **Automates batch processing** of multiple files/folders in a single operation

---

## What Changes

### Core Deliverables

| Component | Description |
|:----------|:------------|
| **TUI Application** | Python Textual-based terminal UI with input prompts, validation feedback, and success/error reporting |
| **Path Parser** | Intelligent parser supporting multiple formats: `""`, `[]`, `{}` encapsulation; comma separation; OS-agnostic path handling |
| **Shortcut Engine** | Cross-platform shortcut creation: `os.symlink()` for Linux/macOS, `pywin32` for Windows `.lnk` files |
| **OS/Terminal Detection** | Auto-detect environment and select appropriate shortcut mechanism |
| **Naming System** | Prompt for custom shortcut names with option for default naming |

### Technical Stack

| Layer | Technology | Rationale |
|:------|:-----------|:----------|
| **TUI Framework** | [Textual](https://github.com/Textualize/textual) + [Rich](https://github.com/Textualize/rich) | Modern, beautiful TUI with mouse support, Input widgets, and styling |
| **Windows Shortcuts** | `pywin32` | Industry-standard for Windows COM automation and `.lnk` creation |
| **Linux/macOS Shortcuts** | `os.symlink()` | Standard library, no dependencies |
| **Path Handling** | `pathlib.Path` | Cross-platform path manipulation |

### File Structure (Planned)

```
shortcut-maker/
├── src/
│   └── shortcut_maker/
│       ├── __init__.py
│       ├── __main__.py          # Entry point
│       ├── app.py               # Textual App class
│       ├── parser.py            # Path parsing logic
│       ├── shortcuts.py         # Cross-platform shortcut creation
│       ├── detector.py          # OS/Terminal detection
│       └── widgets/             # Custom TUI widgets
│           ├── __init__.py
│           ├── path_input.py
│           └── status_panel.py
├── tests/
│   ├── test_parser.py
│   ├── test_shortcuts.py
│   └── test_detector.py
├── pyproject.toml
└── README.md
```

---

## Impact Analysis

### User Experience

- **Before:** Manual `ln -s` / `mklink` commands, error-prone path escaping
- **After:** Launch tool → paste paths → confirm names → shortcuts created

### Dependencies

| Dependency | Condition | Purpose |
|:-----------|:----------|:--------|
| `textual` | Required | TUI framework |
| `rich` | Required | Rich text formatting (bundled with Textual) |
| `pywin32` | Windows only | `.lnk` file creation |

### Risks & Mitigations

| Risk | Mitigation |
|:-----|:-----------|
| Windows UAC blocking symlinks | Use `.lnk` files instead of symlinks on Windows |
| Overwriting existing shortcuts | Prompt user with warning before overwrite |
| Invalid paths | Validate paths before shortcut creation with clear error messages |
| Spaces in paths | Encapsulation syntax (`""`, `[]`, `{}`) handles spaces |

---

## Test Strategy

### Automated Tests

| Test Suite | Scope | Method |
|:-----------|:------|:-------|
| `test_parser.py` | Path parsing logic | Unit tests with pytest |
| `test_shortcuts.py` | Shortcut creation | Integration tests (mocked on CI, real on local) |
| `test_detector.py` | OS/Terminal detection | Unit tests with mocked platform values |

### Manual Verification

| Environment | Tests |
|:------------|:------|
| **Windows 10/11** | PowerShell, CMD, Windows Terminal |
| **Ubuntu 22.04+** | bash, zsh |
| **WSL2** | bash, zsh in Windows Terminal |

### Definition of Done

- [ ] Tool launches successfully on Windows 10+, Ubuntu 22.04+, and WSL2
- [ ] Handles 100+ paths in batch without errors
- [ ] Correctly creates `.lnk` files on Windows and symlinks on Linux
- [ ] Provides clear error messages for invalid paths
- [ ] Prompts before overwriting existing shortcuts
- [ ] Does not require sudo/admin for typical operations

---

## Related Artifacts

- [design.md](./design.md) - Architecture and technical decisions
- [tasks.md](./tasks.md) - Implementation checklist
- [specs/path-parsing/spec.md](./specs/path-parsing/spec.md) - Path parsing requirements
- [specs/shortcut-creation/spec.md](./specs/shortcut-creation/spec.md) - Shortcut creation requirements
- [specs/tui-interface/spec.md](./specs/tui-interface/spec.md) - TUI interface requirements
