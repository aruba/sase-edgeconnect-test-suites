#!/usr/bin/env python3
"""
.docx to Markdown Converter

A simple utility to convert Word documents (.docx) to Markdown (.md) format.
Preserves text structure, tables, and adds placeholders for images.

Usage:
    python convert_docx.py test_plan.docx
    
    or
    
    python convert_docx.py test_plan.docx output_name.md

The script expects .docx files to be in the same directory.
Output .md files will be saved in the same directory.
"""

import sys
import os
import zipfile
import shutil
from pathlib import Path

# Make docx import optional - only required when script is run directly
try:
    from docx import Document
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False
    Document = None

try:
    from PIL import Image
    import pytesseract
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False


def extract_text_from_image(image_path):
    """
    Extract text from an image using OCR.
    
    Args:
        image_path: Path to the image file
    
    Returns:
        Extracted text string, or None if OCR not available
    """
    if not OCR_AVAILABLE:
        return None
    
    try:
        img = Image.open(image_path)
        # Extract text using pytesseract
        text = pytesseract.image_to_string(img)
        # Clean up the text
        text = text.strip()
        return text if text else None
    except Exception as e:
        print(f"⚠️  Warning: Could not extract text from {image_path.name}: {e}")
        return None


def extract_images_from_docx(docx_path, images_dir):
    """
    Extract all images from a DOCX file (which is actually a ZIP archive).
    Also extract text from images using OCR if available.
    
    Args:
        docx_path: Path to the .docx file
        images_dir: Directory where images should be saved
    
    Returns:
        Tuple of (image_map, text_map) where:
        - image_map: Dictionary mapping image indices to extracted filenames
        - text_map: Dictionary mapping image indices to extracted text
    """
    image_map = {}
    text_map = {}
    
    try:
        # DOCX files are ZIP archives
        with zipfile.ZipFile(docx_path, 'r') as zip_ref:
            # List all files in the media folder
            media_files = [f for f in zip_ref.namelist() if f.startswith('word/media/')]
            
            if not media_files:
                return image_map, text_map
            
            # Create images directory if it doesn't exist
            images_dir.mkdir(exist_ok=True)
            
            # Extract each image
            for idx, media_file in enumerate(sorted(media_files), 1):
                # Get the filename
                filename = Path(media_file).name
                
                # Extract to images directory
                source = zip_ref.open(media_file)
                target_path = images_dir / filename
                
                with open(target_path, 'wb') as target:
                    shutil.copyfileobj(source, target)
                
                # Map index to filename
                image_map[idx] = filename
                
                # Extract text from image using OCR
                if OCR_AVAILABLE:
                    extracted_text = extract_text_from_image(target_path)
                    if extracted_text:
                        text_map[idx] = extracted_text
                
            print(f"🖼️  Extracted {len(image_map)} image(s) to {images_dir}")
            if OCR_AVAILABLE and text_map:
                print(f"🔍 OCR extracted text from {len(text_map)} image(s)")
            
    except Exception as e:
        print(f"⚠️  Warning: Could not extract images: {e}")
    
    return image_map, text_map


