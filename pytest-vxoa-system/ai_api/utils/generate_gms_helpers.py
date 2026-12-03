"""
GMS API Helper Function Generator

Generates comprehensive helper functions for GMS API modules following EdgeConnect pattern.
Adds helper functions to modules that only have base API wrappers.
"""

import os
import re
import json
from typing import Dict, List, Tuple


def analyze_module_functions(module_path: str) -> Tuple[List[str], bool]:
    """
    Analyze a module to extract base API functions and check for existing helpers.
    
    Returns:
        Tuple of (list of function names, has_helpers_section)
    """
    with open(module_path, 'r') as f:
        content = f.read()
    
    # Check if module already has helpers
    has_helpers = 'HELPER FUNCTIONS' in content or 'Helper Functions' in content
    
    # Extract function names
    function_pattern = r'^def (\w+)\('
    functions = re.findall(function_pattern, content, re.MULTILINE)
    
    return functions, has_helpers


def get_module_endpoints(spec_path: str, tag_name: str) -> List[Dict]:
    """Get all endpoints for a specific tag from OpenAPI spec."""
    with open(spec_path, 'r') as f:
        spec = json.load(f)
    
    endpoints = []
    for path, methods in spec.get('paths', {}).items():
        for method, details in methods.items():
            if method in ['get', 'post', 'put', 'delete', 'patch']:
                tags = details.get('tags', [])
                if tag_name in tags:
                    endpoints.append({
                        'method': method.upper(),
                        'path': path,
                        'operation_id': details.get('operationId', ''),
                        'summary': details.get('summary', '')
                    })
    
    return endpoints


