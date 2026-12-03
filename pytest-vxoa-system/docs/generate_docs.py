#!/usr/bin/env python3
"""
Hierarchical Documentation Generator for Python Projects

This script generates comprehensive HTML documentation for Python projects by parsing
Python files using AST (Abstract Syntax Tree) and creating an interactive, searchable
documentation website with folder structure navigation.

Features:
    - Auto-detects project root (relative to script location)
    - Supports main project folders (api/, templates/) automatically
    - Optional external tools library documentation via --tools-path
    - Dark/Light theme support
    - Real-time search with highlighting
    - Git repository integration for source code links
    - Collapsible folder tree navigation

Usage:
    Basic (auto-detect project folders):
        python generate_docs.py
    
    With external tools library (files only):
        python generate_docs.py --tools-path /path/to/pytest-tools-lib
    
    With external tools library (include subdirectories):
        python generate_docs.py --tools-path /path/to/pytest-tools-lib --tools-include-folders
    
    Show help:
        python generate_docs.py --help

Arguments:
    --tools-path PATH           Path to external tools library (e.g., pytest-tools-lib)
    --tools-include-folders     Include subdirectories in tools library (default: files only)
    --help, -h                  Show this help message and exit

Examples:
    1. Generate docs for main project only:
       $ python generate_docs.py
    
    2. Generate docs including external tools (files only):
       $ python generate_docs.py --tools-path /home/user/pytest-tools-lib
    
    3. Generate docs including external tools with subdirectories:
       $ python generate_docs.py --tools-path ../pytest-tools-lib --tools-include-folders

Output:
    - Generated HTML file: docs/_build/index.html
    - Open in browser to view interactive documentation
"""

import os
import sys
import ast
import argparse
from pathlib import Path
import html as html_module
from collections import defaultdict

# Git Repository Configuration - Main Project
GIT_BASE_URL = "https://git.example.com/projects/SQA/repos/pytest-vxoa-system/browse/"
GIT_BRANCH = "?at=refs%2Fheads%2Frelease%2F9.3"

# Git Repository Configuration - Tools Library
GIT_TOOLS_BASE_URL = "https://git.example.com/projects/SQA/repos/pytest-tools-lib/browse/"
GIT_TOOLS_BRANCH = "?at=refs%2Fheads%2Ftest_tools"

def print_help():
    """Print detailed help information."""
    help_text = """
╔══════════════════════════════════════════════════════════════════════════════╗
║                  Python Documentation Generator - Help                        ║
╚══════════════════════════════════════════════════════════════════════════════╝

DESCRIPTION:
    Generates comprehensive HTML documentation for Python projects with interactive
    search, dark/light themes, and Git integration.

USAGE:
    python generate_docs.py [OPTIONS]

OPTIONS:
    --tools-path PATH
        Path to external tools library directory (e.g., pytest-tools-lib).
        By default, only Python files in the root of this directory are documented.
        Example: --tools-path /home/user/pytest-tools-lib
        Example: --tools-path ../pytest-tools-lib

    --tools-include-folders
        Include subdirectories when documenting the tools library.
        Only effective when used with --tools-path.
        Default: Disabled (only root-level files are documented)

    --help, -h
        Show this help message and exit.

EXAMPLES:
    1. Basic usage (main project only):
       $ python generate_docs.py
       
       Generates documentation for:
       - api/common/, api/cli/, api/appliancemanager/, api/gms/
       - templates/devtest/, templates/gms/, templates/vxoa/

    2. Include external tools library (files only):
       $ python generate_docs.py --tools-path /home/jenkins/pytest-tools-lib
       
       Generates documentation for main project + tools library root files

    3. Include external tools library with subdirectories:
       $ python generate_docs.py --tools-path ../pytest-tools-lib --tools-include-folders
       
       Generates documentation for main project + all tools library files

PROJECT STRUCTURE:
    The script auto-detects the project root by:
    1. Finding the location of generate_docs.py
    2. Moving one level up to reach the project root
    3. Scanning api/ and templates/ folders

    No hardcoded paths - works anywhere the repository is cloned!

OUTPUT:
    📄 File: docs/_build/index.html
    🌐 Opens automatically in browser after generation

FEATURES:
    ✨ Auto-detection of project structure
    ✨ Optional external tools library support
    ✨ Real-time search with highlighting
    ✨ Dark/Light/Auto theme modes
    ✨ Git repository integration
    ✨ Collapsible folder tree navigation
    ✨ Line-by-line source code links

REQUIREMENTS:
    - Python 3.6+
    - No external dependencies (uses only standard library)

═══════════════════════════════════════════════════════════════════════════════
"""
    print(help_text)
    sys.exit(0)

def parse_arguments():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description='Generate comprehensive HTML documentation for Python projects',
        add_help=False,  # We'll handle help ourselves
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        '--tools-path',
        type=str,
        default=None,
        help='Path to external tools library directory (e.g., pytest-tools-lib)'
    )
    
    parser.add_argument(
        '--tools-include-folders',
        action='store_true',
        default=False,
        help='Include subdirectories in tools library (default: files only)'
    )
    
    parser.add_argument(
        '--help', '-h',
        action='store_true',
        help='Show detailed help message'
    )
    
    args = parser.parse_args()
    
    if args.help:
        print_help()
    
    return args

def generate_git_url(file_path, line_number=None, is_tools_lib=False):
    """Generate Git URL for a file and optionally a specific line number.
    
    Args:
        file_path (str): Relative path to the file from project root.
        line_number (int, optional): Specific line number to link to.
        is_tools_lib (bool): Whether this is a tools library file (uses different repo).
    
    Returns:
        str: Complete Git URL with branch and line anchor.
    """
    if is_tools_lib:
        # For tools-lib, remove the 'pytest-tools-lib/' prefix but keep subdirectories
        # Example: 'pytest-tools-lib/testbeds_dashboard/app.py' -> 'testbeds_dashboard/app.py'
        if '/' in file_path:
            # Split path and remove first part (pytest-tools-lib)
            path_parts = file_path.split('/', 1)
            if len(path_parts) > 1:
                relative_path = path_parts[1]  # Everything after 'pytest-tools-lib/'
            else:
                relative_path = Path(file_path).name  # Just filename if no subdirs
        else:
            relative_path = Path(file_path).name
        
        url = f"{GIT_TOOLS_BASE_URL}{relative_path}{GIT_TOOLS_BRANCH}"
    else:
        url = f"{GIT_BASE_URL}{file_path}{GIT_BRANCH}"
    
    if line_number:
        url += f"#{line_number}"
    return url

HTML_START = r"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>VXOA System API Documentation</title>
<style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}

/* Disable all transitions when switching themes for performance */
.theme-transitioning * {{
    transition: none !important;
}}

html {{ 
    overflow-y: auto;
    overflow-x: hidden;
    scroll-behavior: smooth;
    height: 100%;
}}
body {{ 
    overflow-x: hidden;
    min-height: 100vh;
    height: 100%;
    font-family: system-ui, -apple-system, sans-serif; 
    line-height: 1.6; 
    color: var(--text-primary); 
    background: var(--bg-primary);
    transition: background-color 0.3s ease, color 0.3s ease;
    width: 100%;
}}

