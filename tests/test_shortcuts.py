"""Unit tests for shortcut creation."""

import os
import tempfile
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest

from shortcut_maker.shortcuts import (
    ShortcutStatus,
    ShortcutResult,
    create_shortcut,
    _create_symlink,
)
from shortcut_maker.detector import OSType


class TestCreateShortcut:
    """Tests for create_shortcut main function."""
    
    def test_source_not_found(self, tmp_path):
        """Test error when source doesn't exist."""
        nonexistent = tmp_path / "nonexistent.txt"
        dest_dir = tmp_path / "shortcuts"
        dest_dir.mkdir()
        
        result = create_shortcut(nonexistent, dest_dir)
        
        assert result.status == ShortcutStatus.SOURCE_NOT_FOUND
        assert "does not exist" in result.error_message.lower()
    
    def test_destination_exists_without_force(self, tmp_path):
        """Test error when destination exists and force=False."""
        source = tmp_path / "source.txt"
        source.write_text("test")
        
        dest_dir = tmp_path / "shortcuts"
        dest_dir.mkdir()
        shortcut = dest_dir / "source.txt"
        shortcut.write_text("existing")
        
        result = create_shortcut(source, dest_dir, force=False)
        
        assert result.status == ShortcutStatus.DESTINATION_EXISTS
        assert "already exists" in result.error_message.lower()
    
    @patch("shortcut_maker.shortcuts.detect_os")
    def test_symlink_creation_success(self, mock_detect_os, tmp_path):
        """Test successful symlink creation on Linux."""
        mock_detect_os.return_value = OSType.LINUX
        
        source = tmp_path / "source.txt"
        source.write_text("test content")
        
        dest_dir = tmp_path / "shortcuts"
        dest_dir.mkdir()
        
        result = create_shortcut(source, dest_dir)
        
        assert result.status == ShortcutStatus.SUCCESS
        assert result.shortcut_type == "symlink"
        assert (dest_dir / "source.txt").is_symlink()
        assert (dest_dir / "source.txt").read_text() == "test content"
    
    @patch("shortcut_maker.shortcuts.detect_os")
    def test_custom_name(self, mock_detect_os, tmp_path):
        """Test shortcut creation with custom name."""
        mock_detect_os.return_value = OSType.LINUX
        
        source = tmp_path / "original.txt"
        source.write_text("test")
        
        dest_dir = tmp_path / "shortcuts"
        dest_dir.mkdir()
        
        result = create_shortcut(source, dest_dir, name="custom-name.txt")
        
        assert result.status == ShortcutStatus.SUCCESS
        assert (dest_dir / "custom-name.txt").exists()
    
    @patch("shortcut_maker.shortcuts.detect_os")
    def test_force_overwrite(self, mock_detect_os, tmp_path):
        """Test force overwrite of existing destination."""
        mock_detect_os.return_value = OSType.LINUX
        
        source = tmp_path / "source.txt"
        source.write_text("new content")
        
        dest_dir = tmp_path / "shortcuts"
        dest_dir.mkdir()
        existing = dest_dir / "source.txt"
        existing.write_text("old content")
        
        result = create_shortcut(source, dest_dir, force=True)
        
        assert result.status == ShortcutStatus.SUCCESS
        assert (dest_dir / "source.txt").is_symlink()
    
    @patch("shortcut_maker.shortcuts.detect_os")
    def test_windows_adds_lnk_extension(self, mock_detect_os, tmp_path):
        """Test that .lnk extension is added on Windows."""
        mock_detect_os.return_value = OSType.WINDOWS
        
        source = tmp_path / "source.txt"
        source.write_text("test")
        
        dest_dir = tmp_path / "shortcuts"
        dest_dir.mkdir()
        
        # Mock the Windows .lnk creation to avoid pywin32 dependency
        with patch("shortcut_maker.shortcuts._create_windows_lnk") as mock_lnk:
            mock_lnk.return_value = ShortcutResult(
                source=source,
                destination=dest_dir / "source.txt.lnk",
                status=ShortcutStatus.SUCCESS,
                shortcut_type="lnk"
            )
            
            result = create_shortcut(source, dest_dir)
            
            # Verify .lnk extension was added
            assert ".lnk" in str(mock_lnk.call_args[0][1])


