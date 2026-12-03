#!/usr/bin/env python3
"""
Orchestrator (GMS) API Module Generator

Auto-generates Python API wrapper modules from OpenAPI 3.0.0 specification.
Follows Approach 1 (individual parameters with type hints) and PEP 8 standards.

Usage:
    python3 generate_gms_api_modules.py [--tags TAG1,TAG2] [--validate-only]

Examples:
    # Generate all core management tags
    python3 generate_gms_api_modules.py
    
    # Generate specific tags only
    python3 generate_gms_api_modules.py --tags zones,overlays
    
    # Validate generated files without regenerating
    python3 generate_gms_api_modules.py --validate-only

Author: AI-Generated
Version: 1.0.0
"""

import json
import os
import re
import sys
import ast
import hashlib
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple, Any

# Import consolidation utilities
try:
    from consolidation_helpers import (
        detect_consolidation_patterns,
        generate_section_header,
        generate_consolidated_function
    )
    CONSOLIDATION_AVAILABLE = True
except ImportError:
    CONSOLIDATION_AVAILABLE = False
    print("⚠️  Warning: consolidation_helpers not available - will skip consolidated functions")

# Import TemplateWrapperExtractor for template scanning
try:
    from template_wrapper_extractor import TemplateWrapperExtractor
    TEMPLATE_EXTRACTOR_AVAILABLE = True
except ImportError:
    TEMPLATE_EXTRACTOR_AVAILABLE = False
    print("⚠️  Warning: template_wrapper_extractor not found - template scanning disabled")


# Core tags to generate (based on test framework usage patterns)
CORE_TAGS = [
    'zones',            # Firewall zone management
    'interfaceLabels',  # Interface label management
    'overlays',         # Business Intent Overlays (BIO)
    'overlayAssociation',  # BIO-to-appliance associations
    'appliances',       # Appliance management
    'templates',        # Configuration templates
    'alarms',           # Alarm management
    'groups',           # Appliance groups
]

# Tag to module name mapping (special cases)
TAG_TO_MODULE = {
    'overlayAssociation': 'overlay_association',
}

# Python type mapping from OpenAPI types
TYPE_MAPPING = {
    'string': 'str',
    'integer': 'int',
    'number': 'float',
    'boolean': 'bool',
    'array': 'List',
    'object': 'Dict[str, Any]',
}

# Default values for common OpenAPI types
DEFAULT_VALUES = {
    'string': '""',
    'integer': '0',
    'number': '0.0',
    'boolean': 'False',
    'array': 'None',  # Use None for optional arrays
    'object': 'None',  # Use None for optional objects
}

# HTTP method to helper function mapping
METHOD_TO_HELPER = {
    'GET': 'getGmsRestSession',
    'POST': 'postGmsRestSession',
    'PUT': 'putGmsRestSession',
    'PATCH': 'patchGmsRestSession',  # Add if exists in gmsrestsession
    'DELETE': 'deleteGmsRestSession',
}


class OpenAPISchemaExtractor:
    """Extract schema details from OpenAPI specification."""
    
    def __init__(self, spec_path: str):
        """Initialize with OpenAPI spec file path."""
        with open(spec_path, 'r') as f:
            self.spec = json.load(f)
        self.components = self.spec.get('components', {})
        self.schemas = self.components.get('schemas', {})
        self.request_bodies = self.components.get('requestBodies', {})
    
    def get_endpoints_by_tag(self, tag: str) -> List[Dict[str, Any]]:
        """Get all endpoints for a specific tag."""
        endpoints = []
        for path, methods in self.spec.get('paths', {}).items():
            for method, details in methods.items():
                if isinstance(details, dict) and tag in details.get('tags', []):
                    endpoints.append({
                        'path': path,
                        'method': method.upper(),
                        'details': details,
                    })
        return endpoints
    
    def get_all_tags(self) -> List[str]:
        """Get all unique tags from OpenAPI spec."""
        tags = set()
        for path, methods in self.spec.get('paths', {}).items():
            for method, details in methods.items():
                if isinstance(details, dict):
                    endpoint_tags = details.get('tags', [])
                    tags.update(endpoint_tags)
        return sorted(list(tags))
    
    def resolve_ref(self, ref: str) -> Dict:
        """Resolve $ref to actual schema."""
        if not ref.startswith('#/'):
            return {}
        
        parts = ref[2:].split('/')  # Remove '#/' and split
        current = self.spec
        
        for part in parts:
            if isinstance(current, dict):
                current = current.get(part, {})
            else:
                return {}
        
        return current if isinstance(current, dict) else {}
    
    def get_request_schema(self, endpoint: Dict) -> Optional[Dict]:
        """Extract request body schema from endpoint."""
        details = endpoint['details']
        request_body = details.get('requestBody', {})
        
        # Follow $ref if present
        if '$ref' in request_body:
            request_body = self.resolve_ref(request_body['$ref'])
        
        # Get JSON schema
        content = request_body.get('content', {})
        json_content = content.get('application/json', {})
        schema = json_content.get('schema', {})
        
        # Follow $ref in schema
        if '$ref' in schema:
            schema = self.resolve_ref(schema['$ref'])
        
        return schema if schema else None
    
    def extract_parameters(self, schema: Dict) -> List[Dict[str, Any]]:
        """Extract parameters from schema."""
        if not schema:
            return []
        
        properties = schema.get('properties', {})
        required = schema.get('required', [])
        
        # Check for dynamic key pattern (e.g., IpAddress1, hostname1, <segment_id>, (ifname), x.x.x.x/x, etc.)
        # These are placeholders indicating the actual key varies by use case
        dynamic_key_patterns = [
            'IpAddress', 'ipaddress', 'hostname', 'HostName', 'ifname', 
            'InterfaceName', 'MacAddress', 'VlanId', 'SubnetId'
        ]
        
        for prop_name in properties.keys():
            # Check for bracketed placeholders: <key> or (key)
            if prop_name.startswith('<') or prop_name.startswith('('):
                return []  # Dynamic key pattern - use dict parameter
            
            # Check for IP/subnet patterns: x.x.x.x, x.x.x.x/x, etc.
            if ('.' in prop_name and prop_name.count('.') >= 3) or '/' in prop_name:
                return []  # Dynamic key pattern - use dict parameter
            
            # Strip trailing numbers and check against patterns
            base_name = prop_name.rstrip('0123456789')
            if base_name in dynamic_key_patterns:
                # This is a dynamic key pattern - use dict parameter
                return []  # Return empty to trigger dict parameter usage
        
        parameters = []
        
        for prop_name, prop_details in properties.items():
            # Follow $ref if present
            if '$ref' in prop_details:
                prop_details = self.resolve_ref(prop_details['$ref'])
            
            param_type = prop_details.get('type', 'object')
            python_type = TYPE_MAPPING.get(param_type, 'Any')
            
            # Handle arrays with item types
            if param_type == 'array':
                items = prop_details.get('items', {})
                if '$ref' in items:
                    items = self.resolve_ref(items['$ref'])
                item_type = items.get('type', 'Any')
                item_python_type = TYPE_MAPPING.get(item_type, 'Any')
                python_type = f'List[{item_python_type}]'
            
            # Extract enum values if present
            enum_values = prop_details.get('enum', [])
            
            # Extract additional constraints
            constraints = {}
            if 'minimum' in prop_details:
                constraints['minimum'] = prop_details['minimum']
            if 'maximum' in prop_details:
                constraints['maximum'] = prop_details['maximum']
            if 'minLength' in prop_details:
                constraints['minLength'] = prop_details['minLength']
            if 'maxLength' in prop_details:
                constraints['maxLength'] = prop_details['maxLength']
            
            parameters.append({
                'name': prop_name,
                'type': python_type,
                'required': prop_name in required,
                'description': prop_details.get('description', ''),
                'default': prop_details.get('default'),
                'openapi_type': param_type,
                'enum': enum_values,
                'constraints': constraints,
            })
        
        return parameters


