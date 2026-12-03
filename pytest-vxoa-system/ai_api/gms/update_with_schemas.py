#!/usr/bin/env python3
"""
Script to update REST API functions with detailed schema information from OpenAPI spec

This script reads parsed_swagger.json and updates function docstrings with
detailed schema information for parameters marked as "object" or "array".

Author: Schema updater script
Date: February 10, 2026
"""

import json
import os
import re
from pathlib import Path

# Get the directory containing REST files
REST_DIR = Path(__file__).parent

def load_swagger_data():
    """Load parsed swagger data and full swagger spec with schemas"""
    # Load parsed swagger for endpoint mappings
    parsed_file = REST_DIR / 'parsed_swagger.json'
    full_file = REST_DIR / 'swagger_gms.txt'
    
    try:
        with open(parsed_file, 'r', encoding='utf-8') as f:
            parsed_data = json.load(f)
    except Exception as e:
        print(f"Error loading parsed swagger file: {e}")
        return None, None
    
    try:
        with open(full_file, 'r', encoding='utf-8') as f:
            full_data = json.load(f)
    except Exception as e:
        print(f"Error loading full swagger file: {e}")
        return parsed_data, None
    
    return parsed_data, full_data

def resolve_schema_ref(ref, full_swagger_data, depth=0):
    """Resolve $ref schema reference recursively"""
    if not ref or not full_swagger_data or depth > 5:
        return {}
    
    # Extract schema name from ref like "#/components/schemas/AlarmAction"
    if ref.startswith('#/components/schemas/'):
        schema_name = ref.split('/')[-1]
        schema = full_swagger_data.get('components', {}).get('schemas', {}).get(schema_name, {})
        
        # If the schema itself has a $ref, resolve it recursively
        if '$ref' in schema:
            return resolve_schema_ref(schema['$ref'], full_swagger_data, depth + 1)
        
        # Resolve any $ref within properties
        if 'properties' in schema:
            resolved_props = {}
            for prop_name, prop_details in schema['properties'].items():
                if '$ref' in prop_details:
                    resolved_props[prop_name] = resolve_schema_ref(prop_details['$ref'], full_swagger_data, depth + 1)
                elif prop_details.get('type') == 'array' and 'items' in prop_details:
                    if '$ref' in prop_details['items']:
                        resolved_items = resolve_schema_ref(prop_details['items']['$ref'], full_swagger_data, depth + 1)
                        resolved_props[prop_name] = {
                            'type': 'array',
                            'items': resolved_items,
                            'description': prop_details.get('description', '')
                        }
                    else:
                        resolved_props[prop_name] = prop_details
                else:
                    resolved_props[prop_name] = prop_details
            
            schema = schema.copy()
            schema['properties'] = resolved_props
        
        return schema
    
    return {}

def format_schema_description(schema, indent=12):
    """Format schema as readable description"""
    if not schema or not isinstance(schema, dict):
        return ""
    
    lines = []
    indent_str = " " * indent
    
    schema_type = schema.get('type', '')
    
    if schema_type == 'object':
        properties = schema.get('properties', {})
        required = schema.get('required', [])
        
        if properties:
            lines.append(f"{indent_str}Object with fields:")
            for prop_name, prop_details in properties.items():
                prop_type = prop_details.get('type', 'any')
                prop_desc = prop_details.get('description', '')
                req_marker = ' (required)' if prop_name in required else ' (optional)'
                
                if prop_type == 'object' and prop_details.get('properties'):
                    lines.append(f"{indent_str}  - {prop_name} ({prop_type}){req_marker}:")
                    # Nested object
                    nested_props = prop_details.get('properties', {})
                    for nested_name, nested_details in nested_props.items():
                        nested_type = nested_details.get('type', 'any')
                        nested_desc = nested_details.get('description', '')
                        lines.append(f"{indent_str}      * {nested_name} ({nested_type}): {nested_desc}")
                elif prop_type == 'array':
                    items_type = prop_details.get('items', {}).get('type', 'any')
                    lines.append(f"{indent_str}  - {prop_name} (array of {items_type}){req_marker}: {prop_desc}")
                else:
                    lines.append(f"{indent_str}  - {prop_name} ({prop_type}){req_marker}: {prop_desc}")
    
    elif schema_type == 'array':
        items = schema.get('items', {})
        items_type = items.get('type', 'any')
        
        if items_type == 'object' and items.get('properties'):
            lines.append(f"{indent_str}Array of objects with fields:")
            properties = items.get('properties', {})
            for prop_name, prop_details in properties.items():
                prop_type = prop_details.get('type', 'any')
                prop_desc = prop_details.get('description', '')
                lines.append(f"{indent_str}  - {prop_name} ({prop_type}): {prop_desc}")
        else:
            lines.append(f"{indent_str}Array of {items_type}")
    
    return '\n'.join(lines)

