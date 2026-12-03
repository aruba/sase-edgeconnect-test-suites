#!/usr/bin/env python3
"""
EdgeConnect API Module Generator

Auto-generates Python API wrapper modules from OpenAPI 3.0.0 specification.
Follows Approach 1 (individual parameters with type hints) and PEP 8 standards.

Usage:
    python3 generate_edgeconnect_api_modules.py [--tags TAG1,TAG2] [--validate-only]

Examples:
    # Generate all core networking tags
    python3 generate_edgeconnect_api_modules.py
    
    # Generate specific tags only
    python3 generate_edgeconnect_api_modules.py --tags bgp,vrf,ospf
    
    # Validate generated files without regenerating
    python3 generate_edgeconnect_api_modules.py --validate-only

Author: AI-Generated
Version: 1.0.0
"""

import json
import os
import re
import sys
import ast
import hashlib
from pathlib import Path

# Import consolidation utilities
try:
    from consolidation_helpers import (
        detect_consolidation_patterns,
        generate_section_header,
        generate_consolidated_function,
        deduplicate_wrappers
    )
    CONSOLIDATION_AVAILABLE = True
except ImportError:
    CONSOLIDATION_AVAILABLE = False
    print("⚠️  Warning: consolidation_helpers not available")
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple, Any

# Import TemplateWrapperExtractor for template scanning
try:
    from template_wrapper_extractor import TemplateWrapperExtractor
    TEMPLATE_EXTRACTOR_AVAILABLE = True
except ImportError:
    TEMPLATE_EXTRACTOR_AVAILABLE = False
    print("⚠️  Warning: template_wrapper_extractor not found - template scanning disabled")


# Core tags to generate (based on test framework usage patterns)
CORE_TAGS = [
    'bgp',              # BGP routing protocol
    'vrfs',             # VRF segments (maps to vrf.py)
    'zones',            # Firewall zones
    'flows',            # Flow statistics and monitoring
    'flowRedirection',  # Flow redirection rules
    'deployment',       # Deployment configuration
    'localSubnets',     # Static routes
    'loopback',         # Loopback interfaces
    'interfaceLabels',  # Interface labels
    'redistRouteMaps',  # Route redistribution maps (maps to route_maps.py)
    'vrfZonesMap',      # VRF-to-zone mappings
    'ospf',             # OSPF routing protocol
    'nat',              # NAT configuration
]

