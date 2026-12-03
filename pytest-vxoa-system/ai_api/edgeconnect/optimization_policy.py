"""
Optimization Policy REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: optimizationPolicy

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_current_optimization_policies: Get current optimization policies
    - modify_current_optimization_policies: Modify current optimization policies
    - get_default_rules_optimization_map: Get default rules for optimization map
    - delete_multiple_optimizationMaps: Delete multiple rules from multiple maps
    - delete_optimization_map_mapname: Delete optimization map {mapName}.
    - get_setting_optimization_map_mapname: Get the setting of optimization map {mapName}.
"""

import logging
from typing import Optional, List, Dict, Any
from api.common.appliancerestsession import (
    RestURL,
    applianceGetBySp,
    appliancePostBySp,
    applianceRestDeleteBySp
)


logger = logging.getLogger(__name__)


def get_current_optimization_policies(
    appliance: dict,
) -> dict:
    """
    Get current optimization policies
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_current_optimization_policies(appliance)
    """
    logger.debug(f"get_current_optimization_policies(appliance={appliance})")
    
    url = RestURL.OPTIMIZATION_MAPS
    
    return applianceGetBySp(url, appliance)


def modify_current_optimization_policies(
    appliance: dict,
    data: Dict[str, Any],
    options: Dict[str, Any],
) -> dict:
    """
    Modify current optimization policies
    
    Args:
        appliance: Appliance dict object with session
        data: No description
        options: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> modify_current_optimization_policies(appliance, data={...}, options={...})
    """
    logger.debug(f"modify_current_optimization_policies(appliance={appliance})")
    
    url = RestURL.OPTIMIZATION_MAPS
    
    payload = {
        "data": data,
        "options": options,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_default_rules_optimization_map(
    appliance: dict,
) -> dict:
    """
    Get default rules for optimization map
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_default_rules_optimization_map(appliance)
    """
    logger.debug(f"get_default_rules_optimization_map(appliance={appliance})")
    
    url = RestURL.OPTIMIZATION_MAPS_DEFAULT_RULES
    
    return applianceGetBySp(url, appliance)


def delete_multiple_optimizationMaps(
    appliance: dict,
    map1: Dict[str, Any],
    map2: Dict[str, Any],
) -> dict:
    """
    Delete multiple rules from multiple maps
    
    Args:
        appliance: Appliance dict object with session
        map1: No description
        map2: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_multiple_optimizationMaps(appliance, map1={...}, map2={...})
    """
    logger.debug(f"delete_multiple_optimizationMaps(appliance={appliance})")
    
    url = RestURL.OPTIMIZATION_MAP_DELETE
    
    payload = {
        "map1": map1,
        "map2": map2,
    }
    
    return appliancePostBySp(url, payload, appliance)


def delete_optimization_map_mapname(
    appliance: dict,
    map_name: str,
) -> dict:
    """
    Delete optimization map {mapName}.
    
    Args:
        appliance: Appliance dict object with session
        map_name: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_optimization_map_mapname(appliance, map_name="value")
    """
    logger.debug(f"delete_optimization_map_mapname(appliance={appliance}, map_name={map_name})")
    
    url = RestURL.OPTIMIZATION_MAPS_MAP_NAME % (map_name)
    
    return applianceRestDeleteBySp(url, appliance)


def get_setting_optimization_map_mapname(
    appliance: dict,
    map_name: str,
) -> dict:
    """
    Get the setting of optimization map {mapName}.
    
    Args:
        appliance: Appliance dict object with session
        map_name: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_setting_optimization_map_mapname(appliance, map_name="value")
    """
    logger.debug(f"get_setting_optimization_map_mapname(appliance={appliance}, map_name={map_name})")
    
    url = RestURL.OPTIMIZATION_MAPS_MAP_NAME % (map_name)
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_optimizationPolicy(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure optimizationPolicy with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_optimizationPolicy("<redacted-ip>", config)
    """
    logger.info(f"Configuring optimizationPolicy on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_optimizationPolicy is a template - customize for your use case")
    return {}

