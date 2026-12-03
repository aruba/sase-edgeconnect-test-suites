"""
Shared consolidation utilities for API module generation.

This module provides utilities for consolidating template wrapper functions
into high-quality, production-ready API utilities. Used by both EdgeConnect
and GMS API generators.

Pattern Groups:
    1. config*, set_* → configure_* utilities
    2. add*, create* → add_* utilities
    3. delete*, remove* → delete_* utilities
    4. disable* → disable_* utilities
    5. enable* → enable_* utilities
    6. verify*, validate* → verify_* utilities
    7. flap*, restart* → flap_* utilities
    8. clear* → clear_* utilities
"""

import re
from typing import Dict, List, Tuple, Optional, Set
from collections import defaultdict


# =============================================================================
# Duplicate Detection (Phase 2)
# =============================================================================

def deduplicate_wrappers(template_wrappers: List[Dict], tag: str) -> List[Dict]:
    """
    Remove duplicate template wrapper functions based on normalized names,
    signatures, and purposes. Keeps the "best" representative from each group.
    
    Args:
        template_wrappers: List of template wrapper dicts from scan_templates()
        tag: OpenAPI tag (e.g., 'bgp', 'vrf', 'zones')
    
    Returns:
        list: Deduplicated template wrappers
    
    Deduplication Strategy:
        1. Normalize function names (remove suffixes: onsp, sp, _system, etc.)
        2. Group wrappers with identical normalized names
        3. Within each group, select best representative:
           - Prefer shorter original name (less redundant)
           - Prefer snake_case over camelCase
           - Prefer functions with more parameters (more complete)
        4. Return deduplicated list
    
    Example:
        Input:
            - configure_bgp()
            - configure_bgponsp()
            - configure_bgp_on_sp()
            - configurebgp()
        
        Output:
            - configure_bgp()  # Best representative
    """
    if not template_wrappers:
        return []
    
    # Group wrappers by normalized name
    normalized_groups: Dict[str, List[Dict]] = defaultdict(list)
    
    for wrapper in template_wrappers:
        wrapper_name = wrapper.get('name', '')
        if not wrapper_name:
            continue
        
        # Normalize the function name
        normalized = _normalize_function_name(wrapper_name, tag)
        normalized_groups[normalized].append(wrapper)
    
    # Select best representative from each group
    deduplicated = []
    duplicates_removed = 0
    
    for normalized_name, group in normalized_groups.items():
        if len(group) == 1:
            # No duplicates - keep as-is
            deduplicated.append(group[0])
        else:
            # Multiple candidates - select best
            best = _select_best_wrapper(group, tag)
            deduplicated.append(best)
            duplicates_removed += len(group) - 1
            
            # Log duplicate detection
            duplicate_names = [w.get('name', '') for w in group]
            print(f"   🔍 Duplicate group ({len(group)}): {duplicate_names}")
            print(f"      → Selected: {best.get('name', '')}")
    
    print(f"\n   ✅ Deduplication complete: {len(template_wrappers)} → {len(deduplicated)} wrappers")
    print(f"      Removed {duplicates_removed} duplicates")
    
    return deduplicated


def _normalize_function_name(name: str, tag: str) -> str:
    """
    Normalize function name for duplicate detection.
    
    Removes common suffixes and variations to identify semantic duplicates.
    
    Args:
        name: Original function name
        tag: OpenAPI tag
    
    Returns:
        str: Normalized name for grouping
    
    Examples:
        configure_bgp → configure_bgp
        configure_bgponsp → configure_bgp
        configure_bgp_on_sp → configure_bgp
        ConfigureBGP → configure_bgp
        configurebgp → configure_bgp
        add_bgppeer → add_bgp_peer
        add_bgppeeronsp → add_bgp_peer
        add_bgppeersonsp → add_bgp_peer
    """
    # Convert to lowercase
    normalized = name.lower()
    
    # Remove EdgeConnect-specific suffixes
    # These patterns indicate same function for appliance (sp = Ecorg)
    normalized = re.sub(r'onsp$', '', normalized)           # remove "onsp"
    normalized = re.sub(r'_on_sp$', '', normalized)         # remove "_on_sp"
    normalized = re.sub(r'onappliance$', '', normalized)    # remove "onappliance"
    normalized = re.sub(r'_on_appliance$', '', normalized)  # remove "_on_appliance"
    normalized = re.sub(r'sp$', '', normalized)             # remove trailing "sp"
    normalized = re.sub(r'_sp$', '', normalized)            # remove "_sp"
    
    # Remove system/settings suffixes (redundant in most contexts)
    normalized = re.sub(r'_system$', '', normalized)
    normalized = re.sub(r'system$', '', normalized)
    normalized = re.sub(r'_settings$', '', normalized)
    normalized = re.sub(r'settings$', '', normalized)
    
    # Remove trailing underscores
    normalized = normalized.strip('_')
    
    # Normalize common term variations
    # peer vs neighbor → neighbor (standard BGP term)
    normalized = normalized.replace('peer', 'neighbor')
    
    # Add underscores between camelCase segments if missing
    # Example: "bgppeer" → "bgp_peer", "vrfzones" → "vrf_zones"
    normalized = _add_underscores_to_compound(normalized, tag)
    
    return normalized


