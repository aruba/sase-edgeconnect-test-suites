"""
Nat Policy REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: natPolicy

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_current_nat_policies: Get current NAT policies
    - modify_current_nat_policies: Modify current NAT policies
    - delete_multiple_natMaps: Delete multiple rules from multiple maps
    - delete_nat_map_mapname: Delete NAT map {mapName}.
    - get_setting_nat_map_mapname: Get the setting of NAT map {mapName}.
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


def get_current_nat_policies(
    appliance: dict,
) -> dict:
    """
    Get current NAT policies
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_current_nat_policies(appliance)
    """
    logger.debug(f"get_current_nat_policies(appliance={appliance})")
    
    url = RestURL.NAT_MAPS
    
    return applianceGetBySp(url, appliance)


def modify_current_nat_policies(
    appliance: dict,
    data: Dict[str, Any],
    options: Dict[str, Any],
) -> dict:
    """
    Modify current NAT policies
    
    Args:
        appliance: Appliance dict object with session
        data: No description
        options: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> modify_current_nat_policies(appliance, data={...}, options={...})
    """
    logger.debug(f"modify_current_nat_policies(appliance={appliance})")
    
    url = RestURL.NAT_MAPS
    
    payload = {
        "data": data,
        "options": options,
    }
    
    return appliancePostBySp(url, payload, appliance)


def delete_multiple_natMaps(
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
        >>> delete_multiple_natMaps(appliance, map1={...}, map2={...})
    """
    logger.debug(f"delete_multiple_natMaps(appliance={appliance})")
    
    url = RestURL.NAT_MAPS_DELETE_MULTIPLE
    
    payload = {
        "map1": map1,
        "map2": map2,
    }
    
    return appliancePostBySp(url, payload, appliance)


def delete_nat_map_mapname(
    appliance: dict,
    map_name: str,
) -> dict:
    """
    Delete NAT map {mapName}.
    
    Args:
        appliance: Appliance dict object with session
        map_name: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_nat_map_mapname(appliance, map_name="value")
    """
    logger.debug(f"delete_nat_map_mapname(appliance={appliance}, map_name={map_name})")
    
    url = RestURL.NAT_MAPS_MAP_NAME % (map_name)
    
    return applianceRestDeleteBySp(url, appliance)


def get_setting_nat_map_mapname(
    appliance: dict,
    map_name: str,
) -> dict:
    """
    Get the setting of NAT map {mapName}.
    
    Args:
        appliance: Appliance dict object with session
        map_name: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_setting_nat_map_mapname(appliance, map_name="value")
    """
    logger.debug(f"get_setting_nat_map_mapname(appliance={appliance}, map_name={map_name})")
    
    url = RestURL.NAT_MAPS_MAP_NAME % (map_name)
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_natPolicy(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure natPolicy with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_natPolicy("<redacted-ip>", config)
    """
    logger.info(f"Configuring natPolicy on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_natPolicy is a template - customize for your use case")
    return {}

