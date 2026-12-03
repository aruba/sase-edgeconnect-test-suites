#!/bin/bash
# Setup script for DOCX to Markdown Converter with OCR support

echo "🚀 Setting up DOCX to Markdown Converter with OCR..."
echo ""

# Check if running on Linux
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    echo "📦 Installing system dependencies (tesseract-ocr)..."
    
    # Check if sudo is available
    if command -v sudo &> /dev/null; then
        sudo apt-get update
        sudo apt-get install -y tesseract-ocr
    else
        echo "⚠️  Warning: sudo not available. Please install tesseract-ocr manually:"
        echo "   apt-get install tesseract-ocr"
    fi
elif [[ "$OSTYPE" == "darwin"* ]]; then
    echo "📦 Installing system dependencies (tesseract) via homebrew..."
    if command -v brew &> /dev/null; then
        brew install tesseract
    else
        echo "⚠️  Warning: homebrew not found. Please install tesseract manually:"
        echo "   brew install tesseract"
    fi
else
    echo "⚠️  Unsupported OS: $OSTYPE"
    echo "   Please install tesseract-ocr manually for your system"
fi

echo ""
echo "📦 Installing Python dependencies..."
pip install -r requirements.txt

echo ""
echo "✅ Setup complete!"
echo ""
echo "🔍 Verifying installation..."
echo ""

# Check tesseract
if command -v tesseract &> /dev/null; then
    echo "✅ Tesseract OCR: $(tesseract --version | head -n1)"
else
    echo "❌ Tesseract OCR: Not found"
fi

# Check Python packages
python3 -c "import docx; print('✅ python-docx:', docx.__version__)" 2>/dev/null || echo "❌ python-docx: Not installed"
python3 -c "import pytesseract; print('✅ pytesseract: installed')" 2>/dev/null || echo "❌ pytesseract: Not installed"
python3 -c "import PIL; print('✅ Pillow:', PIL.__version__)" 2>/dev/null || echo "❌ Pillow: Not installed"

echo ""
echo "🎉 Ready to convert DOCX files!"
echo "   Usage: python3 convert_docx.py your_file.docx"