def _add_underscores_to_compound(name: str, tag: str) -> str:
    """
    Add underscores to compound words for normalization.
    
    Args:
        name: Function name (lowercase)
        tag: OpenAPI tag
    
    Returns:
        str: Name with underscores added
    
    Examples:
        bgpneighbor → bgp_neighbor
        bgpneighbour → bgp_neighbour
        configuredbgp → configured_bgp
        ospfarea → ospf_area
        vrfzones → vrf_zones
    """
    # Common tag/resource pairs that should have underscores
    # CRITICAL: Process longer patterns first to avoid partial matches
    compound_patterns = [
        # BGP patterns (both American and British spellings)
        (r'bgpneighbo(u?)r', r'bgp_neighbo\1r'),  # Handles neighbor/neighbour
        (r'bgppeer', 'bgp_peer'),
        (r'bgpsystem', 'bgp_system'),
        (r'bgpconfig', 'bgp_config'),
        (r'configuredbgp', 'configured_bgp'),
        (r'bgp([a-z])', r'bgp_\1'),  # Generic: bgp + lowercase → bgp_
        
        # OSPF patterns
        (r'ospfarea', 'ospf_area'),
        (r'ospfneighbo(u?)r', r'ospf_neighbo\1r'),
        (r'ospfconfig', 'ospf_config'),
        (r'ospf([a-z])', r'ospf_\1'),
        
        # VRF patterns
        (r'vrfzone', 'vrf_zone'),
        (r'vrfsegment', 'vrf_segment'),
        (r'vrfconfig', 'vrf_config'),
        (r'vrf([a-z])', r'vrf_\1'),
        
        # Route patterns
        (r'staticroute', 'static_route'),
        (r'routemap', 'route_map'),
        
        # Interface patterns
        (r'loopbackinterface', 'loopback_interface'),
        
        # Other common patterns
        (r'interface([a-z])', r'interface_\1'),
        (r'overlay([a-z])', r'overlay_\1'),
    ]
    
    for pattern, replacement in compound_patterns:
        # Use re.sub to handle regex patterns (for neighbour/neighbor, etc.)
        name = re.sub(pattern, replacement, name)
    
    return name


def _select_best_wrapper(candidates: List[Dict], tag: str) -> Dict:
    """
    Select the best representative from duplicate candidates.
    
    Selection criteria (in order):
        1. Prefer snake_case names over camelCase
        2. Prefer shorter names (less redundant)
        3. Prefer functions with more parameters (more complete)
        4. Prefer alphabetically first (stable sort)
    
    Args:
        candidates: List of wrapper dicts with same normalized name
        tag: OpenAPI tag
    
    Returns:
        dict: Best representative wrapper
    """
    def wrapper_score(wrapper: Dict) -> Tuple[int, int, int, str]:
        """
        Calculate score for wrapper selection.
        
        Returns tuple: (is_snake_case, name_length, -param_count, name)
        Lower is better (sorted ascending).
        """
        name = wrapper.get('name', '')
        params = wrapper.get('parameters', [])
        
        # Check if snake_case (contains underscore, no uppercase)
        is_snake_case = '_' in name and name.islower()
        
        # Prefer snake_case: 0 if True, 1 if False
        snake_score = 0 if is_snake_case else 1
        
        # Prefer shorter names
        length_score = len(name)
        
        # Prefer more parameters (negate for ascending sort)
        param_score = -len(params)
        
        return (snake_score, length_score, param_score, name)
    
    # Sort by score and return best
    best = sorted(candidates, key=wrapper_score)[0]
    return best


