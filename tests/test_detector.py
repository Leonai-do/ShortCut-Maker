"""Unit tests for platform and shell detection."""

import platform
from unittest.mock import mock_open, patch

import pytest

from shortcut_maker.detector import (
    OSType,
    ShellType,
    detect_os,
    detect_shell,
    get_platform_info,
    _is_wsl,
)


class TestOSDetection:
    """Tests for OS detection."""
    
    @patch("platform.system")
    def test_detect_windows(self, mock_system):
        """Test Windows detection."""
        mock_system.return_value = "Windows"
        assert detect_os() == OSType.WINDOWS
    
    @patch("platform.system")
    @patch("shortcut_maker.detector._is_wsl")
    def test_detect_linux(self, mock_is_wsl, mock_system):
        """Test Linux detection (not WSL)."""
        mock_system.return_value = "Linux"
        mock_is_wsl.return_value = False
        assert detect_os() == OSType.LINUX
    
    @patch("platform.system")
    @patch("shortcut_maker.detector._is_wsl")
    def test_detect_wsl(self, mock_is_wsl, mock_system):
        """Test WSL detection."""
        mock_system.return_value = "Linux"
        mock_is_wsl.return_value = True
        assert detect_os() == OSType.WSL
    
    @patch("platform.system")
    def test_detect_macos(self, mock_system):
        """Test macOS detection."""
        mock_system.return_value = "Darwin"
        assert detect_os() == OSType.MACOS
    
    @patch("platform.system")
    def test_detect_unknown(self, mock_system):
        """Test unknown OS detection."""
        mock_system.return_value = "FreeBSD"
        assert detect_os() == OSType.UNKNOWN


class TestWSLDetection:
    """Tests for WSL detection."""
    
    @patch("builtins.open", mock_open(read_data="Linux version 5.10.16-microsoft-standard"))
    def test_is_wsl_microsoft_in_version(self):
        """Test WSL detection via 'microsoft' in /proc/version."""
        assert _is_wsl() is True
    
    @patch("builtins.open", mock_open(read_data="Linux version 5.15.0-wsl2"))
    def test_is_wsl_wsl_in_version(self):
        """Test WSL detection via 'wsl' in /proc/version."""
        assert _is_wsl() is True
    
    @patch("builtins.open", mock_open(read_data="Linux version 5.15.0-generic"))
    def test_is_not_wsl(self):
        """Test non-WSL Linux detection."""
        assert _is_wsl() is False
    
    @patch("builtins.open", side_effect=FileNotFoundError)
    def test_is_wsl_file_not_found(self, mock_file):
        """Test WSL detection when /proc/version doesn't exist."""
        assert _is_wsl() is False


class TestShellDetection:
    """Tests for shell detection."""
    
    @patch.dict("os.environ", {"SHELL": "/bin/zsh"})
    def test_detect_zsh_from_env(self):
        """Test zsh detection from SHELL environment variable."""
        assert detect_shell() == ShellType.ZSH
    
    @patch.dict("os.environ", {"SHELL": "/bin/bash"})
    def test_detect_bash_from_env(self):
        """Test bash detection from SHELL environment variable."""
        assert detect_shell() == ShellType.BASH
    
    @patch.dict("os.environ", {"PSModulePath": "C:\\Program Files\\PowerShell\\Modules"}, clear=True)
    @patch("platform.system")
    def test_detect_powershell(self, mock_system):
        """Test PowerShell detection."""
        mock_system.return_value = "Windows"
        assert detect_shell() == ShellType.POWERSHELL
    
    @patch.dict("os.environ", {}, clear=True)
    @patch("platform.system")
    def test_detect_cmd(self, mock_system):
        """Test CMD detection (Windows without PSModulePath)."""
        mock_system.return_value = "Windows"
        assert detect_shell() == ShellType.CMD


class TestPlatformInfo:
    """Tests for get_platform_info."""
    
    @patch("shortcut_maker.detector.detect_os")
    @patch("shortcut_maker.detector.detect_shell")
    @patch("platform.platform")
    def test_get_platform_info_structure(self, mock_platform, mock_shell, mock_os):
        """Test that get_platform_info returns correct structure."""
        mock_os.return_value = OSType.LINUX
        mock_shell.return_value = ShellType.BASH
        mock_platform.return_value = "Linux-5.15.0-x86_64"
        
        info = get_platform_info()
        
        assert info.os_type == OSType.LINUX
        assert info.shell_type == ShellType.BASH
        assert info.is_wsl is False
        assert info.platform_name == "Linux-5.15.0-x86_64"
        assert isinstance(info.python_version, str)
    
    @patch("shortcut_maker.detector.detect_os")
    @patch("shortcut_maker.detector.detect_shell")
    def test_get_platform_info_wsl(self, mock_shell, mock_os):
        """Test that is_wsl flag is set correctly for WSL."""
        mock_os.return_value = OSType.WSL
        mock_shell.return_value = ShellType.BASH
        
        info = get_platform_info()
        
        assert info.is_wsl is True
        assert info.os_type == OSType.WSL
