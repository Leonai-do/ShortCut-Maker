# Design: TUI Shortcut Maker

**Change ID:** `create-tui-shortcut-maker`
**Date:** 2026-01-14

---

## Architecture Overview

```mermaid
flowchart TB
    subgraph User["User Interaction Layer"]
        CLI["CLI Entry (__main__.py)"]
        TUI["Textual App (app.py)"]
    end
    
    subgraph Core["Core Logic Layer"]
        Parser["Path Parser (parser.py)"]
        Detector["OS/Terminal Detector (detector.py)"]
        Shortcuts["Shortcut Engine (shortcuts.py)"]
    end
    
    subgraph Platform["Platform Abstraction"]
        Linux["Linux: os.symlink()"]
        Windows["Windows: pywin32 .lnk"]
    end
    
    CLI --> TUI
    TUI --> Parser
    TUI --> Detector
    Parser --> Shortcuts
    Detector --> Shortcuts
    Shortcuts --> Linux
    Shortcuts --> Windows
```

---

## Technical Decisions

### TD-001: TUI Framework Selection

**Decision:** Use Textual with Rich for the terminal UI

**Rationale:**
- Modern, Pythonic API with async support
- Built-in widgets: `Input`, `Static`, `Button`, `DataTable`
- CSS-like styling (TCSS) for visual customization
- Mouse support and keyboard navigation
- Cross-platform terminal compatibility

**Alternatives Considered:**
| Option | Pros | Cons |
|:-------|:-----|:-----|
| `curses` | Standard library, lightweight | Complex API, no styling, no Windows support without `windows-curses` |
| `prompt_toolkit` | Good for simple prompts | Not a full TUI framework |
| `urwid` | Mature | Steeper learning curve, less modern |

---

### TD-002: Path Input Format

**Decision:** Support multiple encapsulation formats for resilience

**Supported Formats:**
```
# Double quotes (recommended)
"/path/to/file one", "/path/to/file two"

# Square brackets (JSON-like)
["/path/one", "/path/two"]

# Curly braces (Python set-like)
{"/path/one", "/path/two"}

# No encapsulation (simple paths without spaces)
/path/one, /path/two
```

**Parsing Strategy:**
1. Detect encapsulation type from input
2. Extract individual paths using regex or tokenizer
3. Normalize path separators based on detected OS
4. Validate each path exists

---

### TD-003: Shortcut Type by Platform

**Decision:** Auto-detect platform and create appropriate shortcut type

| Platform | Shortcut Type | Library | Method |
|:---------|:--------------|:--------|:-------|
| Linux | Symbolic link | `os` (stdlib) | `os.symlink(src, dst)` |
| macOS | Symbolic link | `os` (stdlib) | `os.symlink(src, dst)` |
| Windows | `.lnk` file | `pywin32` | COM IShellLink interface |
| WSL | Symbolic link | `os` (stdlib) | Native Linux symlinks |

**Windows `.lnk` Creation Pattern:**
```python
import pythoncom
from win32com.shell import shell, shellcon

shortcut = pythoncom.CoCreateInstance(
    shell.CLSID_ShellLink,
    None,
    pythoncom.CLSCTX_INPROC_SERVER,
    shell.IID_IShellLink
)
shortcut.SetPath(target_path)
shortcut.SetWorkingDirectory(working_dir)
persist = shortcut.QueryInterface(pythoncom.IID_IPersistFile)
persist.Save(shortcut_path, 0)
```

---

### TD-004: Naming Strategy

**Decision:** Interactive naming with batch defaults

**Flow:**
1. User provides paths
2. Tool displays each path with proposed name (basename of source)
3. User can:
   - Accept default name (Enter)
   - Provide custom name
   - Use batch mode: "Apply default names to all" option

**TUI Layout:**
```
┌─────────────────────────────────────────────────────────┐
│ Shortcut Maker                                          │
├─────────────────────────────────────────────────────────┤
│ Creating shortcut for: /home/user/documents/report.pdf  │
│                                                         │
│ Name: [report.pdf_______________________________]       │
│                                                         │
│ [Apply to All] [Skip] [Create]                          │
└─────────────────────────────────────────────────────────┘
```

---

## Constraints & Anti-Patterns

### Hard Constraints

| Constraint | Enforcement |
|:-----------|:------------|
| No sudo/admin required | Use user-space symlinks on Linux; `.lnk` files on Windows (no admin needed) |
| Validate paths before creation | Check `Path.exists()` before any shortcut creation |
| Handle 100+ paths | Use async/generator patterns to avoid memory issues |

### Anti-Patterns (MUST NOT)

| Anti-Pattern | Prevention |
|:-------------|:-----------|
| Overwrite existing shortcuts without warning | Check `Path.exists()` on destination and prompt user |
| Silent failures | All errors must be displayed in TUI with clear messages |
| Mixed path separators | Normalize all paths to OS-appropriate separator before use |
| Require elevated privileges | Avoid operations that need admin/root |

---

## Error Handling Strategy

| Error Type | Response |
|:-----------|:---------|
| Source path doesn't exist | Display error, skip this path, continue with others |
| Destination already exists | Prompt: "Overwrite? [y/N]" or skip |
| Permission denied | Display error with suggestion (check directory permissions) |
| Invalid input format | Show parsing error with example of correct format |

---

## Security Considerations

| Concern | Mitigation |
|:--------|:-----------|
| Path traversal attacks | Resolve paths to absolute, validate within reasonable boundaries |
| Symlink attacks | Only create shortcuts in the current working directory |
| Malicious `.lnk` files | Tool only creates shortcuts, does not parse untrusted `.lnk` files |

---

## Performance Considerations

| Scenario | Strategy |
|:---------|:---------|
| Large batch (100+ paths) | Process paths in chunks, update TUI progress bar |
| Slow network paths | Set timeout for path validation, allow skip |
| Many existing shortcuts | Batch existence checks before prompting |
