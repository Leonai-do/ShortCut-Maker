# Spec: Path Parsing

**Capability:** `path-parsing`
**Parent Change:** `create-tui-shortcut-maker`
**Date:** 2026-01-14

---

## Overview

This specification defines the path parsing capability that extracts, validates, and normalizes file/folder paths from user input.

---

## ADDED Requirements

### REQ-PP-001: Multi-Format Input Support

The path parser MUST support multiple input encapsulation formats to allow users flexibility in how they provide paths.

**Supported Formats:**

| Format | Example | Description |
|:-------|:--------|:------------|
| Double quotes | `"/path/one", "/path/two"` | Comma-separated, each path in double quotes |
| Square brackets | `["/path/one", "/path/two"]` | JSON-like array syntax |
| Curly braces | `{"/path/one", "/path/two"}` | Python set-like syntax |
| Unquoted simple | `/path/one, /path/two` | Simple paths without spaces |

#### Scenario: Parse double-quoted paths

- **GIVEN** the user provides input: `"/home/user/docs/report.pdf", "/home/user/projects/myapp"`
- **WHEN** the parser processes the input
- **THEN** it returns a list of 2 `Path` objects: `/home/user/docs/report.pdf` and `/home/user/projects/myapp`

#### Scenario: Parse bracket-syntax paths

- **GIVEN** the user provides input: `["/path/with spaces/file.txt", "/another/path"]`
- **WHEN** the parser processes the input
- **THEN** it returns a list of 2 `Path` objects preserving spaces in the first path

#### Scenario: Parse brace-syntax paths

- **GIVEN** the user provides input: `{"/tmp/folder", "/var/log/app.log"}`
- **WHEN** the parser processes the input
- **THEN** it returns a list of 2 `Path` objects

---

### REQ-PP-002: Path with Spaces Handling

The parser MUST correctly handle paths containing spaces when properly encapsulated.

#### Scenario: Spaces in path with double quotes

- **GIVEN** the user provides input: `"/home/user/My Documents/report.pdf"`
- **WHEN** the parser processes the input
- **THEN** it returns a `Path` object with the full path including spaces

#### Scenario: Reject unquoted paths with spaces

- **GIVEN** the user provides input: `/home/user/My Documents/report.pdf` (no quotes)
- **WHEN** the parser processes the input
- **THEN** it returns a parsing error indicating the path may contain unescaped spaces

---

### REQ-PP-003: Cross-Platform Path Normalization

The parser MUST normalize path separators to the current operating system's convention.

#### Scenario: Windows paths on Windows

- **GIVEN** the tool is running on Windows
- **AND** the user provides input: `"C:\Users\John\Documents\file.txt"`
- **WHEN** the parser processes the input
- **THEN** it returns a valid Windows `Path` object with backslashes

#### Scenario: Unix paths on Linux

- **GIVEN** the tool is running on Linux
- **AND** the user provides input: `"/home/john/documents/file.txt"`
- **WHEN** the parser processes the input
- **THEN** it returns a valid POSIX `Path` object with forward slashes

#### Scenario: Mixed separators normalized

- **GIVEN** the tool is running on Linux
- **AND** the user provides input: `"C:\temp/mixed\path/file.txt"`
- **WHEN** the parser processes the input
- **THEN** it normalizes separators to the current OS convention

---

### REQ-PP-004: Path Validation

The parser MUST validate that each parsed path exists on the filesystem.

#### Scenario: Valid path

- **GIVEN** the user provides a path that exists: `"/home/user/real-file.txt"`
- **WHEN** the parser validates the path
- **THEN** it marks the path as valid

#### Scenario: Non-existent path

- **GIVEN** the user provides a path that does not exist: `"/nonexistent/fake-file.txt"`
- **WHEN** the parser validates the path
- **THEN** it returns an error for that specific path without stopping other paths

---

### REQ-PP-005: Empty and Whitespace Handling

The parser MUST gracefully handle empty inputs and extra whitespace.

#### Scenario: Empty input

- **GIVEN** the user provides an empty string
- **WHEN** the parser processes the input
- **THEN** it returns an empty list (not an error)

#### Scenario: Extra whitespace between paths

- **GIVEN** the user provides input: `   "/path/one"  ,   "/path/two"   `
- **WHEN** the parser processes the input
- **THEN** it trims whitespace and returns 2 valid `Path` objects

---

## API Contract

```python
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

@dataclass
class ParsedPath:
    """Represents a parsed and validated path."""
    original: str           # The original input string
    resolved: Path          # The resolved Path object
    exists: bool            # Whether the path exists
    error: Optional[str]    # Error message if validation failed

@dataclass
class ParseResult:
    """Result of parsing path input."""
    paths: List[ParsedPath]  # List of parsed paths
    format_detected: str     # 'double_quote', 'bracket', 'brace', 'simple'
    parse_errors: List[str]  # Any parsing-level errors

def parse_paths(input_string: str) -> ParseResult:
    """Parse and validate user-provided path input."""
    ...
```
