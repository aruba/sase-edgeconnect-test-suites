"""
Security Maps REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: securityMaps

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_security_policies: Get Security Policies
    - add_edit_security_policies: Add/Edit Security Policies
    - get_security_policies_map_name: Get Security Policies by map name
    - delete_security_policy_zone_map: Delete Security Policy by zone map
    - get_security_policies_map_name_get: Get Security Policies by map name & zone map
    - delete_rule_priority: Delete rule by priority
    - get_security_policies_get: Get Security Policies Settings
    - edit_security_policies: Edit Security Policies Settings
    - get_security_policies_map_name_get: Get Security Policies Settings by map name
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


def get_security_policies(
    appliance: dict,
) -> dict:
    """
    Get Security Policies
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_security_policies(appliance)
    """
    logger.debug(f"get_security_policies(appliance={appliance})")
    
    url = RestURL.SECURITY_MAPS
    
    return applianceGetBySp(url, appliance)


def add_edit_security_policies(
    appliance: dict,
    data: Optional[Dict[str, Any]] = None,
    options: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Add/Edit Security Policies
    
    Args:
        appliance: Appliance dict object with session
        data: No description
        options: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_edit_security_policies(appliance)
    """
    logger.debug(f"add_edit_security_policies(appliance={appliance})")
    
    url = RestURL.SECURITY_MAPS
    
    payload = {
        "data": data,
        "options": options,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_security_policies_map_name(
    appliance: dict,
    map_name: str,
) -> dict:
    """
    Get Security Policies by map name
    
    Args:
        appliance: Appliance dict object with session
        map_name: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_security_policies_map_name(appliance, map_name="value")
    """
    logger.debug(f"get_security_policies_map_name(appliance={appliance}, map_name={map_name})")
    
    url = RestURL.SECURITY_MAPS_MAP_NAME % (map_name)
    
    return applianceGetBySp(url, appliance)


def delete_security_policy_zone_map(
    appliance: dict,
    map_name: str,
    zone_map: str,
) -> dict:
    """
    Delete Security Policy by zone map
    
    Args:
        appliance: Appliance dict object with session
        map_name: Path parameter
        zone_map: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_security_policy_zone_map(appliance, map_name="value", zone_map="value")
    """
    logger.debug(f"delete_security_policy_zone_map(appliance={appliance}, map_name={map_name}, zone_map={zone_map})")
    
    url = RestURL.DELETE_SECURITY_MAPS % (map_name, zone_map)
    
    return applianceRestDeleteBySp(url, appliance)


def get_security_policies_map_name_get(
    appliance: dict,
    map_name: str,
    zone_map: str,
) -> dict:
    """
    Get Security Policies by map name & zone map
    
    Args:
        appliance: Appliance dict object with session
        map_name: Path parameter
        zone_map: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_security_policies_map_name_get(appliance, map_name="value", zone_map="value")
    """
    logger.debug(f"get_security_policies_map_name_get(appliance={appliance}, map_name={map_name}, zone_map={zone_map})")
    
    url = RestURL.DELETE_SECURITY_MAPS % (map_name, zone_map)
    
    return applianceGetBySp(url, appliance)


def delete_rule_priority(
    appliance: dict,
    map_name: str,
    zone_map: str,
    priority: str,
) -> dict:
    """
    Delete rule by priority
    
    Args:
        appliance: Appliance dict object with session
        map_name: Path parameter
        zone_map: Path parameter
        priority: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_rule_priority(appliance, map_name="value", zone_map="value", priority="value")
    """
    logger.debug(f"delete_rule_priority(appliance={appliance}, map_name={map_name}, zone_map={zone_map}, priority={priority})")
    
    url = RestURL.SECURITY_MAPS_MAP_NAME_ZONE_MAP_PRIORITY % (map_name, zone_map, priority)
    
    return applianceRestDeleteBySp(url, appliance)


def get_security_policies_get(
    appliance: dict,
) -> dict:
    """
    Get Security Policies Settings
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_security_policies_get(appliance)
    """
    logger.debug(f"get_security_policies_get(appliance={appliance})")
    
    url = RestURL.SECURITY_MAPS_SETTINGS
    
    return applianceGetBySp(url, appliance)


def edit_security_policies(
    appliance: dict,
    map1: Dict[str, Any],
) -> dict:
    """
    Edit Security Policies Settings
    
    Args:
        appliance: Appliance dict object with session
        map1: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> edit_security_policies(appliance, map1={...})
    """
    logger.debug(f"edit_security_policies(appliance={appliance})")
    
    url = RestURL.SECURITY_MAPS_SETTINGS
    
    payload = {
        "map1": map1,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_security_policies_map_name_get(
    appliance: dict,
    map_name: str,
) -> dict:
    """
    Get Security Policies Settings by map name
    
    Args:
        appliance: Appliance dict object with session
        map_name: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_security_policies_map_name_get(appliance, map_name="value")
    """
    logger.debug(f"get_security_policies_map_name_get(appliance={appliance}, map_name={map_name})")
    
    url = RestURL.SECURITY_MAPS_SETTINGS_MAP_NAME % (map_name)
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_securityMap(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure securityMap with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_securityMap("<redacted-ip>", config)
    """
    logger.info(f"Configuring securityMap on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_securityMap is a template - customize for your use case")
    return {}