class URLConstantManager:
    """Manages URL constants in GmsRestURL class."""
    
    def __init__(self, rest_url_file: str):
        """
        Initialize with path to GmsRestURL file.
        
        Args:
            rest_url_file: Path to api/common/gmsrestsession.py containing GmsRestURL class
        """
        self.rest_url_file = rest_url_file
        self.constants: Dict[str, str] = {}  # constant_name -> url_path
        self._load_existing_constants()
    
    def _load_existing_constants(self):
        """
        Parse GmsRestURL file and extract existing constants.
        
        Loads all existing URL constants from the GmsRestURL class to avoid duplicates
        and enable constant lookup by URL path.
        """
        if not os.path.exists(self.rest_url_file):
            return
        
        with open(self.rest_url_file, 'r') as f:
            content = f.read()
        
        # Find GmsRestURL class definition
        class_match = re.search(r'class GmsRestURL\(object\):(.*?)(?=\nclass |\Z)', content, re.DOTALL)
        if not class_match:
            return
        
        class_body = class_match.group(1)
        
        # Extract constant assignments: CONSTANT_NAME = "url/path"
        # Pattern matches:
        #   GMS_OVERLAYS_CONFIG = "gms/overlays/config"
        #   GMS_OVERLAYS_CONFIG_ID = "gms/overlays/config/%s"
        pattern = r'^\s+([A-Z_][A-Z0-9_]*)\s*=\s*["\']([^"\']+)["\']'
        
        for match in re.finditer(pattern, class_body, re.MULTILINE):
            constant_name = match.group(1)
            url_path = match.group(2)
            self.constants[constant_name] = url_path
    
    def find_constant_for_path(self, path: str) -> Optional[str]:
        """
        Find existing constant name for URL path.
        
        Args:
            path: URL path from OpenAPI spec (e.g., "/gms/overlays/config")
        
        Returns:
            str: Constant name if found (e.g., "GMS_OVERLAYS_CONFIG")
            None: If no matching constant exists
        
        Example:
            >>> manager.find_constant_for_path("/gms/overlays/config")
            'GMS_OVERLAYS_CONFIG'
        """
        # Normalize path - remove leading/trailing slashes
        normalized_path = path.strip('/')
        
        # Check for exact match
        for const_name, const_path in self.constants.items():
            if const_path.strip('/') == normalized_path:
                return const_name
        
        # Check for parameterized match (path with %s placeholders)
        # Convert OpenAPI path params {id} to %s format
        # /gms/overlays/config/{id} -> gms/overlays/config/%s
        parameterized_path = re.sub(r'\{[^}]+\}', '%s', normalized_path)
        
        for const_name, const_path in self.constants.items():
            if const_path.strip('/') == parameterized_path:
                return const_name
        
        return None
    
    def generate_constant_name(self, path: str) -> str:
        """
        Generate UPPER_CASE constant name from URL path.
        
        Args:
            path: URL path from OpenAPI spec (e.g., "/gms/overlays/config/{id}")
        
        Returns:
            str: Generated constant name (e.g., "GMS_OVERLAYS_CONFIG_ID")
        
        Algorithm:
            1. Remove leading/trailing slashes
            2. Replace {param} with PARAM (uppercase)
            3. Replace / with _
            4. Convert to UPPER_CASE
        
        Example:
            >>> manager.generate_constant_name("/gms/overlays/config/{id}")
            'GMS_OVERLAYS_CONFIG_ID'
            >>> manager.generate_constant_name("/gms/zones")
            'GMS_ZONES'
        """
        # Remove leading/trailing slashes
        normalized = path.strip('/')
        
        # Replace {param} with PARAM
        # /gms/overlays/config/{id} -> gms/overlays/config/id
        normalized = re.sub(r'\{([^}]+)\}', r'\1', normalized)
        
        # Replace / with _
        normalized = normalized.replace('/', '_')
        
        # Convert camelCase to snake_case first
        # overlayConfig -> overlay_config
        s1 = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', normalized)
        s2 = re.sub('([a-z0-9])([A-Z])', r'\1_\2', s1)
        
        # Convert to UPPER_CASE
        constant_name = s2.upper()
        
        # Clean up multiple underscores
        constant_name = re.sub('_+', '_', constant_name)
        
        return constant_name
    
    def add_constant(self, constant_name: str, url_path: str) -> bool:
        """
        Add new constant to GmsRestURL file.
        
        Args:
            constant_name: Name of constant to add (e.g., "GMS_OVERLAYS_CONFIG_ID")
            url_path: URL path value (e.g., "gms/overlays/config/%s")
        
        Returns:
            bool: True if constant was added, False if already exists or error
        
        Process:
            1. Check if constant already exists
            2. Find GmsRestURL class in file
            3. Find insertion point (end of class before closing)
            4. Add constant with proper indentation
            5. Update internal cache
        
        Example:
            >>> manager.add_constant("GMS_OVERLAYS_CONFIG_ID", "gms/overlays/config/%s")
            True
        """
        # Check if already exists
        if constant_name in self.constants:
            return False
        
        if not os.path.exists(self.rest_url_file):
            print(f"Warning: GmsRestURL file not found: {self.rest_url_file}")
            return False
        
        with open(self.rest_url_file, 'r') as f:
            lines = f.readlines()
        
        # Find GmsRestURL class and last constant line
        class_start = -1
        last_constant_line = -1
        
        for i, line in enumerate(lines):
            if 'class GmsRestURL(object):' in line or 'class GmsRestURL:' in line:
                class_start = i
            elif class_start != -1 and re.match(r'^\s+[A-Z_][A-Z0-9_]*\s*=', line):
                last_constant_line = i
        
        if class_start == -1:
            print(f"Warning: GmsRestURL class not found in {self.rest_url_file}")
            return False
        
        # Insert after last constant or after class definition
        insert_line = last_constant_line + 1 if last_constant_line != -1 else class_start + 1
        
        # Normalize path - remove leading slash, convert {param} to %s
        normalized_path = url_path.strip('/')
        normalized_path = re.sub(r'\{[^}]+\}', '%s', normalized_path)
        
        # Create new constant line with proper indentation
        new_line = f'    {constant_name} = "{normalized_path}"\n'
        
        # Insert the new constant
        lines.insert(insert_line, new_line)
        
        # Write back to file
        with open(self.rest_url_file, 'w') as f:
            f.writelines(lines)
        
        # Update cache
        self.constants[constant_name] = normalized_path
        
        return True


