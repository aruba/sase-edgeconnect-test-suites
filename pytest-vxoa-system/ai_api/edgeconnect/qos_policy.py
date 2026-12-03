"""
Qos Policy REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: qosPolicy

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_current_qos_policies: Get current qos policies
    - modify_current_qos_policies: Modify current qos policies
    - get_default_rules_qos_map: Get default rules for qos map
    - delete_multiple_qosMaps: Delete multiple rules from multiple maps
    - delete_dscp_overrides_appliance: Delete DSCP overrides on the appliance
    - get_currently_defined_dscp_overrides: Get currently defined DSCP overrides
    - update_create_dscp_overrides_appliance: Update/Create DSCP overrides on the appliance
    - delete_qos_map_mapname: Delete qos map {mapName}.
    - get_setting_qos_map_mapname: Get the setting of qos map {mapName}.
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


def get_current_qos_policies(
    appliance: dict,
) -> dict:
    """
    Get current qos policies
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_current_qos_policies(appliance)
    """
    logger.debug(f"get_current_qos_policies(appliance={appliance})")
    
    url = RestURL.QOS_MAPS
    
    return applianceGetBySp(url, appliance)


def modify_current_qos_policies(
    appliance: dict,
    data: Dict[str, Any],
    options: Dict[str, Any],
) -> dict:
    """
    Modify current qos policies
    
    Args:
        appliance: Appliance dict object with session
        data: No description
        options: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> modify_current_qos_policies(appliance, data={...}, options={...})
    """
    logger.debug(f"modify_current_qos_policies(appliance={appliance})")
    
    url = RestURL.QOS_MAPS
    
    payload = {
        "data": data,
        "options": options,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_default_rules_qos_map(
    appliance: dict,
) -> dict:
    """
    Get default rules for qos map
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_default_rules_qos_map(appliance)
    """
    logger.debug(f"get_default_rules_qos_map(appliance={appliance})")
    
    url = RestURL.QOS_MAPS_DEFAULT_RULES
    
    return applianceGetBySp(url, appliance)


def delete_multiple_qosMaps(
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
        >>> delete_multiple_qosMaps(appliance, map1={...}, map2={...})
    """
    logger.debug(f"delete_multiple_qosMaps(appliance={appliance})")
    
    url = RestURL.QOS_MAPS_DELETE_MULTIPLE
    
    payload = {
        "map1": map1,
        "map2": map2,
    }
    
    return appliancePostBySp(url, payload, appliance)


def delete_dscp_overrides_appliance(
    appliance: dict,
) -> dict:
    """
    Delete DSCP overrides on the appliance
    
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_dscp_overrides_appliance(appliance)
    """
    logger.debug(f"delete_dscp_overrides_appliance(appliance={appliance})")
    
    url = RestURL.DSCP_OVERRIDE
    
    return applianceRestDeleteBySp(url, appliance)


def get_currently_defined_dscp_overrides(
    appliance: dict,
) -> dict:
    """
    Get currently defined DSCP overrides
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_currently_defined_dscp_overrides(appliance)
    """
    logger.debug(f"get_currently_defined_dscp_overrides(appliance={appliance})")
    
    url = RestURL.DSCP_OVERRIDE
    
    return applianceGetBySp(url, appliance)


def update_create_dscp_overrides_appliance(
    appliance: dict,
    data: dict,
) -> dict:
    """
    Update/Create DSCP overrides on the appliance
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> update_create_dscp_overrides_appliance(appliance)
    """
    logger.debug(f"update_create_dscp_overrides_appliance(appliance={appliance})")
    
    url = RestURL.DSCP_OVERRIDE
    
    
    return appliancePostBySp(url, data, appliance)


def delete_qos_map_mapname(
    appliance: dict,
    map_name: str,
) -> dict:
    """
    Delete qos map {mapName}.
    
    Args:
        appliance: Appliance dict object with session
        map_name: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_qos_map_mapname(appliance, map_name="value")
    """
    logger.debug(f"delete_qos_map_mapname(appliance={appliance}, map_name={map_name})")
    
    url = RestURL.QOS_MAPS_MAP_NAME % (map_name)
    
    return applianceRestDeleteBySp(url, appliance)


def get_setting_qos_map_mapname(
    appliance: dict,
    map_name: str,
) -> dict:
    """
    Get the setting of qos map {mapName}.
    
    Args:
        appliance: Appliance dict object with session
        map_name: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_setting_qos_map_mapname(appliance, map_name="value")
    """
    logger.debug(f"get_setting_qos_map_mapname(appliance={appliance}, map_name={map_name})")
    
    url = RestURL.QOS_MAPS_MAP_NAME % (map_name)
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_qosPolicy(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure qosPolicy with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_qosPolicy("<redacted-ip>", config)
    """
    logger.info(f"Configuring qosPolicy on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_qosPolicy is a template - customize for your use case")
    return {}