# Tag to module name mapping (special cases)
TAG_TO_MODULE = {
    'vrfs': 'vrf',
    'redistRouteMaps': 'route_maps',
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
    'GET': 'applianceGetBySp',
    'POST': 'appliancePostBySp',
    'PUT': 'appliancePostBySp',  # NOTE: PUT uses POST
    'PATCH': 'appliancePostBySp',  # NOTE: PATCH uses POST
    'DELETE': 'applianceRestDeleteBySp',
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
        """Extract parameters from schema.
        
        Enhanced to handle dynamic-key schemas by extracting:
        1. The dynamic key name as a parameter
        2. All nested properties as individual parameters
        
        Returns list with special 'dynamic_key' flag when applicable.
        """
        if not schema:
            return []
        
        properties = schema.get('properties', {})
        required = schema.get('required', [])
        
        # Check for multiple dynamic keys (e.g., multiple placeholders)
        # If there are multiple dynamic keys, fall back to dict
        dynamic_key_count = sum(1 for p in properties.keys() if p.startswith('<') or p.startswith('('))
        if dynamic_key_count > 1:
            return []  # Multiple dynamic keys - use dict
        
        # Check for dynamic key pattern (e.g., IpAddress1, hostname1, <segment_id>, (ifname), x.x.x.x/x, etc.)
        # These are placeholders indicating the actual key varies by use case
        dynamic_key_patterns = [
            'IpAddress', 'ipaddress', 'hostname', 'HostName', 'ifname', 
            'InterfaceName', 'MacAddress', 'VlanId', 'SubnetId'
        ]
        
        dynamic_key_info = None
        
        for prop_name in properties.keys():
            prop_details = properties[prop_name]
            if '$ref' in prop_details:
                prop_details = self.resolve_ref(prop_details['$ref'])
            
            # Check for bracketed placeholders: <key> or (key)
            if prop_name.startswith('<') or prop_name.startswith('('):
                # Extract the placeholder name
                key_name = prop_name.strip('<>()')
                # Convert to valid Python identifier (snake_case)
                key_name = key_name.lower().replace('-', '_').replace(' ', '_')
                # Remove trailing numbers
                key_name = key_name.rstrip('0123456789').rstrip('_')
                dynamic_key_info = {
                    'placeholder': prop_name,
                    'key_name': key_name,
                    'key_type': 'str',  # Default to string
                    'nested_schema': prop_details
                }
                break
            
            # Check for IP/subnet patterns: x.x.x.x, x.x.x.x/x, etc.
            if ('.' in prop_name and prop_name.count('.') >= 3) or '/' in prop_name:
                # IP address pattern - use generic name
                dynamic_key_info = {
                    'placeholder': prop_name,
                    'key_name': 'ip_address',  # Generic name for IP
                    'key_type': 'str',
                    'nested_schema': prop_details
                }
                break
            
            # Strip trailing numbers and check against patterns
            base_name = prop_name.rstrip('0123456789')
            if base_name in dynamic_key_patterns:
                # This is a dynamic key pattern
                dynamic_key_info = {
                    'placeholder': prop_name,
                    'key_name': base_name.lower(),
                    'key_type': 'str',
                    'nested_schema': prop_details
                }
                break
        
        # If we found a dynamic key pattern, try to extract nested parameters
        if dynamic_key_info:
            nested_schema = dynamic_key_info['nested_schema']
            if nested_schema.get('type') == 'object' and 'properties' in nested_schema:
                nested_props = nested_schema['properties']
                nested_required = nested_schema.get('required', [])
                
                # Check parameter count - if too many, fall back to dict
                if len(nested_props) > 100:
                    return []  # Too many params - use dict
                
                # Extract nested parameters
                parameters = []
                
                # Add the dynamic key itself as a required parameter
                parameters.append({
                    'name': dynamic_key_info['key_name'],
                    'type': dynamic_key_info['key_type'],
                    'required': True,
                    'description': f'Dynamic key: {dynamic_key_info["placeholder"]}',
                    'default': None,
                    'openapi_type': 'string',
                    'is_dynamic_key': True,  # Special flag
                })
                
                # Extract nested properties
                for nested_prop_name, nested_prop_details in nested_props.items():
                    if '$ref' in nested_prop_details:
                        nested_prop_details = self.resolve_ref(nested_prop_details['$ref'])
                    
                    param_type = nested_prop_details.get('type', 'object')
                    python_type = TYPE_MAPPING.get(param_type, 'Any')
                    
                    # Handle arrays with item types
                    if param_type == 'array':
                        items = nested_prop_details.get('items', {})
                        if '$ref' in items:
                            items = self.resolve_ref(items['$ref'])
                        item_type = items.get('type', 'Any')
                        item_python_type = TYPE_MAPPING.get(item_type, 'Any')
                        python_type = f'List[{item_python_type}]'
                    
                    parameters.append({
                        'name': nested_prop_name,
                        'sanitized_name': nested_prop_name.replace('-', '_').replace(' ', '_'),
                        'type': python_type,
                        'required': nested_prop_name in nested_required,
                        'description': nested_prop_details.get('description', ''),
                        'default': nested_prop_details.get('default'),
                        'openapi_type': param_type,
                        'is_dynamic_key': False,
                    })
                
                return parameters
            else:
                # Dynamic key but no nested properties or too complex - use dict
                return []
        
        # Standard schema without dynamic keys
        parameters = []
        
        # Check for numeric-only property names (not valid Python identifiers)
        for prop_name in properties.keys():
            if prop_name.isdigit():
                # Numeric property names - fall back to dict
                return []
        
        # Check total parameter count
        if len(properties) > 100:
            return []  # Too many params - use dict
        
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
            
            parameters.append({
                'name': prop_name,
                'sanitized_name': prop_name.replace('-', '_').replace(' ', '_'),
                'type': python_type,
                'required': prop_name in required,
                'description': prop_details.get('description', ''),
                'default': prop_details.get('default'),
                'openapi_type': param_type,
                'is_dynamic_key': False,
            })
        
        return parameters


class URLConstantManager:
    """Manages URL constants in RestURL class."""
    
    def __init__(self, rest_url_file: str):
        """
        Initialize with path to RestURL file.
        
        Args:
            rest_url_file: Path to api/common/appliancerestsession.py containing RestURL class
        """
        self.rest_url_file = rest_url_file
        self.constants: Dict[str, str] = {}  # constant_name -> url_path
        self._load_existing_constants()
    
    def _load_existing_constants(self):
        """
        Parse RestURL file and extract existing constants.
        
        Loads all existing URL constants from the RestURL class to avoid duplicates
        and enable constant lookup by URL path.
        """
        if not os.path.exists(self.rest_url_file):
            return
        
        with open(self.rest_url_file, 'r') as f:
            content = f.read()
        
        # Find RestURL class definition
        class_match = re.search(r'class RestURL\(object\):(.*?)(?=\nclass |\Z)', content, re.DOTALL)
        if not class_match:
            return
        
        class_body = class_match.group(1)
        
        # Extract constant assignments: CONSTANT_NAME = "url/path"
        # Pattern matches:
        #   BGP_CONFIG = "bgp/config/system"
        #   VRF_BGP_CONFIG = "bgp/config/vrfs/%s/system"
        pattern = r'^\s+([A-Z_][A-Z0-9_]*)\s*=\s*["\']([^"\']+)["\']'
        
        for match in re.finditer(pattern, class_body, re.MULTILINE):
            constant_name = match.group(1)
            url_path = match.group(2)
            self.constants[constant_name] = url_path
    
    def find_constant_for_path(self, path: str) -> Optional[str]:
        """
        Find existing constant name for URL path.
        
        Args:
            path: URL path from OpenAPI spec (e.g., "/bgp/config/neighbor")
        
        Returns:
            str: Constant name if found (e.g., "BGP_CONFIG_NEIGHBOR")
            None: If no matching constant exists
        
        Example:
            >>> manager.find_constant_for_path("/bgp/config/neighbor")
            'BGP_CONFIG_NEIGHBOR'
        """
        # Normalize path - remove leading/trailing slashes
        normalized_path = path.strip('/')
        
        # Check for exact match
        for const_name, const_path in self.constants.items():
            if const_path.strip('/') == normalized_path:
                return const_name
        
        # Check for parameterized match (path with %s placeholders)
        # Convert OpenAPI path params {id} to %s format
        # /bgp/config/vrfs/{vrf_id}/neighbor -> bgp/config/vrfs/%s/neighbor
        parameterized_path = re.sub(r'\{[^}]+\}', '%s', normalized_path)
        
        for const_name, const_path in self.constants.items():
            if const_path.strip('/') == parameterized_path:
                return const_name
        
        return None
    
    def generate_constant_name(self, path: str) -> str:
        """
        Generate UPPER_CASE constant name from URL path.
        
        Args:
            path: URL path from OpenAPI spec (e.g., "/bgp/config/neighbor/{IP}")
        
        Returns:
            str: Generated constant name (e.g., "BGP_CONFIG_NEIGHBOR_IP")
        
        Algorithm:
            1. Remove leading/trailing slashes
            2. Replace {param} with PARAM (uppercase)
            3. Replace / with _
            4. Convert to UPPER_CASE
        
        Example:
            >>> manager.generate_constant_name("/bgp/config/neighbor/{IP}")
            'BGP_CONFIG_NEIGHBOR_IP'
            >>> manager.generate_constant_name("/vrf/segment/{segment_id}")
            'VRF_SEGMENT_SEGMENT_ID'
        """
        # Remove leading/trailing slashes
        normalized = path.strip('/')
        
        # Replace {param} with PARAM
        # /bgp/config/neighbor/{IP} -> bgp/config/neighbor/IP
        normalized = re.sub(r'\{([^}]+)\}', r'\1', normalized)
        
        # Replace / with _
        normalized = normalized.replace('/', '_')
        
        # Convert camelCase to snake_case first
        # vrfSegment -> vrf_segment
        s1 = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', normalized)
        s2 = re.sub('([a-z0-9])([A-Z])', r'\1_\2', s1)
        
        # Convert to UPPER_CASE
        constant_name = s2.upper()
        
        # Clean up multiple underscores
        constant_name = re.sub('_+', '_', constant_name)
        
        return constant_name
    
    def add_constant(self, constant_name: str, url_path: str) -> bool:
        """
        Add new constant to RestURL file.
        
        Args:
            constant_name: Name of constant to add (e.g., "BGP_CONFIG_NEIGHBOR_IP")
            url_path: URL path value (e.g., "bgp/config/neighbor/%s")
        
        Returns:
            bool: True if constant was added, False if already exists or error
        
        Process:
            1. Check if constant already exists
            2. Find RestURL class in file
            3. Find insertion point (end of class before closing)
            4. Add constant with proper indentation
            5. Update internal cache
        
        Example:
            >>> manager.add_constant("BGP_CONFIG_NEIGHBOR_IP", "bgp/config/neighbor/%s")
            True
        """
        # Check if already exists
        if constant_name in self.constants:
            return False
        
        if not os.path.exists(self.rest_url_file):
            print(f"Warning: RestURL file not found: {self.rest_url_file}")
            return False
        
        with open(self.rest_url_file, 'r') as f:
            lines = f.readlines()
        
        # Find RestURL class and last constant line
        class_start = -1
        last_constant_line = -1
        
        for i, line in enumerate(lines):
            if 'class RestURL(object):' in line or 'class RestURL:' in line:
                class_start = i
            elif class_start != -1 and re.match(r'^\s+[A-Z_][A-Z0-9_]*\s*=', line):
                last_constant_line = i
        
        if class_start == -1:
            print(f"Warning: RestURL class not found in {self.rest_url_file}")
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
        """Convert camelCase to snake_case with acronym handling."""
        # Handle acronyms: BGPPeer → BGP_Peer
        name = re.sub(r'([A-Z]+)([A-Z][a-z])', r'\1_\2', name)
        # Handle camelCase: camelCase → camel_Case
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
        # Handles cases like /bgp/config/neighbor/addMultiple where path is more specific than summary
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
            /bgp/config/neighbor/addMultiple → add_multiple_bgp_neighbors
            /zones/deleteAll → delete_all_zones
            /flows/getStatistics → get_statistics_flows
        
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
                # /bgp/config/neighbor/addMultiple → ['bgp', 'config', 'neighbor']
                resource_parts = path_segments[:-1]
                
                # Filter out generic segments
                generic_segments = {'config', 'state', 'api', 'v1', 'v2', 'v3'}
                resource_parts = [p for p in resource_parts if p.lower() not in generic_segments]
                
                if resource_parts:
                    resource_name = '_'.join(resource_parts)
                    # Construct: action_resource (e.g., add_multiple_bgp_neighbors)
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
        # This fixes issues like "deletes_neighbors" becoming "delete_neighbors"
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
        name = name.strip('_')
        
        # Remove EdgeConnect-specific suffixes (sp = Ecorg/EdgeConnect)
        # These are redundant since all functions are EdgeConnect-specific
        name = re.sub(r'_on_sp$', '', name)  # remove "_on_sp" suffix
        name = re.sub(r'_onsp$', '', name)   # remove "_onsp" (when camelCase→snake joins)
        
        return name
    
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
        # Enhanced stop words - filter common words, EdgeConnect-specific terms, and redundant suffixes
        stop_words = {'the', 'a', 'an', 'all', 'for', 'from', 'to', 'of', 'in', 'on', 'at', 'by', 'this', 'api', 'is', 'used',
                      'onsp', 'sp', 'ecorg', 'edgeconnect',
                      'configuration', 'data', 'settings', 'information', 'details'}
        keywords = [w for w in words if w not in stop_words and len(w) > 2]
        
        if not keywords:
            return ''
        
        # Get HTTP method verb
        verb = self._get_method_verb(method)
        
        # Check if first keyword is a verb synonym (same logic as _name_from_summary)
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
        name = name.strip('_')
        
        # Remove EdgeConnect-specific suffixes (sp = Ecorg/EdgeConnect)
        # These are redundant since all functions are EdgeConnect-specific
        name = re.sub(r'_on_sp$', '', name)  # remove "_on_sp" suffix
        name = re.sub(r'_onsp$', '', name)   # remove "_onsp" (when camelCase→snake joins)
        
        return name
    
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
        
        # Detect dynamic key schema
        has_dynamic_key = any(p.get('is_dynamic_key', False) for p in body_params)
        dynamic_key_param = None
        if has_dynamic_key:
            dynamic_key_param = next((p for p in body_params if p.get('is_dynamic_key', False)), None)
        
        # Separate required and optional parameters
        required_params = [p for p in body_params if p['required'] and not p.get('is_dynamic_key', False)]
        optional_params = [p for p in body_params if not p['required'] and not p.get('is_dynamic_key', False)]
        
        # Generate function signature
        signature_lines = [f"def {func_name}("]
        signature_lines.append("    appliance: dict,")
        
        # Add path parameters
        for param in path_params:
            signature_lines.append(f"    {self.camel_to_snake(param)}: str,")
        
        if use_dict_param:
            # Use dict parameter for dynamic key patterns
            signature_lines.append("    data: dict,")
        else:
            # Add dynamic key parameter if present (required)
            if dynamic_key_param:
                param_name = self.camel_to_snake(dynamic_key_param['name'])
                param_type = dynamic_key_param['type']
                signature_lines.append(f"    {param_name}: {param_type},")
            
            # Add required body parameters
            for param in required_params:
                param_name = param.get('sanitized_name', param['name'])
                param_name = self.camel_to_snake(param_name)
                param_type = param['type']
                signature_lines.append(f"    {param_name}: {param_type},")
            
            # Add optional parameters with defaults
            for param in optional_params:
                param_name = param.get('sanitized_name', param['name'])
                param_name = self.camel_to_snake(param_name)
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
            docstring_lines.append('        appliance: Appliance dict object with session')
            
            for param in path_params:
                docstring_lines.append(f'        {self.camel_to_snake(param)}: Path parameter')
            
            if use_dict_param:
                docstring_lines.append('        data: Request payload dict (schema uses dynamic keys)')
            else:
                # Add dynamic key parameter description
                if dynamic_key_param:
                    param_name = self.camel_to_snake(dynamic_key_param['name'])
                    desc = dynamic_key_param['description'] or 'Dynamic key value'
                    docstring_lines.append(f'        {param_name}: {desc}')
                
                # Add other parameters
                for param in required_params + optional_params:
                    param_name = param.get('sanitized_name', param['name'])
                    param_name = self.camel_to_snake(param_name)
                    desc = param['description'] or 'No description'
                    # Truncate long descriptions
                    if len(desc) > 80:
                        desc = desc[:77] + '...'
                    docstring_lines.append(f'        {param_name}: {desc}')
        
        docstring_lines.extend([
            '    ',
            '    Returns:',
            '        dict: API response',
            '    ',
            '    Example:',
        ])
        
        # Generate realistic example (Guideline 6: Comprehensive Docstrings)
        example_call = self._generate_example_call(
            func_name, path_params, required_params, optional_params
        )
        docstring_lines.append(f'        >>> {example_call}')
        docstring_lines.append('    """')
        
        # Generate function body (framework-integrated)
        body_lines = []
        
        # Add entry logging for all functions
        log_params = ['appliance={appliance}']
        for param in path_params:
            log_params.append(f'{self.camel_to_snake(param)}={{{self.camel_to_snake(param)}}}')
        if log_params:
            log_msg = f'{func_name}(' + ', '.join(log_params) + ')'
            body_lines.append(f'    logger.debug(f\"{log_msg}\")')
            body_lines.append('    ')
        
        # Use URLConstantManager to find or create RestURL constant
        url_path = path.strip('/')
        constant_name = self.url_manager.find_constant_for_path(url_path)
        
        if not constant_name:
            # Generate new constant name and add to RestURL file
            constant_name = self.url_manager.generate_constant_name(url_path)
            # Convert path parameters to %s format for constant
            parameterized_path = re.sub(r'\{[^}]+\}', '%s', url_path)
            self.url_manager.add_constant(constant_name, parameterized_path)
            print(f"  Added new constant: RestURL.{constant_name} = \"{parameterized_path}\"")
        
        # Generate code using RestURL constant
        if path_params:
            param_names = ', '.join([self.camel_to_snake(p) for p in path_params])
            body_lines.append(f'    url = RestURL.{constant_name} % ({param_names})')
        else:
            body_lines.append(f'    url = RestURL.{constant_name}')
        
        # Build payload for POST/PUT/PATCH
        if method in ['POST', 'PUT', 'PATCH']:
            if use_dict_param:
                # Use dict parameter directly
                body_lines.append('    ')
                # No payload building needed - data is passed directly
            elif has_dynamic_key and dynamic_key_param:
                # Build nested payload with dynamic key
                body_lines.append('    ')
                body_lines.append('    # Build payload with dynamic key')
                dynamic_key_var = self.camel_to_snake(dynamic_key_param['name'])
                body_lines.append(f'    data = {{')
                body_lines.append(f'        {dynamic_key_var}: {{')
                
                # Add nested properties
                for param in required_params + optional_params:
                    original_name = param['name']  # Use original name for JSON key
                    sanitized_name = param.get('sanitized_name', param['name'])
                    snake_name = self.camel_to_snake(sanitized_name)  # Use sanitized for variable
                    body_lines.append(f'            "{original_name}": {snake_name},')
                
                body_lines.append('        }')
                body_lines.append('    }')
            elif body_params:
                body_lines.append('    ')
                body_lines.append('    payload = {')
                
                for param in required_params + optional_params:
                    original_name = param['name']  # Use original name for JSON key
                    sanitized_name = param.get('sanitized_name', param['name'])
                    snake_name = self.camel_to_snake(sanitized_name)  # Use sanitized for variable
                    body_lines.append(f'        "{original_name}": {snake_name},')
                
                body_lines.append('    }')
        
        # Make API call using framework helpers
        body_lines.append('    ')
        helper_func = METHOD_TO_HELPER[method]
        
        if method == 'GET':
            body_lines.append(f'    return {helper_func}(url, appliance)')
        elif method in ['POST', 'PUT', 'PATCH']:
            if use_dict_param:
                body_lines.append(f'    return {helper_func}(url, data, appliance)')
            elif has_dynamic_key or body_params:
                # Use 'data' for dynamic key, 'payload' for regular
                payload_var = 'data' if has_dynamic_key else 'payload'
                body_lines.append(f'    return {helper_func}(url, {payload_var}, appliance)')
            else:
                # Empty payload
                body_lines.append(f'    return {helper_func}(url, {{}}, appliance)')
        elif method == 'DELETE':
            body_lines.append(f'    return {helper_func}(url, appliance)')
        
        # Combine all parts
        function_code = '\n'.join(signature_lines + docstring_lines + body_lines)
        
        return function_code
    
    def _generate_example_call(self, func_name: str, path_params: List, 
                              required_params: List, optional_params: List) -> str:
        """
        Generate realistic example function call for docstring.
        
        Guideline 6: Comprehensive Docstrings with Examples
        """
        args = ['appliance']
        
        # Add path parameters
        for param in path_params:
            snake_param = self.camel_to_snake(param)
            args.append(f'{snake_param}="value"')
        
        # Add first few required parameters
        for param in required_params[:2]:
            param_name = self.camel_to_snake(param['name'])
            if param['type'] == 'str':
                args.append(f'{param_name}="example"')
            elif param['type'] == 'int':
                args.append(f'{param_name}=100')
            elif param['type'] == 'bool':
                args.append(f'{param_name}=True')
            else:
                args.append(f'{param_name}={{...}}')
        
        # Show one optional parameter if exists
        if optional_params:
            param = optional_params[0]
            param_name = self.camel_to_snake(param['name'])
            if param['type'] == 'bool':
                args.append(f'{param_name}=True')
        
        return f'{func_name}({", ".join(args)})'


class HelperFunctionGenerator:
    """Generate framework helper functions based on available API endpoints."""
    
    def __init__(self, tag: str, endpoints: List[Dict], base_functions: List[str]):
        """
        Initialize helper function generator.
        
        Args:
            tag: API tag name (e.g., 'bgp', 'vrf', 'zones')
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
        has_get_all = self._has_function_pattern('get.*all|get.*list|get.*config')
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
        
        # 4. Delete all helper (if DELETE exists)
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
            f'def get_{self.module_name}_by_name(appliance: dict, name: str) -> Optional[Dict[str, Any]]:',
            f'    """',
            f'    Get {resource} by name.',
            f'    ',
            f'    Args:',
            f'        appliance: Appliance dict object with session',
            f'        name: Name of the {resource.lower()}',
            f'    ',
            f'    Returns:',
            f'        dict: {resource} data if found, None otherwise',
            f'    ',
            f'    Example:',
            f'        >>> resource = get_{self.module_name}_by_name("<redacted-ip>", "MyResource")',
            f'    """',
            f'    logger.debug(f"Looking up {resource.lower()} by name: {{name}} on appliance {{appliance}}")',
            f'    ',
            f'    # Get all resources and search by name',
            f'    all_resources = get_{self.module_name}_config(appliance) if "get_{self.module_name}_config" in dir() else {{}}',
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
            f'    logger.debug(f"{resource} \'{{name}}\' not found on appliance {{appliance}}")',
            f'    return None',
            '',
            '',
        ]
    
    def _generate_exists_helper(self) -> List[str]:
        """Generate helper to check if resource exists by name."""
        resource = self.module_name
        
        return [
            f'def {resource}_exists(appliance: dict, name: str) -> bool:',
            f'    """',
            f'    Check if {resource.replace("_", " ")} exists by name.',
            f'    ',
            f'    Args:',
            f'        appliance: Appliance dict object with session',
            f'        name: Name to check',
            f'    ',
            f'    Returns:',
            f'        bool: True if exists, False otherwise',
            f'    ',
            f'    Example:',
            f'        >>> if {resource}_exists("<redacted-ip>", "MyResource"):',
            f'        ...     print("Found it!")',
            f'    """',
            f'    result = get_{resource}_by_name(appliance, name) if "get_{resource}_by_name" in dir() else None',
            f'    exists = result is not None',
            f'    logger.debug(f"{resource.replace("_", " ").title()} \'{{name}}\' exists on appliance {{appliance}}: {{exists}}")',
            f'    return exists',
            '',
            '',
        ]
    
    def _generate_create_wrapper(self) -> List[str]:
        """Generate convenience wrapper for create/configure operations."""
        resource = self.module_name
        
        return [
            f'def configure_{resource}(appliance: dict, config: Dict[str, Any]) -> dict:',
            f'    """',
            f'    Configure {resource.replace("_", " ")} with provided config.',
            f'    ',
            f'    Convenience wrapper that handles common configuration patterns.',
            f'    ',
            f'    Args:',
            f'        appliance: Appliance dict object with session',
            f'        config: Configuration dictionary',
            f'    ',
            f'    Returns:',
            f'        dict: API response',
            f'    ',
            f'    Example:',
            f'        >>> config = {{"name": "MyResource", "enabled": True}}',
            f'        >>> configure_{resource}("<redacted-ip>", config)',
            f'    """',
            f'    logger.info(f"Configuring {resource.replace("_", " ")} on appliance {{appliance}}: {{config.get(\'name\', \'<unnamed>\')}}")',
            f'    ',
            f'    # Use available create/update function',
            f'    # This is a template - customize based on actual API endpoints',
            f'    logger.warning("configure_{resource} is a template - customize for your use case")',
            f'    return {{}}',
            '',
            '',
        ]
    
    def _generate_delete_all_helper(self) -> List[str]:
        """Generate helper to delete all resources."""
        resource = self.module_name
        
        return [
            f'def delete_all_{resource}s(appliance: dict) -> List[dict]:',
            f'    """',
            f'    Delete all {resource.replace("_", " ")}s.',
            f'    ',
            f'    Args:',
            f'        appliance: Appliance dict object with session',
            f'    ',
            f'    Returns:',
            f'        list: List of deletion results',
            f'    ',
            f'    Example:',
            f'        >>> results = delete_all_{resource}s("<redacted-ip>")',
            f'        >>> print(f"Deleted {{len(results)}} items")',
            f'    """',
            f'    logger.info(f"Deleting all {resource.replace("_", " ")}s on appliance {{appliance}}")',
            f'    ',
            f'    # Get all resources',
            f'    all_resources = get_{resource}_config(appliance) if "get_{resource}_config" in dir() else []',
            f'    ',
            f'    results = []',
            f'    if isinstance(all_resources, list):',
            f'        for item in all_resources:',
            f'            try:',
            f'                # Delete logic - customize based on endpoint structure',
            f'                logger.warning("delete_all_{resource}s needs customization")',
            f'                # result = delete_{resource}(appliance, item.get("id"))',
            f'                # results.append(result)',
            f'            except Exception as e:',
            f'                logger.error(f"Failed to delete: {{e}}")',
            f'    ',
            f'    logger.debug(f"Deleted {{len(results)}} {resource.replace("_", " ")}(s) on appliance {{appliance}}")',
            f'    return results',
            '',
        ]