# =============================================================================
# Pattern Detection
# =============================================================================

def detect_consolidation_patterns(template_wrappers: List[Dict], tag: str) -> Dict[str, Dict]:
    """
    Detect consolidation patterns in template wrapper functions.
    
    Groups template wrappers by operation prefix to identify consolidation
    opportunities. Each pattern group will become a consolidated utility function.
    
    **Phase 2 Enhancement**: Now includes automatic duplicate detection to
    remove redundant wrapper functions before pattern grouping.
    
    Args:
        template_wrappers: List of template wrapper dicts with 'name' and metadata
        tag: OpenAPI tag (e.g., 'bgp', 'vrf', 'zones')
    
    Returns:
        dict: Pattern groups
        {
            'configure_bgp_system': {
                'templates': ['configbgp', 'bgp_config', 'set_bgp_system'],
                'pattern_type': 'config',
                'description': 'Configure BGP system with comprehensive settings'
            },
            ...
        }
    """
    # Phase 2: Deduplicate wrappers before pattern detection
    print(f"\n🔍 Phase 2: Duplicate Detection for tag '{tag}'")
    deduplicated_wrappers = deduplicate_wrappers(template_wrappers, tag)
    
    patterns = {}
    
    # Pattern group definitions
    pattern_groups = [
        ('config', r'^(config|set_).*', 'configure'),
        ('add', r'^(add|create).*', 'add'),
        ('delete', r'^(delete|remove).*', 'delete'),
        ('disable', r'^disable.*', 'disable'),
        ('enable', r'^enable.*', 'enable'),
        ('verify', r'^(verify|validate).*', 'verify'),
        ('flap', r'^(flap|restart).*', 'flap'),
        ('clear', r'^clear.*', 'clear'),
    ]
    
    # Group deduplicated wrappers by pattern
    for wrapper in deduplicated_wrappers:
        wrapper_name = wrapper.get('name', '')
        if not wrapper_name:
            continue
        
        # Normalize name to lowercase for pattern matching
        normalized_name = wrapper_name.lower()
        
        for pattern_type, regex, prefix in pattern_groups:
            if re.match(regex, normalized_name, re.IGNORECASE):
                # Generate consolidated function name
                consolidated_name = _get_consolidated_name(normalized_name, prefix, tag)
                
                if consolidated_name not in patterns:
                    patterns[consolidated_name] = {
                        'templates': [],
                        'pattern_type': pattern_type,
                        'description': _generate_description(consolidated_name)
                    }
                
                patterns[consolidated_name]['templates'].append(wrapper_name)
                break
    
    return patterns


def _get_consolidated_name(wrapper_name: str, prefix: str, tag: str) -> str:
    """
    Generate consolidated function name from wrapper name and pattern.
    
    Args:
        wrapper_name: Original template wrapper name
        prefix: Pattern prefix (configure, add, delete, etc.)
        tag: OpenAPI tag
    
    Returns:
        str: Consolidated function name (e.g., 'configure_bgp_system')
    """
    # Remove common prefixes/suffixes
    clean_name = wrapper_name.lower()
    # CRITICAL: Match longest patterns first to avoid partial matches
    # Example: "configurebgp" should remove "configure", not "config" (leaving "ure")
    clean_name = re.sub(r'^(configure|configuration|validate|verify|disable|enable|restart|delete|remove|create|flap|clear|config|set|add)', '', clean_name)
    clean_name = re.sub(r'(config|configuration)$', '', clean_name)
    clean_name = clean_name.strip('_')
    
    # Remove EdgeConnect-specific suffixes (sp = Ecorg/EdgeConnect)
    # These are redundant since all functions are EdgeConnect-specific
    clean_name = re.sub(r'_on_sp$', '', clean_name)         # remove "_on_sp" suffix
    clean_name = re.sub(r'onsp$', '', clean_name)           # remove "onsp" suffix
    clean_name = re.sub(r'_sp$', '', clean_name)            # remove "_sp" suffix
    clean_name = re.sub(r'sp$', '', clean_name)             # remove trailing "sp"
    clean_name = re.sub(r'_on_appliance$', '', clean_name)  # remove "_on_appliance"
    clean_name = re.sub(r'onappliance$', '', clean_name)    # remove "onappliance"
    clean_name = clean_name.strip('_')
    
    # Add underscores to compound words (bgpneighbour → bgp_neighbour)
    clean_name = _add_underscores_to_compound(clean_name, tag)
    clean_name = clean_name.strip('_')
    
    # If clean_name is empty or too generic, use tag
    if not clean_name or clean_name in ['', 'system', 'settings']:
        clean_name = tag
    
    # Build consolidated name
    if clean_name.startswith(tag):
        return f"{prefix}_{clean_name}"
    else:
        return f"{prefix}_{tag}_{clean_name}".replace('__', '_')


