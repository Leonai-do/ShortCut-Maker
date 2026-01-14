"""Platform and terminal detection for cross-platform shortcut creation."""

import os
import platform
import sys
from dataclasses import dataclass
from enum import Enum
from typing import Optional


class OSType(Enum):
    """Operating system types."""
    WINDOWS = "windows"
    LINUX = "linux"
    MACOS = "macos"
    WSL = "wsl"
    UNKNOWN = "unknown"


class ShellType(Enum):
    """Shell/terminal types."""
    BASH = "bash"
    ZSH = "zsh"
    POWERSHELL = "powershell"
    CMD = "cmd"
    UNKNOWN = "unknown"


@dataclass
class PlatformInfo:
    """Information about the current platform and terminal environment."""
    os_type: OSType
    shell_type: ShellType
    is_wsl: bool
    platform_name: str
    python_version: str


def detect_os() -> OSType:
    """Detect the operating system type.
    
    Returns:
        OSType enum value representing the current OS.
    """
    system = platform.system().lower()
    
    # Check for WSL first (Linux subsystem on Windows)
    if system == "linux" and _is_wsl():
        return OSType.WSL
    elif system == "linux":
        return OSType.LINUX
    elif system == "windows":
        return OSType.WINDOWS
    elif system == "darwin":
        return OSType.MACOS
    else:
        return OSType.UNKNOWN


def _is_wsl() -> bool:
    """Check if running in Windows Subsystem for Linux.
    
    Returns:
        True if running in WSL, False otherwise.
    """
    try:
        # WSL has 'microsoft' in /proc/version
        with open("/proc/version", "r") as f:
            version_info = f.read().lower()
            return "microsoft" in version_info or "wsl" in version_info
    except (FileNotFoundError, PermissionError):
        return False


def detect_shell() -> ShellType:
    """Detect the current shell/terminal type.
    
    Returns:
        ShellType enum value representing the current shell.
    """
    # Try environment variables first
    shell_env = os.environ.get("SHELL", "").lower()
    
    if "zsh" in shell_env:
        return ShellType.ZSH
    elif "bash" in shell_env:
        return ShellType.BASH
    
    # Check for Windows shells
    if platform.system().lower() == "windows":
        # Check if running in PowerShell
        psmodulepath = os.environ.get("PSModulePath")
        if psmodulepath:
            return ShellType.POWERSHELL
        else:
            return ShellType.CMD
    
    # Fallback: check parent process name (POSIX)
    try:
        import subprocess
        parent_pid = os.getppid()
        result = subprocess.run(
            ["ps", "-p", str(parent_pid), "-o", "comm="],
            capture_output=True,
            text=True,
            timeout=1
        )
        parent_name = result.stdout.strip().lower()
        
        if "zsh" in parent_name:
            return ShellType.ZSH
        elif "bash" in parent_name:
            return ShellType.BASH
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass
    
    return ShellType.UNKNOWN


def get_platform_info() -> PlatformInfo:
    """Get comprehensive platform information.
    
    Returns:
        PlatformInfo dataclass with OS, shell, and version details.
    """
    os_type = detect_os()
    shell_type = detect_shell()
    is_wsl = os_type == OSType.WSL
    
    return PlatformInfo(
        os_type=os_type,
        shell_type=shell_type,
        is_wsl=is_wsl,
        platform_name=platform.platform(),
        python_version=f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    )