class PythonFunctionGenerator:
    """Generate Python function code from OpenAPI endpoint."""
    
    def __init__(self, extractor: OpenAPISchemaExtractor, url_manager: URLConstantManager):
        self.extractor = extractor
        self.url_manager = url_manager
    
    def camel_to_snake(self, name: str) -> str:
        """Convert camelCase to snake_case."""
        # Insert underscore before uppercase letters
        name = re.sub(r'([a-z0-9])([A-Z])', r'\1_\2', name)
        return name.lower()
    
    def generate_function_name(self, endpoint: Dict) -> str:
        """
        Generate meaningful function name using enhanced 5-step algorithm.
        
        Priority Order (Guideline 1):
            Step 0: Check path for distinctive action segments (e.g., addMultiple, deleteAll)
            Step 1: Use 'summary' field
            Step 2: Use 'description' field
            Step 3: Derive from path + HTTP method
            Step 4: Use operationId as last resort (cleaned up)
        """
        method = endpoint['method']
        path = endpoint['path']
        details = endpoint['details']
        
        # Step 0: Check path for distinctive action segments (HIGHEST PRIORITY)
        # Handles cases like /zones/addMultiple where path is more specific than summary
        name = self._name_from_path_action(path, method)
        if name:
            return name
        
        # Step 1: Check summary field
        summary = details.get('summary', '')
        if summary and len(summary) > 10:
            name = self._name_from_summary(summary, method)
            if name:
                return name
        
        # Step 2: Check description field
        description = details.get('description', '')
        if description and len(description) > 10:
            name = self._name_from_description(description, method)
            if name:
                return name
        
        # Step 3: Derive from path + HTTP method
        name = self._name_from_path_and_method(path, method)
        if name:
            return name
        
        # Step 4: Use operationId as last resort (cleaned up)
        operation_id = details.get('operationId', '')
        if operation_id:
            return self._clean_operation_id(operation_id, method)
        
        return 'unknown_function'
    
    def _name_from_path_action(self, path: str, method: str) -> str:
        """
        Extract function name from path when it contains distinctive action segments.
        
        Handles patterns like:
            /zones/addMultiple → add_multiple_zones
            /overlays/deleteAll → delete_all_overlays
            /appliances/getStatistics → get_statistics_appliances
        
        Returns empty string if no distinctive action found.
        """
        # Known action patterns that should trigger path-based naming
        action_patterns = [
            r'add(Multiple|All|Bulk)',
            r'delete(Multiple|All|Bulk)',
            r'update(Multiple|All|Bulk)',
            r'get(All|Multiple|Statistics)',
            r'list(All)?',
            r'create(Multiple|All|Bulk)',
            r'remove(Multiple|All|Bulk)',
        ]
        
        # Extract last path segment (usually the most specific)
        path_segments = [p for p in path.split('/') if p and not p.startswith('{')]
        if not path_segments:
            return ''
        
        # Check last segment for action patterns
        last_segment = path_segments[-1]
        
        for pattern in action_patterns:
            match = re.match(pattern, last_segment, re.IGNORECASE)
            if match:
                # Found a distinctive action - construct name from it
                # Example: "addMultiple" → "add_multiple"
                action = self.camel_to_snake(last_segment)
                
                # Get resource names from earlier path segments
                # /zones/config/addMultiple → ['zones', 'config']
                resource_parts = path_segments[:-1]
                
                # Filter out generic segments
                generic_segments = {'config', 'state', 'api', 'v1', 'v2', 'v3', 'gms'}
                resource_parts = [p for p in resource_parts if p.lower() not in generic_segments]
                
                if resource_parts:
                    resource_name = '_'.join(resource_parts)
                    # Construct: action_resource (e.g., add_multiple_zones)
                    return f"{action}_{resource_name}"
                else:
                    # No resource parts, just return action
                    return action
        
        return ''
    
    def _name_from_summary(self, summary: str, method: str) -> str:
        """Extract function name from OpenAPI summary field."""
        # Clean up ambiguous verb patterns: "add/updates" → "add", "create/update" → "create"
        # Pick verb based on HTTP method
        summary = summary.lower()
        
        # Handle patterns like "add/updates", "create/update", "set/modify"
        ambiguous_patterns = [
            (r'\badd/updates?\b', 'add' if method == 'POST' else 'update'),
            (r'\bcreate/updates?\b', 'create' if method == 'POST' else 'update'),
            (r'\bset/updates?\b', 'set'),
            (r'\bmodify/updates?\b', 'update'),
            (r'\bconfigure/updates?\b', 'configure'),
        ]
        
        for pattern, replacement in ambiguous_patterns:
            summary = re.sub(pattern, replacement, summary)
        
        # Convert to lowercase and split into words
        words = re.findall(r'\b[a-zA-Z]+\b', summary)
        
        # Remove common stop words AND redundant suffixes
        stop_words = {'the', 'a', 'an', 'all', 'for', 'from', 'to', 'of', 'in', 'on', 'at', 'by',
                      'configuration', 'data', 'settings', 'information', 'details'}
        keywords = [w for w in words if w not in stop_words and len(w) > 2]
        
        if not keywords:
            return ''
        
        # Get HTTP method verb
        verb = self._get_method_verb(method)
        
        # Check if first keyword is already a verb or verb synonym
        # If so, don't prepend the verb (avoid get_get, add_add, delete_delete)
        verb_synonyms = {
            'get': ['get', 'retrieve', 'retrieves', 'fetch', 'fetches', 'list', 'lists', 'show', 'shows'],
            'add': ['add', 'adds', 'create', 'creates', 'configure', 'configures', 'set', 'sets'],
            'update': ['update', 'updates', 'modify', 'modifies', 'change', 'changes', 'edit', 'edits'],
            'delete': ['delete', 'deletes', 'remove', 'removes', 'clear', 'clears'],
        }
        
        # Check if first keyword is a verb synonym
        first_keyword = keywords[0] if keywords else ''
        
        # Normalize plural verbs to singular: deletes → delete, adds → add, removes → remove
        # This fixes issues like "deletes_zones" becoming "delete_zones"
        if first_keyword.endswith('s') and len(first_keyword) > 3:
            singular = first_keyword[:-1]
            # Check if singular form is a known verb
            if any(singular in synonyms for synonyms in verb_synonyms.values()):
                first_keyword = singular
                keywords[0] = singular  # Update keywords list too
        
        is_verb_already_present = any(first_keyword in synonyms for synonyms in verb_synonyms.values())
        
        if is_verb_already_present:
            # First keyword is already a verb, use keywords as-is (don't prepend)
            name_parts = keywords[:5]
            name = '_'.join(name_parts)
        else:
            # First keyword is NOT a verb, prepend the HTTP method verb
            name_parts = keywords[:5]
            name = '_'.join([verb] + name_parts)
        
        # Clean up
        name = re.sub(r'_+', '_', name)
        return name.strip('_')
    
    def _name_from_description(self, description: str, method: str) -> str:
        """Extract function name from description field."""
        # Use first sentence only
        first_sentence = description.split('.')[0] if '.' in description else description
        first_sentence = first_sentence.lower()
        
        # Handle ambiguous verb patterns (same as _name_from_summary)
        ambiguous_patterns = [
            (r'\badd/updates?\b', 'add' if method == 'POST' else 'update'),
            (r'\bcreate/updates?\b', 'create' if method == 'POST' else 'update'),
            (r'\bset/updates?\b', 'set'),
            (r'\bmodify/updates?\b', 'update'),
            (r'\bconfigure/updates?\b', 'configure'),
        ]
        
        for pattern, replacement in ambiguous_patterns:
            first_sentence = re.sub(pattern, replacement, first_sentence)
        
        # Similar processing to summary
        words = re.findall(r'\b[a-zA-Z]+\b', first_sentence)
        stop_words = {'the', 'a', 'an', 'all', 'for', 'from', 'to', 'of', 'in', 'on', 'at', 'by', 'this', 'api', 'is', 'used',
                      'gms', 'orchestrator',
                      'configuration', 'data', 'settings', 'information', 'details'}
        keywords = [w for w in words if w not in stop_words and len(w) > 2]
        
        if not keywords:
            return ''
        
        # Get HTTP method verb
        verb = self._get_method_verb(method)
        
        # Check if first keyword is already a verb or verb synonym (same logic as _name_from_summary)
        verb_synonyms = {
            'get': ['get', 'retrieve', 'retrieves', 'fetch', 'fetches', 'list', 'lists', 'show', 'shows'],
            'add': ['add', 'adds', 'create', 'creates', 'configure', 'configures', 'set', 'sets'],
            'update': ['update', 'updates', 'modify', 'modifies', 'change', 'changes', 'edit', 'edits'],
            'delete': ['delete', 'deletes', 'remove', 'removes', 'clear', 'clears'],
        }
        
        # Check if first keyword is a verb synonym
        first_keyword = keywords[0] if keywords else ''
        
        # Normalize plural verbs to singular: deletes → delete, adds → add, removes → remove
        if first_keyword.endswith('s') and len(first_keyword) > 3:
            singular = first_keyword[:-1]
            # Check if singular form is a known verb
            if any(singular in synonyms for synonyms in verb_synonyms.values()):
                first_keyword = singular
                keywords[0] = singular  # Update keywords list too
        
        is_verb_already_present = any(first_keyword in synonyms for synonyms in verb_synonyms.values())
        
        if is_verb_already_present:
            # First keyword is already a verb, use keywords as-is (don't prepend)
            name_parts = keywords[:5]
            name = '_'.join(name_parts)
        else:
            # First keyword is NOT a verb, prepend the HTTP method verb
            name_parts = keywords[:5]
            name = '_'.join([verb] + name_parts)
        
        name = re.sub(r'_+', '_', name)
        return name.strip('_')
    
    def _name_from_path_and_method(self, path: str, method: str) -> str:
        """Generate name from endpoint path and HTTP method."""
        path_parts = [p for p in path.split('/') if p and not p.startswith('{')]
        
        if not path_parts:
            return ''
        
        verb = self._get_method_verb(method)
        name_parts = '_'.join(path_parts)
        name = verb + '_' + self.camel_to_snake(name_parts)
        
        # Clean up
        name = re.sub(r'_+', '_', name)
        return name.strip('_')
    
    def _clean_operation_id(self, operation_id: str, method: str) -> str:
        """Clean up operationId for use as function name."""
        # Strip random number suffixes
        clean = re.sub(r'\d+$', '', operation_id)
        
        # Replace spaces with underscores
        clean = clean.replace(' ', '_')
        
        # Remove special characters
        clean = re.sub(r'[^a-zA-Z0-9_]', '', clean)
        
        if not clean:
            return 'unknown_function'
        
        # Convert to snake_case
        return self.camel_to_snake(clean)
    
    def _get_method_verb(self, method: str) -> str:
        """Get appropriate verb for HTTP method (Guideline 1)."""
        verb_map = {
            'GET': 'get',
            'POST': 'add',
            'PUT': 'update',
            'PATCH': 'update',
            'DELETE': 'delete',
        }
        return verb_map.get(method, method.lower())
    
    def generate_function(self, endpoint: Dict, override_func_name: str = None) -> str:
        """Generate complete function code.
        
        Args:
            endpoint: OpenAPI endpoint dict
            override_func_name: Optional function name to use instead of auto-generated
        """
        func_name = override_func_name if override_func_name else self.generate_function_name(endpoint)
        method = endpoint['method']
        path = endpoint['path']
        summary = endpoint['details'].get('summary', 'No description available')
        
        # Extract path parameters
        path_params = re.findall(r'\{(\w+)\}', path)
        
        # Extract request body parameters
        schema = self.extractor.get_request_schema(endpoint)
        body_params = self.extractor.extract_parameters(schema) if schema else []
        
        # Detect if we should use dict parameter (empty body_params but schema exists)
        use_dict_param = (schema is not None and len(body_params) == 0 and method in ['POST', 'PUT', 'PATCH'])
        
        # Separate required and optional parameters
        required_params = [p for p in body_params if p['required']]
        optional_params = [p for p in body_params if not p['required']]
        
        # Generate function signature
        signature_lines = [f"def {func_name}("]
        # Note: GMS/Orchestrator APIs don't need appliance parameter
        
        # Add path parameters
        for param in path_params:
            signature_lines.append(f"    {self.camel_to_snake(param)}: str,")
        
        if use_dict_param:
            # Use dict parameter for dynamic key patterns
            signature_lines.append("    data: dict,")
        else:
            # Add required body parameters
            for param in required_params:
                param_name = self.camel_to_snake(param['name'])
                param_type = param['type']
                signature_lines.append(f"    {param_name}: {param_type},")
            
            # Add optional parameters with defaults
            for param in optional_params:
                param_name = self.camel_to_snake(param['name'])
                param_type = param['type']
                
                # Determine default value
                if param['default'] is not None:
                    if isinstance(param['default'], str):
                        default = f'"{param["default"]}"'
                    elif isinstance(param['default'], bool):
                        default = str(param['default'])
                    else:
                        default = str(param['default'])
                else:
                    default = DEFAULT_VALUES.get(param['openapi_type'], 'None')
                
                # Use Optional for nullable types
                if default == 'None' and not param_type.startswith('Optional'):
                    param_type = f'Optional[{param_type}]'
                
                signature_lines.append(f"    {param_name}: {param_type} = {default},")
        
        signature_lines.append(") -> dict:")
        
        # Generate docstring
        docstring_lines = [
            '    """',
            f'    {summary}',
            '    ',
        ]
        
        if path_params or body_params or use_dict_param:
            docstring_lines.append('    Args:')
            # Note: No appliance parameter for GMS/Orchestrator APIs
            
            for param in path_params:
                docstring_lines.append(f'        {self.camel_to_snake(param)}: Path parameter')
            
            if use_dict_param:
                docstring_lines.append('        data: Request payload dict (schema uses dynamic keys)')
            else:
                for param in required_params + optional_params:
                    param_name = self.camel_to_snake(param['name'])
                    desc = param['description'] or 'No description'
                    param_type = param.get('openapi_type', '')
                    
                    # Include type information for clarity
                    type_hint = f" ({param_type})" if param_type and param_type != 'object' else ""
                    
                    # Handle enum values if present
                    enum_info = ""
                    if 'enum' in param and param['enum']:
                        enum_values = ', '.join([str(e) for e in param['enum'][:5]])  # Show first 5
                        if len(param['enum']) > 5:
                            enum_values += ', ...'
                        enum_info = f" Valid values: {enum_values}."
                    
                    # Build full description with optional/required marker
                    req_marker = " (required)" if param.get('required') else " (optional)"
                    full_desc = f"{desc}{enum_info}"
                    
                    # Don't truncate - include full description for better docs
                    # Split long descriptions across multiple lines for readability
                    if len(full_desc) > 100:
                        # Add first line with parameter name
                        docstring_lines.append(f'        {param_name}{type_hint}{req_marker}: {full_desc[:100]}')
                        # Add continuation lines
                        remaining = full_desc[100:]
                        while remaining:
                            chunk = remaining[:100]
                            docstring_lines.append(f'            {chunk}')
                            remaining = remaining[100:]
                    else:
                        docstring_lines.append(f'        {param_name}{type_hint}{req_marker}: {full_desc}')
        
        docstring_lines.extend([
            '    ',
            '    Returns:',
            '        dict: API response',
            '    """',
        ])
        
        # Generate function body (framework-integrated)
        body_lines = []
        
        # Add entry logging for all functions
        log_params = []
        for param in path_params:
            log_params.append(f'{self.camel_to_snake(param)}={{{self.camel_to_snake(param)}}}')
        if log_params:
            log_msg = f'{func_name}(' + ', '.join(log_params) + ')'
            body_lines.append(f'    logger.debug(f\"{log_msg}\")')
            body_lines.append('    ')
        
        # Use URLConstantManager to find or create GmsRestURL constant
        url_path = path.strip('/')
        constant_name = self.url_manager.find_constant_for_path(url_path)
        
        if not constant_name:
            # Generate new constant name and add to GmsRestURL file
            constant_name = self.url_manager.generate_constant_name(url_path)
            # Convert path parameters to %s format for constant
            parameterized_path = re.sub(r'\{[^}]+\}', '%s', url_path)
            self.url_manager.add_constant(constant_name, parameterized_path)
            print(f"  Added new constant: GmsRestURL.{constant_name} = \"{parameterized_path}\"")
        
        # Generate code using GmsRestURL constant
        if path_params:
            param_names = ', '.join([self.camel_to_snake(p) for p in path_params])
            body_lines.append(f'    url = GmsRestURL.{constant_name} % ({param_names})')
        else:
            body_lines.append(f'    url = GmsRestURL.{constant_name}')
        
        # Build payload for POST/PUT/PATCH
        if method in ['POST', 'PUT', 'PATCH']:
            if use_dict_param:
                # Use dict parameter directly
                body_lines.append('    ')
                # No payload building needed - data is passed directly
            elif body_params:
                body_lines.append('    ')
                body_lines.append('    payload = {')
                
                for param in required_params + optional_params:
                    original_name = param['name']
                    snake_name = self.camel_to_snake(param['name'])
                    body_lines.append(f'        "{original_name}": {snake_name},')
                
                body_lines.append('    }')
        
        # Make API call using framework helpers
        body_lines.append('    ')
        helper_func = METHOD_TO_HELPER[method]
        
        if method == 'GET':
            body_lines.append(f'    return {helper_func}(url)')
        elif method in ['POST', 'PUT', 'PATCH']:
            if use_dict_param:
                body_lines.append(f'    return {helper_func}(url, data)')
            elif body_params:
                body_lines.append(f'    return {helper_func}(url, payload)')
            else:
                # Empty payload
                body_lines.append(f'    return {helper_func}(url, {{}})')
        elif method == 'DELETE':
            body_lines.append(f'    return {helper_func}(url)')
        
        # Combine all parts
        function_code = '\n'.join(signature_lines + docstring_lines + body_lines)
        
        return function_code