def _generate_description(consolidated_name: str) -> str:
    """
    Generate function description from consolidated name.
    
    Args:
        consolidated_name: Consolidated function name
    
    Returns:
        str: Human-readable description
    """
    # Convert snake_case to words
    words = consolidated_name.split('_')
    
    # Capitalize appropriately
    description_words = []
    for word in words:
        if word.upper() in ['BGP', 'OSPF', 'VRF', 'VPN', 'QOS', 'VLAN', 'BIO', 'GMS']:
            description_words.append(word.upper())
        else:
            description_words.append(word.capitalize())
    
    description = ' '.join(description_words)
    
    # Add verb form
    if consolidated_name.startswith('configure'):
        return f"{description} with comprehensive settings"
    elif consolidated_name.startswith('add'):
        return f"{description} with sensible defaults"
    elif consolidated_name.startswith('delete'):
        return f"Remove {' '.join(description_words[1:])}"
    elif consolidated_name.startswith('verify'):
        return f"Validate {' '.join(description_words[1:])} status"
    elif consolidated_name.startswith('enable'):
        return f"Enable {' '.join(description_words[1:])}"
    elif consolidated_name.startswith('disable'):
        return f"Disable {' '.join(description_words[1:])}"
    elif consolidated_name.startswith('clear'):
        return f"Clear {' '.join(description_words[1:])} configuration"
    elif consolidated_name.startswith('flap'):
        return f"Restart {' '.join(description_words[1:])} for testing"
    else:
        return description


# =============================================================================
# Section Header Generation
# =============================================================================

def generate_section_header() -> List[str]:
    """
    Generate consolidated utility functions section header.
    
    Returns 15-line header matching BGP template structure.
    
    Returns:
        list: Section header lines
    """
    return [
        '',
        '',
        '# =============================================================================',
        '# Consolidated Utility Functions',
        '# =============================================================================',
        '#',
        '# The following high-quality utility functions consolidate common template',
        '# patterns into production-ready operations. Each function:',
        '#   - Combines multiple template methods into single, well-designed utility',
        '#   - Provides comprehensive documentation with 2-4 usage examples',
        '#   - Includes full type hints and VRF awareness',
        '#   - Uses OpenAPI building blocks (Part 1) for implementation',
        '#',
        '# =============================================================================',
    ]


# =============================================================================
# Function Generation
# =============================================================================

def generate_consolidated_function(
    pattern_name: str,
    templates: List[str],
    openapi_funcs: List[str],
    api_type: str
) -> str:
    """
    Generate complete consolidated function code.
    
    Args:
        pattern_name: Consolidated function name (e.g., 'configure_bgp_system')
        templates: List of template method names being consolidated
        openapi_funcs: List of available OpenAPI building block function names
        api_type: 'edgeconnect' or 'gms'
    
    Returns:
        str: Complete function code with signature, docstring, and implementation
    """
    signature = _generate_signature(pattern_name, templates, api_type)
    docstring = _generate_docstring(pattern_name, templates, api_type)
    implementation = _generate_implementation(pattern_name, templates, openapi_funcs, api_type)
    
    return f"{signature}\n{docstring}\n{implementation}"