/* Custom Scrollbar Styles - Light Mode */
::-webkit-scrollbar {{
    width: 12px;
    height: 12px;
}}

::-webkit-scrollbar-track {{
    background: #f1f1f1;
    border-radius: 10px;
}}

::-webkit-scrollbar-thumb {{
    background: #888;
    border-radius: 10px;
    border: 2px solid #f1f1f1;
}}

::-webkit-scrollbar-thumb:hover {{
    background: #555;
}}

/* Firefox Scrollbar - Light Mode */
* {{
    scrollbar-width: thin;
    scrollbar-color: #888 #f1f1f1;
}}

/* Light Mode Colors (Default) */
:root {{
    --bg-primary: #f5f5f5;
    --bg-secondary: #ffffff;
    --bg-tertiary: #f9f9f9;
    --bg-code: #2d2d2d;
    --text-primary: #333333;
    --text-secondary: #555555;
    --text-tertiary: #666666;
    --text-muted: #888888;
    --text-code: #f8f8f2;
    --border-color: #e0e0e0;
    --border-light: #f1f1f1;
    --hover-bg: #f0f0f0;
    --shadow: rgba(0,0,0,0.1);
    --shadow-strong: rgba(0,0,0,0.3);
    --gradient-start: #667eea;
    --gradient-end: #764ba2;
    --primary-color: #667eea;
    --primary-dark: #5568d3;
    --secondary-color: #764ba2;
    --accent-color: #fbbf24;
    --accent-text: #78350f;
    --badge-bg: #fbbf24;
    --badge-text: #78350f;
    --highlight-bg: #fef08a;
    --highlight-text: #713f12;
    --stats-bg: #f0f7ff;
    --clear-btn: #999999;
    --file-path-color: #4a5568;
    --file-path-icon: #667eea;
    --module-title: #667eea;
    --link-color: #2563eb;
    --link-hover: #1d4ed8;
}}

/* Dark Mode Colors */
[data-theme="dark"] {{
    --bg-primary: #1a1a1a;
    --bg-secondary: #2d2d2d;
    --bg-tertiary: #3a3a3a;
    --bg-code: #1e1e1e;
    --text-primary: #e0e0e0;
    --text-secondary: #c0c0c0;
    --text-tertiary: #a0a0a0;
    --text-muted: #808080;
    --text-code: #f8f8f2;
    --border-color: #404040;
    --border-light: #353535;
    --hover-bg: #3a3a3a;
    --shadow: rgba(0,0,0,0.3);
    --shadow-strong: rgba(0,0,0,0.6);
    --gradient-start: #667eea;
    --gradient-end: #764ba2;
    --primary-color: #7c8ef7;
    --primary-dark: #667eea;
    --secondary-color: #8a5bb8;
    --accent-color: #fbbf24;
    --accent-text: #fef3c7;
    --badge-bg: #d97706;
    --badge-text: #fef3c7;
    --highlight-bg: #854d0e;
    --highlight-text: #fef3c7;
    --stats-bg: #2a3f5f;
    --clear-btn: #a0a0a0;
    --file-path-color: #94a3b8;
    --file-path-icon: #7c8ef7;
    --module-title: #9aa5ff;
    --link-color: #60a5fa;      /* Lighter blue for dark mode links */
    --link-hover: #93c5fd;      /* Even lighter blue on hover */
}}

/* Dark Mode Scrollbar */
[data-theme="dark"] ::-webkit-scrollbar-track {{
    background: #2d2d2d;
}}

[data-theme="dark"] ::-webkit-scrollbar-thumb {{
    background: #666;
    border-color: #2d2d2d;
}}

[data-theme="dark"] ::-webkit-scrollbar-thumb:hover {{
    background: #888;
}}

/* Firefox Scrollbar - Dark Mode */
[data-theme="dark"] * {{
    scrollbar-color: #666 #2d2d2d;
}}