def generate_helper_functions(module_name: str, functions: List[str], endpoints: List[Dict]) -> str:
    """
    Generate comprehensive helper functions based on module type and available base functions.
    """
    helpers = []
    
    # Analyze what base functions exist
    has_get_all = any('get_' in f and 'by' not in f for f in functions)
    has_get_by_id = any('get_' in f and any(x in f for x in ['by_id', 'by_name']) for f in functions)
    has_create = any('create_' in f for f in functions)
    has_update = any('update_' in f for f in functions)
    has_delete = any('delete_' in f for f in functions)
    
    # Common resource name (singular)
    resource_name = module_name.replace('_', ' ').rstrip('s').title().replace(' ', '')
    resource_name_lower = resource_name.lower()
    
    helpers.append("""
# ============================================================================
# HELPER FUNCTIONS
# ============================================================================
""")
    
    # 1. get_by_name helper (if has get_all but not get_by_id/name)
    if has_get_all and not has_get_by_id:
        get_all_func = [f for f in functions if f.startswith('get_') and 'by' not in f][0]
        helpers.append(f'''
def get_{resource_name_lower}_by_name(name: str) -> Optional[Dict[str, Any]]:
    """
    Get {resource_name} by name.
    
    Args:
        name: {resource_name} name
    
    Returns:
        dict: {resource_name} details if found, None otherwise
        
    Example:
        >>> item = get_{resource_name_lower}_by_name("MyItem")
        >>> if item:
        ...     print(f"Found: {{item['id']}}")
    """
    logger.debug(f"get_{resource_name_lower}_by_name: {{name}}")
    
    try:
        response = {get_all_func}()
        items = response if isinstance(response, list) else response.get('items', [])
        
        for item in items:
            if item.get('name') == name or item.get('id') == name:
                return item
        
        return None
    except Exception as e:
        logger.warning(f"Failed to get {resource_name_lower} by name: {{e}}")
        return None
''')
    
    # 2. exists helper (if has get function)
    if has_get_all or has_get_by_id:
        helpers.append(f'''
def {resource_name_lower}_exists(name_or_id: str) -> bool:
    """
    Check if {resource_name} exists.
    
    Args:
        name_or_id: {resource_name} name or ID
    
    Returns:
        bool: True if exists, False otherwise
        
    Example:
        >>> if {resource_name_lower}_exists("MyItem"):
        ...     print("{resource_name} exists")
    """
    logger.debug(f"{resource_name_lower}_exists: {{name_or_id}}")
    
    try:
        item = get_{resource_name_lower}_by_name(name_or_id)
        return item is not None
    except:
        return False
''')
    
    # 3. delete_all helper (if has get_all and delete)
    if has_get_all and has_delete:
        delete_func = [f for f in functions if f.startswith('delete_')][0]
        get_all_func = [f for f in functions if f.startswith('get_') and 'by' not in f][0]
        helpers.append(f'''
def delete_all_{module_name}() -> Dict[str, int]:
    """
    Delete all {module_name}.
    
    Returns:
        dict: Result with count of deleted items
        
    Example:
        >>> result = delete_all_{module_name}()
        >>> print(f"Deleted {{result['deleted_count']}} items")
    """
    logger.debug("delete_all_{module_name}")
    
    deleted_count = 0
    failed_count = 0
    
    try:
        response = {get_all_func}()
        items = response if isinstance(response, list) else response.get('items', [])
        
        for item in items:
            item_id = item.get('id') or item.get('name')
            if item_id:
                try:
                    {delete_func}(item_id)
                    deleted_count += 1
                except Exception as e:
                    logger.warning(f"Failed to delete {{item_id}}: {{e}}")
                    failed_count += 1
    except Exception as e:
        logger.error(f"Failed to get items: {{e}}")
    
    return {{
        'deleted_count': deleted_count,
        'failed_count': failed_count
    }}
''')
    
    # 4. create_multiple helper (if has create)
    if has_create:
        create_func = [f for f in functions if f.startswith('create_')][0]
        helpers.append(f'''
def create_multiple_{module_name}(items_data: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Create multiple {module_name} in bulk.
    
    Args:
        items_data: List of item configurations
    
    Returns:
        dict: Results with created and failed counts
        
    Example:
        >>> items = [
        ...     {{"name": "Item1", ...}},
        ...     {{"name": "Item2", ...}}
        ... ]
        >>> result = create_multiple_{module_name}(items)
    """
    logger.debug(f"create_multiple_{module_name}: {{len(items_data)}} items")
    
    created_items = []
    failed_items = []
    
    for item_data in items_data:
        try:
            item = {create_func}(item_data)
            created_items.append(item)
        except Exception as e:
            logger.warning(f"Failed to create {{item_data.get('name')}}: {{e}}")
            failed_items.append({{
                'item_data': item_data,
                'error': str(e)
            }})
    
    return {{
        'created_count': len(created_items),
        'failed_count': len(failed_items),
        'created_items': created_items,
        'failed_items': failed_items
    }}
''')
    
    # 5. wait_for_ready helper (if appropriate - for resources with status)
    if has_get_by_id or (has_get_all and module_name in ['appliance', 'template', 'connector', 'cluster']):
        helpers.append(f'''
def wait_for_{resource_name_lower}_ready(
    name_or_id: str,
    timeout: int = 300,
    poll_interval: int = 5,
    expected_status: str = "ready"
) -> bool:
    """
    Wait for {resource_name} to reach ready state.
    
    Args:
        name_or_id: {resource_name} name or ID
        timeout: Maximum wait time in seconds. Defaults to 300
        poll_interval: Polling interval in seconds. Defaults to 5
        expected_status: Expected status value. Defaults to "ready"
    
    Returns:
        bool: True if ready, False if timeout or error
        
    Example:
        >>> if wait_for_{resource_name_lower}_ready("MyItem", timeout=120):
        ...     print("{resource_name} is ready")
    """
    logger.debug(f"wait_for_{resource_name_lower}_ready: {{name_or_id}}, timeout={{timeout}}s")
    
    import time
    elapsed = 0
    
    while elapsed < timeout:
        try:
            item = get_{resource_name_lower}_by_name(name_or_id)
            if item:
                status = item.get('status', '').lower()
                if status == expected_status.lower() or status == 'online' or status == 'active':
                    logger.info(f"{resource_name} {{name_or_id}} is ready")
                    return True
            
            time.sleep(poll_interval)
            elapsed += poll_interval
        except Exception as e:
            logger.warning(f"Error checking status: {{e}}")
            time.sleep(poll_interval)
            elapsed += poll_interval
    
    logger.warning(f"Timeout waiting for {resource_name_lower} {{name_or_id}} to be ready")
    return False
''')
    
    return '\n'.join(helpers)


