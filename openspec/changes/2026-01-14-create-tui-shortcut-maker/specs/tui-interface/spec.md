# Spec: TUI Interface

**Capability:** `tui-interface`
**Parent Change:** `create-tui-shortcut-maker`
**Date:** 2026-01-14

---

## Overview

This specification defines the terminal user interface (TUI) built with Textual that provides an interactive experience for creating shortcuts.

---

## ADDED Requirements

### REQ-TUI-001: Application Launch and Layout

The TUI application MUST launch with a clear, organized layout.

**Layout Structure:**
```
┌─────────────────────────────────────────────────────────┐
│ [Header: Shortcut Maker v1.0]                           │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  [Main Content Area - varies by state]                  │
│                                                         │
├─────────────────────────────────────────────────────────┤
│ [Footer: Q=Quit | ?=Help | Enter=Submit]                │
└─────────────────────────────────────────────────────────┘
```

#### Scenario: Successful launch

- **GIVEN** the user runs `python -m shortcut_maker`
- **WHEN** the application starts
- **THEN** a TUI appears with header, main content area, and footer
- **AND** the main content shows the path input prompt

---

### REQ-TUI-002: Path Input Screen

The first screen MUST prompt the user to enter paths for shortcut creation.

**Layout:**
```
┌─────────────────────────────────────────────────────────┐
│ Shortcut Maker                                          │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Enter paths to create shortcuts for:                   │
│  (Separate multiple paths with commas, use quotes for   │
│   paths with spaces)                                    │
│                                                         │
│  ┌─────────────────────────────────────────────────┐    │
│  │ "/path/to/file", "/path/to/folder"              │    │
│  │                                                 │    │
│  └─────────────────────────────────────────────────┘    │
│                                                         │
│  Examples:                                              │
│  • "/home/user/docs/report.pdf", "/tmp/myapp"           │
│  • ["/path/one", "/path/two"]                           │
│                                                         │
│  [Parse Paths]                                          │
│                                                         │
├─────────────────────────────────────────────────────────┤
│ Q=Quit | ?=Help | Enter=Parse                           │
└─────────────────────────────────────────────────────────┘
```

#### Scenario: User enters paths

- **GIVEN** the path input screen is displayed
- **WHEN** the user types `"/home/user/docs/report.pdf", "/home/user/projects/myapp"`
- **AND** presses Enter or clicks "Parse Paths"
- **THEN** the paths are parsed and validated
- **AND** the naming screen is displayed

#### Scenario: Invalid input

- **GIVEN** the path input screen is displayed
- **WHEN** the user enters invalid input (e.g., unbalanced quotes)
- **AND** submits the input
- **THEN** an error message is displayed inline
- **AND** the user can edit and retry

---

### REQ-TUI-003: Path Validation Feedback

After parsing, the TUI MUST display validation results for each path.

**Layout:**
```
┌─────────────────────────────────────────────────────────┐
│ Shortcut Maker                                          │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Parsed 3 paths:                                        │
│                                                         │
│  ✓ /home/user/docs/report.pdf                           │
│  ✓ /home/user/projects/myapp                            │
│  ✗ /nonexistent/file.txt  (Path does not exist)         │
│                                                         │
│  [Continue with 2 valid paths]  [Edit Input]            │
│                                                         │
├─────────────────────────────────────────────────────────┤
│ Q=Quit | Enter=Continue                                 │
└─────────────────────────────────────────────────────────┘
```

#### Scenario: Mix of valid and invalid paths

- **GIVEN** the user submitted 3 paths
- **AND** 2 exist and 1 does not
- **WHEN** validation completes
- **THEN** valid paths show green checkmarks (✓)
- **AND** invalid paths show red X (✗) with error message
- **AND** user can continue with valid paths or go back to edit

---

### REQ-TUI-004: Naming Dialog

For each valid path, the TUI MUST prompt for a shortcut name.

**Layout:**
```
┌─────────────────────────────────────────────────────────┐
│ Shortcut Maker                                          │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Creating shortcut (1 of 2):                            │
│                                                         │
│  Source: /home/user/documents/report.pdf                │
│                                                         │
│  Shortcut name: [report.pdf___________________]         │
│                                                         │
│  [Use Default for All]  [Skip]  [Create]                │
│                                                         │
├─────────────────────────────────────────────────────────┤
│ Tab=Next Field | Enter=Create                           │
└─────────────────────────────────────────────────────────┘
```