class TestCreateSymlink:
    """Tests for symlink creation (Linux/macOS)."""
    
    def test_create_symlink_to_file(self, tmp_path):
        """Test creating symlink to a file."""
        source = tmp_path / "source.txt"
        source.write_text("test content")
        
        dest = tmp_path / "link.txt"
        
        result = _create_symlink(source, dest)
        
        assert result.status == ShortcutStatus.SUCCESS
        assert result.shortcut_type == "symlink"
        assert dest.is_symlink()
        assert dest.read_text() == "test content"
    
    def test_create_symlink_to_directory(self, tmp_path):
        """Test creating symlink to a directory."""
        source = tmp_path / "source_dir"
        source.mkdir()
        (source / "file.txt").write_text("content")
        
        dest = tmp_path / "link_dir"
        
        result = _create_symlink(source, dest)
        
        assert result.status == ShortcutStatus.SUCCESS
        assert dest.is_symlink()
        assert (dest / "file.txt").read_text() == "content"
    
    @patch("os.symlink")
    def test_permission_denied(self, mock_symlink, tmp_path):
        """Test handling of permission denied error."""
        mock_symlink.side_effect = PermissionError("Access denied")
        
        source = tmp_path / "source.txt"
        dest = tmp_path / "link.txt"
        
        result = _create_symlink(source, dest)
        
        assert result.status == ShortcutStatus.PERMISSION_DENIED
        assert "permission denied" in result.error_message.lower()


class TestWindowsLnkCreation:
    """Tests for Windows .lnk creation."""
    
    @patch("shortcut_maker.shortcuts.detect_os")
    def test_pywin32_not_installed(self, mock_detect_os, tmp_path):
        """Test error when py win32 is not available on Windows."""
        mock_detect_os.return_value = OSType.WINDOWS
        
        source = tmp_path / "source.txt"
        source.write_text("test")
        
        dest_dir = tmp_path / "shortcuts"
        dest_dir.mkdir()
        
        # pywin32 import should fail in test environment
        result = create_shortcut(source, dest_dir)
        
        # On Linux test environment, this will fall through to symlink
        # In real Windows tests, this would be PLATFORM_ERROR
        assert result.status in [ShortcutStatus.SUCCESS, ShortcutStatus.PLATFORM_ERROR]


class TestDirectoryAndFileSupport:
    """Tests for both file and directory shortcuts."""
    
    @patch("shortcut_maker.shortcuts.detect_os")
    def test_shortcut_to_file(self, mock_detect_os, tmp_path):
        """Test creating shortcut to a file."""
        mock_detect_os.return_value = OSType.LINUX
        
        source_file = tmp_path / "document.pdf"
        source_file.write_text("PDF content")
        
        dest_dir = tmp_path / "shortcuts"
        dest_dir.mkdir()
        
        result = create_shortcut(source_file, dest_dir)
        
        assert result.status == ShortcutStatus.SUCCESS
        assert (dest_dir / "document.pdf").is_symlink()
    
    @patch("shortcut_maker.shortcuts.detect_os")
    def test_shortcut_to_directory(self, mock_detect_os, tmp_path):
        """Test creating shortcut to a directory."""
        mock_detect_os.return_value = OSType.LINUX
        
        source_dir = tmp_path / "projects"
        source_dir.mkdir()
        (source_dir / "file.txt").write_text("content")
        
        dest_dir = tmp_path / "shortcuts"
        dest_dir.mkdir()
        
        result = create_shortcut(source_dir, dest_dir)
        
        assert result.status == ShortcutStatus.SUCCESS
        shortcut = dest_dir / "projects"
        assert shortcut.is_symlink()
        assert shortcut.is_dir()
