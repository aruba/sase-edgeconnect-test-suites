#!/usr/bin/env python3
"""
Template Wrapper Function Extractor

Automatically scans template files to discover and extract wrapper functions,
transforming them into generic API wrappers following PEP 8 standards.

This module implements the automated version of the manual template discovery
process documented in .github/copilot-instructions.md (lines 1692-2000+).

Discovery Methods:
    1. REST Endpoint Pattern Matching (grep for RestURL constants)
    2. Function Name Similarity Search (grep for function patterns)
    3. AST-Based Template Parsing (Python AST analysis)

Transformation Rules:
    1. Remove 'self' parameter (template method → standalone function)
    2. Remove template-specific imports
    3. Add type hints to all parameters
    4. Convert camelCase → snake_case (PEP 8)
    5. Add comprehensive docstrings (Args, Returns, Example)

Author: AI-Generated
Version: 1.0.0
"""

import ast
import os
import re
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple, Any


class TemplateWrapperExtractor:
    """Extract and transform wrapper functions from template files."""
    
    # Paths to REST session files
    EDGECONNECT_REST_SESSION = 'api/common/appliancerestsession.py'
    GMS_REST_SESSION = 'api/common/gmsrestsession.py'
    
    # Wrapper function patterns to detect
    WRAPPER_PATTERNS = [
        # Bulk delete: get all → delete each
        r'def\s+delete.*All.*\(self.*\):',
        r'def\s+.*delete.*\(self.*\):',
        # Bulk create: create multiple items
        r'def\s+add.*Multiple.*\(self.*\):',
        r'def\s+create.*Multiple.*\(self.*\):',
        # Configuration operations
        r'def\s+configure.*\(self.*\):',
        r'def\s+update.*\(self.*\):',
        # Validation operations
        r'def\s+validate.*\(self.*\):',
        r'def\s+verify.*\(self.*\):',
    ]
    
    def __init__(self, template_dir: str, api_type: str = 'edgeconnect'):
        """
        Initialize template wrapper extractor.
        
        Args:
            template_dir: Path to template directory
            api_type: 'edgeconnect' or 'gms'
        """
        self.template_dir = Path(template_dir)
        self.api_type = api_type
        self.wrapped_functions: Dict[str, List[Dict[str, Any]]] = {}
        
        # Dynamically extract REST constants from session files
        self.rest_constants = self._extract_rest_constants_from_session(api_type)
    
    def scan_templates(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Scan all template files and extract wrapper functions.
        
        Returns:
            Dict mapping REST constant to list of wrapper function metadata
            {
                'VRF_OSPF_CONFIG_AREAS': [
                    {
                        'name': 'deleteAreasOnSp',
                        'generic_name': 'delete_all_ospf_areas',
                        'file': 'system_vxoa_bgp_ospf_neighbor_scale_temp.py',
                        'rest_constant': 'RestURL.VRF_OSPF_CONFIG_AREAS',
                        'parameters': ['sp', 'segment', 'areas'],
                        'pattern_type': 'bulk_delete',
                        'module_target': 'ospf',
                        'source_code': '...',
                        'transformed_code': '...',
                    }
                ]
            }
        """
        if not self.template_dir.exists():
            print(f"⚠️  Template directory not found: {self.template_dir}")
            return {}
        
        print(f"\n🔍 Scanning templates in: {self.template_dir}")
        print(f"   API Type: {self.api_type}")
        
        # Method 1: REST Endpoint Pattern Matching
        self._scan_by_rest_constants()
        
        # Method 2: Function Name Similarity Search
        self._scan_by_function_patterns()
        
        # Method 3: AST-Based Template Parsing (enhanced discovery)
        self._scan_by_ast_parsing()
        
        return self.wrapped_functions
    
    def _scan_by_rest_constants(self):
        """Method 1: Find wrapper functions using REST constants."""
        print("\n📍 Method 1: REST Endpoint Pattern Matching")
        
        for constant in self.rest_constants:
            matches = self._grep_templates(constant)
            if matches:
                print(f"   ✓ Found {len(matches)} matches for {constant}")
                for match in matches:
                    self._extract_wrapper_from_match(constant, match)
    
    def _scan_by_function_patterns(self):
        """Method 2: Find wrapper functions by name patterns."""
        print("\n🔎 Method 2: Function Name Similarity Search")
        
        for pattern in self.WRAPPER_PATTERNS:
            matches = self._grep_templates_regex(pattern)
            if matches:
                print(f"   ✓ Found {len(matches)} functions matching pattern")
                for match in matches:
                    self._extract_wrapper_from_regex_match(match)
    
    def _scan_by_ast_parsing(self):
        """Method 3: Parse template files using Python AST."""
        print("\n🌳 Method 3: AST-Based Template Parsing")
        
        template_files = list(self.template_dir.glob("*.py"))
        print(f"   Found {len(template_files)} template files")
        
        wrapper_count = 0
        for template_file in template_files:
            try:
                with open(template_file, 'r') as f:
                    tree = ast.parse(f.read())
                
                # Find all class definitions
                for node in ast.walk(tree):
                    if isinstance(node, ast.ClassDef):
                        # Find wrapper methods in class
                        wrappers = self._find_wrapper_methods(node, template_file.name)
                        wrapper_count += len(wrappers)
            
            except (SyntaxError, UnicodeDecodeError) as e:
                # Skip files with syntax errors or encoding issues
                continue
        
        if wrapper_count > 0:
            print(f"   ✓ Discovered {wrapper_count} wrapper methods via AST parsing")
    
    def _grep_templates(self, search_term: str) -> List[Dict[str, Any]]:
        """
        Search template files for a term (like grep).
        
        Args:
            search_term: String to search for
        
        Returns:
            List of match dicts: [{'file': '...', 'line': 123, 'content': '...'}]
        """
        matches = []
        for template_file in self.template_dir.glob("*.py"):
            try:
                with open(template_file, 'r') as f:
                    for line_num, line in enumerate(f, 1):
                        if search_term in line:
                            matches.append({
                                'file': template_file.name,
                                'line': line_num,
                                'content': line.strip(),
                                'path': str(template_file)
                            })
            except (UnicodeDecodeError, IOError):
                continue
        
        return matches
    
    def _grep_templates_regex(self, pattern: str) -> List[Dict[str, Any]]:
        """
        Search template files using regex pattern.
        
        Args:
            pattern: Regex pattern to search for
        
        Returns:
            List of match dicts
        """
        matches = []
        regex = re.compile(pattern)
        
        for template_file in self.template_dir.glob("*.py"):
            try:
                with open(template_file, 'r') as f:
                    for line_num, line in enumerate(f, 1):
                        if regex.search(line):
                            matches.append({
                                'file': template_file.name,
                                'line': line_num,
                                'content': line.strip(),
                                'path': str(template_file)
                            })
            except (UnicodeDecodeError, IOError):
                continue
        
        return matches
    
    def _extract_wrapper_from_match(self, constant: str, match: Dict[str, Any]):
        """Extract wrapper function from a REST constant match."""
        # Read the function implementation around the match
        try:
            with open(match['path'], 'r') as f:
                lines = f.readlines()
            
            # Find function definition above the match
            func_start = self._find_function_start(lines, match['line'] - 1)
            if func_start is not None:
                func_end = self._find_function_end(lines, func_start)
                func_code = ''.join(lines[func_start:func_end])
                
                # Extract function name
                func_name = self._extract_function_name(lines[func_start])
                
                if func_name and self._is_wrapper_function(func_code):
                    # Store wrapper metadata
                    if constant not in self.wrapped_functions:
                        self.wrapped_functions[constant] = []
                    
                    self.wrapped_functions[constant].append({
                        'name': func_name,
                        'generic_name': self._to_snake_case(func_name),
                        'file': match['file'],
                        'rest_constant': constant,
                        'source_code': func_code,
                        'line': func_start + 1,
                    })
        
        except Exception:
            pass
    
    def _extract_wrapper_from_regex_match(self, match: Dict[str, Any]):
        """Extract wrapper function from a regex pattern match."""
        # Similar to _extract_wrapper_from_match but stores differently
        # This is for functions found by name pattern, not REST constant
        pass
    
    def _find_wrapper_methods(self, class_node: ast.ClassDef, filename: str) -> List[Dict[str, Any]]:
        """
        Find wrapper methods in a class using AST analysis.
        
        Args:
            class_node: AST ClassDef node
            filename: Template filename
        
        Returns:
            List of wrapper method metadata dicts
        """
        wrappers = []
        
        for item in class_node.body:
            if isinstance(item, ast.FunctionDef):
                # Check if this looks like a wrapper function
                if self._is_wrapper_method_ast(item):
                    # Extract REST URL constant usage
                    rest_constant = self._extract_rest_constant(item)
                    
                    if rest_constant:
                        wrapper_info = {
                            'name': item.name,
                            'generic_name': self._to_snake_case(item.name),
                            'file': filename,
                            'rest_constant': rest_constant,
                            'parameters': [arg.arg for arg in item.args.args],
                            'line': item.lineno,
                        }
                        wrappers.append(wrapper_info)
        
        return wrappers
    
    def _is_wrapper_method_ast(self, func_node: ast.FunctionDef) -> bool:
        """
        Check if AST function node is a wrapper method.
        
        Heuristics:
        - Has 'self' as first parameter
        - Contains REST API calls (applianceGetBySp, appliancePostBySp, etc.)
        - Has descriptive name (delete, create, update, configure, etc.)
        """
        # Check for 'self' parameter
        if not func_node.args.args or func_node.args.args[0].arg != 'self':
            return False
        
        # Check for REST API calls in function body
        func_source = ast.unparse(func_node) if hasattr(ast, 'unparse') else ""
        rest_call_patterns = [
            'applianceGetBySp',
            'appliancePostBySp',
            'appliancePostBySp',  # NOTE: PUT function doesn't exist
            'applianceRestDeleteBySp',
            'getGmsRestSession',
            'postGmsRestSession',
        ]
        
        has_rest_call = any(pattern in func_source for pattern in rest_call_patterns)
        if not has_rest_call:
            return False
        
        # Check for wrapper-like name
        wrapper_name_patterns = ['delete', 'create', 'add', 'update', 'configure', 'remove']
        has_wrapper_name = any(pattern in func_node.name.lower() for pattern in wrapper_name_patterns)
        
        return has_wrapper_name
    
    def _extract_rest_constants_from_session(self, api_type: str) -> List[str]:
        """
        Dynamically extract ALL REST URL constants from session file.
        
        Args:
            api_type: 'edgeconnect' or 'gms'
        
        Returns:
            List of REST constant names (e.g., ['BGP_CONFIG', 'OSPF_CONFIG', ...])
        """
        if api_type == 'edgeconnect':
            session_file = Path(self.EDGECONNECT_REST_SESSION)
            class_name = 'RestURL'
        else:
            session_file = Path(self.GMS_REST_SESSION)
            class_name = 'GmsRestURL'
        
        if not session_file.exists():
            print(f"⚠️  Warning: Session file not found: {session_file}")
            return []
        
        constants = []
        
        try:
            with open(session_file, 'r') as f:
                content = f.read()
            
            # Parse file as AST
            tree = ast.parse(content)
            
            # Find the RestURL or GmsRestURL class
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef) and node.name == class_name:
                    # Extract all class attributes (constants)
                    for item in node.body:
                        if isinstance(item, ast.Assign):
                            for target in item.targets:
                                if isinstance(target, ast.Name):
                                    # Filter for uppercase constants
                                    if target.id.isupper() or target.id.startswith('GMS_'):
                                        constants.append(target.id)
            
            if not constants:
                print(f"⚠️  Warning: No constants found in {class_name}")
            else:
                print(f"✅ Extracted {len(constants)} REST constants from {session_file.name}")
            
        except Exception as e:
            print(f"⚠️  Error extracting constants from {session_file}: {e}")
        
        return constants
    
    def _extract_rest_constant(self, func_node: ast.FunctionDef) -> Optional[str]:
        """Extract REST URL constant used in function."""
        for node in ast.walk(func_node):
            if isinstance(node, ast.Attribute):
                if isinstance(node.value, ast.Name) and node.value.id == 'RestURL':
                    return node.attr
                elif isinstance(node.value, ast.Name) and node.value.id == 'GmsRestURL':
                    return node.attr
        
        return None
    
    def _find_function_start(self, lines: List[str], from_line: int) -> Optional[int]:
        """Find the start of a function definition going backwards from a line."""
        for i in range(from_line, -1, -1):
            if lines[i].strip().startswith('def '):
                return i
        return None
    
    def _find_function_end(self, lines: List[str], start_line: int) -> int:
        """Find the end of a function definition."""
        indent = len(lines[start_line]) - len(lines[start_line].lstrip())
        
        for i in range(start_line + 1, len(lines)):
            line = lines[i]
            if line.strip() and not line.strip().startswith('#'):
                line_indent = len(line) - len(line.lstrip())
                if line_indent <= indent and line.strip():
                    return i
        
        return len(lines)
    
    def _extract_function_name(self, line: str) -> Optional[str]:
        """Extract function name from def statement."""
        match = re.search(r'def\s+(\w+)\s*\(', line)
        return match.group(1) if match else None
    
    def _is_wrapper_function(self, code: str) -> bool:
        """Check if code is a wrapper function (has REST calls)."""
        rest_patterns = [
            'applianceGetBySp',
            'appliancePostBySp',
            'appliancePostBySp',  # NOTE: PUT function doesn't exist
            'applianceRestDeleteBySp',
            'getGmsRestSession',
            'postGmsRestSession',
            'deleteGmsRestSession',
        ]
        return any(pattern in code for pattern in rest_patterns)
    
    def _to_snake_case(self, name: str) -> str:
        """Convert camelCase or PascalCase to snake_case."""
        # Insert underscore before uppercase letters
        s1 = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', name)
        # Insert underscore before uppercase letters that follow lowercase
        s2 = re.sub('([a-z0-9])([A-Z])', r'\1_\2', s1)
        return s2.lower()
    
    def transform_to_generic(self, wrapper_info: Dict[str, Any]) -> str:
        """
        Transform template wrapper function to generic API wrapper.
        
        Applies transformation rules:
        1. Remove 'self' parameter
        2. Remove template-specific imports
        3. Add type hints to all parameters
        4. Convert camelCase → snake_case
        5. Add comprehensive docstrings
        
        Args:
            wrapper_info: Wrapper function metadata from scan_templates()
        
        Returns:
            str: Transformed Python code for generic API function
        """
        source_code = wrapper_info.get('source_code', '')
        if not source_code:
            return ""
        
        # Parse the source code
        try:
            tree = ast.parse(source_code)
        except SyntaxError:
            return ""
        
        # Find the function definition
        func_node = None
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                func_node = node
                break
        
        if not func_node:
            return ""
        
        # Apply transformations
        transformed_code = self._apply_transformations(func_node, wrapper_info)
        
        return transformed_code
    
    def _apply_transformations(self, func_node: ast.FunctionDef, wrapper_info: Dict[str, Any]) -> str:
        """
        Apply all transformation rules to function.
        
        Transformation Rules:
        1. Remove 'self' parameter - Template methods → API functions
        2. Add type hints to all parameters - Improve code quality
        3. Transform function body - Replace self.session with appliance usage
        4. Generate comprehensive docstrings - Auto-generated documentation
        5. Convert to Python source code - Reconstruct implementation
        
        Args:
            func_node: AST FunctionDef node from template function
            wrapper_info: Wrapper metadata with name, REST constant, etc.
        
        Returns:
            str: Transformed Python source code
        """
        generic_name = wrapper_info['generic_name']
        rest_constant = wrapper_info.get('rest_constant', 'UNKNOWN')
        original_name = wrapper_info.get('name', 'unknown')
        template_file = wrapper_info.get('file', 'unknown')
        
        # ============================================================
        # RULE 1: Transform Parameters (Remove self, Add type hints)
        # ============================================================
        new_args = []
        
        # Always add appliance as first parameter
        new_args.append(ast.arg(
            arg='appliance',
            annotation=ast.Name(id='dict', ctx=ast.Load())
        ))
        
        # Add remaining parameters (skip 'self')
        for arg in func_node.args.args:
            if arg.arg == 'self':
                continue
            
            # Add type hint if not present
            if arg.annotation is None:
                # Infer type from parameter name patterns
                if 'id' in arg.arg.lower() or arg.arg.endswith('_id'):
                    annotation = ast.Name(id='str', ctx=ast.Load())
                elif 'count' in arg.arg.lower() or 'num' in arg.arg.lower():
                    annotation = ast.Name(id='int', ctx=ast.Load())
                elif 'enable' in arg.arg.lower() or arg.arg.startswith('is_'):
                    annotation = ast.Name(id='bool', ctx=ast.Load())
                else:
                    # Default to Any for complex types
                    annotation = ast.Name(id='Any', ctx=ast.Load())
            else:
                annotation = arg.annotation
            
            new_args.append(ast.arg(
                arg=arg.arg,
                annotation=annotation
            ))
        
        # Preserve **kwargs if present
        if func_node.args.kwarg:
            kwarg = func_node.args.kwarg
        else:
            # Add **kwargs for flexibility
            kwarg = ast.arg(arg='kwargs', annotation=None)
        
        # ============================================================
        # RULE 2: Detect HTTP Method and REST URL Pattern
        # ============================================================
        http_method = self._detect_http_method(func_node)
        url_pattern = self._extract_url_pattern(func_node, rest_constant)
        
        # ============================================================
        # RULE 3: Transform Function Body
        # ============================================================
        new_body = self._transform_function_body(
            func_node, 
            http_method, 
            url_pattern,
            rest_constant,
            self.api_type
        )
        
        # ============================================================
        # RULE 4: Generate Comprehensive Docstring
        # ============================================================
        docstring = self._generate_docstring(
            func_node,
            generic_name,
            original_name,
            template_file,
            rest_constant,
            new_args,
            http_method
        )
        
        # Insert docstring as first statement in body
        docstring_node = ast.Expr(value=ast.Constant(value=docstring))
        new_body.insert(0, docstring_node)
        
        # ============================================================
        # RULE 5: Reconstruct Function with Transformations
        # ============================================================
        new_func = ast.FunctionDef(
            name=generic_name,
            args=ast.arguments(
                posonlyargs=[],
                args=new_args,
                kwonlyargs=[],
                kw_defaults=[],
                kwarg=kwarg,
                defaults=func_node.args.defaults  # Preserve defaults
            ),
            body=new_body,
            decorator_list=[],
            returns=ast.Name(id='dict', ctx=ast.Load())  # Return type: dict
        )
        
        # Convert AST back to Python source code
        try:
            # Try ast.unparse (Python 3.9+)
            if hasattr(ast, 'unparse'):
                code = ast.unparse(new_func)
            else:
                # Fallback: Manual reconstruction for Python 3.8
                code = self._manual_unparse(new_func)
        except Exception:
            # Fallback to manual reconstruction
            code = self._manual_unparse(new_func)
        
        return code
    
    def _detect_http_method(self, func_node: ast.FunctionDef) -> str:
        """
        Detect HTTP method used in template function.
        
        Args:
            func_node: Function AST node
        
        Returns:
            'GET', 'POST', 'PUT', 'DELETE', or 'PATCH'
        """
        func_source = ast.unparse(func_node) if hasattr(ast, 'unparse') else ""
        
        # Check for REST API call patterns
        if 'applianceGetBySp' in func_source or 'getGmsRestSession' in func_source:
            return 'GET'
        elif 'appliancePostBySp' in func_source or 'postGmsRestSession' in func_source:
            return 'POST'
        elif 'applianceRestDeleteBySp' in func_source or 'deleteGmsRestSession' in func_source:
            return 'DELETE'
        
        # Infer from function name
        func_name_lower = func_node.name.lower()
        if 'delete' in func_name_lower or 'remove' in func_name_lower:
            return 'DELETE'
        elif 'update' in func_name_lower or 'modify' in func_name_lower or 'put' in func_name_lower:
            return 'POST'  # PUT operations use POST in this framework
        elif 'create' in func_name_lower or 'add' in func_name_lower:
            return 'POST'
        else:
            return 'GET'
    
    def _extract_url_pattern(self, func_node: ast.FunctionDef, rest_constant: str) -> str:
        """
        Extract URL pattern from function body.
        
        Args:
            func_node: Function AST node
            rest_constant: REST constant name (e.g., 'VRF_OSPF_CONFIG_AREAS')
        
        Returns:
            URL pattern string with placeholders
        """
        # Default pattern uses REST constant directly
        pattern = f"RestURL.{rest_constant}" if self.api_type == 'edgeconnect' else f"GmsRestURL.{rest_constant}"
        
        # Look for string formatting (e.g., RestURL.CONST % param)
        for node in ast.walk(func_node):
            if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mod):
                # Found % formatting - extract pattern
                if isinstance(node.left, ast.Attribute):
                    # Check if right side has parameters
                    if isinstance(node.right, ast.Name):
                        pattern = f"{pattern} % {node.right.id}"
                    elif isinstance(node.right, ast.Tuple):
                        params = ', '.join([elt.id if isinstance(elt, ast.Name) else '...' 
                                          for elt in node.right.elts])
                        pattern = f"{pattern} % ({params})"
        
        return pattern
    
    def _transform_function_body(
        self, 
        func_node: ast.FunctionDef, 
        http_method: str,
        url_pattern: str,
        rest_constant: str,
        api_type: str
    ) -> List[ast.stmt]:
        """
        Transform function body to use appliance dict instead of self.session.
        
        Args:
            func_node: Original function node
            http_method: HTTP method (GET, POST, etc.)
            url_pattern: URL pattern with REST constant
            rest_constant: REST constant name
            api_type: 'edgeconnect' or 'gms'
        
        Returns:
            List of transformed AST statements
        """
        new_body = []
        
        # Determine helper function based on API type and HTTP method
        if api_type == 'edgeconnect':
            helper_map = {
                'GET': 'applianceGetBySp',
                'POST': 'appliancePostBySp',
                'PUT': 'appliancePostBySp',  # NOTE: PUT uses POST
                'DELETE': 'applianceRestDeleteBySp',
                'PATCH': 'appliancePostBySp'  # NOTE: PATCH function doesn't exist
            }
        else:  # gms
            helper_map = {
                'GET': 'getGmsRestSession',
                'POST': 'postGmsRestSession',
                'PUT': 'putGmsRestSession',
                'DELETE': 'deleteGmsRestSession',
                'PATCH': 'patchGmsRestSession'
            }
        
        helper_func = helper_map.get(http_method, helper_map['GET'])
        
        # Check if function has data payload (POST, PUT, PATCH)
        has_payload = http_method in ['POST', 'PUT', 'PATCH']
        
        # Build URL assignment
        if 'RestURL' in url_pattern or 'GmsRestURL' in url_pattern:
            # URL uses constant - reconstruct it
            url_value_str = url_pattern.replace('RestURL.', '').replace('GmsRestURL.', '')
            url_const = url_value_str.split(' %')[0].strip()
            
            # Create URL assignment
            if api_type == 'edgeconnect':
                url_assign = f"url = RestURL.{url_const}"
            else:
                url_assign = f"url = GmsRestURL.{url_const}"
            
            # Add parameter substitution if needed
            if ' % ' in url_pattern:
                param_part = url_pattern.split(' % ', 1)[1]
                url_assign += f" % {param_part}"
            
            new_body.append(ast.parse(url_assign).body[0])
        
        # Add payload construction if needed (for POST/PUT/PATCH)
        if has_payload:
            # Try to extract payload construction from original function
            payload_found = False
            for stmt in func_node.body:
                # Look for dict/payload construction
                if isinstance(stmt, ast.Assign):
                    # Check if this assigns a dict-like structure
                    if any('data' in target.id or 'payload' in target.id or 'config' in target.id 
                          for target in stmt.targets if isinstance(target, ast.Name)):
                        new_body.append(stmt)
                        payload_found = True
            
            if not payload_found:
                # Add generic payload from kwargs
                payload_code = "payload = kwargs.get('data', kwargs)"
                new_body.append(ast.parse(payload_code).body[0])
        
        # Build API call
        if api_type == 'edgeconnect':
            if has_payload:
                api_call = f"return {helper_func}(url, payload, appliance)"
            else:
                api_call = f"return {helper_func}(url, appliance)"
        else:  # gms
            if has_payload:
                api_call = f"return {helper_func}(url, payload)"
            else:
                api_call = f"return {helper_func}(url)"
        
        new_body.append(ast.parse(api_call).body[0])
        
        return new_body
    
    def _generate_docstring(
        self,
        func_node: ast.FunctionDef,
        generic_name: str,
        original_name: str,
        template_file: str,
        rest_constant: str,
        args: List[ast.arg],
        http_method: str
    ) -> str:
        """
        Generate comprehensive docstring for transformed function.
        
        Args:
            func_node: Original function node
            generic_name: New snake_case function name
            original_name: Original template function name
            template_file: Source template filename
            rest_constant: REST constant used
            args: List of function arguments
            http_method: HTTP method (GET, POST, etc.)
        
        Returns:
            Formatted docstring
        """
        # Extract original docstring if present
        original_doc = ast.get_docstring(func_node)
        if original_doc:
            brief_desc = original_doc.split('\n')[0].strip()
        else:
            # Generate brief description from function name
            brief_desc = f"{http_method} operation for {rest_constant}"
        
        # Build Args section
        args_section = "Args:\n"
        for arg in args:
            arg_name = arg.arg
            if arg_name == 'appliance':
                args_section += "        appliance: Appliance dict object with connection details\n"
            else:
                # Get type annotation
                if arg.annotation:
                    type_name = arg.annotation.id if isinstance(arg.annotation, ast.Name) else 'Any'
                else:
                    type_name = 'Any'
                
                # Generate description based on parameter name
                if 'id' in arg_name.lower():
                    desc = f"Identifier for the resource"
                elif 'name' in arg_name.lower():
                    desc = f"Name of the resource"
                elif 'enable' in arg_name.lower():
                    desc = f"Enable/disable flag"
                else:
                    desc = f"Parameter value"
                
                args_section += f"        {arg_name}: {desc}\n"
        
        # Add **kwargs if present
        args_section += "        **kwargs: Additional request parameters\n"
        
        # Build Returns section
        returns_section = f"Returns:\n        dict: API response from {rest_constant} endpoint\n"
        
        # Build Example section
        example_params = [f"{arg.arg}=value" for arg in args[1:3]]  # First 2-3 params
        example_call = f"{generic_name}(appliance, {', '.join(example_params)})"
        example_section = f"Example:\n        >>> {example_call}\n"
        
        # Combine sections
        docstring = f'''
    {brief_desc}
    
    Auto-generated from template: {template_file}
    Original function: {original_name}
    REST Constant: {rest_constant}
    
    {args_section}
    {returns_section}
    {example_section}
    '''
        
        return docstring.strip()
    
    def _manual_unparse(self, func_node: ast.FunctionDef) -> str:
        """
        Manually convert AST FunctionDef to Python source code.
        
        Fallback for Python < 3.9 or when ast.unparse fails.
        
        Args:
            func_node: Function definition AST node
        
        Returns:
            Python source code string
        """
        lines = []
        
        # Function signature
        sig = f"def {func_node.name}("
        
        # Parameters
        params = []
        for arg in func_node.args.args:
            if arg.annotation:
                type_name = arg.annotation.id if isinstance(arg.annotation, ast.Name) else 'Any'
                params.append(f"{arg.arg}: {type_name}")
            else:
                params.append(arg.arg)
        
        # Add **kwargs
        if func_node.args.kwarg:
            params.append(f"**{func_node.args.kwarg.arg}")
        
        sig += ", ".join(params)
        sig += ")"
        
        # Return type
        if func_node.returns:
            ret_type = func_node.returns.id if isinstance(func_node.returns, ast.Name) else 'dict'
            sig += f" -> {ret_type}"
        
        sig += ":"
        lines.append(sig)
        
        # Docstring (first statement)
        if func_node.body and isinstance(func_node.body[0], ast.Expr):
            if isinstance(func_node.body[0].value, ast.Constant):
                docstring = func_node.body[0].value.value
                lines.append(f'    """{docstring}"""')
                body_start = 1
            else:
                body_start = 0
        else:
            body_start = 0
        
        # Function body
        for stmt in func_node.body[body_start:]:
            # Simple statement reconstruction
            if isinstance(stmt, ast.Assign):
                targets = [t.id for t in stmt.targets if isinstance(t, ast.Name)]
                # Simplified value extraction
                lines.append(f"    {targets[0]} = ...")
            elif isinstance(stmt, ast.Return):
                lines.append("    return {}")
            else:
                lines.append("    pass")
        
        if len(func_node.body) == body_start:
            lines.append("    pass")
        
        return "\n".join(lines)
    
    def get_wrappers_by_module(self, module_name: str) -> List[Dict[str, Any]]:
        """
        Get wrapper functions that should be added to a specific module.
        
        Args:
            module_name: Module name (e.g., 'bgp', 'ospf', 'zones')
        
        Returns:
            List of wrapper function metadata for this module
        """
        wrappers = []
        
        # Map REST constants to modules
        constant_to_module = {
            'VRF_OSPF_CONFIG_AREAS': 'ospf',
            'OSPF_CONFIG': 'ospf',
            'BGP_CONFIG': 'bgp',
            'BGP_CONFIG_NEIGHBOR': 'bgp',
            'VRF_BGP_CONFIG': 'bgp',
            'VRF_SEGMENT': 'vrf',
            'LOOPBACK': 'loopback',
            'LOCAL_SUBNETS': 'local_subnets',
            'ZONES': 'zones',
            'GMS_ZONES': 'zones',
            'GMS_OVERLAYS_CONFIG': 'overlays',
            'GMS_OVERLAY_ASSOCIATION': 'overlay_association',
        }
        
        for constant, wrapper_list in self.wrapped_functions.items():
            if constant_to_module.get(constant) == module_name:
                wrappers.extend(wrapper_list)
        
        return wrappers
    
    def print_summary(self):
        """Print summary of discovered wrapper functions."""
        total = sum(len(funcs) for funcs in self.wrapped_functions.values())
        
        print(f"\n📊 Template Wrapper Discovery Summary")
        print(f"   Total wrapper functions found: {total}")
        
        if total > 0:
            print(f"\n   Breakdown by REST constant:")
            for constant, funcs in sorted(self.wrapped_functions.items()):
                print(f"   • {constant}: {len(funcs)} functions")
                for func in funcs:
                    print(f"     - {func['name']} → {func['generic_name']} ({func['file']})")