#### Scenario: Custom name entry

- **GIVEN** the naming dialog is displayed for `/home/user/docs/report.pdf`
- **AND** the default name "report.pdf" is pre-filled
- **WHEN** the user changes the name to "my-report"
- **AND** clicks "Create"
- **THEN** the shortcut is created with name "my-report"

#### Scenario: Use default for all

- **GIVEN** there are 5 paths to process
- **AND** the first naming dialog is displayed
- **WHEN** the user clicks "Use Default for All"
- **THEN** all remaining shortcuts use their source basenames
- **AND** the progress screen is displayed

#### Scenario: Skip path

- **GIVEN** the naming dialog is displayed
- **WHEN** the user clicks "Skip"
- **THEN** no shortcut is created for this path
- **AND** the next path's naming dialog is displayed

---

### REQ-TUI-005: Overwrite Confirmation

When a destination already exists, the TUI MUST prompt for confirmation.

**Layout:**
```
┌─────────────────────────────────────────────────────────┐
│ ⚠️ Warning: File Exists                                  │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  A file or shortcut already exists at:                  │
│  ./report.pdf                                           │
│                                                         │
│  Do you want to overwrite it?                           │
│                                                         │
│  [Yes, Overwrite]  [No, Skip]  [Cancel All]             │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

#### Scenario: Overwrite confirmed

- **GIVEN** the destination `./report.pdf` already exists
- **WHEN** the user clicks "Yes, Overwrite"
- **THEN** the existing file is removed
- **AND** the new shortcut is created

#### Scenario: Skip on conflict

- **GIVEN** the destination already exists
- **WHEN** the user clicks "No, Skip"
- **THEN** this shortcut is skipped
- **AND** processing continues with next path

---

### REQ-TUI-006: Progress and Results

During and after shortcut creation, the TUI MUST show progress and results.

**During Progress:**
```
┌─────────────────────────────────────────────────────────┐
│ Shortcut Maker                                          │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Creating shortcuts...                                  │
│                                                         │
│  [████████████░░░░░░░░] 60% (3 of 5)                    │
│                                                         │
│  ✓ report.pdf                                           │
│  ✓ myapp                                                │
│  ⟳ processing...                                        │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

**Final Results:**
```
┌─────────────────────────────────────────────────────────┐
│ Shortcut Maker                                          │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ✅ Complete!                                            │
│                                                         │
│  Created: 4 shortcuts                                   │
│  Skipped: 1                                             │
│  Failed:  0                                             │
│                                                         │
│  Shortcuts created in: /home/user/desktop               │
│                                                         │
│  [Create More]  [Exit]                                  │
│                                                         │
├─────────────────────────────────────────────────────────┤
│ Q=Quit                                                  │
└─────────────────────────────────────────────────────────┘
```

#### Scenario: Successful batch completion

- **GIVEN** 5 shortcuts were requested
- **AND** 4 succeeded and 1 was skipped
- **WHEN** processing completes
- **THEN** the results screen shows "Created: 4, Skipped: 1, Failed: 0"

---

### REQ-TUI-007: Help Screen

The TUI MUST provide a help screen accessible via `?` or F1.

#### Scenario: Access help

- **GIVEN** the app is running
- **WHEN** the user presses `?` or F1
- **THEN** a modal appears with:
  - Supported input formats
  - Keyboard shortcuts
  - Explanation of shortcut types per OS

---

### REQ-TUI-008: Keyboard Navigation

The TUI MUST support full keyboard navigation.

| Key | Action |
|:----|:-------|
| `Tab` | Move to next widget |
| `Shift+Tab` | Move to previous widget |
| `Enter` | Submit/Confirm |
| `Escape` | Cancel/Go back |
| `Q` | Quit application |
| `?` / `F1` | Show help |

#### Scenario: Navigate with keyboard only

- **GIVEN** the app is running
- **WHEN** the user navigates using only keyboard
- **THEN** all actions are accessible without mouse

---

## Visual Styling

The TUI MUST apply a modern, clean visual style using TCSS.

**Color Palette:**
- Primary: Blue (`$primary`)
- Success: Green (`$success`)
- Error: Red (`$error`)
- Warning: Yellow (`$warning`)
- Background: Dark (`$surface`)

**Typography:**
- Headers: Bold
- Labels: Normal weight
- Errors: Red, italic
