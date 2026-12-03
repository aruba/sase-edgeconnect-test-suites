# 📚 Python Documentation Generator - User Guide

## Overview

This documentation generator automatically creates comprehensive, interactive HTML documentation for Python projects. It features:

- ✨ **Auto-detection** of project structure (no hardcoded paths!)
- 🔍 **Real-time search** with highlighting
- 🌓 **Dark/Light/Auto themes**
- 🔗 **Git integration** with line-by-line source links
- 📁 **Collapsible folder tree** navigation
- 📚 **External tools library** support

---

## Quick Start

### 1. Basic Usage (Main Project Only)

```bash
cd /path/to/pytest-vxoa-system/docs
python3 generate_docs.py
```

**Generates documentation for:**
- `api/common/`, `api/cli/`, `api/appliancemanager/`, `api/gms/`
- `templates/devtest/`, `templates/gms/`, `templates/vxoa/`

**Output:** `docs/_build/index.html`

---

### 2. Include External Tools Library (Files Only)

```bash
python3 generate_docs.py --tools-path /home/jenkins/pytest-tools-lib
```

**Generates documentation for:**
- Main project folders
- **+ All `.py` files in pytest-tools-lib root directory (no subdirectories)**

---

### 3. Include External Tools Library (With Subdirectories)

```bash
python3 generate_docs.py --tools-path /home/jenkins/pytest-tools-lib --tools-include-folders
```

**Generates documentation for:**
- Main project folders
- **+ All `.py` files in pytest-tools-lib including subdirectories**

---

## Command-Line Options

### `--tools-path PATH`

Specify path to external tools library.

**Examples:**
```bash
# Absolute path
--tools-path /home/jenkins/pytest-tools-lib

# Relative path (from docs/ directory)
--tools-path ../../pytest-tools-lib

# Relative path (parent directory)
--tools-path ../pytest-tools-lib
```

**Default behavior:**
- Only `.py` files in the **root** of the tools directory are documented
- Subdirectories are **excluded** by default

---

### `--tools-include-folders`

Include subdirectories when documenting tools library.

**Usage:**
```bash
python3 generate_docs.py --tools-path /path/to/tools --tools-include-folders
```

**Effect:**
- ✅ Includes all `.py` files in subdirectories
- ✅ Maintains folder hierarchy in documentation
- ⚠️ Only works when `--tools-path` is specified

---

### `--help` or `-h`

Display detailed help information.

```bash
python3 generate_docs.py --help
```

---

## How It Works

### 1. Auto-Detection of Project Root

The script automatically detects the project structure:

```
pytest-vxoa-system/           ← Auto-detected project root
├── api/                      ← Automatically scanned
│   ├── common/
│   ├── cli/
│   ├── appliancemanager/
│   └── gms/
├── templates/                ← Automatically scanned
│   ├── devtest/
│   ├── gms/
│   └── vxoa/
└── docs/                     ← Script location
    ├── generate_docs.py      ← You are here
    └── _build/
        └── index.html        ← Generated output
```

**Key advantage:** Works anywhere you clone the repository!

---

### 2. External Tools Library Integration

When `--tools-path` is specified:

```
pytest-tools-lib/             ← External library
├── file1.py                  ← ✅ Always included
├── file2.py                  ← ✅ Always included
├── subfolder1/               ← ❌ Excluded by default
│   ├── file3.py              ← ❌ Excluded by default
│   └── file4.py              ← ❌ Excluded by default
└── subfolder2/               ← ❌ Excluded by default
    └── file5.py              ← ❌ Excluded by default
```

**With `--tools-include-folders`:**

```
pytest-tools-lib/             ← External library
├── file1.py                  ← ✅ Included
├── file2.py                  ← ✅ Included
├── subfolder1/               ← ✅ Included
│   ├── file3.py              ← ✅ Included
│   └── file4.py              ← ✅ Included
└── subfolder2/               ← ✅ Included
    └── file5.py              ← ✅ Included
```

---

## Usage Examples

### Example 1: Documentation for Developers

```bash
# Just the main project
cd /home/user/pytest-vxoa-system/docs
python3 generate_docs.py
```

**Use case:** Quick reference for project API

---

### Example 2: Complete Documentation with Tools

```bash
# Include pytest-tools-lib (files only)
python3 generate_docs.py --tools-path /home/jenkins/pytest-tools-lib
```

**Use case:** Full documentation for CI/CD integration

---

### Example 3: Full Documentation with All Subdirectories

```bash
# Include everything
python3 generate_docs.py \
    --tools-path /home/jenkins/pytest-tools-lib \
    --tools-include-folders
```