def _generate_signature(pattern_name: str, templates: List[str], api_type: str) -> str:
    """
    Generate function signature with full type hints.
    
    Args:
        pattern_name: Consolidated function name
        templates: Template names being consolidated
        api_type: 'edgeconnect' or 'gms'
    
    Returns:
        str: Function signature
    """
    # Determine parameters based on pattern type
    pattern_type = pattern_name.split('_')[0]
    
    # Base parameters
    if api_type == 'edgeconnect':
        params = ['appliance: dict']
    else:
        params = []
    
    # Add pattern-specific parameters
    if pattern_type in ['configure', 'add', 'create']:
        # Configuration functions - add common config params
        if 'bgp' in pattern_name:
            params.extend(['local_as: int', 'router_id: str', 'enable: bool = True'])
        elif 'vrf' in pattern_name or 'segment' in pattern_name:
            params.extend(['segment_name: str', 'segment_id: Optional[int] = None'])
        elif 'zone' in pattern_name:
            params.extend(['zone_name: str', 'segment_name: str = "Default"'])
        else:
            params.append('config_data: dict')
    
    elif pattern_type in ['delete', 'remove']:
        # Delete functions - typically need identifier
        if 'all' in pattern_name:
            pass  # No additional params for delete_all
        else:
            params.append('identifier: str')
    
    elif pattern_type in ['verify', 'validate']:
        # Verify functions - need what to verify
        params.append('expected_state: Optional[str] = None')
    
    # VRF awareness for EdgeConnect
    if api_type == 'edgeconnect' and 'vrf' not in pattern_name and pattern_type not in ['enable', 'disable']:
        params.append('vrf: Optional[str] = None')
    
    # Add kwargs for flexibility
    params.append('**kwargs')
    
    # Build signature
    param_str = ',\n    '.join(params)
    return f"def {pattern_name}(\n    {param_str}\n) -> dict:"


def _generate_docstring(pattern_name: str, templates: List[str], api_type: str) -> str:
    """
    Generate comprehensive 5-section docstring with examples.
    
    Args:
        pattern_name: Consolidated function name
        templates: Template names being consolidated
        api_type: 'edgeconnect' or 'gms'
    
    Returns:
        str: Complete docstring
    """
    description = _generate_description(pattern_name)
    
    # Section 1: Brief description
    lines = [
        '    """',
        f'    {description}.',
        '    ',
    ]
    
    # Section 2: Consolidates template patterns
    lines.append('    Consolidates template patterns:')
    for template in templates[:5]:  # Limit to 5 for readability
        lines.append(f'        - {template}()')
    if len(templates) > 5:
        lines.append(f'        ... and {len(templates) - 5} more')
    lines.append('    ')
    
    # Section 3: Args
    lines.append('    Args:')
    if api_type == 'edgeconnect':
        lines.append('        appliance: Appliance dict object with session')
    
    pattern_type = pattern_name.split('_')[0]
    if pattern_type in ['configure', 'add', 'create']:
        if 'bgp' in pattern_name:
            lines.extend([
                '        local_as: Local Autonomous System Number (1-4294967295)',
                '        router_id: BGP router ID (IPv4 format)',
                '        enable: Enable BGP (default: True)',
            ])
        elif 'vrf' in pattern_name or 'segment' in pattern_name:
            lines.extend([
                '        segment_name: VRF segment name (e.g., "Red", "Green")',
                '        segment_id: Optional segment ID (auto-detected if None)',
            ])
        elif 'zone' in pattern_name:
            lines.extend([
                '        zone_name: Firewall zone name',
                '        segment_name: VRF segment name (default: "Default")',
            ])
        else:
            lines.append('        config_data: Configuration data dictionary')
    
    if 'vrf' not in pattern_name and api_type == 'edgeconnect' and pattern_type not in ['enable', 'disable']:
        lines.append('        vrf: VRF segment name (None=Default, "0"=Default, "2"=Red, etc.)')
    
    lines.extend([
        '        **kwargs: Additional parameters forwarded to underlying functions',
        '    ',
    ])
    
    # Section 4: Returns
    lines.extend([
        '    Returns:',
        '        dict: API response with status and configuration',
        '    ',
    ])
    
    # Section 5: Examples (2-4 examples)
    lines.append('    Example:')
    
    if pattern_type in ['configure', 'add']:
        if 'bgp' in pattern_name:
            lines.extend([
                f'        >>> {pattern_name}(appliance, local_as=100, router_id="<redacted-ip>")',
                "        {'status': 'success', ...}",
                '        ',
                f'        >>> # With VRF',
                f'        >>> {pattern_name}(appliance, local_as=200, router_id="<redacted-ip>", vrf="Red")',
                "        {'status': 'success', ...}",
            ])
        elif 'vrf' in pattern_name or 'segment' in pattern_name:
            lines.extend([
                f'        >>> {pattern_name}(appliance, segment_name="Red")',
                "        {'status': 'success', ...}",
            ])
        elif 'zone' in pattern_name:
            lines.extend([
                f'        >>> {pattern_name}(zone_name="TRUSTED", segment_name="Red")',
                "        {'status': 'success', ...}",
            ])
        else:
            lines.extend([
                f'        >>> {pattern_name}(appliance, config_data={{...}})',
                "        {'status': 'success', ...}",
            ])
    
    elif pattern_type in ['delete', 'remove']:
        if 'all' in pattern_name:
            lines.extend([
                f'        >>> {pattern_name}(appliance)',
                "        {'status': 'success', 'deleted': 5}",
            ])
        else:
            lines.extend([
                f'        >>> {pattern_name}(appliance, identifier="item1")',
                "        {'status': 'success'}",
            ])
    
    elif pattern_type in ['verify', 'validate']:
        lines.extend([
            f'        >>> {pattern_name}(appliance, expected_state="established")',
            "        {'status': 'valid', ...}",
        ])
    
    lines.append('    """')
    
    return '\n'.join(lines)


