# Tasks: TUI Shortcut Maker

**Change ID:** `create-tui-shortcut-maker`
**Date:** 2026-01-14

---

## Phase 1: Project Setup & Foundation

### 1.1 Initialize Project Structure
- **Priority:** P0 (Critical)
- **Estimate:** 1 hour
- **Dependencies:** None
- **Acceptance Criteria:**
  - [ ] `pyproject.toml` configured with dependencies (textual, rich, pywin32[windows])
  - [ ] Source directory structure created (`src/shortcut_maker/`)
  - [ ] `__main__.py` entry point allows `python -m shortcut_maker`
  - [ ] `.gitignore` configured for Python project

### 1.2 Configure Development Environment
- **Priority:** P0 (Critical)
- **Estimate:** 30 minutes
- **Dependencies:** 1.1
- **Acceptance Criteria:**
  - [ ] Virtual environment created and documented
  - [ ] Dev dependencies added (pytest, black, ruff)
  - [ ] Pre-commit hooks configured (optional)

---

## Phase 2: Core Logic Implementation

### 2.1 Implement OS/Terminal Detector
- **Priority:** P0 (Critical)
- **Estimate:** 2 hours
- **Dependencies:** 1.1
- **Acceptance Criteria:**
  - [ ] Detects Windows, Linux, macOS, WSL
  - [ ] Detects shell type (bash, zsh, PowerShell, CMD)
  - [ ] Returns structured `PlatformInfo` dataclass
  - [ ] Unit tests pass for all platforms (mocked)

### 2.2 Implement Path Parser
- **Priority:** P0 (Critical)
- **Estimate:** 3 hours
- **Dependencies:** 2.1
- **Acceptance Criteria:**
  - [ ] Parses double-quoted paths: `"/path/one", "/path/two"`
  - [ ] Parses bracket syntax: `["/path/one", "/path/two"]`
  - [ ] Parses brace syntax: `{"/path/one", "/path/two"}`
  - [ ] Handles paths with spaces correctly
  - [ ] Normalizes path separators for current OS
  - [ ] Returns list of `pathlib.Path` objects
  - [ ] Unit tests cover all formats and edge cases

### 2.3 Implement Shortcut Engine
- **Priority:** P0 (Critical)
- **Estimate:** 4 hours
- **Dependencies:** 2.1
- **Acceptance Criteria:**
  - [ ] Creates symlinks on Linux/macOS using `os.symlink()`
  - [ ] Creates `.lnk` files on Windows using `pywin32`
  - [ ] Validates source path exists before creation
  - [ ] Checks if destination exists (returns status, no auto-overwrite)
  - [ ] Returns `ShortcutResult` with success/error info
  - [ ] Unit tests pass (mocked filesystem on CI)

---

## Phase 3: TUI Implementation

### 3.1 Create Base Textual App
- **Priority:** P1 (High)
- **Estimate:** 2 hours
- **Dependencies:** 1.1
- **Acceptance Criteria:**
  - [ ] App launches with `python -m shortcut_maker`
  - [ ] Header displays "Shortcut Maker"
  - [ ] Footer shows keybindings (Quit, Help)
  - [ ] Basic TCSS styling applied

### 3.2 Implement Path Input Widget
- **Priority:** P1 (High)
- **Estimate:** 3 hours
- **Dependencies:** 3.1, 2.2
- **Acceptance Criteria:**
  - [ ] Multi-line text area for path input
  - [ ] Placeholder text shows example format
  - [ ] Submit button triggers parsing
  - [ ] Parsing errors displayed inline

### 3.3 Implement Naming Dialog
- **Priority:** P1 (High)
- **Estimate:** 3 hours
- **Dependencies:** 3.2
- **Acceptance Criteria:**
  - [ ] Modal dialog for each path shows source and proposed name
  - [ ] Input field allows custom name entry
  - [ ] "Apply Default to All" button skips remaining dialogs
  - [ ] "Skip" button omits current path
  - [ ] "Create" button confirms and proceeds

### 3.4 Implement Status/Results Panel
- **Priority:** P1 (High)
- **Estimate:** 2 hours
- **Dependencies:** 3.3, 2.3
- **Acceptance Criteria:**
  - [ ] Progress bar during batch creation
  - [ ] Success/failure status for each shortcut
  - [ ] Summary at end: "Created X shortcuts, Y failed"
  - [ ] Error details expandable