**Use case:** Comprehensive documentation for onboarding new team members

---

### Example 4: Using Relative Paths

```bash
# From any location
cd /home/user/pytest-vxoa-system/docs
python3 generate_docs.py --tools-path ../../pytest-tools-lib
```

**Use case:** Flexible path handling across different environments

---

## Output Structure

### Generated HTML Structure

```html
index.html
├── Sidebar
│   ├── Search box (real-time filtering)
│   ├── api/common (38 files)
│   ├── api/cli (7 files)
│   ├── api/appliancemanager (86 files)
│   ├── api/gms (146 files)
│   ├── templates/devtest (20 files)
│   ├── templates/gms (29 files)
│   ├── templates/vxoa (292 files)
│   └── tools-lib/pytest-tools-lib (optional)
│       ├── Root files
│       └── Subdirectories (if --tools-include-folders)
└── Content Area
    ├── Module documentation
    ├── Function signatures
    ├── Class documentation
    └── Git source links
```

---

## Features

### 🔍 Search Functionality

- **Real-time filtering** as you type
- **Highlights matches** in yellow (light mode) or amber (dark mode)
- **Searches across:**
  - Module names
  - Function names
  - Class names
  - Docstrings
  - File paths

### 🌓 Theme Support

- **Auto Mode:** Matches system theme
- **Light Mode:** Classic bright theme
- **Dark Mode:** Modern dark theme
- **Persistent:** Theme choice saved in browser

### 🔗 Git Integration

- **File-level links:** "View in Git" button for each module
- **Line-level links:** 📍 L123 links jump to specific lines
- **Direct navigation:** Opens in new tab

### 📁 Folder Navigation

- **Collapsible tree:** Click folders to expand/collapse
- **File counts:** Shows number of files per folder
- **Tooltips:** Hover for full names
- **Sticky sidebar:** Always visible while scrolling

---

## Troubleshooting

### Issue: "Folder not found" Warning

**Cause:** Specified folder doesn't exist

**Solution:**
```bash
# Verify folder exists
ls -la /home/jenkins/pytest-tools-lib

# Use correct absolute path
python3 generate_docs.py --tools-path /correct/path/to/pytest-tools-lib
```

---

### Issue: No Files in Tools Library

**Cause:** Only `.py` files are documented (excludes `__init__.py`, `.bak`)

**Solution:**
- Ensure folder contains `.py` files
- Use `--tools-include-folders` to scan subdirectories

---

### Issue: Script Not Finding Project Root

**Cause:** Script must be run from `docs/` directory or its parent

**Solution:**
```bash
# Always run from docs/ directory
cd /path/to/pytest-vxoa-system/docs
python3 generate_docs.py
```

---

## Technical Details

### Requirements

- **Python:** 3.6 or higher
- **Dependencies:** None (uses only standard library)
- **Platform:** Linux, macOS, Windows (WSL)

### Performance

- **618 modules:** ~20-30 seconds
- **+ Tools library (200 files):** ~40-50 seconds
- **Output size:** ~5-8 MB HTML file

### File Filters

**Included:**
- All `.py` files
- Functions/classes with public names (no leading `_`)
- Docstrings (first 500 characters)

**Excluded:**
- `__init__.py` files
- `.bak` backup files
- `__pycache__` directories
- Private functions/classes (starting with `_`)

---

## Best Practices

### 1. Regular Updates

```bash
# Update after major changes
python3 generate_docs.py
```

### 2. Automated Generation

```bash
# Add to CI/CD pipeline
cd docs && python3 generate_docs.py --tools-path /path/to/tools
```

### 3. Version Control

```bash
# Add to .gitignore
docs/_build/
```

### 4. Sharing Documentation

```bash
# Open generated file
xdg-open docs/_build/index.html  # Linux
open docs/_build/index.html      # macOS
```

---

## FAQ

**Q: Can I customize the Git URL?**  
A: Yes, edit `GIT_BASE_URL` and `GIT_BRANCH` constants in `generate_docs.py`

**Q: Can I exclude specific folders?**  
A: Yes, modify `main_folders` list in `generate_html()` function

**Q: Can I change the output location?**  
A: Yes, modify `output_dir` in `generate_html()` function

**Q: Does it work with Python 2?**  
A: No, requires Python 3.6+

**Q: Can I generate PDF documentation?**  
A: Not directly, but you can print HTML to PDF from browser

---

## Support

For issues or questions:
1. Check this README
2. Run `python3 generate_docs.py --help`
3. Review console output for error messages
4. Contact the SQA automation team

---