.header {{ 
    background: linear-gradient(135deg, var(--gradient-start) 0%, var(--gradient-end) 100%); 
    color: white; 
    padding: 2rem; 
    box-shadow: 0 2px 10px var(--shadow); 
    position: relative; 
    width: 100%;
}}
.header h1 {{ font-size: 2.5rem; margin-bottom: 0.5rem; word-wrap: break-word; }}
.header-stats {{ font-size: 0.9rem; opacity: 0.9; margin-top: 0.5rem; }}
.theme-switcher {{ position: absolute; top: 2rem; right: 2rem; display: flex; align-items: center; gap: 0.5rem; }}
.theme-switcher label {{ font-size: 0.9rem; opacity: 0.9; }}
.theme-switcher select {{ padding: 0.5rem 0.75rem; border-radius: 6px; border: 2px solid rgba(255,255,255,0.3); background: rgba(255,255,255,0.2); color: white; font-size: 0.9rem; cursor: pointer; backdrop-filter: blur(10px); }}
.theme-switcher select:hover {{ background: rgba(255,255,255,0.3); }}
.theme-switcher select option {{ background: var(--bg-secondary); color: var(--text-primary); }}
.container {{ 
    max-width: 100%; 
    width: 100%;
    margin: 0 auto; 
    padding: 1rem; 
    display: flex; 
    gap: 1.5rem; 
    align-items: flex-start;
    min-height: calc(100vh - 200px);
}}
.sidebar {{ 
    position: relative;
    flex: 0 0 320px; 
    min-width: 250px; 
    max-width: 600px;
    width: 320px;
    background: var(--bg-secondary); 
    padding: 1.5rem; 
    border-radius: 8px; 
    box-shadow: 0 2px 8px var(--shadow); 
    height: calc(100vh - 2rem); 
    max-height: calc(100vh - 2rem); 
    display: flex; 
    flex-direction: column; 
    transition: background-color 0.3s ease;
    overflow: hidden;
    z-index: 10;
}}
.sidebar-wrapper {{
    position: -webkit-sticky;
    position: sticky;
    top: 1rem;
    align-self: flex-start;
}}
.sidebar-resizer {{
    position: absolute;
    top: 0;
    right: 0;
    width: 6px;
    height: 100%;
    cursor: ew-resize;
    background: transparent;
    z-index: 20;
    transition: background 0.2s;
}}
.sidebar-resizer:hover {{
    background: var(--primary-color);
}}
.sidebar-resizer.resizing {{
    background: var(--primary-color);
}}
.sidebar h3 {{ margin-bottom: 1rem; color: var(--primary-color); flex-shrink: 0; }}
.search-wrapper {{ position: relative; margin-bottom: 1rem; flex-shrink: 0; }}
.sidebar input {{ width: 100%; padding: 0.75rem 2.5rem 0.75rem 0.75rem; border: 2px solid var(--border-color); border-radius: 6px; box-sizing: border-box; background: var(--bg-primary); color: var(--text-primary); transition: all 0.3s ease; }}
.sidebar input:focus {{ outline: none; border-color: var(--primary-color); }}
.clear-search {{ position: absolute; right: 0.5rem; top: 50%; transform: translateY(-50%); background: transparent; border: none; color: var(--clear-btn); font-size: 1.2rem; cursor: pointer; padding: 0.25rem; width: 1.5rem; height: 1.5rem; display: none; align-items: center; justify-content: center; border-radius: 50%; transition: all 0.2s; }}
.clear-search:hover {{ background: var(--hover-bg); color: var(--primary-color); }}
.clear-search.visible {{ display: flex; }}
.sidebar-tree {{ overflow-y: auto; overflow-x: hidden; flex: 1; padding-right: 0.5rem; }}
.sidebar-tree::-webkit-scrollbar {{ width: 8px; }}
.sidebar-tree::-webkit-scrollbar-track {{ background: var(--border-light); border-radius: 4px; }}
.sidebar-tree::-webkit-scrollbar-thumb {{ background: var(--primary-color); border-radius: 4px; }}
.sidebar-tree::-webkit-scrollbar-thumb:hover {{ background: var(--primary-dark); }}
.folder {{ 
    margin-bottom: 0.5rem;
    position: relative;
}}
.folder-header {{ 
    cursor: pointer; 
    padding: 0.5rem 0.5rem 0.5rem 0.25rem; 
    border-radius: 4px; 
    display: flex; 
    align-items: center; 
    gap: 0.5rem; 
    user-select: none;
    background: var(--bg-secondary);
    position: sticky;
    top: 0;
    z-index: 5;
    box-shadow: 0 1px 2px var(--shadow);
    margin-bottom: 0.25rem;
}}
/* Nested folder headers stick below their parents when scrolling */
.folder-children .folder .folder-header {{
    top: calc(2.75rem);  /* Below 1st level */
    z-index: 4;
}}
.folder-children .folder-children .folder .folder-header {{
    top: calc(2.75rem * 2);  /* Below 2nd level */
    z-index: 3;
}}
.folder-children .folder-children .folder-children .folder .folder-header {{
    top: calc(2.75rem * 3);  /* Below 3rd level */
    z-index: 2;
}}
.folder-children .folder-children .folder-children .folder-children .folder .folder-header {{
    top: calc(2.75rem * 4);  /* Below 4th level */
    z-index: 1;
}}
.folder-children .folder-children .folder-children .folder-children .folder-children .folder .folder-header {{
    top: calc(2.75rem * 5);  /* Below 5th level */
    z-index: 1;
}}
.folder-header:hover {{ background: var(--hover-bg); }}
.folder-icon {{ font-size: 1rem; transition: transform 0.2s; flex-shrink: 0; width: 1rem; }}
.folder-icon.expanded {{ transform: rotate(90deg); }}
.folder-emoji {{ font-size: 1rem; margin-right: 0.25rem; }}
.folder-name {{ font-weight: 600; color: var(--text-secondary); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; flex: 1; min-width: 0; position: relative; }}
.folder-name[title]:hover::after {{ content: attr(title); position: absolute; left: calc(100% + 0.5rem); top: 50%; transform: translateY(-50%); padding: 0.5rem 0.75rem; background: var(--bg-code); color: white; border-radius: 4px; white-space: nowrap; font-size: 0.85rem; z-index: 1000; box-shadow: 0 2px 8px var(--shadow-strong); pointer-events: none; max-width: 300px; }}
.folder-count {{ font-size: 0.75rem; color: var(--text-muted); margin-left: auto; flex-shrink: 0; white-space: nowrap; }}
.folder-children {{ display: none; margin-top: 0.25rem; }}
.folder-children.expanded {{ display: block; }}
/* Indent everything inside folder-children */
.folder-children > * {{ margin-left: 1.5rem; }}
.file-link {{ display: block; padding: 0.4rem 0.5rem; color: var(--text-tertiary); text-decoration: none; border-radius: 4px; font-size: 0.9rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; position: relative; }}
.file-link:hover {{ background: var(--hover-bg); color: var(--primary-color); }}
.file-link::before {{ content: "📄"; margin-right: 0.5rem; font-size: 0.8rem; }}
.file-link[title]:hover::after {{ content: attr(title); position: absolute; left: calc(100% + 0.5rem); top: 50%; transform: translateY(-50%); padding: 0.5rem 0.75rem; background: var(--bg-code); color: white; border-radius: 4px; white-space: nowrap; font-size: 0.85rem; z-index: 1000; box-shadow: 0 2px 8px var(--shadow-strong); pointer-events: none; max-width: 300px; }}
.content {{ 
    flex: 1; 
    min-width: 0; 
    max-width: 100%;
    overflow-x: hidden;
}}
.module {{ 
    background: var(--bg-secondary); 
    padding: 1.5rem; 
    margin-bottom: 2rem; 
    border-radius: 8px; 
    box-shadow: 0 2px 8px var(--shadow); 
    transition: background-color 0.3s ease;
    overflow-x: hidden;
    word-wrap: break-word;
}}
.module h2 {{ 
    color: var(--module-title); 
    border-bottom: 3px solid var(--module-title); 
    padding-bottom: 0.5rem; 
    margin-bottom: 1rem; 
    font-weight: 700; 
    font-size: 1.5rem; 
    text-shadow: 0 1px 2px var(--shadow); 
    word-wrap: break-word;
    overflow-wrap: break-word;
    display: flex;
    align-items: baseline;
    flex-wrap: wrap;
    gap: 0.5rem;
}}
.module-path {{ 
    color: var(--file-path-color); 
    font-size: 0.85rem; 
    font-family: 'Consolas', 'Monaco', 'Courier New', monospace; 
    font-weight: 500; 
    margin-bottom: 1.25rem; 
    padding: 0.75rem 1rem; 
    background: var(--bg-tertiary); 
    border-radius: 6px; 
    border-left: 3px solid var(--file-path-icon); 
    word-break: break-all; 
    display: flex; 
    align-items: center; 
    gap: 0.75rem; 
    transition: all 0.3s ease; 
    box-shadow: 0 1px 3px var(--shadow);
    flex-wrap: wrap;
    overflow-wrap: break-word;
}}
.module-path:hover {{ background: var(--hover-bg); border-left-color: var(--primary-color); transform: translateX(2px); }}
.module-path span {{ 
    color: var(--file-path-icon); 
    font-weight: 600; 
    word-break: break-all;
}}
.module-path a {{ 
    color: var(--link-color); 
    text-decoration: none; 
    display: inline-flex; 
    align-items: center; 
    gap: 0.4rem; 
    font-weight: 600; 
    padding: 0.25rem 0.5rem; 
    border-radius: 4px; 
    transition: all 0.2s;
    white-space: nowrap;
}}
.module-path a:hover {{ background: var(--link-hover); color: white; text-decoration: none; }}
[data-theme="dark"] .module-path a:hover {{ background: #2563eb; }}
.git-icon {{ font-size: 1rem; }}
.badge {{ 
    display: inline-block; 
    padding: 0.3rem 0.8rem; 
    border-radius: 20px; 
    font-size: 0.8rem; 
    font-weight: 600; 
    background: var(--primary-color); 
    color: white;
    white-space: nowrap;
    flex-shrink: 0;
}}
.module-folder-badge {{ 
    display: inline-block; 
    padding: 0.25rem 0.7rem; 
    border-radius: 12px; 
    font-size: 0.75rem; 
    font-weight: 600; 
    background: var(--badge-bg); 
    color: var(--badge-text);
    white-space: nowrap;
    flex-shrink: 0;
}}
.function {{ 
    background: var(--bg-tertiary); 
    border-left: 4px solid var(--secondary-color); 
    padding: 1.5rem; 
    margin-bottom: 1.5rem; 
    border-radius: 4px; 
    transition: background-color 0.3s ease;
    overflow-x: hidden;
    word-wrap: break-word;
}}
.function h3 {{ 
    color: var(--secondary-color); 
    margin-bottom: 1rem; 
    font-family: monospace; 
    display: flex; 
    align-items: center; 
    gap: 0.5rem; 
    flex-wrap: wrap;
    word-break: break-word;
    overflow-wrap: break-word;
}}
.function h3 .git-link {{ color: var(--link-color); text-decoration: none; font-size: 0.9rem; opacity: 0.9; white-space: nowrap; }}
.function h3 .git-link:hover {{ color: var(--link-hover); opacity: 1; text-decoration: underline; }}
.function .signature {{ 
    background: var(--bg-code); 
    color: var(--text-code); 
    padding: 1rem; 
    border-radius: 4px; 
    overflow-x: auto; 
    margin-bottom: 1rem; 
    font-family: monospace;
    max-width: 100%;
    word-wrap: break-word;
    white-space: pre-wrap;
}}
.function .docstring {{ 
    color: var(--text-secondary); 
    white-space: pre-wrap; 
    line-height: 1.6;
    word-wrap: break-word;
    overflow-wrap: break-word;
}}
.highlight {{ background-color: var(--highlight-bg) !important; font-weight: 700 !important; padding: 2px 4px; border-radius: 3px; color: var(--highlight-text) !important; box-shadow: 0 1px 2px var(--shadow); white-space: nowrap; display: inline-block; }}
.hidden {{ display: none !important; }}
.stats-box {{ background: var(--stats-bg); padding: 1rem; border-radius: 6px; margin-bottom: 1rem; border-left: 4px solid var(--primary-color); transition: background-color 0.3s ease; }}
.stats-box h4 {{ color: var(--primary-color); margin-bottom: 0.5rem; }}
.stats-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 0.5rem; font-size: 0.85rem; }}

