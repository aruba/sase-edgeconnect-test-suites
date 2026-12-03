# DOCX to Markdown Converter with OCR

Simple utility to convert Word documents (.docx) to Markdown (.md) format for use with GitHub Copilot Chat.

## 📋 Features

- ✅ Converts text and preserves structure
- ✅ Handles headings (H1, H2, H3, etc.)
- ✅ Preserves **bold** and *italic* formatting
- ✅ Converts tables to markdown tables
- ✅ **Extracts images to organized folders**
- ✅ **OCR text extraction from images** (optional)
- ✅ Lists and bullet points support
- ✅ No path dependencies - works in current directory
- ✅ Multiple test plans supported (separate image folders per document)

## 🚀 Quick Start

### Option 1: Automated Setup (Recommended)

```bash
chmod +x setup.sh
./setup.sh
```

This will install:
- Tesseract OCR engine (system level)
- Python dependencies (python-docx, pytesseract, Pillow)

### Option 2: Manual Setup

#### 1. Install System Dependencies

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install tesseract-ocr
```

**macOS:**
```bash
brew install tesseract
```

#### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

Or manually:
```bash
pip install python-docx pytesseract Pillow
```

### 2. Place Your .docx File Here

Copy your test plan or document to this folder:
```
pytest-vxoa-system/ai_api/utils/docx_to_markdown/
```

### 3. Run Conversion

**Important:** Make sure your `.docx` file is in this directory (`ai_api/utils/docx_to_markdown/`) before running the command.

```bash
# Basic usage (auto-generates output name)
python convert_docx.py test_plan.docx

# Specify custom output name
python convert_docx.py test_plan.docx my_converted_file.md
```

### 4. Output Structure

The converter creates:
- `test_plan.md` - Markdown file
- `test_plan_images/` - Folder with extracted images
  - `image1.png`
  - `image2.png`
  - etc.

**Benefits:**
- Each test plan has its own image folder (no conflicts)
- Easy to regenerate - only that test plan's images are overwritten
- Clean organization for multiple documents

### 5. Use the Markdown File

The converted `.md` file will be in the same folder. You can now:
- Attach it to GitHub Copilot Chat
- Copilot can read OCR-extracted text from images
- Use it for test generation
- Version control it in Git
- Edit it further if needed

## 📖 Usage Examples

### Example 1: Convert Test Plan with OCR

```bash
$ python convert_docx.py "QoS-DRC Detailed Test Cases.docx"

📄 Converting: QoS-DRC Detailed Test Cases.docx
📁 Location: /path/to/docx_to_markdown
🖼️  Extracted 3 image(s) to QoS-DRC Detailed Test Cases_images
🔍 OCR extracted text from 3 image(s)

✅ Conversion successful!
📝 Output: QoS-DRC Detailed Test Cases.md
📍 Location: QoS-DRC Detailed Test Cases.md
📷 Images found: 3
🖼️  Images extracted to: QoS-DRC Detailed Test Cases_images
🔍 OCR text extracted from: 3 image(s)
📊 Tables found: 0
📏 Size: 8,456 bytes

✨ Done! You can now use the .md file with GitHub Copilot Chat
```

### Example 2: Without OCR (If Not Installed)

```bash
$ python convert_docx.py test_plan.docx

⚠️  Warning: OCR not available (pytesseract/Pillow not installed)
📦 Install with: pip install pytesseract Pillow
   Continuing without OCR...

📄 Converting: test_plan.docx
🖼️  Extracted 5 image(s) to test_plan_images

✅ Conversion successful!
📷 Images found: 5
📊 Tables found: 2
```

### Example 3: Custom Output Name

```bash
$ python convert_docx.py long_test_name.docx test_plan.md

✅ Conversion successful!
📝 Output: test_plan.md
```

## 📝 What Gets Converted?

| Element | Markdown Output | Notes |
|---------|----------------|-------|
| Heading 1 | `## Heading` | Top-level doc title becomes `#` |
| Heading 2 | `### Heading` | |
| Bold text | `**bold**` | |
| Italic text | `*italic*` | |
| Tables | Markdown tables with `|` separators | |
| Images | `![Screenshot N](path/to/image.png)` | **Extracted & OCR processed** |
| Lists | `- List item` | |
| Paragraphs | Plain text with line breaks | |

## 🔍 OCR Features

When OCR is enabled (pytesseract + tesseract installed), the converter:

1. **Extracts images** from DOCX to `{document_name}_images/` folder
2. **Runs OCR** on each image to extract visible text
3. **Embeds text** in markdown as code blocks below images