---

## Phase 4: Integration & Polish

### 4.1 Wire All Components Together
- **Priority:** P0 (Critical)
- **Estimate:** 2 hours
- **Dependencies:** 3.1-3.4, 2.1-2.3
- **Acceptance Criteria:**
  - [ ] End-to-end flow works: input → parse → name → create → result
  - [ ] Error states handled gracefully at each step
  - [ ] No unhandled exceptions reach user

### 4.2 Implement Overwrite Confirmation
- **Priority:** P1 (High)
- **Estimate:** 1 hour
- **Dependencies:** 4.1
- **Acceptance Criteria:**
  - [ ] If destination exists, prompt user: "Overwrite? [Y/n]"
  - [ ] "No" skips that shortcut
  - [ ] "Yes" removes existing and creates new

### 4.3 Add Help Screen
- **Priority:** P2 (Medium)
- **Estimate:** 1 hour
- **Dependencies:** 3.1
- **Acceptance Criteria:**
  - [ ] Pressing `?` or F1 shows help modal
  - [ ] Documents supported input formats
  - [ ] Explains shortcut types per OS

---

## Phase 5: Testing & Validation

### 5.1 Unit Test Suite
- **Priority:** P0 (Critical)
- **Estimate:** 3 hours
- **Dependencies:** 2.1-2.3
- **Acceptance Criteria:**
  - [ ] `test_parser.py`: All parsing formats covered
  - [ ] `test_detector.py`: Platform detection mocked
  - [ ] `test_shortcuts.py`: Shortcut creation mocked
  - [ ] Coverage ≥ 80%

### 5.2 Integration Tests
- **Priority:** P1 (High)
- **Estimate:** 2 hours
- **Dependencies:** 4.1
- **Acceptance Criteria:**
  - [ ] Full workflow test with temp directories
  - [ ] Both symlink and `.lnk` creation tested (on respective OS)

### 5.3 Manual Cross-Platform Testing
- **Priority:** P1 (High)
- **Estimate:** 2 hours
- **Dependencies:** 5.1, 5.2
- **Acceptance Criteria:**
  - [ ] Tested on Windows 10/11 (PowerShell, CMD, Windows Terminal)
  - [ ] Tested on Ubuntu 22.04+ (bash, zsh)
  - [ ] Tested on WSL2 (bash, zsh in Windows Terminal)
  - [ ] 100+ paths batch test passes without errors

---

## Phase 6: Documentation & Finalization

### 6.1 Write README.md
- **Priority:** P1 (High)
- **Estimate:** 1 hour
- **Dependencies:** 4.1
- **Acceptance Criteria:**
  - [ ] Installation instructions (pip, pipx)
  - [ ] Usage examples with screenshots
  - [ ] Supported platforms listed
  - [ ] Input format examples

### 6.2 Update project.md
- **Priority:** P2 (Medium)
- **Estimate:** 30 minutes
- **Dependencies:** 6.1
- **Acceptance Criteria:**
  - [ ] `openspec/project.md` reflects actual tech stack and conventions

### 6.3 Final Code Review
- **Priority:** P1 (High)
- **Estimate:** 1 hour
- **Dependencies:** All above
- **Acceptance Criteria:**
  - [ ] Code formatted with black/ruff
  - [ ] No lint errors
  - [ ] All tests passing
  - [ ] No hardcoded paths or credentials

---

## Definition of Done (Global)

- [ ] Tool launches successfully on Windows 10+, Ubuntu 22.04+, and WSL2
- [ ] Handles 100+ paths in batch without errors
- [ ] Correctly creates `.lnk` files on Windows and symlinks on Linux
- [ ] Provides clear error messages for invalid paths
- [ ] Prompts before overwriting existing shortcuts
- [ ] Does not require sudo/admin for typical operations
- [ ] All automated tests pass
- [ ] README.md complete with usage examples

---

## Estimated Total Effort

| Phase | Hours |
|:------|------:|
| Phase 1: Setup | 1.5 |
| Phase 2: Core Logic | 9 |
| Phase 3: TUI | 10 |
| Phase 4: Integration | 4 |
| Phase 5: Testing | 7 |
| Phase 6: Documentation | 2.5 |
| **Total** | **34 hours** |
