"""Unit tests for path parsing."""

import tempfile
from pathlib import Path

import pytest

from shortcut_maker.parser import (
    ParsedPath,
    ParseResult,
    parse_paths,
    _extract_paths,
    _extract_quoted_paths,
    _parse_single_path,
)


class TestExtractQuotedPaths:
    """Tests for extracting quoted paths."""
    
    def test_extract_double_quoted_paths(self):
        """Test extraction of double-quoted paths."""
        content = '"/path/one", "/path/two"'
        paths = _extract_quoted_paths(content)
        assert paths == ["/path/one", "/path/two"]
    
    def test_extract_paths_with_spaces(self):
        """Test extraction with spaces in paths."""
        content = '"/path/with spaces/file.txt", "/another/path"'
        paths = _extract_quoted_paths(content)
        assert paths == ["/path/with spaces/file.txt", "/another/path"]
    
    def test_extract_single_path(self):
        """Test extraction of single quoted path."""
        content = '"/home/user/document.pdf"'
        paths = _extract_quoted_paths(content)
        assert paths == ["/home/user/document.pdf"]


class TestExtractPaths:
    """Tests for path extraction with format detection."""
    
    def test_detect_bracket_format(self):
        """Test detection and extraction of bracket format."""
        input_str = '["/path/one", "/path/two"]'
        format_type, paths, errors = _extract_paths(input_str)
        assert format_type == "bracket"
        assert paths == ["/path/one", "/path/two"]
        assert errors == []
    
    def test_detect_brace_format(self):
        """Test detection and extraction of brace format."""
        input_str = '{"/path/one", "/path/two"}'
        format_type, paths, errors = _extract_paths(input_str)
        assert format_type == "brace"
        assert paths == ["/path/one", "/path/two"]
        assert errors == []
    
    def test_detect_double_quote_format(self):
        """Test detection and extraction of double quote format."""
        input_str = '"/path/one", "/path/two"'
        format_type, paths, errors = _extract_paths(input_str)
        assert format_type == "double_quote"
        assert paths == ["/path/one", "/path/two"]
        assert errors == []
    
    def test_detect_simple_format(self):
        """Test detection and extraction of simple format."""
        input_str = '/path/one, /path/two'
        format_type, paths, errors = _extract_paths(input_str)
        assert format_type == "simple"
        assert paths == ["/path/one", "/path/two"]
    
    def test_warn_on_spaces_in_simple_format(self):
        """Test warning when spaces detected in simple format."""
        input_str = '/path with spaces/file.txt'
        format_type, paths, errors = _extract_paths(input_str)
        assert format_type == "simple"
        assert len(errors) > 0
        assert "spaces" in errors[0].lower()


class TestParseSinglePath:
    """Tests for single path parsing and validation."""
    
    def test_parse_valid_existing_path(self, tmp_path):
        """Test parsing a path that exists."""
        # Create a temporary file
        test_file = tmp_path / "test.txt"
        test_file.write_text("test")
        
        parsed = _parse_single_path(str(test_file))
        
        assert parsed.original == str(test_file)
        assert parsed.exists is True
        assert parsed.error is None
        assert isinstance(parsed.resolved, Path)
    
    def test_parse_nonexistent_path(self):
        """Test parsing a path that doesn't exist."""
        parsed = _parse_single_path("/nonexistent/fake/path.txt")
        
        assert parsed.original == "/nonexistent/fake/path.txt"
        assert parsed.exists is False
        assert parsed.error is not None
        assert "does not exist" in parsed.error.lower()
    
    def test_parse_path_with_tilde(self, tmp_path, monkeypatch):
        """Test parsing path with ~ expansion."""
        monkeypatch.setenv("HOME", str(tmp_path))
        test_file = tmp_path / "document.txt"
        test_file.write_text("test")
        
        parsed = _parse_single_path("~/document.txt")
        
        assert parsed.exists is True
        assert parsed.resolved == test_file


class TestParsePathsIntegration:
    """Integration tests for complete path parsing."""
    
    def test_parse_empty_input(self):
        """Test parsing empty input."""
        result = parse_paths("")
        
        assert result.format_detected == "empty"
        assert result.paths == []
        assert result.parse_errors == []
    
    def test_parse_whitespace_only(self):
        """Test parsing whitespace-only input."""
        result = parse_paths("   \n\t   ")
        
        assert result.format_detected == "empty"
        assert result.paths == []
    
    def test_parse_double_quoted_with_existing_files(self, tmp_path):
        """Test parsing double-quoted format with real files."""
        file1 = tmp_path / "file1.txt"
        file2 = tmp_path / "file2.txt"
        file1.write_text("test1")
        file2.write_text("test2")
        
        input_str = f'"{file1}", "{file2}"'
        result = parse_paths(input_str)
        
        assert result.format_detected == "double_quote"
        assert len(result.paths) == 2
        assert all(p.exists for p in result.paths)
        assert all(p.error is None for p in result.paths)
    
    def test_parse_bracket_format_with_spaces(self, tmp_path):
        """Test bracket format with paths containing spaces."""
        file_with_spaces = tmp_path / "my document.txt"
        file_with_spaces.write_text("test")
        
        input_str = f'["{file_with_spaces}"]'
        result = parse_paths(input_str)
        
        assert result.format_detected == "bracket"
        assert len(result.paths) == 1
        assert result.paths[0].exists is True
    
    def test_parse_mixed_existing_and_nonexistent(self, tmp_path):
        """Test parsing mix of existing and non-existing paths."""
        existing = tmp_path / "exists.txt"
        existing.write_text("test")
        
        input_str = f'"{existing}", "/fake/nonexistent.txt"'
        result = parse_paths(input_str)
        
        assert len(result.paths) == 2
        assert result.paths[0].exists is True
        assert result.paths[0].error is None
        assert result.paths[1].exists is False
        assert result.paths[1].error is not None
    
    def test_parse_with_extra_whitespace(self, tmp_path):
        """Test parsing with extra whitespace."""
        file1 = tmp_path / "file1.txt"
        file1.write_text("test")
        
        input_str = f'   "{file1}"  ,   "/another/path"   '
        result = parse_paths(input_str)
        
        assert len(result.paths) == 2
        assert result.paths[0].exists is True