class HelperFunctionGenerator:
    """Generate framework helper functions based on available API endpoints."""
    
    def __init__(self, tag: str, endpoints: List[Dict], base_functions: List[str]):
        """
        Initialize helper function generator.
        
        Args:
            tag: API tag name (e.g., 'interfaceLabels', 'zones')
            endpoints: List of endpoint definitions from OpenAPI spec
            base_functions: List of base function names already generated
        """
        self.tag = tag
        self.endpoints = endpoints
        self.base_functions = set(base_functions)
        self.module_name = self._normalize_tag(tag)
    
    def _normalize_tag(self, tag: str) -> str:
        """Convert tag to normalized resource name."""
        # Remove plurals for singular operations
        if tag.endswith('s') and tag not in ['zones', 'flows']:
            return tag[:-1]
        return tag
    
    def generate_helpers(self) -> str:
        """Generate all appropriate helper functions for this module."""
        lines = []
        
        # Add section header
        lines.extend([
            '',
            '',
            '# ============================================================================',
            '# HELPER FUNCTIONS - Common usage patterns',
            '# ============================================================================',
            '',
            '',
        ])
        
        # Detect available operations (GET/POST/PUT/DELETE)
        has_get_all = self._has_function_pattern('get.*all|get.*list')
        has_get_by_id = self._has_path_parameter()
        has_create = self._has_method('POST')
        has_update = self._has_method('PUT')
        has_delete = self._has_method('DELETE')
        
        # Generate helper functions based on detected capabilities
        helpers_generated = []
        
        # 1. Get by name/ID helpers (if GET endpoints exist)
        if has_get_all:
            name_lookup = self._generate_get_by_name_helper()
            if name_lookup:
                lines.extend(name_lookup)
                helpers_generated.append('get_by_name')
        
        # 2. Exists check helper
        if has_get_all:
            exists_check = self._generate_exists_helper()
            if exists_check:
                lines.extend(exists_check)
                helpers_generated.append('exists')
        
        # 3. Create/configure convenience wrapper
        if has_create:
            create_wrapper = self._generate_create_wrapper()
            if create_wrapper:
                lines.extend(create_wrapper)
                helpers_generated.append('create_wrapper')
        
        # 4. Batch operations (if applicable)
        if has_create and 'multiple' not in ' '.join(self.base_functions).lower():
            batch_helper = self._generate_batch_create_helper()
            if batch_helper:
                lines.extend(batch_helper)
                helpers_generated.append('batch_create')
        
        # 5. Delete all helper (if DELETE exists)
        if has_delete and has_get_all:
            delete_all = self._generate_delete_all_helper()
            if delete_all:
                lines.extend(delete_all)
                helpers_generated.append('delete_all')
        
        # Return empty string if no helpers generated
        if not helpers_generated:
            return ''
        
        return '\n'.join(lines)
    
    def _has_function_pattern(self, pattern: str) -> bool:
        """Check if any base function matches the pattern."""
        import re
        for func in self.base_functions:
            if re.search(pattern, func, re.IGNORECASE):
                return True
        return False
    
    def _has_path_parameter(self) -> bool:
        """Check if any endpoint has path parameters (like {id})."""
        for endpoint in self.endpoints:
            if '{' in endpoint.get('path', ''):
                return True
        return False
    
    def _has_method(self, method: str) -> bool:
        """Check if any endpoint uses the specified HTTP method."""
        for endpoint in self.endpoints:
            if endpoint.get('method', '').upper() == method:
                return True
        return False
    
    def _generate_get_by_name_helper(self) -> List[str]:
        """Generate helper to get resource by name instead of ID."""
        resource = self.module_name.replace('_', ' ').title().replace(' ', '')
        
        return [
            f'def get_{self.module_name}_by_name(name: str, gms: object) -> Optional[Dict[str, Any]]:',
            f'    """',
            f'    Get {resource} by name.',
            f'    ',
            f'    Args:',
            f'        name: Name of the {resource.lower()}',
            f'        gms: GMS session object',
            f'    ',
            f'    Returns:',
            f'        dict: {resource} data if found, None otherwise',
            f'    ',
            f'    Example:',
            f'        >>> resource = get_{self.module_name}_by_name("MyResource", gms)',
            f'    """',
            f'    logger.debug(f"Looking up {resource.lower()} by name: {{name}}")',
            f'    ',
            f'    # Get all resources and search by name',
            f'    all_resources = get_all_{self.module_name}s(gms) if "get_all_{self.module_name}s" in dir() else {{}}',
            f'    ',
            f'    # Search logic depends on response structure',
            f'    if isinstance(all_resources, list):',
            f'        for item in all_resources:',
            f'            if isinstance(item, dict) and item.get("name") == name:',
            f'                logger.debug(f"Found {resource.lower()} \'{{name}}\' with ID: {{item.get(\'id\')}}")',
            f'                return item',
            f'    elif isinstance(all_resources, dict):',
            f'        for key, item in all_resources.items():',
            f'            if isinstance(item, dict) and item.get("name") == name:',
            f'                logger.debug(f"Found {resource.lower()} \'{{name}}\' with key: {{key}}")',
            f'                return item',
            f'    ',
            f'    logger.debug(f"{resource} \'{{name}}\' not found")',
            f'    return None',
            '',
            '',
        ]
    
    def _generate_exists_helper(self) -> List[str]:
        """Generate helper to check if resource exists by name."""
        resource = self.module_name
        
        return [
            f'def {resource}_exists(name: str, gms: object) -> bool:',
            f'    """',
            f'    Check if {resource.replace("_", " ")} exists by name.',
            f'    ',
            f'    Args:',
            f'        name: Name to check',
            f'        gms: GMS session object',
            f'    ',
            f'    Returns:',
            f'        bool: True if exists, False otherwise',
            f'    ',
            f'    Example:',
            f'        >>> if {resource}_exists("MyResource", gms):',
            f'        ...     print("Found it!")',
            f'    """',
            f'    result = get_{resource}_by_name(name, gms) if "get_{resource}_by_name" in dir() else None',
            f'    exists = result is not None',
            f'    logger.debug(f"{resource.replace("_", " ").title()} \'{{name}}\' exists: {{exists}}")',
            f'    return exists',
            '',
            '',
        ]
    
    def _generate_create_wrapper(self) -> List[str]:
        """Generate convenience wrapper for create/configure operations."""
        resource = self.module_name
        
        return [
            f'def configure_{resource}(config: Dict[str, Any], gms: object) -> dict:',
            f'    """',
            f'    Configure {resource.replace("_", " ")} with provided config.',
            f'    ',
            f'    Convenience wrapper that handles common configuration patterns.',
            f'    ',
            f'    Args:',
            f'        config: Configuration dictionary',
            f'        gms: GMS session object',
            f'    ',
            f'    Returns:',
            f'        dict: API response',
            f'    ',
            f'    Example:',
            f'        >>> config = {{"name": "MyResource", "enabled": True}}',
            f'        >>> configure_{resource}(config, gms)',
            f'    """',
            f'    logger.info(f"Configuring {resource.replace("_", " ")}: {{config.get(\'name\', \'<unnamed>\')}}")',
            f'    ',
            f'    # Use available create/update function',
            f'    # This is a template - customize based on actual API endpoints',
            f'    logger.warning("configure_{resource} is a template - customize for your use case")',
            f'    return {{}}',
            '',
            '',
        ]
    
    def _generate_batch_create_helper(self) -> List[str]:
        """Generate helper for batch creation of resources."""
        resource = self.module_name
        
        return [
            f'def create_multiple_{resource}s(configs: List[Dict[str, Any]], gms: object) -> List[dict]:',
            f'    """',
            f'    Create multiple {resource.replace("_", " ")}s.',
            f'    ',
            f'    Args:',
            f'        configs: List of configuration dictionaries',
            f'        gms: GMS session object',
            f'    ',
            f'    Returns:',
            f'        list: List of API responses',
            f'    ',
            f'    Example:',
            f'        >>> configs = [{{"name": "Item1"}}, {{"name": "Item2"}}]',
            f'        >>> results = create_multiple_{resource}s(configs, gms)',
            f'    """',
            f'    logger.info(f"Creating {{len(configs)}} {resource.replace("_", " ")}(s)")',
            f'    ',
            f'    results = []',
            f'    for config in configs:',
            f'        try:',
            f'            result = configure_{resource}(config, gms)',
            f'            results.append(result)',
            f'        except Exception as e:',
            f'            logger.error(f"Failed to create {resource}: {{e}}")',
            f'            results.append(None)',
            f'    ',
            f'    logger.debug(f"Created {{len([r for r in results if r])}} of {{len(configs)}} {resource.replace("_", " ")}(s)")',
            f'    return results',
            '',
            '',
        ]
    
    def _generate_delete_all_helper(self) -> List[str]:
        """Generate helper to delete all resources."""
        resource = self.module_name
        
        return [
            f'def delete_all_{resource}s(gms: object) -> List[dict]:',
            f'    """',
            f'    Delete all {resource.replace("_", " ")}s.',
            f'    ',
            f'    Args:',
            f'        gms: GMS session object',
            f'    ',
            f'    Returns:',
            f'        list: List of deletion results',
            f'    ',
            f'    Example:',
            f'        >>> results = delete_all_{resource}s(gms)',
            f'        >>> print(f"Deleted {{len(results)}} items")',
            f'    """',
            f'    logger.info(f"Deleting all {resource.replace("_", " ")}s")',
            f'    ',
            f'    # Get all resources',
            f'    all_resources = get_all_{resource}s(gms) if "get_all_{resource}s" in dir() else []',
            f'    ',
            f'    results = []',
            f'    if isinstance(all_resources, list):',
            f'        for item in all_resources:',
            f'            try:',
            f'                # Delete logic - customize based on endpoint structure',
            f'                logger.warning("delete_all_{resource}s needs customization")',
            f'                # result = delete_{resource}(item.get("id"), gms)',
            f'                # results.append(result)',
            f'            except Exception as e:',
            f'                logger.error(f"Failed to delete: {{e}}")',
            f'    ',
            f'    logger.debug(f"Deleted {{len(results)}} {resource.replace("_", " ")}(s)")',
            f'    return results',
            '',
        ]