class ModuleGenerator:
    """Generate complete Python module for a tag."""
    
    def __init__(self, extractor: OpenAPISchemaExtractor, url_manager: URLConstantManager):
        self.extractor = extractor
        self.url_manager = url_manager
        self.func_generator = PythonFunctionGenerator(extractor, url_manager)
        
        # Cache setup
        self.workspace_root = Path(__file__).resolve().parents[2]
        self.cache_dir = self.workspace_root / 'ai_api' / '.cache'
        self.cache_dir.mkdir(exist_ok=True)
        self.cache_file = self.cache_dir / 'edgeconnect_generation_cache.json'
        self.cache = self._load_cache()
    
    def _load_cache(self) -> Dict:
        """Load generation cache.
        
        Cache structure:
        {
            'spec_hash': 'sha256...',
            'last_generated': 'ISO timestamp',
            'modules': {
                'bgp': {
                    'endpoints': ['/bgp/config/system', ...],
                    'functions': ['get_bgp_system_config', ...],
                    'last_updated': 'ISO timestamp'
                },
                ...
            }
        }
        """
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
        """Initialize cache from existing generated files (first run after git clone)."""
        print(f"\n📦 Generated Files Found in Repository")
        print("-" * 80)
        
        output_path = Path(output_dir)
        module_files = [f for f in output_path.glob('*.py') if f.name != '__init__.py']
        module_count = len(module_files)
        
        print(f"✅ Found {module_count} existing module(s) in {output_dir}")
        print(f"\n💡 Smart Cache Initialization:")
        print(f"   • Cache file doesn't exist (first run on this machine)")
        print(f"   • BUT generated files exist (committed by another developer)")
        print(f"   • Initializing cache from existing state...")
        print(f"   • Skipping regeneration to save time!")
        
        # Build cache from existing files
        self.cache['modules'] = {}
        for module_file in module_files:
            module_name = module_file.stem
            # Extract tag from module name (reverse mapping)
            tag = None
            for t, m in TAG_TO_MODULE.items():
                if m == module_name:
                    tag = t
                    break
            if not tag:
                # Convert snake_case back to original tag
                tag = module_name
            
            # Get endpoints for this tag from spec
            endpoints_data = self.extractor.get_endpoints_by_tag(tag)
            endpoint_paths = [ep['path'] for ep in endpoints_data]
            
            # Extract function names from file
            with open(module_file, 'r') as f:
                content = f.read()
                func_names = re.findall(r'^def (\w+)\(', content, re.MULTILINE)
            
            self.cache['modules'][module_name] = {
                'endpoints': endpoint_paths,
                'functions': func_names,
                'last_updated': datetime.now().isoformat()
            }
        
        # Initialize cache with current spec hash
        self._update_spec_cache(spec_path)
        
        print(f"\n✅ Cache initialized successfully")
        print(f"   Next run will use incremental updates based on spec changes")
    
    def tag_to_module_name(self, tag: str) -> str:
        """Convert tag to module filename."""
        if tag in TAG_TO_MODULE:
            return TAG_TO_MODULE[tag]
        
        # Convert camelCase to snake_case
        return self.func_generator.camel_to_snake(tag)
    
    def generate_module(self, tag: str, template_wrappers: Optional[List[Dict[str, Any]]] = None, 
                       incremental: bool = False, output_dir: str = 'ai_api/edgeconnect') -> Tuple[str, str]:
        """Generate complete module code for a tag, optionally including template wrappers.
        
        Args:
            tag: OpenAPI tag for this module
            template_wrappers: Optional list of wrapper function metadata from templates
            incremental: If True, preserve existing consolidated section instead of regenerating
            output_dir: Output directory to check for existing module files
        
        Returns:
            Tuple of (module_name, module_code)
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
            'Auto-generated from EdgeConnect OpenAPI specification.',
            f'Tag: {tag}',
            '',
            'This module provides framework-integrated wrapper functions that use',
            'the EdgeConnect REST session helpers for authentication, logging,',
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
        
        # List all OpenAPI functions using deduplicated names
        for i, endpoint in enumerate(endpoints):
            func_name = deduped_func_names[i]
            summary = endpoint['details'].get('summary', '')
            lines.append(f'    - {func_name}: {summary}')
        
        # List template wrapper functions (if any)
        # Use consolidated pattern names to avoid duplicates and _sp suffixes
        if template_wrappers and CONSOLIDATION_AVAILABLE:
            patterns = detect_consolidation_patterns(template_wrappers, tag)
            if patterns:
                lines.append('')
                lines.append('Template-based wrapper functions:')
                for pattern_name, pattern_info in patterns.items():
                    lines.append(f'    - {pattern_name}: Consolidated from multiple templates')
        
        lines.extend([
            '"""',
            '',
            'import logging',
            'from typing import Optional, List, Dict, Any',
            'from api.common.appliancerestsession import (',
            '    RestURL,',
            '    applianceGetBySp,',
            '    appliancePostBySp,',
            '    applianceRestDeleteBySp',
            ')',
            '',
            '',
            'logger = logging.getLogger(__name__)',
            '',
            '',
        ])
        
        # Generate all OpenAPI functions using deduplicated names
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
        
        # Append consolidated utility functions
        if incremental:
            # Incremental mode: preserve existing consolidated section
            existing_file = Path(output_dir) / f"{module_name}.py"
            if existing_file.exists():
                try:
                    existing_content = existing_file.read_text()
                    consolidated_marker = "# =============================================================================\n# Part 2: Consolidated Utility Functions"
                    
                    if consolidated_marker in existing_content:
                        # Extract everything from marker onwards
                        parts = existing_content.split(consolidated_marker, 1)
                        if len(parts) == 2:
                            lines.append('')
                            lines.append('')
                            lines.append('# =============================================================================')
                            lines.append('# Part 2: Consolidated Utility Functions')
                            # Append preserved section (skip the marker line itself)
                            preserved_section = parts[1].split('\n', 2)[-1]  # Skip first line after split
                            lines.append(preserved_section.rstrip())
                            print(f"  ✅ Preserved existing consolidated section")
                        else:
                            print(f"  ⚠️  Consolidated section not found in existing file")
                    else:
                        print(f"  ℹ️  No existing consolidated section to preserve")
                except Exception as e:
                    print(f"  ⚠️  Failed to preserve consolidated section: {e}")
        elif template_wrappers and CONSOLIDATION_AVAILABLE:
            # Normal mode: generate consolidated functions from templates
            # Detect consolidation patterns (already detected above for docstring)
            patterns = detect_consolidation_patterns(template_wrappers, tag)
            
            if patterns:
                # Add section header
                header_lines = generate_section_header()
                for line in header_lines:
                    lines.append(line)
                
                # Get list of OpenAPI function names (for building blocks reference)
                openapi_func_names = []
                for endpoint in endpoints:
                    func_name = self.func_generator.generate_function_name(endpoint)
                    openapi_func_names.append(func_name)
                
                # Generate consolidated functions
                for pattern_name, pattern_info in patterns.items():
                    templates = pattern_info['templates']
                    
                    lines.append('')
                    lines.append('')
                    
                    # Generate complete function code
                    func_code = generate_consolidated_function(
                        pattern_name=pattern_name,
                        templates=templates,
                        openapi_funcs=openapi_func_names,
                        api_type='edgeconnect'
                    )
                    lines.append(func_code)
                
                print(f"  ✅ Generated {len(patterns)} consolidated functions")
            else:
                print(f"  ℹ️  No consolidation patterns detected")
        
        elif template_wrappers and not CONSOLIDATION_AVAILABLE:
            # Fallback: generate as OpenAPI building blocks only
            print(f"  ⚠️  Consolidation unavailable - generating building blocks only")
        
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
    print("\n1. Use existing OpenAPI spec (edgeconnect_openapi_spec.json)")
    print("2. Download latest spec from testbed")
    print()
    
    while True:
        choice = input("Your choice (1/2): ").strip()
        
        if choice == '1':
            spec_path = 'ai_api/api_specs/edgeconnect_openapi_spec.json'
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
            download_script = 'ai_api/utils/download_swagger_edgeconnect.py'
            
            if not os.path.exists(download_script):
                print(f"\n❌ Error: {download_script} not found!")
                print("   Cannot download spec. Using existing spec.")
                return 'ai_api/api_specs/edgeconnect_openapi_spec.json', False
            
            try:
                result = subprocess.run(
                    ['python3', download_script, '--testbed', testbed],
                    capture_output=True,
                    text=True,
                    timeout=120
                )
                
                if result.returncode == 0:
                    print("✅ Spec downloaded successfully")
                    return 'ai_api/api_specs/edgeconnect_openapi_spec.json', True
                else:
                    print(f"\n❌ Download failed: {result.stderr}")
                    print("   Using existing spec if available.")
                    return 'ai_api/api_specs/edgeconnect_openapi_spec.json', False
            
            except subprocess.TimeoutExpired:
                print("\n❌ Download timeout (120s)")
                print("   Using existing spec if available.")
                return 'ai_api/api_specs/edgeconnect_openapi_spec.json', False
            
            except Exception as e:
                print(f"\n❌ Download error: {e}")
                print("   Using existing spec if available.")
                return 'ai_api/api_specs/edgeconnect_openapi_spec.json', False
        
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
    
    parser = argparse.ArgumentParser(description='Generate EdgeConnect API modules')
    parser.add_argument('--tags', help='Comma-separated list of tags to generate')
    parser.add_argument('--validate-only', action='store_true', help='Only validate existing files')
    parser.add_argument('--force', action='store_true', help='Force regeneration even if no changes detected')
    parser.add_argument('--incremental', action='store_true',
                       help='Incremental update mode: skip template consolidation, preserve existing consolidated functions')
    parser.add_argument('--interactive', action='store_true', help='Interactive mode (asks about spec source)')
    parser.add_argument('--spec', default=None,
                       help='Path to OpenAPI spec file (default: ai_api/api_specs/edgeconnect_openapi_spec.json)')
    parser.add_argument('--download-from-testbed', metavar='TESTBED', default=None,
                       help='Download spec from specified testbed (e.g., autovrf4, sqabgp3) before generation')
    parser.add_argument('--output-dir', default='ai_api/edgeconnect',
                       help='Output directory for generated modules')
    
    args = parser.parse_args()
    
    # Interactive mode - only prompt if explicitly requested
    if args.interactive:
        spec_path, downloaded = interactive_spec_source()
        args.spec = spec_path
    else:
        # Use default or provided spec path (non-interactive mode)
        if not args.spec:
            args.spec = 'ai_api/api_specs/edgeconnect_openapi_spec.json'
        downloaded = False
    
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
    
    print(f"\nEdgeConnect API Module Generator")
    print(f"=" * 80)
    print(f"OpenAPI Spec: {args.spec}")
    print(f"Output Dir: {args.output_dir}")
    print(f"Tags: {', '.join(tags)}")
    print()
    
    # Initialize URL constant manager for RestURL file
    workspace_root = Path(__file__).resolve().parents[2]
    
    # Convert relative output_dir to absolute path (FIX: Prevents writing to wrong location)
    args.output_dir = str(workspace_root / args.output_dir)
    
    rest_url_file = workspace_root / 'api' / 'common' / 'appliancerestsession.py'
    url_manager = URLConstantManager(str(rest_url_file))
    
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

    # ⭐ Template Wrapper Extraction
    wrapper_extractor = None
    all_wrappers = {}
    
    # Skip template scanning in incremental mode
    if args.incremental:
        print("\n📦 Incremental Mode Enabled")
        print("-" * 80)
        print("ℹ️  Skipping template consolidation")
        print("   Existing consolidated functions will be preserved")
        print()
    elif TEMPLATE_EXTRACTOR_AVAILABLE:
        print("\n🔧 Extracting Template Wrappers...")
        print("-" * 80)
        
        template_dir = Path(__file__).parent.parent.parent / 'templates' / 'vxoa'
        
        if template_dir.exists():
            try:
                wrapper_extractor = TemplateWrapperExtractor(str(template_dir), api_type='edgeconnect')
                all_wrappers = wrapper_extractor.scan_templates()
                wrapper_extractor.print_summary()
            except Exception as e:
                print(f"⚠️  Template scanning failed: {e}")
                print("   Continuing without template wrappers")
        else:
            print(f"⚠️  Template directory not found: {template_dir}")
            print("   Skipping template wrapper extraction")
        
        print()
    else:
        print("\nℹ️  Template wrapper extraction disabled (template_wrapper_extractor not available)\n")
    
    # Generation mode
    print("Generating Modules...")
    print("-" * 80)
    
    generated = []
    failed = []
    
    for tag in tags:
        # Get template wrappers for this module (if available)
        module_wrappers = []
        if wrapper_extractor:
            module_name_for_lookup = generator.tag_to_module_name(tag)
            raw_wrappers = wrapper_extractor.get_wrappers_by_module(module_name_for_lookup)
            
            # Deduplicate wrappers to remove duplicates with _sp/_on_sp suffixes
            if raw_wrappers and CONSOLIDATION_AVAILABLE:
                from consolidation_helpers import deduplicate_wrappers
                module_wrappers = deduplicate_wrappers(raw_wrappers, tag)
                if len(raw_wrappers) != len(module_wrappers):
                    print(f"   🔍 Deduplicated {tag} wrappers: {len(raw_wrappers)} → {len(module_wrappers)}")
            else:
                module_wrappers = raw_wrappers
        
        # Generate module with wrappers (pass incremental flag and output_dir)
        module_name, module_code = generator.generate_module(
            tag, 
            template_wrappers=module_wrappers, 
            incremental=args.incremental,
            output_dir=args.output_dir
        )
        if not module_code:
            print(f"⚠️  {tag}: No endpoints found")
            continue
        
        # DEBUG: Write generated code to temp file for inspection
        debug_path = os.path.join(args.output_dir, f'{module_name}.py.debug')
        with open(debug_path, 'w') as f:
            f.write(module_code)
        print(f"  📝 Debug: Written generated code to {debug_path}")
        
        # Validate syntax
        valid, msg = generator.validate_syntax(module_code, module_name)
        
        if not valid:
            print(msg)
            print(f"  💡 Check debug file for details: {debug_path}")
            failed.append((module_name, msg))
            continue
        
        # Remove debug file if validation passed
        if os.path.exists(debug_path):
            os.remove(debug_path)
        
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