/* Responsive Design */
@media (max-width: 1200px) {{
    .container {{ padding: 1rem; gap: 1rem; }}
    .sidebar {{ flex: 0 0 240px; min-width: 240px; max-width: 240px; }}
    .module {{ padding: 1.25rem; }}
    .module h2 {{ font-size: 1.4rem; }}
}}

@media (max-width: 768px) {{
    .header h1 {{ font-size: 1.8rem; }}
    .theme-switcher {{ position: static; margin-top: 1rem; }}
    .container {{ flex-direction: column; padding: 0.75rem; }}
    .sidebar {{ 
        flex: 1 1 auto; 
        min-width: 100%; 
        max-width: 100%; 
        max-height: 400px; 
        position: relative; 
        top: 0;
    }}
    .module {{ padding: 1rem; }}
    .module h2 {{ font-size: 1.3rem; }}
    .function {{ padding: 1rem; }}
}}

@media (max-width: 480px) {{
    .header {{ padding: 1rem; }}
    .header h1 {{ font-size: 1.5rem; }}
    .container {{ padding: 0.5rem; }}
    .module {{ padding: 0.75rem; margin-bottom: 1rem; }}
    .module h2 {{ font-size: 1.2rem; }}
    .function {{ padding: 0.75rem; }}
    .stats-grid {{ grid-template-columns: 1fr; }}
}}
</style>
</head>
<body>
<div class="header">
<h1>SQA Automation: Pytest VXOA System API Documentation</h1>
<p>Hierarchical API Reference with Folder Structure</p>
<div class="header-stats">📊 {total_files} modules across {total_folders} folders</div>
<div class="theme-switcher">
<label for="theme-select">🎨 Theme:</label>
<select id="theme-select" onchange="changeTheme(this.value)">
<option value="auto">Auto (System)</option>
<option value="light">Light Mode</option>
<option value="dark">Dark Mode</option>
</select>
</div>
</div>
<div class="container">
<div class="sidebar-wrapper">
<div class="sidebar" id="sidebar">
<div class="sidebar-resizer" id="sidebarResizer"></div>
<h3>Search</h3>
<div class="search-wrapper">
<input type="text" id="search" placeholder="Search modules, functions..." onkeyup="debounceSearch()" oninput="debounceSearch()">
<button class="clear-search" id="clearBtn" onclick="clearSearch()" title="Clear search">✖</button>
</div>
<h3>📁 Module Structure</h3>
<div class="sidebar-tree" id="tree">
{folder_tree}
</div>
</div>
</div>
<div class="content" id="content">
{modules_content}
</div>
</div>
<script>
let searchTerm = '';

// Theme Management with Performance Optimization
function getSystemTheme() {{
    return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
}}

function applyTheme(theme) {{
    const targetTheme = theme === 'auto' ? getSystemTheme() : theme;
    const root = document.documentElement;
    
    // Add class to disable all transitions during theme change
    root.classList.add('theme-transitioning');
    
    // Apply the theme immediately
    root.setAttribute('data-theme', targetTheme);
    
    // Remove the class after a minimal delay to allow the theme to be applied
    // Using setTimeout with 0ms to defer to next event loop
    setTimeout(() => {{
        root.classList.remove('theme-transitioning');
    }}, 50);
}}

function changeTheme(theme) {{
    localStorage.setItem('theme', theme);
    applyTheme(theme);
}}

function initTheme() {{
    const savedTheme = localStorage.getItem('theme') || 'auto';
    document.getElementById('theme-select').value = savedTheme;
    applyTheme(savedTheme);
    
    // Listen for system theme changes when in auto mode
    window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => {{
        const currentTheme = localStorage.getItem('theme') || 'auto';
        if (currentTheme === 'auto') {{
            applyTheme('auto');
        }}
    }});
}}

// Initialize theme on page load
initTheme();

// Sidebar Resizer Functionality
(function() {{
    const resizer = document.getElementById('sidebarResizer');
    const sidebar = document.getElementById('sidebar');
    const sidebarWrapper = document.querySelector('.sidebar-wrapper');
    let isResizing = false;
    let startX = 0;
    let startWidth = 0;
    
    // Load saved width from localStorage
    const savedWidth = localStorage.getItem('sidebarWidth');
    if (savedWidth) {{
        sidebar.style.width = savedWidth + 'px';
        sidebar.style.flexBasis = savedWidth + 'px';
        sidebarWrapper.style.flexBasis = savedWidth + 'px';
        sidebarWrapper.style.width = savedWidth + 'px';
    }}
    
    resizer.addEventListener('mousedown', (e) => {{
        isResizing = true;
        startX = e.clientX;
        startWidth = sidebar.offsetWidth;
        resizer.classList.add('resizing');
        document.body.style.cursor = 'ew-resize';
        document.body.style.userSelect = 'none';
        e.preventDefault();
    }});
    
    document.addEventListener('mousemove', (e) => {{
        if (!isResizing) return;
        
        const diff = e.clientX - startX;
        const newWidth = startWidth + diff;
        const minWidth = 250;
        const maxWidth = 600;
        
        if (newWidth >= minWidth && newWidth <= maxWidth) {{
            sidebar.style.width = newWidth + 'px';
            sidebar.style.flexBasis = newWidth + 'px';
            sidebarWrapper.style.flexBasis = newWidth + 'px';
            sidebarWrapper.style.width = newWidth + 'px';
        }}
    }});
    
    document.addEventListener('mouseup', () => {{
        if (isResizing) {{
            isResizing = false;
            resizer.classList.remove('resizing');
            document.body.style.cursor = '';
            document.body.style.userSelect = '';
            // Save width to localStorage
            localStorage.setItem('sidebarWidth', sidebar.offsetWidth);
        }}
    }});
}})();