class ModuleGenerator:
    """Generate complete Python module for a tag."""
    
    def __init__(self, extractor: OpenAPISchemaExtractor, url_manager: URLConstantManager):
        self.extractor = extractor
        self.url_manager = url_manager
        self.func_generator = PythonFunctionGenerator(extractor, url_manager)
        self.helper_generator = None  # Will be initialized per module
        
        # Cache setup
        self.workspace_root = Path(__file__).resolve().parents[2]
        self.cache_dir = self.workspace_root / 'ai_api' / '.cache'
        self.cache_dir.mkdir(exist_ok=True)
        self.cache_file = self.cache_dir / 'gms_generation_cache.json'
        self.cache = self._load_cache()
    
    def _load_cache(self) -> Dict:
        """Load generation cache with detailed module tracking."""
        if self.cache_file.exists():
            try:
                with open(self.cache_file, 'r') as f:
                    cache = json.load(f)
                    # Ensure modules key exists
                    if 'modules' not in cache:
                        cache['modules'] = {}
                    return cache
            except Exception:
                return {'modules': {}}
        return {'modules': {}}
    
    def _save_cache(self):
        """Save generation cache."""
        with open(self.cache_file, 'w') as f:
            json.dump(self.cache, f, indent=2)
    
    def _get_spec_hash(self, spec_path: str) -> str:
        """Calculate hash of OpenAPI spec file."""
        with open(spec_path, 'rb') as f:
            return hashlib.sha256(f.read()).hexdigest()
    
    def _has_spec_changed(self, spec_path: str) -> bool:
        """Check if OpenAPI spec has changed since last generation."""
        current_hash = self._get_spec_hash(spec_path)
        cached_hash = self.cache.get('spec_hash')
        
        if cached_hash is None:
            return True
        
        return current_hash != cached_hash
    
    def _update_spec_cache(self, spec_path: str):
        """Update spec hash in cache."""
        current_hash = self._get_spec_hash(spec_path)
        self.cache['spec_hash'] = current_hash
        self.cache['last_generated'] = datetime.now().isoformat()
        self._save_cache()
    
    def _check_generated_files_exist(self, output_dir: str) -> bool:
        """Check if generated files already exist (e.g., from git clone)."""
        output_path = Path(output_dir)
        
        if not output_path.exists():
            return False
        
        # Check for at least one generated module
        py_files = list(output_path.glob('*.py'))
        module_files = [f for f in py_files if f.name != '__init__.py']
        return len(module_files) > 0
    
    def _initialize_cache_from_existing_files(self, spec_path: str, output_dir: str):
        """Initialize cache from existing generated files with detailed tracking."""
        print(f"\n📦 Generated Files Found in Repository")
        print("-" * 80)
        
        output_path = Path(output_dir)
        module_files = [f for f in output_path.glob('*.py') if f.name != '__init__.py']
        
        print(f"✅ Found {len(module_files)} existing module(s) in {output_dir}")
        print(f"\n💡 Smart Cache Initialization:")
        print(f"   • Cache file doesn't exist (first run on this machine)")
        print(f"   • BUT generated files exist (committed by another developer)")
        print(f"   • Initializing cache from existing state...")
        print(f"   • Skipping regeneration to save time!")
        
        # Build detailed cache from existing files
        self.cache['modules'] = {}
        for module_file in module_files:
            module_name = module_file.stem
            
            # Reverse lookup tag from module name
            tag = module_name
            for t, m in TAG_TO_MODULE.items():
                if m == module_name:
                    tag = t
                    break
            
            # Get endpoints for this tag from spec
            try:
                endpoints_data = self.extractor.get_endpoints_by_tag(tag)
                endpoint_paths = [ep['path'] for ep in endpoints_data]
            except:
                endpoint_paths = []
            
            # Extract function names from existing file
            with open(module_file, 'r') as f:
                content = f.read()
                func_names = re.findall(r'^def (\w+)\(', content, re.MULTILINE)
            
            # Store in cache
            self.cache['modules'][module_name] = {
                'endpoints': endpoint_paths,
                'functions': func_names,
                'last_updated': datetime.now().isoformat()
            }
        
        # Update spec hash
        self._update_spec_cache(spec_path)
        
        print(f"\n✅ Cache initialized successfully")
        print(f"   Next run will use incremental updates based on spec changes")
    
    def tag_to_module_name(self, tag: str) -> str:
        """Convert tag to module filename."""
        if tag in TAG_TO_MODULE:
            return TAG_TO_MODULE[tag]
        
        # Convert camelCase to snake_case
        return self.func_generator.camel_to_snake(tag)
    
    def generate_module(self, tag: str, template_wrappers: Optional[List[Dict]] = None, 
                       incremental: bool = False, output_dir: str = 'ai_api/gms') -> Tuple[str, str]:
        """Generate complete module code for a tag.
        
        Args:
            tag: OpenAPI tag name
            template_wrappers: Optional list of wrapper functions from templates
        
        Returns:
            tuple: (module_name, module_code)
        """
        module_name = self.tag_to_module_name(tag)
        endpoints = self.extractor.get_endpoints_by_tag(tag)
        
        if not endpoints:
            return module_name, ""
        
        # Module header
        lines = [
            '"""',
            f'{module_name.replace("_", " ").title()} REST API wrapper functions.',
            '',
            'Auto-generated from Orchestrator (GMS) OpenAPI specification.',
            f'Tag: {tag}',
            '',
            'This module provides framework-integrated wrapper functions that use',
            'the GMS REST session helpers for authentication, logging,',
            'retry logic, and error handling.',
            '',
            'Functions:',
        ]
        
        # Pre-compute all function names with duplicate detection
        seen_names = set()
        deduped_func_names = []
        
        for endpoint in endpoints:
            func_name = self.func_generator.generate_function_name(endpoint)
            original_name = func_name
            
            # Check for duplicates and append descriptive suffix if needed
            if func_name in seen_names:
                # Generate suffix based on endpoint characteristics
                method = endpoint.get('method', '').upper()
                path = endpoint.get('path', '')
                
                # Try different suffix strategies
                if 'multiple' in path.lower() or 'all' in path.lower():
                    func_name = f"{func_name}_multiple"
                elif method:
                    func_name = f"{func_name}_{method.lower()}"
                else:
                    # Fallback: append numeric suffix
                    counter = 2
                    base_name = func_name
                    while func_name in seen_names:
                        func_name = f"{base_name}_{counter}"
                        counter += 1
                
                print(f"  ⚠️  Duplicate function name detected: '{original_name}' → '{func_name}'")
            
            seen_names.add(func_name)
            deduped_func_names.append(func_name)
        
        # List all functions using deduplicated names
        for i, endpoint in enumerate(endpoints):
            func_name = deduped_func_names[i]
            summary = endpoint['details'].get('summary', '')
            lines.append(f'    - {func_name}: {summary}')
        
        lines.extend([
            '"""',
            '',
            'import logging',
            'from typing import Optional, List, Dict, Any',
            'from api.common.gmsrestsession import (',
            '    getGmsRestSession,',
            '    postGmsRestSession,',
            '    putGmsRestSession,',
            '    deleteGmsRestSession,',
            '    GmsRestURL',
            ')',
            '',
            '',
            'logger = logging.getLogger(__name__)',
            '',
            '',
        ])
        
        # Generate all functions using deduplicated names
        for i, endpoint in enumerate(endpoints):
            if i > 0:
                lines.append('')
                lines.append('')
            
            # Use pre-computed deduplicated function name
            func_code = self.func_generator.generate_function(endpoint, override_func_name=deduped_func_names[i])
            lines.append(func_code)
        
        # Generate helper functions based on available endpoints
        if not incremental:  # Only generate helpers in non-incremental mode
            helper_gen = HelperFunctionGenerator(tag, endpoints, deduped_func_names)
            helper_code = helper_gen.generate_helpers()
            if helper_code:
                lines.append(helper_code)
                print(f"  ✅ Generated helper functions for {tag}")
        
        # Add consolidated utility functions if available
        if incremental:
            # Incremental mode: Preserve existing consolidated section
            module_file = os.path.join(output_dir, f'{tag}.py')
            
            if os.path.exists(module_file):
                try:
                    with open(module_file, 'r') as f:
                        existing_content = f.read()
                    
                    # Detect consolidated section marker
                    marker = '# Part 2: Consolidated Utility Functions'
                    
                    if marker in existing_content:
                        # Extract everything after the marker
                        marker_idx = existing_content.find(marker)
                        consolidated_section = existing_content[marker_idx:]
                        
                        # Append to module lines
                        lines.append('')
                        lines.append('')
                        for line in consolidated_section.split('\n'):
                            lines.append(line)
                        
                        print(f"  ✅ Preserved existing consolidated functions for {tag}")
                    else:
                        # No consolidated section found - first time incremental, warn user
                        print(f"  ⚠️  No consolidated section marker found in {tag}.py")
                        print(f"     You may need to run initial generation first (without --incremental)")
                
                except Exception as e:
                    print(f"  ⚠️  Failed to preserve consolidated section for {tag}: {e}")
                    print(f"     Generating new consolidated section...")
                    # Fall through to generation if preservation fails
            else:
                # Module doesn't exist yet - skip preservation
                print(f"  ℹ️  {tag}.py doesn't exist yet - skipping consolidation preservation")
        
        elif template_wrappers and CONSOLIDATION_AVAILABLE:
            # Detect consolidation patterns from template wrappers
            patterns = detect_consolidation_patterns(template_wrappers, tag)
            
            if patterns:
                # Add section header (15 lines matching BGP template format)
                header_lines = generate_section_header()
                for line in header_lines:
                    lines.append(line)
                
                # Extract OpenAPI function names for building block reference
                openapi_func_names = []
                for endpoint_path, methods in self.openapi_spec.get('paths', {}).items():
                    for method, endpoint in methods.items():
                        if method.upper() in ['GET', 'POST', 'PUT', 'DELETE', 'PATCH']:
                            endpoint_tags = endpoint.get('tags', [])
                            if tag in endpoint_tags:
                                # Get function name from operationId or generate from path
                                operation_id = endpoint.get('operationId', '')
                                if operation_id:
                                    func_name = self._operation_id_to_function_name(operation_id)
                                else:
                                    func_name = self._path_to_function_name(endpoint_path, method)
                                openapi_func_names.append(func_name)
                
                # Generate consolidated functions for each pattern
                for pattern_name, pattern_info in patterns.items():
                    templates = pattern_info['templates']
                    func_code = generate_consolidated_function(
                        pattern_name=pattern_name,
                        templates=templates,
                        openapi_funcs=openapi_func_names,
                        api_type='gms'  # GMS/Orchestrator API type
                    )
                    lines.append(func_code)
                
                print(f"  ✅ Generated {len(patterns)} consolidated utility functions for {tag}")
        elif template_wrappers and not CONSOLIDATION_AVAILABLE:
            print(f"  ⚠️  Template wrappers available but consolidation_helpers not found - skipping")
        
        module_code = '\n'.join(lines)
        
        return module_name, module_code
    
    def validate_syntax(self, code: str, module_name: str) -> Tuple[bool, str]:
        """Validate Python syntax."""
        try:
            ast.parse(code)
            return True, f"✅ {module_name}.py: Syntax valid"
        except SyntaxError as e:
            return False, f"❌ {module_name}.py: Syntax error at line {e.lineno}: {e.msg}"
    
    def validate_pep8(self, code: str, module_name: str) -> List[str]:
        """Check PEP 8 compliance."""
        issues = []
        
        lines = code.split('\n')
        for i, line in enumerate(lines, 1):
            # Check line length (prefer 79-100)
            if len(line) > 120 and 'http' not in line:
                issues.append(f"  ⚠️  Line {i}: Exceeds 120 characters ({len(line)})")
            
            # Check for .format() instead of f-strings
            if '.format(' in line and 'self' not in line:
                issues.append(f"  ❌ Line {i}: Use f-strings instead of .format()")
            
            # Check for random numbers in function names
            if re.search(r'def \w+\d{5,}', line):
                issues.append(f"  ❌ Line {i}: Random numbers in function name")
            
            # Check for spaces in function names
            if re.search(r'def \w+ \w+', line):
                issues.append(f"  ❌ Line {i}: Space in function name")
        
        return issues


