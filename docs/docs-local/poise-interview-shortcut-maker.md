# POISE Interview: Python TUI Shortcut Maker

**Change Identifier:** `create-tui-shortcut-maker`
**Date:** 2026-01-14
**Domain Context:** SOFTWARE/CODE

---

## 📋 Your Answers Required

Please answer each question below. Replace the `[YOUR ANSWER]` placeholders with your responses.

---

### 1. Intent & Objectives (For `proposal.md`)

**Q1.1: Distribution Model**
Is this intended for **personal developer use** (script) or as a **distributable CLI tool** (e.g., installable via `pipx`)?

> Personal use

**Q1.2: Shortcut Type Behavior**
- On **Windows**, "shortcut" usually means a `.lnk` file.
- On **Linux** (bash/zsh), "shortcut" usually means a **symbolic link** (`symlink`).

Should the tool automatically detect the OS and create the appropriate type (`.lnk` vs symlink), or do you have a specific format in mind for Linux (like `.desktop` files)?

> Yes, it should detect the OS and the terminal type to avoid errors and mistakes between them when executing the shortcut tool.

---

### 2. Constraints & Boundaries (For `design.md`)

**Q2.1: TUI Library Preference**
Do you have a preference for the TUI framework?

| Option | Description |
|:-------|:------------|
| **A** | **Textual/Rich** - Modern, beautiful, mouse support *(Recommended)* |
| **B** | `curses` / standard library - Lightweight, but basic UI |

> A

**Q2.2: Third-Party Dependencies**
Are there any restrictions on using 3rd party libraries (like `pywin32` for Windows shortcuts)?

> No restrictiosn, use the best libraries to make the best tool.

**Q2.3: Anti-Patterns**
What should the tool **NOT** do? (e.g., overwrite existing shortcuts without warning, require sudo, etc.)

> overwrite existing shortcuts without warning, require sudo, etc. Suggest the standard way to handle these and extreme cases.

---

### 3. Output Specifications (For `specs/`)

**Q3.1: Input Parsing**
You mentioned inputs like `""`, `[]`, `{}`.

- Should the tool support **batch processing** (e.g., pasting a raw list from Python/JSON directly)?
- Example formats you want supported:
  - `"/path/one", "/path/two"`
  - `["/path/one", "/path/two"]`
  - `{"/path/one", "/path/two"}`

> Yes, it should support batch processing and the formats mentioned above. We need to decide a format that is easy to use and understand for the user and for the tool and the OS/Terminal too. We need to define the format and ecapsulation of the inputs and outputs, as well as the specific format each OS/Terminal expects for the shortcuts and tool execution, specifically the paths distintion between "/", "\" and the blanc spaces and how to handle them.

**Q3.2: Shortcut Naming**
Should the shortcut inherit the **exact name** of the source file/folder, or should the tool **prompt for a custom name** for each?

> Prompt for a custom name for each shortcut, but also allow the user to specify a default name for all shortcuts.

**Q3.3: Key Scenario (Happy Path)**
Complete this scenario:

- **GIVEN** a user launches the tool in a target directory
- **WHEN** they input paths like `"/home/user/docs/report.pdf", "/home/user/projects/myapp"`
- **THEN** [DESCRIBE EXPECTED OUTCOME]

> Suggest the best way to handle this scenario and the expected outcome.

---

### 4. Verification (For `tasks.md`)

**Q4.1: Cross-Platform Testing**
Since this is cross-platform, should verification tasks include testing on:
- [ ] Windows environment
- [ ] Linux/WSL environment
- [ ] Both

> Yes, both, as well as the different terminals on each OS, CMd, PowerShell, Windows Terminal, Ubuntu Terminal, zsh, bash, etc.

**Q4.2: Definition of Done**
What criteria must be met for this tool to be considered "finished"?
(e.g., "Works on Windows 10+, Ubuntu 22.04+, handles 100+ paths without errors")

> Exactly those. But we need to consider edge cases and extreme cases too.

---

## ✅ When Complete

After you fill in all answers above, **save this file** and let me know. I will then generate the **Final Execution Command** for the OpenSpec workflow.