**Example output:**
```markdown
![Screenshot 1](QoS-DRC Detailed Test Cases_images/image1.png)

*OCR Text from image:*
```
Realtime Charts
Traffic: All
Inbound WAN Rate bps
```
```

This allows GitHub Copilot to "understand" the content of screenshots!

## 🔧 Troubleshooting

### "python-docx not installed"

```bash
pip install python-docx
```

### "OCR not available" Warning

If you see this warning, OCR features won't work but image extraction still works.

**To enable OCR:**

1. Install system dependency:
   ```bash
   sudo apt-get install tesseract-ocr  # Ubuntu/Debian
   # or
   brew install tesseract  # macOS
   ```

2. Install Python packages:
   ```bash
   pip install pytesseract Pillow
   ```

3. Verify:
   ```bash
   tesseract --version
   ```

### "tesseract: command not found"

The Python package is installed but system package is missing:

```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install tesseract-ocr

# macOS
brew install tesseract
```

### "File not found"

Make sure your .docx file is in the same folder as `convert_docx.py`:

```bash
ls *.docx  # Check if your file is here
```

### Images Don't Render in Markdown Viewer

Make sure the images folder exists alongside the .md file:
```
QoS-DRC Detailed Test Cases.md
QoS-DRC Detailed Test Cases_images/
    ├── image1.png
    ├── image2.png
    └── image3.png
```

## 🎯 Next Steps

After conversion:

1. **Review the .md file** - Open it in VS Code and check formatting
2. **Add image descriptions** - Replace placeholders with descriptions if needed
3. **Use with Copilot** - Attach the .md file to Copilot Chat
4. **Generate tests** - Ask Copilot to generate pytest code from test cases

## 📁 File Structure

```
docx_to_markdown/
├── convert_docx.py                          # Conversion script
├── setup.sh                                 # Automated setup script
├── requirements.txt                         # Python dependencies
├── README.md                                # This file
│
├── QoS-DRC Detailed Test Cases.docx         # Input DOCX files
├── QoS-DRC Detailed Test Cases.md           # Generated markdown
├── QoS-DRC Detailed Test Cases_images/      # Extracted images (auto-created)
│   ├── image1.png
│   ├── image2.png
│   └── image3.png
│
├── Another_Test_Plan.docx                   # Another test plan
├── Another_Test_Plan.md                     # Its markdown
└── Another_Test_Plan_images/                # Its images (separate folder)
    ├── image1.png
    └── image2.png
```

**Key Benefits:**
- Each test plan has its own image folder (no conflicts)
- Regenerating a test plan only affects its own images
- Clean and organized structure

## 💡 Tips

1. **Keep files organized** - Use descriptive names like `ESW-1381_test_plan.docx`
2. **Version control .md files** - They're text files, perfect for Git
3. **Include image folders in Git** - Images help Copilot understand test context
4. **OCR improves Copilot accuracy** - Extracted text from screenshots helps test generation
5. **Multiple test plans** - Each gets its own image folder automatically
6. **Regenerate safely** - Re-running only overwrites that test plan's files

## 🎯 Using with GitHub Copilot Chat

### Best Practice Workflow (Recommended)

This workflow gives Copilot both text structure and visual context for best results:

1. **Convert the test plan:**
   ```bash
   python convert_docx.py test_plan.docx
   ```

2. **In GitHub Copilot Chat:**
   - Click **+** button to attach `test_plan.md` file
   - Open images from `test_plan_images/` folder
   - Right-click each image → **Copy** → **Paste** into chat
   - You can paste multiple images sequentially

3. **Ask Copilot:**
   ```
   Generate pytest tests from this test plan and screenshots
   ```

**Why this works best:**
- ✅ Markdown file provides structured test plan text
- ✅ Images give visual context (UI screenshots, diagrams)
- ✅ Copilot can analyze both text and images together
- ✅ Results in more accurate and complete test generation

**Note:** Right-click → "Add file to chat" doesn't work reliably for PNG files. Use Copy/Paste instead.

### Alternative: Text-Only Workflow

If screenshots aren't critical:

1. Convert: `python convert_docx.py test_plan.docx`
2. Attach: `test_plan.md` to Copilot Chat
3. Generate: "Generate pytest test cases from this test plan"

### Automated Workflow (Future)

Could integrate with existing test generation scripts in `ai_api/utils/`:
- `generate_edgeconnect_api_modules.py`
- `generate_gms_api_modules.py`

## 📞 Support

For issues or questions, check:
- Python version: `python --version` (requires 3.6+)
- Package installed: `pip show python-docx`
- File permissions: `ls -la *.docx`

---
*Created as part of pytest-vxoa-system test automation framework*