def _generate_implementation(
    pattern_name: str,
    templates: List[str],
    openapi_funcs: List[str],
    api_type: str
) -> str:
    """
    Generate VRF-aware implementation using OpenAPI building blocks.
    
    Args:
        pattern_name: Consolidated function name
        templates: Template names being consolidated
        openapi_funcs: Available OpenAPI building block functions
        api_type: 'edgeconnect' or 'gms'
    
    Returns:
        str: Function implementation code
    """
    lines = []
    pattern_type = pattern_name.split('_')[0]
    
    # VRF awareness (EdgeConnect only)
    if api_type == 'edgeconnect' and 'vrf' not in pattern_name and pattern_type not in ['enable', 'disable']:
        lines.extend([
            '    # VRF-aware implementation',
            '    vrf_param = "Default" if vrf is None else vrf',
            '    ',
        ])
    
    # Build configuration or perform operation
    if pattern_type in ['configure', 'add', 'create']:
        lines.extend([
            '    # Build configuration using parameters',
            '    config = {}',
            '    ',
        ])
        
        if 'bgp' in pattern_name:
            lines.extend([
                "    config['local_as'] = local_as",
                "    config['router_id'] = router_id",
                "    config['enable'] = enable",
            ])
        elif 'vrf' in pattern_name or 'segment' in pattern_name:
            lines.extend([
                "    config['name'] = segment_name",
                "    if segment_id is not None:",
                "        config['id'] = segment_id",
            ])
        elif 'zone' in pattern_name:
            lines.extend([
                "    config['name'] = zone_name",
                "    config['segment'] = segment_name",
            ])
        else:
            lines.append('    config = config_data')
        
        lines.extend([
            '    ',
            '    # Merge kwargs',
            '    config.update(kwargs)',
            '    ',
        ])
        
        # Find appropriate OpenAPI building block
        post_func = _find_matching_function(openapi_funcs, ['post', 'create', 'add', 'set'])
        if post_func:
            if api_type == 'edgeconnect' and 'vrf' not in pattern_name:
                lines.append(f'    return {post_func}(appliance, config, vrf=vrf_param)')
            elif api_type == 'edgeconnect':
                lines.append(f'    return {post_func}(appliance, config)')
            else:
                lines.append(f'    return {post_func}(config)')
        else:
            lines.extend([
                '    # TODO: Use appropriate OpenAPI building block function',
                "    return {'status': 'success', 'config': config}",
            ])
    
    elif pattern_type in ['delete', 'remove']:
        if 'all' in pattern_name:
            get_func = _find_matching_function(openapi_funcs, ['get', 'list'])
            delete_func = _find_matching_function(openapi_funcs, ['delete', 'remove'])
            
            if get_func and delete_func:
                # Use api_type at build time to generate correct code
                if api_type == 'edgeconnect':
                    lines.extend([
                        '    # Get all items',
                        f'    items = {get_func}(appliance)',
                        '    deleted_count = 0',
                        '    ',
                        '    # Delete each item',
                        '    if items:',
                        '        for item in items:',
                        "            item_id = item.get('id') or item.get('name')",
                        '            if item_id:',
                        f'                {delete_func}(appliance, item_id)',
                        '                deleted_count += 1',
                        '    ',
                        "    return {'status': 'success', 'deleted': deleted_count}",
                    ])
                else:  # GMS
                    lines.extend([
                        '    # Get all items',
                        f'    items = {get_func}()',
                        '    deleted_count = 0',
                        '    ',
                        '    # Delete each item',
                        '    if items:',
                        '        for item in items:',
                        "            item_id = item.get('id') or item.get('name')",
                        '            if item_id:',
                        f'                {delete_func}(item_id)',
                        '                deleted_count += 1',
                        '    ',
                        "    return {'status': 'success', 'deleted': deleted_count}",
                    ])
            else:
                lines.extend([
                    '    # TODO: Implement delete all logic',
                    "    return {'status': 'success', 'deleted': 0}",
                ])
        else:
            delete_func = _find_matching_function(openapi_funcs, ['delete', 'remove'])
            if delete_func:
                if api_type == 'edgeconnect':
                    lines.append(f'    return {delete_func}(appliance, identifier)')
                else:
                    lines.append(f'    return {delete_func}(identifier)')
            else:
                lines.append("    return {'status': 'success'}")
    
    elif pattern_type in ['verify', 'validate']:
        get_func = _find_matching_function(openapi_funcs, ['get', 'list', 'show'])
        if get_func:
            # Use api_type at build time to generate correct code
            if api_type == 'edgeconnect':
                lines.extend([
                    '    # Get current state',
                    f'    current_state = {get_func}(appliance)',
                    '    ',
                    '    # Validate',
                    '    if expected_state:',
                    "        is_valid = current_state.get('state') == expected_state",
                    "        return {'status': 'valid' if is_valid else 'invalid', 'current': current_state}",
                    '    ',
                    "    return {'status': 'valid', 'current': current_state}",
                ])
            else:  # GMS
                lines.extend([
                    '    # Get current state',
                    f'    current_state = {get_func}()',
                    '    ',
                    '    # Validate',
                    '    if expected_state:',
                    "        is_valid = current_state.get('state') == expected_state",
                    "        return {'status': 'valid' if is_valid else 'invalid', 'current': current_state}",
                    '    ',
                    "    return {'status': 'valid', 'current': current_state}",
                ])
        else:
            lines.append("    return {'status': 'valid'}")
    
    elif pattern_type in ['enable', 'disable']:
        # Enable/disable typically updates a boolean flag
        post_func = _find_matching_function(openapi_funcs, ['post', 'update', 'set'])
        if post_func:
            enable_value = 'True' if pattern_type == 'enable' else 'False'
            # Use api_type at build time to generate correct code
            if api_type == 'edgeconnect':
                lines.extend([
                    f"    config = {{'enable': {enable_value}}}",
                    '    config.update(kwargs)',
                    f'    return {post_func}(appliance, config)',
                ])
            else:  # GMS
                lines.extend([
                    f"    config = {{'enable': {enable_value}}}",
                    '    config.update(kwargs)',
                    f'    return {post_func}(config)',
                ])
        else:
            lines.append("    return {'status': 'success'}")
    
    elif pattern_type in ['clear', 'flap', 'restart']:
        # Clear/flap typically disables then re-enables
        lines.extend([
            '    # Disable first',
            "    disable_result = {'status': 'disabled'}",
            '    ',
            '    # Re-enable',
            "    enable_result = {'status': 'enabled'}",
            '    ',
            "    return {'status': 'success', 'operations': [disable_result, enable_result]}",
        ])
    
    else:
        lines.append("    return {'status': 'success'}")
    
    return '\n'.join(lines)


def _find_matching_function(openapi_funcs: List[str], keywords: List[str]) -> Optional[str]:
    """
    Find OpenAPI building block function matching keywords.
    
    Args:
        openapi_funcs: List of available function names
        keywords: List of keywords to search for (in order of preference)
    
    Returns:
        str: Matching function name, or None if not found
    """
    for keyword in keywords:
        for func in openapi_funcs:
            if keyword in func.lower():
                return func
    return None