def add_helpers_to_module(module_path: str, spec_path: str, module_tag: str):
    """
    Add helper functions to a GMS module.
    """
    print(f"\nProcessing: {module_path}")
    
    # Read current module
    with open(module_path, 'r') as f:
        content = f.read()
    
    # Check if already has helpers
    if 'HELPER FUNCTIONS' in content:
        print("  ⏭️  Already has helpers, skipping...")
        return
    
    # Analyze functions
    module_name = os.path.basename(module_path).replace('.py', '')
    functions, _ = analyze_module_functions(module_path)
    endpoints = get_module_endpoints(spec_path, module_tag)
    
    print(f"  Base functions: {len(functions)}")
    print(f"  Endpoints: {len(endpoints)}")
    
    # Generate helpers
    helpers = generate_helper_functions(module_name, functions, endpoints)
    
    # Add imports if needed
    if 'from typing import' not in content:
        # Find import section and add typing imports
        import_addition = "\nfrom typing import Optional, Dict, Any, List\n"
        # Add after logging import
        content = content.replace('import logging\n', f'import logging\n{import_addition}')
    
    # Append helpers to end of file
    content = content.rstrip() + '\n' + helpers + '\n'
    
    # Write back
    with open(module_path, 'w') as f:
        f.write(content)
    
    print(f"  ✅ Added {helpers.count('def ')} helper functions")


def main():
    """Main entry point for helper generation."""
    # Paths
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    gms_dir = os.path.join(base_dir, 'gms')
    spec_path = os.path.join(base_dir, 'api_specs', 'gms_openapi_spec.json')
    
    # Load spec to get tag mappings
    with open(spec_path, 'r') as f:
        spec = json.load(f)
    
    # Priority modules needing helpers (top 17 by endpoint count - correct filenames)
    priority_modules = [
        ('timeseries_stats.py', 'timeseriesStats'),
        ('aggregate_stats.py', 'aggregateStats'),
        ('sp_portal.py', 'spPortal'),
        ('azure_cloud_deployment.py', 'azureCloudDeployment'),
        ('application_definition.py', 'applicationDefinition'),
        ('dhcp_config.py', 'dhcpConfig'),
        ('gms_remote_auth.py', 'gmsRemoteAuth'),
        ('stats_debug.py', 'StatsDebug'),
        ('gcp_cloud_deployment.py', 'gcpCloudDeployment'),
        ('ip_objects.py', 'ipObjects'),
        ('aws_cloud_deployment.py', 'awsCloudDeployment'),
        ('appliance_preconfig.py', 'appliancePreconfig'),
        ('gms_server.py', 'gmsServer'),
        ('tunnels_configuration.py', 'tunnelsConfiguration'),
        ('custom_certs.py', 'customCerts'),
        ('stats_retention.py', 'statsRetention'),
        ('topology_config.py', 'topologyConfig'),
    ]
    
    print(f"GMS Helper Generator - Processing {len(priority_modules)} modules")
    print("=" * 80)
    
    success_count = 0
    skip_count = 0
    error_count = 0
    
    for module_file, tag_name in priority_modules:
        module_path = os.path.join(gms_dir, module_file)
        
        if not os.path.exists(module_path):
            print(f"\n❌ Module not found: {module_file}")
            error_count += 1
            continue
        
        try:
            add_helpers_to_module(module_path, spec_path, tag_name)
            success_count += 1
        except Exception as e:
            print(f"\n❌ Error processing {module_file}: {e}")
            error_count += 1
    
    print("\n" + "=" * 80)
    print(f"COMPLETE: {success_count} enhanced, {skip_count} skipped, {error_count} errors")


if __name__ == '__main__':
    main()
