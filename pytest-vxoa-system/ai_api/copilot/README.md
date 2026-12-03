# GitHub Copilot Setup Guide

## Setup Instructions

To enable GitHub Copilot with custom instructions for API and test generation, copy the following files to your workspace's `.github` folder:

### Files to Copy
```bash
# From your workspace root
mkdir -p .github
cp ai_api/copilot/copilot-instructions-lean.md .github/
cp -r ai_api/copilot/guides .github/
```

### Folder Structure
After copying, your `.github` folder should look like:
```
.github/
├── copilot-instructions-lean.md
└── guides/
    ├── api-generation.md
    ├── coding-standards.md
    ├── framework-reference.md
    ├── quick-reference.md
    └── test-generation.md
```

## Configure Paths (Required)

After copying files, **update the paths** in `.github/copilot-instructions-lean.md` to match your workspace:

1. Open `.github/copilot-instructions-lean.md`
2. Find the **User Configuration** section near the top
3. Update these paths with your actual workspace paths:

```yaml
pytest-vxoa-system_path: /your/path/to/pytest-vxoa-system
pytest-tools-lib_path: /your/path/to/pytest-tools-lib
python: /your/path/to/python_venv/bin/python
```

**Example:**
```yaml
pytest-vxoa-system_path: /home/yourname/git/pytest-vxoa-system_9.3_ai/pytest-vxoa-system
pytest-tools-lib_path: /home/yourname/git/pytest-tools-lib
python: /home/yourname/git/venv_pytest_python_3.8/bin/python
```

**Why this matters**: Copilot uses these paths to run generator scripts and access testbed configurations.

## Usage Tags

Use these tags in your prompts to activate specific instructions:

- **`[API]`** - For API wrapper creation
- **`[TEST]`** - For test case generation
- **`[API] [TEST]`** - For both API and test generation

### Examples

**Generate API wrapper:**
```
[API] Create API wrapper for BGP configuration endpoints
```

**Generate test cases:**
```
[TEST] Generate test cases for VLAN configuration
```

**Generate both:**
```
[API] [TEST] Create API wrapper and tests for OSPF module
```

## Working with Test Plan Documents

If you have test plans in DOCX format, here are two ways to use them with Copilot:

### Option 1: Simple Text Export (No Tools Required)

1. **Export to text:**
   - Open your DOCX test plan in Word
   - **File → Save As** → Choose **Plain Text (.txt)**

2. **Use with Copilot Chat:**
   - Click **+** to attach the `.txt` file
   - Open the original DOCX in Word
   - Copy images **one at a time** (bulk selection doesn't work)
   - Right-click each image → **Copy** → **Paste** into Copilot Chat

3. **Generate tests:**
   ```
   [TEST] Generate pytest tests from this test plan and screenshots
   ```

### Option 2: Convert to Markdown (With OCR)

Same workflow, but includes OCR text extraction from images:

**Setup once:**
```bash
cd ai_api/utils/docx_to_markdown
./setup.sh  # Installs tesseract-ocr (requires sudo)
```

**Convert:**
```bash
python convert_docx.py "Your Test Plan.docx"
# Creates: Your Test Plan.md + Your Test Plan_images/
```

**Use with Copilot Chat:**
- Attach the `.md` file (includes OCR-extracted text)
- Copy/paste images from Word (same as Option 1)

**Benefits over plain text:**
- OCR extracts text from screenshots automatically
- Preserves markdown formatting (tables, headings, bold/italic)


See `ai_api/utils/docx_to_markdown/README.md` for details.

## Additional Resources

- See `prompts.md` for standard prompt templates
- Check `guides/` folder for detailed documentation
- Refer to `coding-standards.md` for code conventions

## Notes

- **⚠️ Important**: Update paths in `.github/copilot-instructions-lean.md` (see "Configure Paths" section above)
- Ensure GitHub Copilot is enabled in your workspace
- The instructions will be automatically loaded from `.github` folder
- Keep the files updated from the source when changes are made
- Verify paths point to your actual workspace locations before generating APIs or tests