def interactive_spec_source():
    """Interactive prompt for spec source.
    
    Returns:
        tuple: (spec_path, downloaded)
    """
    print("\n📋 OpenAPI Specification Source")
    print("=" * 80)
    print("\n1. Use existing OpenAPI spec (gms_openapi_spec.json)")
    print("2. Download latest spec from testbed")
    print()
    
    while True:
        choice = input("Your choice (1/2): ").strip()
        
        if choice == '1':
            spec_path = 'ai_api/api_specs/gms_openapi_spec.json'
            if not os.path.exists(spec_path):
                print(f"\n❌ Error: {spec_path} not found!")
                print("   Please download spec first or choose option 2.")
                continue
            return spec_path, False
        
        elif choice == '2':
            print()
            testbed = input("Enter testbed name (e.g., autovrf4, sqabgp3): ").strip()
            
            if not testbed:
                print("❌ Testbed name required!")
                continue
            
            print(f"\n⏬ Downloading OpenAPI spec from {testbed}...")
            
            # Run download script
            download_script = 'ai_api/utils/download_swagger_gms.py'
            
            if not os.path.exists(download_script):
                print(f"\n❌ Error: {download_script} not found!")
                print("   Cannot download spec. Using existing spec.")
                return 'ai_api/api_specs/gms_openapi_spec.json', False
            
            try:
                result = subprocess.run(
                    ['python3', download_script, '--testbed', testbed],
                    capture_output=True,
                    text=True,
                    timeout=120
                )
                
                if result.returncode == 0:
                    print("✅ Spec downloaded successfully")
                    return 'ai_api/api_specs/gms_openapi_spec.json', True
                else:
                    print(f"\n❌ Download failed: {result.stderr}")
                    print("   Using existing spec if available.")
                    return 'ai_api/api_specs/gms_openapi_spec.json', False
            
            except subprocess.TimeoutExpired:
                print("\n❌ Download timeout (120s)")
                print("   Using existing spec if available.")
                return 'ai_api/api_specs/gms_openapi_spec.json', False
            
            except Exception as e:
                print(f"\n❌ Download error: {e}")
                print("   Using existing spec if available.")
                return 'ai_api/api_specs/gms_openapi_spec.json', False
        
        else:
            print("❌ Invalid choice. Please enter 1 or 2.")


