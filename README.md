# Shortcut Maker

Cross-platform TUI tool for creating shortcuts (symbolic links on Linux/macOS, `.lnk` files on Windows).

## Features

✨ **Chat-style interface** - Conversational flow guides you through the process  
🎨 **Color-coded UI** - Clear visual feedback with beautiful color palette  
🔄 **Cross-platform** - Works on Windows, Linux, macOS, and WSL  
📦 **Batch processing** - Create multiple shortcuts at once  
🛡️ **Safe defaults** - Prompts before overwriting existing files

## Installation

```bash
# Clone the repository
cd ShortCut-Maker

# Install with UV
uv venv
source .venv/bin/activate  # or `.venv\Scripts\activate` on Windows
uv pip install -e ".[dev]"
```

## Usage

```bash
# Run the tool
python -m shortcut_maker
```

### Input Formats Supported

```bash
# Double quotes (recommended for paths with spaces)
"/home/user/documents/report.pdf", "/home/user/projects/myapp"

# JSON-style brackets
["/path/to/file1", "/path/to/file2"]

# Python set-style braces
{"/path/to/file1", "/path/to/file2"}

# Simple comma-separated (for paths without spaces)
/path/one, /path/two
```

## Color Palette

The TUI uses a carefully selected color scheme:

| Element | Color | Usage |
|:--------|:------|:------|
| **Paths** | Green | File/folder paths |
| **Files** | Cyan | Shortcut names |
| **Success** | Green | Successful operations |
| **Errors** | Red | Error messages |
| **Warnings** | Yellow | Warnings and confirmations |
| **Info** | Blue | Informational messages |
| **User Input** | Cyan | User messages in chat |

## Conversational Flow

The app works like a chat conversation:

1. **App prompts**: "Please enter paths..."
2. **You respond**: Paste your paths
3. **App validates**: Shows which paths are valid
4. **You confirm**: Name each shortcut (or use defaults)
5. **App creates**: Creates shortcuts with feedback

## Platform Support

| Platform | Shortcut Type | No Admin Required |
|:---------|:--------------|:------------------|
| Linux | Symbolic link | ✅ |
| macOS | Symbolic link | ✅ |
| Windows 10+ | `.lnk` file | ✅ |
| WSL2 | Symbolic link | ✅ |

## Development

```bash
# Run tests
pytest tests/ -v

# Check coverage
pytest tests/ --cov=src/shortcut_maker --cov-report=term-missing

# Format code
black src/ tests/
ruff check src/ tests/

# Type check
mypy src/
```

## Project Structure

```
shortcut-maker/
├── src/shortcut_maker/
│   ├── __init__.py
│   ├── __main__.py       # Entry point
│   ├── app.py            # Chat-style TUI
│   ├── detector.py       # OS/terminal detection
│   ├── parser.py         # Path parsing
│   └── shortcuts.py      # Shortcut creation
├── tests/
│   ├── test_detector.py
│   ├── test_parser.py
│   └── test_shortcuts.py
├── pyproject.toml
└── README.md
```

## License

MIT
