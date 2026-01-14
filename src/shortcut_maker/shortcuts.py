"""Cross-platform shortcut creation engine."""

import os
import sys
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Optional

from shortcut_maker.detector import OSType, detect_os


class ShortcutStatus(Enum):
    """Status of a shortcut creation operation."""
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
    # Resolve source to absolute path
    source = source.resolve()
    
    # Validate source exists
    if not source.exists():
        return ShortcutResult(
            source=source,
            destination=destination,
            status=ShortcutStatus.SOURCE_NOT_FOUND,
            error_message=f"Source path does not exist: {source}"
        )
    
    # Determine shortcut name
    if name is None:
        name = source.name
    
    # Build full destination path
    if destination.is_dir():
        shortcut_path = destination / name
    else:
        shortcut_path = destination
    
    # Detect OS and add appropriate extension for Windows
    os_type = detect_os()
    if os_type == OSType.WINDOWS and not name.endswith('.lnk'):
        shortcut_path = shortcut_path.with_suffix('.lnk')
    
    # Check if destination exists
    if shortcut_path.exists() and not force:
        return ShortcutResult(
            source=source,
            destination=shortcut_path,
            status=ShortcutStatus.DESTINATION_EXISTS,
            error_message=f"Destination already exists: {shortcut_path}. Use --force to overwrite."
        )
    
    # Remove existing if force=True
    if shortcut_path.exists() and force:
        try:
            if shortcut_path.is_symlink() or shortcut_path.is_file():
                shortcut_path.unlink()
            else:
                import shutil
                shutil.rmtree(shortcut_path)
        except (OSError, PermissionError) as e:
            return ShortcutResult(
                source=source,
                destination=shortcut_path,
                status=ShortcutStatus.PERMISSION_DENIED,
                error_message=f"Cannot remove existing file: {str(e)}"
            )
    
    # Create platform-appropriate shortcut
    if os_type == OSType.WINDOWS:
        return _create_windows_lnk(source, shortcut_path)
    else:
        return _create_symlink(source, shortcut_path)


def _create_symlink(source: Path, destination: Path) -> ShortcutResult:
    """Create a symbolic link (Linux/macOS/WSL).
    
    Args:
        source: Source file/directory
        destination: Path where symlink will be created
        
    Returns:
        ShortcutResult with operation status
    """
    try:
        os.symlink(source, destination)
        return ShortcutResult(
            source=source,
            destination=destination,
            status=ShortcutStatus.SUCCESS,
            shortcut_type="symlink"
        )
    except PermissionError as e:
        return ShortcutResult(
            source=source,
            destination=destination,
            status=ShortcutStatus.PERMISSION_DENIED,
            error_message=f"Permission denied: Cannot create shortcut in {destination.parent}. Check write permissions.",
            shortcut_type="symlink"
        )
    except OSError as e:
        return ShortcutResult(
            source=source,
            destination=destination,
            status=ShortcutStatus.UNKNOWN_ERROR,
            error_message=f"Failed to create symlink: {str(e)}",
            shortcut_type="symlink"
        )


def _create_windows_lnk(source: Path, destination: Path) -> ShortcutResult:
    """Create a Windows .lnk shortcut file.
    
    Args:
        source: Source file/directory
        destination: Path where .lnk will be created
        
    Returns:
        ShortcutResult with operation status
    """
    try:
        # Import Windows-specific modules
        import pythoncom
        from win32com.shell import shell, shellcon
        
        # Create shortcut object
        shortcut = pythoncom.CoCreateInstance(
            shell.CLSID_ShellLink,
            None,
            pythoncom.CLSCTX_INPROC_SERVER,
            shell.IID_IShellLink
        )
        
        # Set shortcut properties
        shortcut.SetPath(str(source))
        
        # Set working directory (parent of source)
        if source.is_dir():
            shortcut.SetWorkingDirectory(str(source))
        else:
            shortcut.SetWorkingDirectory(str(source.parent))
        
        # Save shortcut
        persist = shortcut.QueryInterface(pythoncom.IID_IPersistFile)
        persist.Save(str(destination), 0)
        
        return ShortcutResult(
            source=source,
            destination=destination,
            status=ShortcutStatus.SUCCESS,
            shortcut_type="lnk"
        )
    
    except ImportError:
        return ShortcutResult(
            source=source,
            destination=destination,
            status=ShortcutStatus.PLATFORM_ERROR,
            error_message="pywin32 module not installed. Install with: uv pip install pywin32",
            shortcut_type="lnk"
        )
    except Exception as e:
        return ShortcutResult(
            source=source,
            destination=destination,
            status=ShortcutStatus.UNKNOWN_ERROR,
            error_message=f"Failed to create .lnk file: {str(e)}",
            shortcut_type="lnk"
        )