def extract_docx_to_markdown(input_filename, output_filename=None):
    """
    Convert .docx file to markdown format.
    
    Args:
        input_filename: Name of the .docx file (in current directory)
        output_filename: Optional name for output .md file
    
    Returns:
        Path to the created .md file
    """
    
    # Get script directory (where .docx files should be)
    script_dir = Path(__file__).parent
    
    # Build full path for input file
    input_path = script_dir / input_filename
    
    # Check if input file exists
    if not input_path.exists():
        print(f"❌ Error: File '{input_filename}' not found in {script_dir}")
        print(f"📁 Place your .docx file in: {script_dir}")
        return None
    
    # Determine output filename
    if output_filename is None:
        output_filename = input_path.stem + ".md"
    
    output_path = script_dir / output_filename
    
    print(f"📄 Converting: {input_filename}")
    print(f"📁 Location: {script_dir}")
    
    try:
        doc = Document(input_path)
    except Exception as e:
        print(f"❌ Error reading .docx file: {e}")
        return None
    
    # Extract images from DOCX to document-specific images/ directory
    # Use document name to create unique folder (e.g., "TestPlan_images/")
    images_dir_name = f"{input_path.stem}_images"
    images_dir = script_dir / images_dir_name
    image_map, text_map = extract_images_from_docx(input_path, images_dir)
    
    # Start conversion
    output_lines = []
    image_counter = 1
    table_counter = 1
    
    # Add header
    output_lines.append(f"# {input_path.stem.replace('_', ' ').title()}")
    output_lines.append(f"\n*Converted from: {input_filename}*")
    output_lines.append(f"*Conversion date: {Path(output_path).stat().st_mtime if output_path.exists() else 'N/A'}*\n")
    output_lines.append("---\n")
    
    # Process paragraphs
    for para in doc.paragraphs:
        # Handle headings
        if para.style.name.startswith('Heading'):
            level = para.style.name.replace('Heading ', '').strip()
            if level.isdigit():
                heading_level = int(level) + 1  # +1 because we already used # for title
                output_lines.append(f"\n{'#' * heading_level} {para.text}\n")
            else:
                output_lines.append(f"\n## {para.text}\n")
        
        # Handle list items
        elif para.style.name.startswith('List'):
            text = para.text.strip()
            if text:
                output_lines.append(f"- {text}")
        
        # Regular paragraphs
        elif para.text.strip():
            # Check for bold/italic formatting
            formatted_text = []
            for run in para.runs:
                text = run.text
                if run.bold and run.italic:
                    formatted_text.append(f"***{text}***")
                elif run.bold:
                    formatted_text.append(f"**{text}**")
                elif run.italic:
                    formatted_text.append(f"*{text}*")
                else:
                    formatted_text.append(text)
            
            output_lines.append(''.join(formatted_text))
        
        # Check for embedded images
        for run in para.runs:
            if run._element.xpath('.//pic:pic'):
                # Use proper markdown image syntax with reference to extracted images
                if image_counter in image_map:
                    image_filename = image_map[image_counter]
                    # Use document-specific image folder path
                    image_path = f"{images_dir_name}/{image_filename}"
                    output_lines.append(f"\n![Screenshot {image_counter}]({image_path})")
                    
                    # Add OCR extracted text as caption if available
                    if image_counter in text_map:
                        ocr_text = text_map[image_counter]
                        # Format as blockquote for better visibility
                        output_lines.append(f"\n*OCR Text from image:*")
                        output_lines.append("```")
                        output_lines.append(ocr_text)
                        output_lines.append("```\n")
                    else:
                        output_lines.append("")  # Add blank line after image
                else:
                    output_lines.append(f"\n**[📷 Screenshot {image_counter}]**")
                    output_lines.append("*[Image from original document - screenshot placeholder]*\n")
                image_counter += 1
    
    # Process tables
    if doc.tables:
        output_lines.append("\n---\n")
        output_lines.append("\n## Tables\n")
    
    for table in doc.tables:
        output_lines.append(f"\n### Table {table_counter}\n")
        
        # Convert table to markdown
        for row_idx, row in enumerate(table.rows):
            cells = [cell.text.strip().replace('\n', ' ') for cell in row.cells]
            
            # Skip empty rows
            if not any(cells):
                continue
            
            output_lines.append("| " + " | ".join(cells) + " |")
            
            # Add header separator after first row
            if row_idx == 0:
                output_lines.append("| " + " | ".join(["---"] * len(cells)) + " |")
        
        output_lines.append("")
        table_counter += 1
    
    # Write output file
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(output_lines))
    except Exception as e:
        print(f"❌ Error writing output file: {e}")
        return None
    
    # Print summary
    print(f"\n✅ Conversion successful!")
    print(f"📝 Output: {output_filename}")
    print(f"📍 Location: {output_path}")
    print(f"📷 Images found: {image_counter - 1}")
    if image_map:
        print(f"🖼️  Images extracted to: {images_dir}")
    if text_map:
        print(f"🔍 OCR text extracted from: {len(text_map)} image(s)")
    print(f"📊 Tables found: {table_counter - 1}")
    print(f"📏 Size: {output_path.stat().st_size:,} bytes")
    
    return output_path


def main():
    """Main entry point for the script."""
    
    # Check if python-docx is available
    if not DOCX_AVAILABLE:
        print("❌ Error: python-docx not installed")
        print("📦 Install it with: pip install python-docx")
        sys.exit(1)
    
    # Check OCR availability and warn if needed
    if not OCR_AVAILABLE:
        print("⚠️  Warning: OCR not available (pytesseract/Pillow not installed)")
        print("📦 Install with: pip install pytesseract Pillow")
        print("📦 Also install tesseract: sudo apt-get install tesseract-ocr (Linux)")
        print("   Continuing without OCR...\n")
    
    if len(sys.argv) < 2:
        print("Usage: python convert_docx.py <filename.docx> [output.md]")
        print("\nExample:")
        print("  python convert_docx.py test_plan.docx")
        print("  python convert_docx.py test_plan.docx my_test_plan.md")
        print("\n📁 Place your .docx files in this folder:")
        print(f"   {Path(__file__).parent}")
        sys.exit(1)
    
    input_filename = sys.argv[1]
    output_filename = sys.argv[2] if len(sys.argv) > 2 else None
    
    # Validate input filename
    if not input_filename.endswith('.docx'):
        print("⚠️  Warning: Input file should have .docx extension")
        print(f"   Got: {input_filename}")
    
    result = extract_docx_to_markdown(input_filename, output_filename)
    
    if result:
        print("\n✨ Done! You can now use the .md file with GitHub Copilot Chat")
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
