"""Path parsing and validation for cross-platform file/folder paths."""

import re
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
    """Parse and validate user-provided path input.
    
    Supports multiple formats:
    - Double quotes: "/path/one", "/path/two"
    - Brackets: ["/path/one", "/path/two"]
    - Braces: {"/path/one", "/path/two"}
    - Simple: /path/one, /path/two
    
    Args:
        input_string: Raw user input containing one or more paths
        
    Returns:
        ParseResult with parsed paths, detected format, and any errors
    """
    # Handle empty input
    input_string = input_string.strip()
    if not input_string:
        return ParseResult(
            paths=[],
            format_detected="empty",
            parse_errors=[]
        )
    
    # Detect format and extract paths
    format_detected, raw_paths, parse_errors = _extract_paths(input_string)
    
    # Parse and validate each path
    parsed_paths: List[ParsedPath] = []
    for raw_path in raw_paths:
        parsed = _parse_single_path(raw_path)
        parsed_paths.append(parsed)
    
    return ParseResult(
        paths=parsed_paths,
        format_detected=format_detected,
        parse_errors=parse_errors
    )


def _extract_paths(input_string: str) -> tuple[str, List[str], List[str]]:
    """Extract paths from input string based on detected format.
    
    Returns:
        Tuple of (format_detected, list_of_paths, list_of_errors)
    """
    errors = []
    
    # Try bracket format: ["path1", "path2"]
    if input_string.strip().startswith('[') and input_string.strip().endswith(']'):
        content = input_string.strip()[1:-1]
        paths = _extract_quoted_paths(content)
        return ("bracket", paths, errors)
    
    # Try brace format: {"path1", "path2"}
    if input_string.strip().startswith('{') and input_string.strip().endswith('}'):
        content = input_string.strip()[1:-1]
        paths = _extract_quoted_paths(content)
        return ("brace", paths, errors)
    
    # Try double quote format: "path1", "path2"
    if '"' in input_string:
        paths = _extract_quoted_paths(input_string)
        return ("double_quote", paths, errors)
    
    # Simple format (comma-separated, no quotes)
    paths = [p.strip() for p in input_string.split(',') if p.strip()]
    
    # Warn if paths might have spaces (common error)
    for path in paths:
        if ' ' in path and not path.startswith('"'):
            errors.append(
                f"Path '{path}' contains spaces but is not quoted. "
                "Use quotes to handle paths with spaces."
            )
    
    return ("simple", paths, errors)


def _extract_quoted_paths(content: str) -> List[str]:
    """Extract paths from quoted format.
    
    Handles: "path1", "path2" or "/path/one", "/path/two"
    """
    # Regex to find quoted strings
    pattern = r'"([^"]*)"'
    matches = re.findall(pattern, content)
    return [m.strip() for m in matches if m.strip()]


def _parse_single_path(path_str: str) -> ParsedPath:
    """Parse and validate a single path string.
    
    Args:
        path_str: Raw path string to parse
        
    Returns:
        ParsedPath with validation results
    """
    path_str = path_str.strip()
    
    try:
        # Convert to Path object (handles cross-platform normalization)
        resolved_path = Path(path_str).expanduser().resolve()
        
        # Check if path exists
        exists = resolved_path.exists()
        error = None if exists else f"Path does not exist: {path_str}"
        
        return ParsedPath(
            original=path_str,
            resolved=resolved_path,
            exists=exists,
            error=error
        )
    
    except (ValueError, OSError) as e:
        # Handle invalid paths
        return ParsedPath(
            original=path_str,
            resolved=Path(path_str),  # Create Path anyway for reference
            exists=False,
            error=f"Invalid path: {str(e)}"
        )