def extract_detailed_param_info(endpoint, full_swagger_data):
    """Extract detailed parameter information including schemas"""
    params_info = {}
    
    # Check request body for schema information
    request_body = endpoint.get('requestBody', {})
    if request_body:
        content = request_body.get('content', {})
        schema = None
        
        if 'application/json' in content:
            schema = content['application/json'].get('schema', {})
        elif 'application/x-www-form-urlencoded' in content:
            schema = content['application/x-www-form-urlencoded'].get('schema', {})
        
        if schema:
            # Handle $ref
            if '$ref' in schema:
                # Resolve the reference
                resolved_schema = resolve_schema_ref(schema['$ref'], full_swagger_data)
                schema = resolved_schema if resolved_schema else schema
            
            # Process properties
            properties = schema.get('properties', {})
            required = schema.get('required', [])
            
            for prop_name, prop_details in properties.items():
                prop_type = prop_details.get('type', 'unknown')
                
                # Store detailed info for complex types
                if prop_type in ['object', 'array']:
                    params_info[prop_name] = {
                        'type': prop_type,
                        'schema': prop_details,
                        'required': prop_name in required,
                        'description': prop_details.get('description', '')
                    }
    
    return params_info

def find_matching_endpoint(func_name, method, swagger_data):
    """Find matching endpoint in swagger data based on function name and method"""
    # Try to map function name back to resource
    # Remove common prefixes
    base_name = func_name
    for prefix in ['get_', 'add_', 'update_', 'delete_', 'post_', 'put_']:
        if base_name.startswith(prefix):
            base_name = base_name[len(prefix):]
            break
    
    # Search through all resources
    for resource_name, endpoints in swagger_data.items():
        if not isinstance(endpoints, list):
            continue
        
        for endpoint in endpoints:
            endpoint_method = endpoint.get('method', '').upper()
            
            # Match by method and check if function could be generated from this endpoint
            if endpoint_method == method.upper():
                # Check if resource name is in function name or vice versa
                resource_lower = resource_name.lower()
                if resource_lower in func_name.lower() or base_name in resource_lower:
                    return endpoint
    
    return None

def read_file(filepath):
    """Read file content"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        print(f"Error reading {filepath}: {e}")
        return None

def write_file(filepath, content):
    """Write content to file"""
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        return True
    except Exception as e:
        print(f"Error writing {filepath}: {e}")
        return False

def update_function_docstring(func_code, parsed_swagger_data, full_swagger_data):
    """Update function docstring with detailed schema information"""
    # Extract function name and method from the code
    func_match = re.search(r'def (\w+)\([^)]*\):', func_code)
    if not func_match:
        return func_code
    
    func_name = func_match.group(1)
    
    # Extract endpoint method from the code
    method_match = re.search(r'(getGmsRestSession|postGmsRestSession|putGmsRestSession|deleteGmsRestSession)', func_code)
    if not method_match:
        return func_code
    
    method_func = method_match.group(1)
    method_map = {
        'getGmsRestSession': 'GET',
        'postGmsRestSession': 'POST',
        'putGmsRestSession': 'PUT',
        'deleteGmsRestSession': 'DELETE'
    }
    method = method_map.get(method_func, 'GET')
    
    # Find matching endpoint in swagger data
    endpoint = find_matching_endpoint(func_name, method, parsed_swagger_data)
    if not endpoint:
        return func_code  # No match found, return unchanged
    
    # Extract detailed parameter info
    params_info = extract_detailed_param_info(endpoint, full_swagger_data)
    
    if not params_info:
        return func_code  # No complex parameters to update
    
    # Find the docstring
    docstring_match = re.search(r'(    """.*?""")', func_code, re.DOTALL)
    if not docstring_match:
        return func_code
    
    old_docstring = docstring_match.group(1)
    
    # Parse the existing docstring to update Parameters section
    lines = old_docstring.split('\n')
    new_lines = []
    in_params_section = False
    params_section_found = False
    
    i = 0
    while i < len(lines):
        line = lines[i]
        
        if '    Parameters:' in line:
            in_params_section = True
            params_section_found = True
            new_lines.append(line)
            i += 1
            continue
        
        if in_params_section:
            # Check if we're past the parameters section
            if line.strip() and not line.startswith('        ') and line != '    """':
                in_params_section = False
                new_lines.append(line)
                i += 1
                continue
            
            # Process parameter line
            param_match = re.match(r'        (\w+) \((object|array),', line)
            if param_match:
                param_name = param_match.group(1)
                param_type = param_match.group(2)
                
                # Check if we have detailed info for this parameter
                if param_name in params_info:
                    # Get the current line content
                    new_lines.append(line)
                    
                    # Add schema details after the parameter line
                    schema_details = format_schema_description(params_info[param_name].get('schema', {}))
                    if schema_details:
                        new_lines.append(schema_details)
                    
                    i += 1
                    continue
            
        new_lines.append(line)
        i += 1
    
    new_docstring = '\n'.join(new_lines)
    
    # Replace old docstring with new one
    updated_code = func_code.replace(old_docstring, new_docstring)
    
    return updated_code