def detect_endpoint_changes(generator, tag: str, spec_endpoints: List[Dict]) -> Dict:
    """Detect what changed for a specific tag.
    
    Returns:
        dict: {
            'new': [...],  # New endpoints
            'modified': [...],  # Modified endpoints
            'deleted': [...],  # Deleted endpoints
            'unchanged': [...]  # Unchanged endpoints
        }
    """
    module_name = generator.tag_to_module_name(tag)
    cached_module = generator.cache.get('modules', {}).get(module_name, {})
    cached_endpoints = set(cached_module.get('endpoints', []))
    current_endpoints = {ep['path'] for ep in spec_endpoints}
    
    new = current_endpoints - cached_endpoints
    deleted = cached_endpoints - current_endpoints
    unchanged = current_endpoints & cached_endpoints
    
    # For simplicity, we'll regenerate the whole module if any endpoint changed
    # More sophisticated diff would check parameter changes
    
    return {
        'new': list(new),
        'deleted': list(deleted),
        'unchanged': list(unchanged),
        'needs_update': len(new) > 0 or len(deleted) > 0
    }


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Generate Orchestrator (GMS) API modules')
    parser.add_argument('--tags', help='Comma-separated list of tags to generate')
    parser.add_argument('--validate-only', action='store_true', help='Only validate existing files')
    parser.add_argument('--force', action='store_true', help='Force regeneration even if no changes detected')
    parser.add_argument('--incremental', action='store_true',
                       help='Incremental update mode: skip template consolidation, preserve existing consolidated functions')
    parser.add_argument('--interactive', action='store_true', help='Interactive mode (asks about spec source)')
    parser.add_argument('--spec', default=None,
                       help='Path to OpenAPI spec file (default: ai_api/api_specs/gms_openapi_spec.json)')
    parser.add_argument('--download-from-testbed', metavar='TESTBED', default=None,
                       help='Download spec from specified testbed (e.g., autovrf4, sqabgp3) before generation')
    parser.add_argument('--output-dir', default='ai_api/gms',
                       help='Output directory for generated modules')
    
    args = parser.parse_args()
    
    # Handle spec source (non-interactive by default)
    downloaded = False
    
    if args.interactive:
        # Only prompt when explicitly requested
        spec_path, downloaded = interactive_spec_source()
        args.spec = spec_path
    elif args.download_from_testbed:
        # Download from specified testbed
        print(f"\n⏬ Downloading OpenAPI spec from {args.download_from_testbed}...")
        download_script = 'ai_api/utils/download_swagger_gms.py'
        
        if not os.path.exists(download_script):
            print(f"\n❌ Error: {download_script} not found!")
            print("   Cannot download spec. Using existing spec.")
            args.spec = args.spec or 'ai_api/api_specs/gms_openapi_spec.json'
        else:
            try:
                result = subprocess.run(
                    ['python3', download_script, '--testbed', args.download_from_testbed],
                    capture_output=True,
                    text=True,
                    timeout=120
                )
                
                if result.returncode == 0:
                    print("✅ Spec downloaded successfully")
                    args.spec = args.spec or 'ai_api/api_specs/gms_openapi_spec.json'
                    downloaded = True
                else:
                    print(f"\n❌ Download failed: {result.stderr}")
                    print("   Using existing spec if available.")
                    args.spec = args.spec or 'ai_api/api_specs/gms_openapi_spec.json'
            except subprocess.TimeoutExpired:
                print("\n❌ Download timeout (120s)")
                print("   Using existing spec if available.")
                args.spec = args.spec or 'ai_api/api_specs/gms_openapi_spec.json'
            except Exception as e:
                print(f"\n❌ Download error: {e}")
                print("   Using existing spec if available.")
                args.spec = args.spec or 'ai_api/api_specs/gms_openapi_spec.json'
    else:
        # Non-interactive mode: use default or provided spec path
        if not args.spec:
            args.spec = 'ai_api/api_specs/gms_openapi_spec.json'
    
    # Verify spec file exists
    if not os.path.exists(args.spec):
        print(f"\n❌ Error: OpenAPI spec not found: {args.spec}")
        print("\n💡 Options:")
        print("   1. Download spec: --download-from-testbed TESTBED_NAME")
        print("   2. Use interactive mode: --interactive")
        print("   3. Provide custom spec path: --spec PATH")
        sys.exit(1)
    
    # Initialize extractor for dynamic tag discovery
    extractor = OpenAPISchemaExtractor(args.spec)
    
    # Determine which tags to generate
    if args.tags:
          # User-specified tags (comma-separated)
        tags = [t.strip() for t in args.tags.split(',')]
        print(f"\nℹ️  Using user-specified tags: {', '.join(tags)}")
    else:
        # Extract ALL tags from OpenAPI spec (dynamic discovery)
        all_spec_tags = extractor.get_all_tags()
        
        if all_spec_tags:
            tags = all_spec_tags
            print(f"\n✅ Discovered {len(tags)} tags from OpenAPI spec")
            print(f"   Tags: {', '.join(tags[:10])}..." if len(tags) > 10 else f"   Tags: {', '.join(tags)}")
        else:
            # Fallback to CORE_TAGS if extraction fails
            tags = CORE_TAGS
            print(f"\n⚠️  Could not extract tags from spec - using CORE_TAGS as fallback")
    
    print(f"\nOrchestrator (GMS) API Module Generator")
    print(f"=" * 80)
    print(f"OpenAPI Spec: {args.spec}")
    print(f"Output Dir: {args.output_dir}")
    print(f"Tags: {', '.join(tags)}")
    print()
    
    # Initialize URL constant manager for GmsRestURL file
    workspace_root = Path(__file__).resolve().parents[2]
    
    # Convert relative output_dir to absolute path (FIX: Prevents writing to wrong location)
    args.output_dir = str(workspace_root / args.output_dir)
    
    gms_rest_url_file = workspace_root / 'api' / 'common' / 'gmsrestsession.py'
    url_manager = URLConstantManager(str(gms_rest_url_file))
    
    # Initialize generator with url_manager
    generator = ModuleGenerator(extractor, url_manager)
    
    # Validate only mode
    if args.validate_only:
        print("Validation Mode")
        print("-" * 80)
        
        for tag in tags:
            module_name = generator.tag_to_module_name(tag)
            module_path = os.path.join(args.output_dir, f'{module_name}.py')
            
            if not os.path.exists(module_path):
                print(f"⚠️  {module_name}.py: File not found")
                continue
            
            with open(module_path, 'r') as f:
                code = f.read()
            
            valid, msg = generator.validate_syntax(code, module_name)
            print(msg)
            
            if valid:
                issues = generator.validate_pep8(code, module_name)
                if issues:
                    print(f"  PEP 8 issues found:")
                    for issue in issues:
                        print(issue)
                else:
                    print(f"  ✅ PEP 8: Compliant")
        
        return
    
    # Check cache and decide if regeneration is needed
    if not args.force and not downloaded:
        # SCENARIO 1: Git clone - cache missing but files exist
        if not generator.cache.get('spec_hash') and generator._check_generated_files_exist(args.output_dir):
            print("\n🔍 Detection: First run on this machine")
            print("   Cache: ❌ Not found (expected after git clone)")
            print("   Files: ✅ Found (committed by another developer)")
            generator._initialize_cache_from_existing_files(args.spec, args.output_dir)
            print("\n✅ All modules up to date - nothing to generate")
            return
        
        # SCENARIO 2: No changes detected (spec hash unchanged)
        if generator.cache.get('spec_hash') and not generator._has_spec_changed(args.spec):
            print("ℹ️  No spec changes detected - all tags up to date")
            print("✅ All modules up to date - nothing to generate")
            print("\nUse --force to regenerate anyway")
            return
    
    # SCENARIO 3: Incremental update - detect what changed
    if not args.force and generator.cache.get('spec_hash'):
        print("\n🔍 Analyzing Changes...")
        print("-" * 80)
        
        needs_update = []
        
        for tag in tags:
            spec_endpoints = extractor.get_endpoints_by_tag(tag)
            if not spec_endpoints:
                continue
            
            changes = detect_endpoint_changes(generator, tag, spec_endpoints)
            
            if changes['needs_update']:
                needs_update.append((tag, changes))
                module_name = generator.tag_to_module_name(tag)
                print(f"\n📝 {module_name}:")
                if changes['new']:
                    print(f"   ➕ New endpoints: {len(changes['new'])}")
                    for ep in changes['new'][:3]:
                        print(f"      • {ep}")
                    if len(changes['new']) > 3:
                        print(f"      ... and {len(changes['new']) - 3} more")
                
                if changes['deleted']:
                    print(f"   ➖ Deleted endpoints: {len(changes['deleted'])}")
                    for ep in changes['deleted'][:3]:
                        print(f"      • {ep}")
                    if len(changes['deleted']) > 3:
                        print(f"      ... and {len(changes['deleted']) - 3} more")
        
        if not needs_update:
            print("\n✅ No changes detected in any module")
            print("   All endpoints up to date!")
            return
        
        print(f"\n✅ Found changes in {len(needs_update)} module(s)")
        print(f"   Will regenerate only modified modules\n")
        
        # Update tags to only those that need updates
        tags = [tag for tag, _ in needs_update]
    
    # Template wrapper extraction (if available)
    template_wrappers = []
    if args.incremental:
        print("\n📦 Incremental Mode Enabled")
        print("-" * 80)
        print("ℹ️  Skipping template consolidation")
        print("   Existing consolidated functions will be preserved")
        print()
    elif TEMPLATE_EXTRACTOR_AVAILABLE:
        print("\n🔍 Scanning Template Files...")
        print("-" * 80)
        
        try:
            template_dir = 'templates/vxoa'
            if os.path.exists(template_dir):
                template_extractor = TemplateWrapperExtractor(template_dir)
                template_wrappers = template_extractor.scan_templates()
                
                if template_wrappers:
                    print(f"✅ Found {len(template_wrappers)} wrapper functions in templates")
                    for wrapper in template_wrappers[:3]:  # Show first 3
                        print(f"   • {wrapper['name']} → {wrapper['generic_name']} ({wrapper['file']})")
                    if len(template_wrappers) > 3:
                        print(f"   ... and {len(template_wrappers) - 3} more")
                else:
                    print("ℹ️  No wrapper functions found in templates")
            else:
                print(f"⚠️  Template directory not found: {template_dir}")
        except Exception as e:
            print(f"⚠️  Template scanning failed: {e}")
            template_wrappers = []
    else:
        print("\nℹ️  Template scanning disabled (TemplateWrapperExtractor not available)")
    
    # Generation mode
    print("\nGenerating Modules...")
    print("-" * 80)
    
    generated = []
    failed = []
    
    for tag in tags:
        module_name, module_code = generator.generate_module(
            tag, 
            template_wrappers=template_wrappers, 
            incremental=args.incremental,
            output_dir=args.output_dir
        )
        
        if not module_code:
            print(f"⚠️  {tag}: No endpoints found")
            continue
        
        # Validate syntax
        valid, msg = generator.validate_syntax(module_code, module_name)
        
        if not valid:
            print(msg)
            failed.append((module_name, msg))
            continue
        
        # Check PEP 8
        issues = generator.validate_pep8(module_code, module_name)
        
        # Separate critical errors (❌) from warnings (⚠️)
        critical_issues = [i for i in issues if '❌' in i]
        warnings = [i for i in issues if '⚠️' in i]
        
        if critical_issues:
            msg = f"❌ {module_name}.py: PEP 8 violations found (auto-reject patterns)"
            print(msg)
            for issue in critical_issues:
                print(f"   {issue}")
            failed.append((module_name, msg))
            continue
        
        # Write file
        output_path = os.path.join(args.output_dir, f'{module_name}.py')
        os.makedirs(args.output_dir, exist_ok=True)
        
        with open(output_path, 'w') as f:
            f.write(module_code)
        
        # Count functions and lines
        func_count = module_code.count('\ndef ')
        line_count = len(module_code.split('\n'))
        
        # Update cache for this specific module
        spec_endpoints = extractor.get_endpoints_by_tag(tag)
        endpoint_paths = [ep['path'] for ep in spec_endpoints]
        func_names = [match.group(1) for match in re.finditer(r'^def (\w+)\(', module_code, re.MULTILINE)]
        
        if 'modules' not in generator.cache:
            generator.cache['modules'] = {}
        
        generator.cache['modules'][module_name] = {
            'endpoints': endpoint_paths,
            'functions': func_names,
            'last_updated': datetime.now().isoformat()
        }
        
        print(f"✅ {module_name}.py: {func_count} functions, {line_count} lines")
        if warnings:
            print(f"   ⚠️  PEP 8 warnings: {len(warnings)}")
            for issue in warnings[:3]:  # Show first 3
                print(f"   {issue}")
        
        generated.append(module_name)
    
    # Update cache after successful generation
    if generated:
        generator._update_spec_cache(args.spec)
    
    # Summary
    print()
    print("=" * 80)
    print(f"✅ Generated: {len(generated)} modules")
    
    if generated:
        print(f"   Modules: {', '.join(generated)}")
    
    if failed:
        print(f"❌ Failed: {len(failed)} modules")
        for name, error in failed:
            print(f"   {name}: {error}")
    
    print()
    print(f"Total functions: {sum(1 for _ in Path(args.output_dir).glob('*.py') for line in open(_) if line.startswith('def '))}")
    print(f"Output directory: {args.output_dir}")


if __name__ == '__main__':
    main()