// Sticky Sidebar Fallback (for browsers with sticky positioning issues)
function ensureSidebarSticky() {{
    const sidebar = document.querySelector('.sidebar');
    if (!sidebar) return;
    
    // Check if CSS sticky is working
    const stickySupported = CSS.supports('position', 'sticky') || CSS.supports('position', '-webkit-sticky');
    
    if (!stickySupported) {{
        // Fallback for browsers without sticky support
        let lastScroll = 0;
        window.addEventListener('scroll', function() {{
            const currentScroll = window.pageYOffset || document.documentElement.scrollTop;
            const container = document.querySelector('.container');
            const containerTop = container.offsetTop;
            
            if (currentScroll > containerTop) {{
                sidebar.style.position = 'fixed';
                sidebar.style.top = '1rem';
            }} else {{
                sidebar.style.position = 'sticky';
            }}
            lastScroll = currentScroll;
        }});
    }}
}}

// Initialize sticky fallback on page load
window.addEventListener('DOMContentLoaded', ensureSidebarSticky);

// Debounce function for search performance
let searchDebounceTimer;
function debounceSearch() {{
    // Clear the previous timer
    clearTimeout(searchDebounceTimer);
    
    // Update clear button immediately for responsive UI
    toggleClearButton();
    
    // Set a new timer to run the search after user stops typing
    searchDebounceTimer = setTimeout(() => {{
        filterContent();
    }}, 300); // Wait 300ms after user stops typing
}}

function toggleClearButton() {{
    const searchInput = document.getElementById('search');
    const clearBtn = document.getElementById('clearBtn');
    if (searchInput.value.length > 0) {{
        clearBtn.classList.add('visible');
    }} else {{
        clearBtn.classList.remove('visible');
    }}
}}

function clearSearch() {{
    const searchInput = document.getElementById('search');
    searchInput.value = '';
    toggleClearButton();
    filterContent();
    searchInput.focus();
}}

function toggleFolder(folderId) {{
    const folder = document.getElementById(folderId);
    const icon = document.getElementById(folderId + '-icon');
    folder.classList.toggle('expanded');
    icon.classList.toggle('expanded');
}}

function escapeRegExp(string) {{
    return string.replace(/[.*+?^${{}}()|[\]\\\\]/g, '\\\\$&');
}}

function highlightText(text, term) {{
    if (!term) return text;
    const regex = new RegExp(`(${{escapeRegExp(term)}})`, 'gi');
    return text.replace(regex, '<span class="highlight">$1</span>');
}}

function highlightTextInline(text, term) {{
    if (!term) return text;
    
    // Get theme colors
    const lightBg = '#fef08a';
    const lightText = '#713f12';
    const darkBg = '#854d0e';
    const darkText = '#fef3c7';
    const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
    const bg = isDark ? darkBg : lightBg;
    const color = isDark ? darkText : lightText;
    
    // Escape special regex characters
    const escapedTerm = escapeRegExp(term);
    
    // Create case-insensitive regex
    const regex = new RegExp(escapedTerm, 'gi');
    
    // Replace all matches with highlighted spans
    return text.replace(regex, function(match) {{
        return `<span style="background-color: ${{bg}} !important; color: ${{color}} !important; font-weight: 700 !important; padding: 2px 4px; border-radius: 3px; white-space: nowrap; display: inline-block;">${{match}}</span>`;
    }});
}}

function removeHighlights() {{
    // Remove highlights from signatures and docstrings
    document.querySelectorAll('.highlight').forEach(el => {{
        const parent = el.parentNode;
        parent.replaceChild(document.createTextNode(el.textContent), el);
        parent.normalize();
    }});
    
    // Restore original h3 content for functions/classes
    document.querySelectorAll('.function h3').forEach(h3 => {{
        if (!h3.dataset.original) {{
            // Store original HTML on first run
            h3.dataset.original = h3.innerHTML;
        }} else {{
            // Restore from stored original
            h3.innerHTML = h3.dataset.original;
        }}
    }});
}}

function filterContent() {{
    searchTerm = document.getElementById('search').value.toLowerCase().trim();
    
    console.log('Search term:', searchTerm, 'Length:', searchTerm.length);
    
    removeHighlights();
    
    if (!searchTerm) {{
        document.querySelectorAll('.module').forEach(m => {{
            m.classList.remove('hidden');
            m.querySelectorAll('.function').forEach(f => f.classList.remove('hidden'));
        }});
        return;
    }}
    
    document.querySelectorAll('.module').forEach(module => {{
        let moduleHasMatch = false;
        const moduleName = module.querySelector('h2').textContent.toLowerCase();
        
        module.querySelectorAll('.function').forEach(func => {{
            const funcText = func.textContent.toLowerCase();
            if (funcText.includes(searchTerm)) {{
                func.classList.remove('hidden');
                moduleHasMatch = true;
                
                const funcName = func.querySelector('h3');
                if (funcName && funcName.textContent.toLowerCase().includes(searchTerm)) {{
                    // Preserve the git link while highlighting text
                    const gitLink = funcName.querySelector('.git-link');
                    const gitLinkHTML = gitLink ? gitLink.outerHTML : '';
                    
                    // Get text without the git link - preserve exact spacing
                    let textContent = '';
                    funcName.childNodes.forEach(node => {{
                        if (node.nodeType === Node.TEXT_NODE) {{
                            textContent += node.textContent;
                        }}
                    }});
                    
                    // Trim the text content to remove extra whitespace
                    textContent = textContent.trim();
                    
                    console.log('Highlighting h3:', textContent, 'with term:', searchTerm);
                    
                    // Apply highlighting with inline styles for h3 elements
                    const highlightedText = textContent ? highlightTextInline(textContent, searchTerm) : textContent;
                    
                    console.log('Result:', highlightedText.substring(0, 200));
                    
                    // Only update if we have text content
                    if (textContent) {{
                        // Wrap text in span to prevent wrapping, NO space before gitLinkHTML
                        funcName.innerHTML = '<span style="white-space: nowrap; flex-shrink: 0;">' + highlightedText + '</span>' + gitLinkHTML;
                    }}
                }}
                
                const signature = func.querySelector('.signature');
                if (signature && signature.textContent.toLowerCase().includes(searchTerm)) {{
                    signature.innerHTML = highlightText(signature.textContent, searchTerm);
                }}
                
                const docstring = func.querySelector('.docstring');
                if (docstring && docstring.textContent.toLowerCase().includes(searchTerm)) {{
                    docstring.innerHTML = highlightText(docstring.textContent, searchTerm);
                }}
            }} else {{
                func.classList.add('hidden');
            }}
        }});
        
        if (moduleName.includes(searchTerm)) {{
            moduleHasMatch = true;
            module.querySelectorAll('.function').forEach(f => f.classList.remove('hidden'));
            
            const moduleTitle = module.querySelector('h2');
            const badge = moduleTitle.querySelector('.badge');
            const folderBadge = moduleTitle.querySelector('.module-folder-badge');
            
            // Get only the actual module name text (after badges)
            let moduleNameText = '';
            let foundBadges = false;
            moduleTitle.childNodes.forEach(node => {{
                if (node.nodeType === Node.TEXT_NODE && foundBadges) {{
                    moduleNameText += node.textContent;
                }} else if (node === folderBadge) {{
                    foundBadges = true;
                }}
            }});
            moduleNameText = moduleNameText.trim();
            
            // Reconstruct the title with highlighting
            moduleTitle.innerHTML = '';
            if (badge) moduleTitle.appendChild(badge.cloneNode(true));
            moduleTitle.appendChild(document.createTextNode(' '));
            if (folderBadge) moduleTitle.appendChild(folderBadge.cloneNode(true));
            moduleTitle.appendChild(document.createTextNode(' '));
            
            // Add highlighted module name
            const tempDiv = document.createElement('div');
            tempDiv.innerHTML = highlightText(moduleNameText, searchTerm);
            while (tempDiv.firstChild) {{
                moduleTitle.appendChild(tempDiv.firstChild);
            }}
        }}
        
        if (moduleHasMatch) {{
            module.classList.remove('hidden');
        }} else {{
            module.classList.add('hidden');
        }}
    }});
}}

