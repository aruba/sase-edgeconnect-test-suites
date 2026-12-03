"""
Route Policy REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: routePolicy

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_dependency_route_map: Get dependency information for route map
    - get_current_route_policies: Get current route policies
    - modify_current_route_policies: Modify current route policies
    - delete_multiple_routeMaps: Delete multiple rules from multiple maps
    - delete_route_map_mapname: Delete route map {mapName}.
    - get_setting_route_map_mapname: Get the setting of route map {mapName}.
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


def get_dependency_route_map(
    appliance: dict,
    name: str,
) -> dict:
    """
    Get dependency information for route map
    
    Args:
        appliance: Appliance dict object with session
        name: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_dependency_route_map(appliance, name="value")
    """
    logger.debug(f"get_dependency_route_map(appliance={appliance}, name={name})")
    
    url = RestURL.ROUTE_MAP_DEPENDENCIES_NAME % (name)
    
    return applianceGetBySp(url, appliance)


def get_current_route_policies(
    appliance: dict,
) -> dict:
    """
    Get current route policies
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_current_route_policies(appliance)
    """
    logger.debug(f"get_current_route_policies(appliance={appliance})")
    
    url = RestURL.ROUTE_MAPS
    
    return applianceGetBySp(url, appliance)


def modify_current_route_policies(
    appliance: dict,
    data: Dict[str, Any],
    options: Dict[str, Any],
) -> dict:
    """
    Modify current route policies
    
    Args:
        appliance: Appliance dict object with session
        data: No description
        options: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> modify_current_route_policies(appliance, data={...}, options={...})
    """
    logger.debug(f"modify_current_route_policies(appliance={appliance})")
    
    url = RestURL.ROUTE_MAPS
    
    payload = {
        "data": data,
        "options": options,
    }
    
    return appliancePostBySp(url, payload, appliance)


def delete_multiple_routeMaps(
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
        >>> delete_multiple_routeMaps(appliance, map1={...}, map2={...})
    """
    logger.debug(f"delete_multiple_routeMaps(appliance={appliance})")
    
    url = RestURL.ROUTE_MAP_DELETE
    
    payload = {
        "map1": map1,
        "map2": map2,
    }
    
    return appliancePostBySp(url, payload, appliance)


def delete_route_map_mapname(
    appliance: dict,
    map_name: str,
) -> dict:
    """
    Delete route map {mapName}.
    
    Args:
        appliance: Appliance dict object with session
        map_name: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_route_map_mapname(appliance, map_name="value")
    """
    logger.debug(f"delete_route_map_mapname(appliance={appliance}, map_name={map_name})")
    
    url = RestURL.ROUTE_MAPS_MAP_NAME % (map_name)
    
    return applianceRestDeleteBySp(url, appliance)


def get_setting_route_map_mapname(
    appliance: dict,
    map_name: str,
) -> dict:
    """
    Get the setting of route map {mapName}.
    
    Args:
        appliance: Appliance dict object with session
        map_name: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_setting_route_map_mapname(appliance, map_name="value")
    """
    logger.debug(f"get_setting_route_map_mapname(appliance={appliance}, map_name={map_name})")
    
    url = RestURL.ROUTE_MAPS_MAP_NAME % (map_name)
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_routePolicy(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure routePolicy with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_routePolicy("<redacted-ip>", config)
    """
    logger.info(f"Configuring routePolicy on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_routePolicy is a template - customize for your use case")
    return {}

