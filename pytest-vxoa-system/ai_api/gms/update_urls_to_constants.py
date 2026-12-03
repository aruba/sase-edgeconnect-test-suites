"""
Script to automatically update hardcoded URLs to use GmsRestURL constants
"""
import os
import re
from pathlib import Path
from collections import defaultdict

# Directory paths
SCRIPT_DIR = Path(__file__).parent
AI_COMMON_GMS_DIR = SCRIPT_DIR
GMSRESTSESSION_FILE = SCRIPT_DIR.parent / "common" / "gmsrestsession.py"

# Files to skip
SKIP_FILES = {"parse_swagger.py", "generate_rest_files.py", "example_usage.py", 
              "update_urls_to_constants.py", "__init__.py", "README.md"}

def extract_gmsresturl_constants():
    """Extract all URL constants from GmsRestURL class"""
    url_to_const = {}
    const_to_url = {}
    
    with open(GMSRESTSESSION_FILE, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Find the GmsRestURL class
    class_match = re.search(r'class GmsRestURL\(object\):(.+?)(?=\n\nclass |\n\ndef |\Z)', content, re.DOTALL)
    if not class_match:
        print("ERROR: Could not find GmsRestURL class")
        return {}, {}
    
    class_content = class_match.group(1)
    
    # Extract constants: CONSTANT_NAME = "url_value"
    pattern = r'^\s+([A-Z_][A-Z0-9_]*)\s*=\s*["\']([^"\']+)["\']'
    matches = re.findall(pattern, class_content, re.MULTILINE)
    
    for const_name, url_value in matches:
        const_to_url[const_name] = url_value
        # Store multiple variants for matching
        url_to_const[url_value] = const_name
        # Also store without query params
        base_url = url_value.split('?')[0]
        if base_url != url_value and base_url not in url_to_const:
            url_to_const[base_url] = const_name
    
    print(f"Found {len(const_to_url)} existing URL constants in GmsRestURL")
    return url_to_const, const_to_url

def find_best_constant_match(url, url_to_const):
    """Find the best matching constant for a given URL"""
    # Try exact match
    if url in url_to_const:
        return url_to_const[url]
    
    # Try without leading slash
    url_no_slash = url.lstrip('/')
    if url_no_slash in url_to_const:
        return url_to_const[url_no_slash]
    
    # Try with leading slash
    if not url.startswith('/'):
        url_with_slash = '/' + url
        if url_with_slash in url_to_const:
            return url_to_const[url_with_slash]
    
    return None

def create_constant_name(url):
    """Generate a constant name from a URL"""
    # Remove leading/trailing slashes
    clean_url = url.strip('/')
    
    # Replace slashes and special characters with underscokes
    const_name = clean_url.upper()
    const_name = re.sub(r'[/\-]', '_', const_name)
    const_name = re.sub(r'[^A-Z0-9_]', '_', const_name)
    const_name = re.sub(r'_+', '_', const_name)  # Remove duplicate underscores
    const_name = const_name.strip('_')
    
    return const_name

def update_file(file_path, url_to_const):
    """Update a single file to use GmsRestURL constants"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            original_content = f.read()
    except Exception as e:
        print(f"Error reading {file_path.name}: {e}")
        return 0, {}
    
    content = original_content
    
    # Check if file needs updating (has hardcoded URLs)
    url_pattern = r'^\s*url\s*=\s*"(/[^"]+)"'
    matches = list(re.finditer(url_pattern, content, re.MULTILINE))
    
    if not matches:
        return 0, {}  # No hardcoded URLs found
    
    # Update import statement to include GmsRestURL
    import_pattern = r'from api\.common\.gmsrestsession import \(([^)]+)\)'
    import_match = re.search(import_pattern, content, re.DOTALL)
    
    if import_match:
        imports = import_match.group(1)
        if 'GmsRestURL' not in imports:
            # Add GmsRestURL to imports
            new_imports = imports.rstrip() + ',\n    GmsRestURL'
            content = content.replace(import_match.group(0), 
                                    f'from api.common.gmsrestsession import ({new_imports}\n)')
    
    updated_count = 0
    missing_urls = {}
    
    # Build replacement map
    replacements = []
    for match in matches:
        url = match.group(1)
        const_name = find_best_constant_match(url, url_to_const)
        
        if not const_name:
            # Generate new constant name
            const_name = create_constant_name(url)
            missing_urls[url] = const_name
        
        # Record replacement
        old_text = match.group(0)
        new_text = old_text.replace(f'"{url}"', f'GmsRestURL.{const_name}')
        replacements.append((match.start(), match.end(), new_text))
        updated_count += 1
    
    # Apply replacements in reverse order
    for start, end, new_text in reversed(replacements):
        content = content[:start] + new_text + content[end:]
    
    # Only write if changed
    if content != original_content:
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
        except Exception as e:
            print(f"Error writing {file_path.name}: {e}")
            return 0, {}
    
    return updated_count, missing_urls

def main():
    """Main function to update all files"""
    print("="*60)
    print("URL Constant Update Script")
    print("="*60)
    print()
    
    # Extract existing constants
    url_to_const, const_to_url = extract_gmsresturl_constants()
    
    if not url_to_const:
        print("ERROR: Could not extract URL constants from gmsrestsession.py")
        return
    
    # Collect all files to process
    files_to_process = []
    for file_path in sorted(AI_COMMON_GMS_DIR.glob("*.py")):
        if file_path.name not in SKIP_FILES:
            files_to_process.append(file_path)
    
    print(f"Found {len(files_to_process)} files to process\n")
    
    # Process all Python files
    total_files = 0
    total_updates = 0
    all_missing_urls = {}
    
    for file_path in files_to_process:
        updates, missing = update_file(file_path, url_to_const)
        
        if updates > 0:
            total_files += 1
            total_updates += updates
            status = f"✓ {file_path.name}: {updates} URLs replaced"
            if missing:
                status += f" ({len(missing)} new constants needed)"
            print(status)
            all_missing_urls.update(missing)
    
    print()
    print("="*60)
    print("Summary")
    print("="*60)
    print(f"Files updated: {total_files}")
    print(f"URLs replaced: {total_updates}")
    print(f"New constants needed: {len(all_missing_urls)}")
    
    if all_missing_urls:
        print("\nNew constants that need to be added to GmsRestURL:")
        for url, const_name in sorted(all_missing_urls.items()):
            print(f"  {const_name} = \"{url}\"")

if __name__ == "__main__":
    main()