document.querySelectorAll('.file-link').forEach(link => {{
    link.addEventListener('click', function(e) {{
        document.getElementById('search').value = '';
        filterContent();
    }});
}});
</script>
</body>
</html>"""

def parse_module_ast(file_path):
    """Parse Python file using AST to extract functions and classes with line numbers."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            source_code = f.read()
            tree = ast.parse(source_code)
        
        module_doc = ast.get_docstring(tree) or ""
        functions = []
        classes = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and not node.name.startswith('_'):
                func_doc = ast.get_docstring(node) or "No documentation"
                args = [arg.arg for arg in node.args.args]
                line_number = node.lineno
                functions.append((node.name, args, func_doc, line_number))
            
            elif isinstance(node, ast.ClassDef) and not node.name.startswith('_'):
                class_doc = ast.get_docstring(node) or "No documentation"
                methods = [n.name for n in node.body if isinstance(n, ast.FunctionDef) and not n.name.startswith('_')]
                line_number = node.lineno
                classes.append((node.name, class_doc, methods, line_number))
        
        return module_doc, functions, classes
    except Exception as e:
        return f"Error parsing: {e}", [], []

def build_folder_structure(base_dir, folders_to_scan, include_subfolders=True):
    """Build folder structure with file counts.
    
    Args:
        base_dir (Path): Base directory to scan from.
        folders_to_scan (list): List of folder paths to scan.
        include_subfolders (bool): Whether to include subdirectories recursively.
    
    Returns:
        dict: Dictionary with folder structure and file lists.
    """
    
    def scan_directory_recursive(dir_path, relative_base="", depth=0):
        """Recursively scan directory and return nested structure.
        
        Args:
            dir_path (Path): Directory to scan.
            relative_base (str): Relative path prefix for nested dirs.
            depth (int): Recursion depth for debugging.
        
        Returns:
            dict: Dictionary with 'files' list and 'subdirs' dict.
        """
        result = {
            'path': dir_path,
            'subdirs': {},
            'files': []
        }
        
        # Get Python files in this directory (excluding __init__.py and .bak files)
        files = sorted([f for f in dir_path.glob("*.py") 
                       if f.name not in ['__init__.py'] and not f.name.endswith('.bak')])
        result['files'] = files
        
        # Recursively scan subdirectories, skipping hidden/system folders
        SKIP_FOLDERS = {'.git', '.hg', '.svn', '.venv', 'venv', '__pycache__', '.mypy_cache', '.pytest_cache', '.idea', '.vscode', 'node_modules'}
        subdirs = [d for d in dir_path.iterdir()
                  if d.is_dir() and d.name not in SKIP_FOLDERS and not d.name.startswith('.')]
        for subdir in sorted(subdirs):
            # Build relative path for nested directory
            nested_path = f"{relative_base}/{subdir.name}" if relative_base else subdir.name
            # Recursively scan this subdirectory
            subdir_data = scan_directory_recursive(subdir, nested_path, depth+1)
            # Only add if it has files (either directly or in nested subdirs)
            if subdir_data['files'] or subdir_data['subdirs']:
                result['subdirs'][subdir.name] = subdir_data
        return result
    
    structure = {}
    
    for folder in folders_to_scan:
        folder_path = base_dir / folder
        if not folder_path.exists():
            print(f"⚠️  Warning: Folder not found: {folder_path}")
            continue
        
        if include_subfolders:
            # Use recursive scanning
            structure[folder] = scan_directory_recursive(folder_path)
        else:
            # Only scan root level (original behavior)
            structure[folder] = {
                'path': folder_path,
                'subdirs': {},
                'files': sorted([f for f in folder_path.glob("*.py") 
                               if f.name not in ['__init__.py'] and not f.name.endswith('.bak')])
            }
    
    return structure

