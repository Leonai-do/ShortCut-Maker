# Spec: Shortcut Creation

**Capability:** `shortcut-creation`
**Parent Change:** `create-tui-shortcut-maker`
**Date:** 2026-01-14

---

## Overview

This specification defines the cross-platform shortcut creation capability that creates symbolic links on Linux/macOS and `.lnk` files on Windows.

---

## ADDED Requirements

### REQ-SC-001: Platform-Appropriate Shortcut Type

The shortcut engine MUST automatically detect the platform and create the appropriate shortcut type.

| Platform | Shortcut Type | Implementation |
|:---------|:--------------|:---------------|
| Linux | Symbolic link | `os.symlink()` |
| macOS | Symbolic link | `os.symlink()` |
| Windows | `.lnk` file | `pywin32` COM interface |
| WSL | Symbolic link | `os.symlink()` |

#### Scenario: Create symlink on Linux

- **GIVEN** the tool is running on Linux
- **AND** the source path `/home/user/documents/report.pdf` exists
- **WHEN** the user requests a shortcut named `report.pdf` in the current directory
- **THEN** a symbolic link `./report.pdf` → `/home/user/documents/report.pdf` is created

#### Scenario: Create .lnk on Windows

- **GIVEN** the tool is running on Windows
- **AND** the source path `C:\Users\John\Documents\report.pdf` exists
- **WHEN** the user requests a shortcut named `report.pdf` in the current directory
- **THEN** a `.lnk` file `.\report.pdf.lnk` is created pointing to the source

---

### REQ-SC-002: Source Path Validation Before Creation

The shortcut engine MUST validate that the source path exists before attempting to create a shortcut.

#### Scenario: Valid source path

- **GIVEN** the source path `/home/user/real-file.txt` exists
- **WHEN** a shortcut creation is requested
- **THEN** the shortcut is created successfully

#### Scenario: Non-existent source path

- **GIVEN** the source path `/home/user/fake-file.txt` does NOT exist
- **WHEN** a shortcut creation is requested
- **THEN** no shortcut is created
- **AND** an error is returned: "Source path does not exist: /home/user/fake-file.txt"

---

### REQ-SC-003: Destination Exists Handling

The shortcut engine MUST check if the destination already exists and NOT overwrite without explicit user confirmation.

#### Scenario: Destination does not exist

- **GIVEN** the destination path `./my-shortcut` does NOT exist
- **WHEN** a shortcut creation is requested
- **THEN** the shortcut is created successfully

#### Scenario: Destination exists - report conflict

- **GIVEN** the destination path `./my-shortcut` already exists
- **WHEN** a shortcut creation is requested
- **THEN** no shortcut is created
- **AND** the engine returns a conflict status: `DESTINATION_EXISTS`

#### Scenario: Force overwrite when confirmed

- **GIVEN** the destination path `./my-shortcut` already exists
- **AND** the user has confirmed overwrite
- **WHEN** a shortcut creation is requested with `force=True`
- **THEN** the existing file/link is removed
- **AND** the new shortcut is created

---

### REQ-SC-004: Directory and File Support

The shortcut engine MUST support creating shortcuts to both files and directories.

#### Scenario: Shortcut to file

- **GIVEN** the source path `/home/user/report.pdf` is a file
- **WHEN** a shortcut is created
- **THEN** the shortcut points to the file and is usable

#### Scenario: Shortcut to directory

- **GIVEN** the source path `/home/user/projects` is a directory
- **WHEN** a shortcut is created
- **THEN** the shortcut points to the directory and is navigable

---

### REQ-SC-005: Shortcut Naming Convention

The shortcut engine MUST handle naming appropriately for each platform.

#### Scenario: Linux symlink naming

- **GIVEN** the tool is running on Linux
- **AND** the user specifies name `my-report`
- **WHEN** a shortcut is created
- **THEN** the symlink is named exactly `my-report` (no extension added)

#### Scenario: Windows .lnk naming

- **GIVEN** the tool is running on Windows
- **AND** the user specifies name `my-report`
- **WHEN** a shortcut is created
- **THEN** the file is named `my-report.lnk` (extension added automatically if not present)

---

### REQ-SC-006: No Elevated Privileges Required

The shortcut engine MUST NOT require sudo/admin privileges for normal operation.

#### Scenario: User-space symlink on Linux

- **GIVEN** the tool is running on Linux as a normal user
- **AND** the destination directory is writable by the user
- **WHEN** a shortcut is created
- **THEN** no sudo is required and the shortcut is created

#### Scenario: .lnk on Windows without admin

- **GIVEN** the tool is running on Windows as a normal user
- **AND** the destination directory is writable by the user
- **WHEN** a shortcut is created
- **THEN** no administrator elevation is required

---

### REQ-SC-007: Error Handling and Reporting

The shortcut engine MUST provide clear, actionable error messages for all failure cases.

| Error Case | Expected Message |
|:-----------|:-----------------|
| Source doesn't exist | "Source path does not exist: {path}" |
| Destination exists | "Destination already exists: {path}. Use --force to overwrite." |
| Permission denied | "Permission denied: Cannot create shortcut in {directory}. Check write permissions." |
| Invalid source type | "Cannot create shortcut: Source is not a regular file or directory" |

#### Scenario: Permission denied error

- **GIVEN** the destination directory `/etc` is not writable by the user
- **WHEN** a shortcut creation is attempted
- **THEN** an error is returned: "Permission denied: Cannot create shortcut in /etc. Check write permissions."

---

## API Contract

```python
from dataclasses import dataclass
from pathlib import Path
from enum import Enum
from typing import Optional

class ShortcutStatus(Enum):
    SUCCESS = "success"
    SOURCE_NOT_FOUND = "source_not_found"
    DESTINATION_EXISTS = "destination_exists"
    PERMISSION_DENIED = "permission_denied"
    PLATFORM_ERROR = "platform_error"
    UNKNOWN_ERROR = "unknown_error"

@dataclass
class ShortcutResult:
    """Result of a shortcut creation attempt."""
    source: Path
    destination: Path
    status: ShortcutStatus
    error_message: Optional[str] = None
    shortcut_type: str = ""  # 'symlink' or 'lnk'

def create_shortcut(
    source: Path,
    destination: Path,
    name: Optional[str] = None,
    force: bool = False
) -> ShortcutResult:
    """
    Create a shortcut to the source at the destination.
    
    Args:
        source: Path to the file/directory to create shortcut for
        destination: Directory where the shortcut will be created
        name: Optional custom name (defaults to source basename)
        force: If True, overwrite existing destination
    
    Returns:
        ShortcutResult with status and details
    """
    ...
```
