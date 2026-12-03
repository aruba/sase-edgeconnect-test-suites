"""
RedistRouteMaps REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: redistRouteMaps

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_redist_route_maps: Get redistribution route maps
    - update_redist_route_maps: Update redistribution route maps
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


def get_redist_route_maps(
    appliance: dict,
) -> dict:
    """
    Get redistribution route maps
    
    Returns:
        dict: API response containing redistribution route maps
    
    Example:
        >>> get_redist_route_maps(appliance)
    """
    logger.debug(f"get_redist_route_maps(appliance={appliance})")
    
    url = RestURL.REDIST_ROUTE_MAPS
    
    return applianceGetBySp(url, appliance)


def update_redist_route_maps(
    appliance: dict,
    route_maps_data: dict,
) -> dict:
    """
    Update redistribution route maps
    
    Args:
        appliance: Appliance dictionary
        route_maps_data: Route maps configuration data
    
    Returns:
        dict: API response
    
    Example:
        >>> route_maps = {
        ...     "map1": {"action": "permit", "metric": 100},
        ...     "map2": {"action": "deny"}
        ... }
        >>> update_redist_route_maps(appliance, route_maps)
    """
    logger.debug(f"update_redist_route_maps(appliance={appliance}, route_maps_data={route_maps_data})")
    
    url = RestURL.REDIST_ROUTE_MAPS
    
    return appliancePostBySp(url, route_maps_data, appliance)


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_redist_route_map_by_name(
    appliance: dict,
    name: str
) -> Optional[Dict[str, Any]]:
    """
    Get redistribution route map by name.
    
    Args:
        appliance: Appliance dictionary
        name: Route map name
    
    Returns:
        Optional[Dict[str, Any]]: Route map data or None if not found
    
    Example:
        >>> route_map = get_redist_route_map_by_name(appliance, "map1")
    """
    logger.debug(f"Getting redist route map by name: {name}")
    
    route_maps = get_redist_route_maps(appliance)
    
    if name in route_maps:
        return route_maps[name]
    
    logger.warning(f"Redist route map '{name}' not found")
    return None


def redist_route_map_exists(
    appliance: dict,
    name: str
) -> bool:
    """
    Check if redistribution route map exists.
    
    Args:
        appliance: Appliance dictionary
        name: Route map name
    
    Returns:
        bool: True if route map exists
    
    Example:
        >>> if redist_route_map_exists(appliance, "map1"):
        ...     print("Route map exists")
    """
    return get_redist_route_map_by_name(appliance, name) is not None


def create_redist_route_map(
    appliance: dict,
    name: str,
    action: str = "permit",
    metric: Optional[int] = None,
    **kwargs
) -> dict:
    """
    Create a redistribution route map.
    
    Args:
        appliance: Appliance dictionary
        name: Route map name
        action: Action (permit or deny)
        metric: Metric value
        **kwargs: Additional route map parameters
    
    Returns:
        dict: API response
    
    Example:
        >>> create_redist_route_map(appliance, "map1", action="permit", metric=100)
    """
    logger.info(f"Creating redist route map: {name}")
    
    # Get existing route maps
    route_maps = get_redist_route_maps(appliance)
    
    # Create new route map entry
    route_map_data = {"action": action}
    if metric is not None:
        route_map_data["metric"] = metric
    route_map_data.update(kwargs)
    
    # Add to existing maps
    route_maps[name] = route_map_data
    
    return update_redist_route_maps(appliance, route_maps)


def delete_redist_route_map(
    appliance: dict,
    name: str
) -> Optional[dict]:
    """
    Delete a redistribution route map by name.
    
    Args:
        appliance: Appliance dictionary
        name: Route map name
    
    Returns:
        Optional[dict]: API response or None if not found
    
    Example:
        >>> delete_redist_route_map(appliance, "map1")
    """
    logger.info(f"Deleting redist route map: {name}")
    
    route_maps = get_redist_route_maps(appliance)
    
    if name in route_maps:
        del route_maps[name]
        return update_redist_route_maps(appliance, route_maps)
    
    logger.warning(f"Redist route map '{name}' not found for deletion")
    return None


def delete_all_redist_route_maps(
    appliance: dict
) -> dict:
    """
    Delete all redistribution route maps.
    
    Args:
        appliance: Appliance dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_all_redist_route_maps(appliance)
    """
    logger.info(f"Deleting all redist route maps on {appliance.get('name', 'appliance')}")
    
    return update_redist_route_maps(appliance, {})


def get_redist_route_maps_summary(
    appliance: dict
) -> Dict[str, Any]:
    """
    Get summary of redistribution route maps.
    
    Args:
        appliance: Appliance dictionary
    
    Returns:
        Dict[str, Any]: Summary with count and list of route map names
    
    Example:
        >>> summary = get_redist_route_maps_summary(appliance)
        >>> print(f"Total route maps: {summary['count']}")
    """
    logger.debug(f"Getting redist route maps summary for {appliance.get('name', 'appliance')}")
    
    route_maps = get_redist_route_maps(appliance)
    
    return {
        "count": len(route_maps),
        "route_map_names": list(route_maps.keys()),
        "route_maps": route_maps
    }