def generate_folder_tree_html(structure):
    """Generate HTML for collapsible folder tree with recursive subdirectories."""
    
    def count_total_files(folder_data):
        """Recursively count all files in folder and subdirectories."""
        count = len(folder_data.get('files', []))
        for subdir_data in folder_data.get('subdirs', {}).values():
            count += count_total_files(subdir_data)
        return count
    
    def generate_subdir_html(subdir_name, subdir_data, parent_path, level=0):
        """Recursively generate HTML for a subdirectory and its contents.
        
        Args:
            subdir_name (str): Name of the subdirectory.
            subdir_data (dict): Data structure containing files and subdirs.
            parent_path (str): Full path prefix for module IDs.
            level (int): Nesting level for indentation.
        
        Returns:
            str: HTML string for this subdirectory.
        """
        subdir_id = f"{parent_path}_{subdir_name}".replace('/', '_').replace('.', '_')
        total_files = count_total_files(subdir_data)
        
        # No inline style - let folder-children handle indentation
        html = f'<div class="folder">\n'
        html += f'<div class="folder-header" onclick="toggleFolder(\'{subdir_id}-children\')">\n'
        html += f'<span class="folder-icon" id="{subdir_id}-children-icon">▶</span>\n'
        html += f'<span class="folder-emoji">📁</span>\n'
        html += f'<span class="folder-name" title="{subdir_name}">{subdir_name}</span>\n'
        html += f'<span class="folder-count">{total_files} files</span>\n'
        html += f'</div>\n'
        html += f'<div class="folder-children" id="{subdir_id}-children">\n'
        
        # Add files in this subdirectory
        for file in subdir_data.get('files', []):
            module_id = f"{parent_path}_{subdir_name}_{file.stem}".replace('/', '_').replace('.', '_')
            html += f'<a href="#{module_id}" class="file-link" title="{file.stem}">{file.stem}</a>\n'
        
        # Recursively add nested subdirectories (level + 1 for proper nesting)
        for nested_name, nested_data in sorted(subdir_data.get('subdirs', {}).items()):
            html += generate_subdir_html(nested_name, nested_data, f"{parent_path}_{subdir_name}", level=level+1)
        
        html += '</div>\n</div>\n'
        return html
    
    html = ""
    
    for folder_name, folder_data in structure.items():
        folder_id = folder_name.replace('/', '_').replace('.', '_')
        total_files = count_total_files(folder_data)
        
        # Simplify display name - remove "tools-lib/" prefix for better readability
        display_name = folder_name.replace('tools-lib/', '')
        
        html += f'<div class="folder">\n'
        html += f'<div class="folder-header" onclick="toggleFolder(\'{folder_id}-children\')">\n'
        html += f'<span class="folder-icon" id="{folder_id}-children-icon">▶</span>\n'
        html += f'<span class="folder-emoji">📁</span>\n'
        html += f'<span class="folder-name" title="{display_name}">{display_name}</span>\n'
        html += f'<span class="folder-count">{total_files} files</span>\n'
        html += f'</div>\n'
        html += f'<div class="folder-children" id="{folder_id}-children">\n'
        
        # Add files in root folder
        for file in folder_data.get('files', []):
            module_id = f"{folder_name}_{file.stem}".replace('/', '_').replace('.', '_')
            html += f'<a href="#{module_id}" class="file-link" title="{file.stem}">{file.stem}</a>\n'
        
        # Add all subdirectories recursively (start at level 0)
        for subdir_name, subdir_data in sorted(folder_data.get('subdirs', {}).items()):
            html += generate_subdir_html(subdir_name, subdir_data, folder_id, level=0)
        
        html += '</div>\n</div>\n'
    
    return html