def process_rest_file(filepath, parsed_swagger_data, full_swagger_data):
    """Process a single REST API file"""
    result = {
        'file': filepath.name,
        'status': 'skipped',
        'functions_updated': 0
    }
    
    try:
        content = read_file(filepath)
        if content is None:
            result['status'] = 'error'
            result['error'] = 'Failed to read file'
            return result
        
        original_content = content
        
        # Find all functions in the file
        func_pattern = r'(def \w+\([^)]*\):.*?(?=\ndef |\Z))'
        functions = re.findall(func_pattern, content, re.DOTALL)
        
        updated_functions = 0
        for func_code in functions:
            updated_func = update_function_docstring(func_code, parsed_swagger_data, full_swagger_data)
            if updated_func != func_code:
                content = content.replace(func_code, updated_func)
                updated_functions += 1
        
        if content != original_content:
            if write_file(filepath, content):
                result['status'] = 'updated'
                result['functions_updated'] = updated_functions
            else:
                result['status'] = 'error'
                result['error'] = 'Failed to write file'
        else:
            result['status'] = 'no_changes'
    
    except Exception as e:
        result['status'] = 'error'
        result['error'] = str(e)
    
    return result

def main():
    """Main update process"""
    print("=" * 80)
    print("REST API Schema Update Script")
    print("=" * 80)
    print()
    
    # Load swagger data
    print("Loading swagger data...")
    parsed_swagger_data, full_swagger_data = load_swagger_data()
    if not parsed_swagger_data:
        print("Failed to load swagger data!")
        return
    
    if not full_swagger_data:
        print("Warning: Full swagger data with schemas not loaded!")
        return
    
    schemas_count = len(full_swagger_data.get('components', {}).get('schemas', {}))
    print(f"Loaded {len(parsed_swagger_data)} resource groups and {schemas_count} schema definitions")
    print()
    
    # Find all REST files
    rest_files = sorted(REST_DIR.glob("*_rest.py"))
    rest_files = [f for f in rest_files if f.name not in ['example_usage.py']]
    
    print(f"Found {len(rest_files)} REST API files to process")
    print()
    
    response = input("Do you want to proceed with schema updates? (yes/no): ")
    if response.lower() not in ['yes', 'y']:
        print("Update cancelled.")
        return
    
    print("\nProcessing files...")
    print("-" * 80)
    
    results = []
    for i, filepath in enumerate(rest_files, 1):
        print(f"[{i}/{len(rest_files)}] Processing {filepath.name}...", end=' ')
        result = process_rest_file(filepath, parsed_swagger_data, full_swagger_data)
        results.append(result)
        if result['status'] == 'updated':
            print(f"[UPDATED] - {result['functions_updated']} function(s)")
        else:
            print(f"[{result['status'].upper()}]")
    
    # Summary
    updated = [r for r in results if r['status'] == 'updated']
    errors = [r for r in results if r['status'] == 'error']
    
    print("\n" + "=" * 80)
    print("Summary:")
    print("=" * 80)
    print(f"Total files processed: {len(results)}")
    print(f"Updated: {len(updated)}")
    print(f"Errors: {len(errors)}")
    
    if updated:
        total_functions = sum(r['functions_updated'] for r in updated)
        print(f"Total functions updated: {total_functions}")
    
    if errors:
        print("\nFiles with errors:")
        for r in errors:
            print(f"  - {r['file']}: {r.get('error', 'Unknown error')}")
    
    print("=" * 80)

if __name__ == "__main__":
    main()