def generate_html(tools_path=None, tools_include_folders=False):
    """Generate the HTML documentation with folder structure.
    
    Args:
        tools_path (str, optional): Path to external tools library.
        tools_include_folders (bool): Whether to include subdirectories in tools library.
    """
    # Auto-detect project root (one level up from generate_docs.py location)
    script_dir = Path(__file__).resolve().parent  # docs/ (absolute path)
    base_dir = script_dir.parent  # pytest-vxoa-system/ (absolute path)
    output_dir = script_dir / "_build"
    output_dir.mkdir(exist_ok=True)
    
    print("╔══════════════════════════════════════════════════════════════════════════════╗")
    print("║              Python Documentation Generator - Starting                       ║")
    print("╚══════════════════════════════════════════════════════════════════════════════╝")
    
    # Show relative paths for portability
    cwd = Path.cwd()
    
    def get_relative_path(path):
        """Get relative path or absolute if not in subdirectory"""
        try:
            return path.relative_to(cwd)
        except ValueError:
            # Path is not relative to cwd, try the reverse
            try:
                return Path('..') / cwd.relative_to(path)
            except ValueError:
                # Use absolute path as fallback
                return path
    
    rel_base = get_relative_path(base_dir)
    rel_script = get_relative_path(script_dir)
    rel_output = get_relative_path(output_dir)
    
    print(f"\n📂 Project root: {rel_base}")
    print(f"📂 Script location: {rel_script}")
    print(f"📂 Output directory: {rel_output}")
    
    # Define main project folders to scan (with subdirectories)
    main_folders = ['api/common', 'api/cli', 'api/appliancemanager', 'api/gms', 
                   'templates/devtest', 'templates/gms', 'templates/vxoa']
    
    print(f"\n📁 Main project folders: {', '.join(main_folders)}")
    
    # Build main project structure
    structure = build_folder_structure(base_dir, main_folders, include_subfolders=True)
    
    # Add external tools library if provided
    if tools_path:
        tools_path_obj = Path(tools_path).resolve()
        if not tools_path_obj.exists():
            print(f"\n❌ Error: Tools path does not exist: {tools_path}")
            sys.exit(1)
        
        if not tools_path_obj.is_dir():
            print(f"\n❌ Error: Tools path is not a directory: {tools_path}")
            sys.exit(1)
        
        # Show just the base folder name (e.g., pytest-tools-lib)
        tools_display_name = tools_path_obj.name
        print(f"\n📚 External tools library: {tools_display_name}")
        print(f"   Include subdirectories: {'Yes' if tools_include_folders else 'No (files only)'}")
        
        # Add tools library to structure - use the actual folder name
        tools_folder_name = tools_path_obj.name
        tools_structure = build_folder_structure(
            tools_path_obj.parent, 
            [tools_path_obj.name],
            include_subfolders=tools_include_folders
        )
        
        # Merge tools structure into main structure with renamed key
        for key, value in tools_structure.items():
            structure[tools_folder_name] = value
    
    # Count totals
    total_files = 0
    total_folders = len(structure)
    for folder_data in structure.values():
        total_files += len(folder_data['files'])
        total_files += sum(len(files) for files in folder_data['subdirs'].values())
    
    print(f"\n📊 Statistics:")
    print(f"   Total folders: {total_folders}")
    print(f"   Total modules: {total_files}")
    
    # Generate folder tree HTML
    folder_tree = generate_folder_tree_html(structure)
    
    # Generate module documentation
    content = ""
    file_count = 0
    
    print(f"\n🔄 Processing modules...")
    
    for folder_name, folder_data in structure.items():
        # Check if this is a tools-lib folder (starts with pytest-tools-lib)
        is_tools_lib = 'pytest-tools-lib' in folder_name
        
        # Process files in root folder
        for module_file in folder_data['files']:
            file_count += 1
            module_id = f"{folder_name}_{module_file.stem}".replace('/', '_')
            relative_path = f"{folder_name}/{module_file.name}"
            
            print(f"  [{file_count}/{total_files}] Processing {relative_path}...")
            
            module_doc, functions, classes = parse_module_ast(module_file)
            
            # Generate Git URL for this file
            git_url = generate_git_url(relative_path, is_tools_lib=is_tools_lib)
            
            content += f'<div class="module" id="{module_id}">\n'
            content += f'<h2><span class="badge">MODULE</span> '
            content += f'<span class="module-folder-badge">{folder_name}</span> {module_file.stem}</h2>\n'
            content += f'<div class="module-path">'
            content += f'<span>📁 {relative_path}</span>'
            content += f'<a href="{git_url}" target="_blank" title="View source in Git">'
            content += f'<span class="git-icon">🔗</span> View in Git</a>'
            content += f'</div>\n'
            
            if module_doc and not module_doc.startswith('Error'):
                content += f'<p style="margin-bottom:2rem;color:#666">{html_module.escape(module_doc[:500])}</p>\n'
            
            # Stats box
            if functions or classes:
                content += '<div class="stats-box"><h4>Module Contents</h4><div class="stats-grid">'
                content += f'<div>⚡ Functions: {len(functions)}</div>'
                content += f'<div>🏛️ Classes: {len(classes)}</div>'
                content += '</div></div>\n'
            
            # Functions
            for func_name, args, doc, line_num in functions:
                func_git_url = generate_git_url(relative_path, line_num, is_tools_lib=is_tools_lib)
                content += '<div class="function">\n'
                content += f'<h3>'
                content += f'{func_name}'
                content += f'<a href="{func_git_url}" target="_blank" class="git-link" title="View in Git at line {line_num}">📍 L{line_num}</a>'
                content += f'</h3>\n'
                content += f'<div class="signature">def {func_name}({", ".join(args)})</div>\n'
                content += f'<div class="docstring">{html_module.escape(doc[:500])}</div>\n'
                content += '</div>\n'
            
            # Classes
            for class_name, doc, methods, line_num in classes:
                class_git_url = generate_git_url(relative_path, line_num, is_tools_lib=is_tools_lib)
                content += '<div class="function">\n'
                content += f'<h3>'
                content += f'class {class_name}'
                content += f'<a href="{class_git_url}" target="_blank" class="git-link" title="View in Git at line {line_num}">📍 L{line_num}</a>'
                content += f'</h3>\n'
                content += f'<h3>class {class_name}</h3>\n'
                content += f'<div class="docstring">{html_module.escape(doc[:500])}</div>\n'
                if methods:
                    content += f'<div style="margin-top:1rem"><strong>Methods:</strong> {", ".join(methods[:15])}'
                    if len(methods) > 15:
                        content += f' <em>(+{len(methods)-15} more)</em>'
                    content += '</div>\n'
                content += '</div>\n'
            
            content += '</div>\n'
        
        # Process subdirectories recursively
        def process_subdir_recursive(subdir_name, subdir_data, parent_path):
            """Recursively process subdirectory and all nested subdirectories.
            
            Args:
                subdir_name (str): Name of current subdirectory.
                subdir_data (dict): Dictionary with 'files' and 'subdirs'.
                parent_path (str): Path prefix for relative paths.
            """
            nonlocal file_count, content
            
            current_path = f"{parent_path}/{subdir_name}"
            
            # Process files in this subdirectory
            for module_file in subdir_data.get('files', []):
                file_count += 1
                module_id = f"{folder_name}_{current_path.replace(folder_name + '/', '')}_{module_file.stem}".replace('/', '_').replace('.', '_')
                relative_path = f"{current_path}/{module_file.name}"
                
                print(f"  [{file_count}/{total_files}] Processing {relative_path}...")
                
                module_doc, functions, classes = parse_module_ast(module_file)
                
                # Generate Git URL for this file
                git_url = generate_git_url(relative_path, is_tools_lib=is_tools_lib)
                
                # Get folder badge (show path without root folder name)
                folder_badge = current_path.replace(folder_name + '/', '') if folder_name != current_path else folder_name
                
                content += f'<div class="module" id="{module_id}">\n'
                content += f'<h2><span class="badge">MODULE</span> '
                content += f'<span class="module-folder-badge">{folder_badge}</span> {module_file.stem}</h2>\n'
                content += f'<div class="module-path">'
                content += f'<span>📁 {relative_path}</span>'
                content += f'<a href="{git_url}" target="_blank" title="View source in Git">'
                content += f'<span class="git-icon">🔗</span> View in Git</a>'
                content += f'</div>\n'
                
                if module_doc and not module_doc.startswith('Error'):
                    content += f'<p style="margin-bottom:2rem;color:#666">{html_module.escape(module_doc[:500])}</p>\n'
                
                # Stats box
                if functions or classes:
                    content += '<div class="stats-box"><h4>Module Contents</h4><div class="stats-grid">'
                    content += f'<div>⚡ Functions: {len(functions)}</div>'
                    content += f'<div>🏛️ Classes: {len(classes)}</div>'
                    content += '</div></div>\n'
                
                # Functions
                for func_name, args, doc, line_num in functions:
                    func_git_url = generate_git_url(relative_path, line_num, is_tools_lib=is_tools_lib)
                    content += '<div class="function">\n'
                    content += f'<h3>'
                    content += f'{func_name}'
                    content += f'<a href="{func_git_url}" target="_blank" class="git-link" title="View in Git at line {line_num}">📍 L{line_num}</a>'
                    content += f'</h3>\n'
                    content += f'<div class="signature">def {func_name}({", ".join(args)})</div>\n'
                    content += f'<div class="docstring">{html_module.escape(doc[:500])}</div>\n'
                    content += '</div>\n'
                
                # Classes
                for class_name, doc, methods, line_num in classes:
                    class_git_url = generate_git_url(relative_path, line_num, is_tools_lib=is_tools_lib)
                    content += '<div class="function">\n'
                    content += f'<h3>'
                    content += f'class {class_name}'
                    content += f'<a href="{class_git_url}" target="_blank" class="git-link" title="View in Git at line {line_num}">📍 L{line_num}</a>'
                    content += f'</h3>\n'
                    content += f'<div class="docstring">{html_module.escape(doc[:500])}</div>\n'
                    if methods:
                        content += f'<div style="margin-top:1rem"><strong>Methods:</strong> {", ".join(methods[:15])}'
                        if len(methods) > 15:
                            content += f' <em>(+{len(methods)-15} more)</em>'
                        content += '</div>\n'
                    content += '</div>\n'
                
                content += '</div>\n'
            
            # Recursively process nested subdirectories
            for nested_name, nested_data in sorted(subdir_data.get('subdirs', {}).items()):
                process_subdir_recursive(nested_name, nested_data, current_path)
        
        # Process all top-level subdirectories
        for subdir_name, subdir_data in sorted(folder_data.get('subdirs', {}).items()):
            process_subdir_recursive(subdir_name, subdir_data, folder_name)
    
    # Generate final HTML
    html = HTML_START.format(
        folder_tree=folder_tree,
        modules_content=content,
        total_files=total_files,
        total_folders=total_folders
    )
    
    # Write file
    output_file = output_dir / "index.html"
    output_file.write_text(html, encoding='utf-8')
    
    # Use the helper function to get relative path for display
    relative_output = get_relative_path(output_file)
    
    print(f"\n╔══════════════════════════════════════════════════════════════════════════════╗")
    print(f"║                    ✅ Documentation Generated Successfully!                   ║")
    print(f"╚══════════════════════════════════════════════════════════════════════════════╝")
    print(f"\n📄 Output file: {relative_output}")
    print(f"📊 Total modules: {total_files}")
    print(f"📁 Total folders: {total_folders}")
    print(f"🌐 Open in browser: file://{output_file.absolute()}")
    print(f"\n💡 Tip: Use the search box above to filter modules and functions")
    print(f"💡 Tip: Try dark mode using the theme switcher in top-right corner")
    
    return output_file

if __name__ == "__main__":
    args = parse_arguments()
    generate_html(
        tools_path=args.tools_path,
        tools_include_folders=args.tools_include_folders
    )
